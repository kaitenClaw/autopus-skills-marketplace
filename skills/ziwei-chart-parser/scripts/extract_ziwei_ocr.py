#!/usr/bin/env python3
import argparse
import json
import math
import sqlite3
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image

try:
    from rapidocr_onnxruntime import RapidOCR
except ImportError as e:
    raise SystemExit(
        "Missing dependency: rapidocr_onnxruntime. Run scripts/setup_env.sh first."
    ) from e


@dataclass
class OcrItem:
    text: str
    score: float
    cx: float
    cy: float
    left: float
    top: float
    right: float
    bottom: float
    width: float
    height: float
    region: str


@dataclass
class Region:
    key: str
    kind: str
    left: float
    top: float
    right: float
    bottom: float


def avg(points: List[List[float]]) -> Tuple[float, float, float, float]:
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def build_regions(width: int, height: int) -> List[Region]:
    chart_left = width * 0.025
    chart_right = width * 0.975
    chart_top = height * 0.085
    chart_bottom = height * 0.705

    chart_w = chart_right - chart_left
    chart_h = chart_bottom - chart_top
    col = chart_w / 4
    row = chart_h / 4

    regions = [
        Region("header", "meta", 0, 0, width, chart_top),
        Region("timeline", "timeline", 0, chart_bottom, width, height),
        Region("top_left", "palace_slot", chart_left, chart_top, chart_left + col, chart_top + row),
        Region("top_mid_left", "palace_slot", chart_left + col, chart_top, chart_left + 2 * col, chart_top + row),
        Region("top_mid_right", "palace_slot", chart_left + 2 * col, chart_top, chart_left + 3 * col, chart_top + row),
        Region("top_right", "palace_slot", chart_left + 3 * col, chart_top, chart_right, chart_top + row),
        Region("mid_left_top", "palace_slot", chart_left, chart_top + row, chart_left + col, chart_top + 2 * row),
        Region("center", "center", chart_left + col, chart_top + row, chart_left + 3 * col, chart_top + 3 * row),
        Region("mid_right_top", "palace_slot", chart_left + 3 * col, chart_top + row, chart_right, chart_top + 2 * row),
        Region("mid_left_bottom", "palace_slot", chart_left, chart_top + 2 * row, chart_left + col, chart_top + 3 * row),
        Region("mid_right_bottom", "palace_slot", chart_left + 3 * col, chart_top + 2 * row, chart_right, chart_top + 3 * row),
        Region("bottom_left", "palace_slot", chart_left, chart_top + 3 * row, chart_left + col, chart_bottom),
        Region("bottom_mid_left", "palace_slot", chart_left + col, chart_top + 3 * row, chart_left + 2 * col, chart_bottom),
        Region("bottom_mid_right", "palace_slot", chart_left + 2 * col, chart_top + 3 * row, chart_left + 3 * col, chart_bottom),
        Region("bottom_right", "palace_slot", chart_left + 3 * col, chart_top + 3 * row, chart_right, chart_bottom),
    ]
    return regions


def find_region(cx: float, cy: float, regions: List[Region]) -> str:
    for region in regions:
        if region.left <= cx <= region.right and region.top <= cy <= region.bottom:
            return region.key
    return "outside"


def normalize_text(text: str) -> str:
    return " ".join(text.replace("\n", " ").split())


def group_lines(items: List[OcrItem]) -> List[List[OcrItem]]:
    if not items:
        return []
    items = sorted(items, key=lambda x: (x.cy, x.cx))
    lines: List[List[OcrItem]] = []
    for item in items:
        placed = False
        for line in lines:
            y_anchor = sum(i.cy for i in line) / len(line)
            threshold = max(14.0, (sum(i.height for i in line) / len(line)) * 0.8)
            if abs(item.cy - y_anchor) <= threshold:
                line.append(item)
                placed = True
                break
        if not placed:
            lines.append([item])
    for line in lines:
        line.sort(key=lambda x: x.cx)
    lines.sort(key=lambda line: sum(i.cy for i in line) / len(line))
    return lines


def pick_label(lines: List[str]) -> Optional[str]:
    palace_keywords = ["命宮", "兄弟", "夫妻", "子女", "財帛", "疾厄", "遷移", "交友", "官祿", "田宅", "福德", "父母"]
    for line in lines:
        for kw in palace_keywords:
            if kw in line:
                return kw
    return None


def save_sqlite(db_path: Path, image_path: Path, width: int, height: int, regions: List[Region], items: List[OcrItem], summaries: Dict[str, Dict]):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.executescript(
        """
        DROP TABLE IF EXISTS images;
        DROP TABLE IF EXISTS regions;
        DROP TABLE IF EXISTS ocr_items;
        CREATE TABLE images (
            id INTEGER PRIMARY KEY,
            path TEXT,
            width INTEGER,
            height INTEGER
        );
        CREATE TABLE regions (
            id INTEGER PRIMARY KEY,
            image_id INTEGER,
            region_key TEXT,
            kind TEXT,
            label TEXT,
            left_px REAL,
            top_px REAL,
            right_px REAL,
            bottom_px REAL,
            text_blob TEXT
        );
        CREATE TABLE ocr_items (
            id INTEGER PRIMARY KEY,
            image_id INTEGER,
            region_key TEXT,
            text TEXT,
            score REAL,
            cx REAL,
            cy REAL,
            left_px REAL,
            top_px REAL,
            right_px REAL,
            bottom_px REAL
        );
        """
    )
    cur.execute("INSERT INTO images(path, width, height) VALUES (?, ?, ?)", (str(image_path), width, height))
    image_id = cur.lastrowid
    for region in regions:
        summary = summaries.get(region.key, {})
        cur.execute(
            "INSERT INTO regions(image_id, region_key, kind, label, left_px, top_px, right_px, bottom_px, text_blob) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                image_id,
                region.key,
                region.kind,
                summary.get("label"),
                region.left,
                region.top,
                region.right,
                region.bottom,
                "\n".join(summary.get("lines", [])),
            ),
        )
    for item in items:
        cur.execute(
            "INSERT INTO ocr_items(image_id, region_key, text, score, cx, cy, left_px, top_px, right_px, bottom_px) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (image_id, item.region, item.text, item.score, item.cx, item.cy, item.left, item.top, item.right, item.bottom),
        )
    conn.commit()
    conn.close()


def main():
    parser = argparse.ArgumentParser(description="Extract OCR from a 文墨天機 / 紫微斗數 chart screenshot and organize it by position.")
    parser.add_argument("image", help="Path to chart screenshot")
    parser.add_argument("--outdir", default="./tmp/ziwei-ocr", help="Directory for JSON / SQLite / summary outputs")
    parser.add_argument("--min-score", type=float, default=0.45, help="Discard OCR items below this confidence")
    args = parser.parse_args()

    image_path = Path(args.image).expanduser().resolve()
    outdir = Path(args.outdir).expanduser().resolve()
    outdir.mkdir(parents=True, exist_ok=True)

    img = Image.open(image_path)
    width, height = img.size
    regions = build_regions(width, height)

    engine = RapidOCR()
    raw_result, _ = engine(str(image_path))
    raw_result = raw_result or []

    items: List[OcrItem] = []
    for box, text, score in raw_result:
        text = normalize_text(text)
        if not text or float(score) < args.min_score:
            continue
        left, top, right, bottom = avg(box)
        cx = (left + right) / 2
        cy = (top + bottom) / 2
        region = find_region(cx, cy, regions)
        items.append(
            OcrItem(
                text=text,
                score=float(score),
                cx=cx,
                cy=cy,
                left=left,
                top=top,
                right=right,
                bottom=bottom,
                width=right - left,
                height=bottom - top,
                region=region,
            )
        )

    region_items: Dict[str, List[OcrItem]] = {}
    for item in items:
        region_items.setdefault(item.region, []).append(item)

    summaries: Dict[str, Dict] = {}
    for region in regions:
        r_items = region_items.get(region.key, [])
        lines = [" ".join(piece.text for piece in line) for line in group_lines(r_items)]
        summaries[region.key] = {
            "kind": region.kind,
            "bounds": {"left": region.left, "top": region.top, "right": region.right, "bottom": region.bottom},
            "label": pick_label(lines),
            "line_count": len(lines),
            "lines": lines,
        }

    data = {
        "image": {"path": str(image_path), "width": width, "height": height},
        "regions": summaries,
        "ocr_items": [asdict(item) for item in sorted(items, key=lambda x: (x.region, x.cy, x.cx))],
    }

    json_path = outdir / f"{image_path.stem}.json"
    summary_path = outdir / f"{image_path.stem}.summary.md"
    db_path = outdir / f"{image_path.stem}.sqlite"

    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    parts = [f"# OCR summary for {image_path.name}", ""]
    for region in regions:
        summary = summaries[region.key]
        parts.append(f"## {region.key} ({region.kind})")
        if summary.get("label"):
            parts.append(f"- detected_label: {summary['label']}")
        parts.append(f"- bounds_px: {summary['bounds']}")
        for line in summary["lines"]:
            parts.append(f"- {line}")
        parts.append("")
    summary_path.write_text("\n".join(parts), encoding="utf-8")

    save_sqlite(db_path, image_path, width, height, regions, items, summaries)

    print(json.dumps({
        "json": str(json_path),
        "summary": str(summary_path),
        "sqlite": str(db_path),
        "ocr_item_count": len(items),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
