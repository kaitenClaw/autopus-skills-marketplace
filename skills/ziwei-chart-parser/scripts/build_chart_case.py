#!/usr/bin/env python3
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image

PALACE_REGION_ORDER = [
    "top_left",
    "top_mid_left",
    "top_mid_right",
    "top_right",
    "mid_left_top",
    "mid_right_top",
    "mid_left_bottom",
    "mid_right_bottom",
    "bottom_left",
    "bottom_mid_left",
    "bottom_mid_right",
    "bottom_right",
]


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = value.replace("**", "starstar")
    value = re.sub(r"[^a-z0-9\u4e00-\u9fff_-]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value or "unknown"


def build_case_slug(parsed: Dict, image_path: Path) -> str:
    basic = parsed.get("basic_info", {})
    name = basic.get("name") or "unknown-name"
    dt = basic.get("true_solar_time") or basic.get("clock_time") or image_path.stem
    dt = dt.replace(":", "-").replace(" ", "_")
    return f"{slugify(str(name))}__{slugify(str(dt))}"


def region_display_name(region_key: str, parsed: Dict) -> str:
    palace_map = parsed.get("palace_map", {})
    labels = [palace for palace, info in palace_map.items() if info.get("region") == region_key]
    if labels:
        return "-".join(labels)
    return region_key


def crop_from_bounds(img: Image.Image, bounds: Dict[str, float], pad: int = 0) -> Image.Image:
    left = max(int(bounds["left"]) - pad, 0)
    top = max(int(bounds["top"]) - pad, 0)
    right = min(int(bounds["right"]) + pad, img.width)
    bottom = min(int(bounds["bottom"]) + pad, img.height)
    return img.crop((left, top, right, bottom))


def main():
    parser = argparse.ArgumentParser(description="Create a per-chart case folder with OCR outputs and 12 palace crops.")
    parser.add_argument("image", help="Path to chart image")
    parser.add_argument("--cases-root", default="./tmp/ziwei-cases", help="Root folder for archived chart cases")
    parser.add_argument("--extract-script", default=None, help="Path to extract_ziwei_ocr.py")
    args = parser.parse_args()

    image_path = Path(args.image).expanduser().resolve()
    script_dir = Path(__file__).resolve().parent
    extract_script = Path(args.extract_script).resolve() if args.extract_script else script_dir / "extract_ziwei_ocr.py"
    cases_root = Path(args.cases_root).expanduser().resolve()
    cases_root.mkdir(parents=True, exist_ok=True)

    staging = cases_root / ".staging"
    staging.mkdir(parents=True, exist_ok=True)

    cmd = [sys.executable, str(extract_script), str(image_path), "--outdir", str(staging)]
    subprocess.run(cmd, check=True)

    parsed_json = staging / f"{image_path.stem}.json"
    parsed_summary = staging / f"{image_path.stem}.summary.md"
    parsed_sqlite = staging / f"{image_path.stem}.sqlite"
    parsed = json.loads(parsed_json.read_text(encoding="utf-8"))

    case_slug = build_case_slug(parsed, image_path)
    case_dir = cases_root / case_slug
    crops_dir = case_dir / "crops"
    crops_dir.mkdir(parents=True, exist_ok=True)

    shutil.copy2(image_path, case_dir / image_path.name)
    shutil.copy2(parsed_json, case_dir / parsed_json.name)
    shutil.copy2(parsed_summary, case_dir / parsed_summary.name)
    shutil.copy2(parsed_sqlite, case_dir / parsed_sqlite.name)

    img = Image.open(image_path)
    regions = parsed.get("regions", {})

    crop_manifest: List[Dict[str, str]] = []
    for idx, region_key in enumerate(PALACE_REGION_ORDER, start=1):
        summary = regions.get(region_key)
        if not summary:
            continue
        bounds = summary.get("bounds")
        if not bounds:
            continue
        display_name = region_display_name(region_key, parsed)
        filename = f"{idx:02d}-{region_key}-{display_name}.png"
        crop = crop_from_bounds(img, bounds, pad=4)
        crop_path = crops_dir / filename
        crop.save(crop_path)
        crop_manifest.append({
            "index": idx,
            "region_key": region_key,
            "display_name": display_name,
            "file": str(crop_path.name),
        })

    for extra_region in ["center", "header", "timeline"]:
        summary = regions.get(extra_region)
        if not summary or not summary.get("bounds"):
            continue
        crop = crop_from_bounds(img, summary["bounds"], pad=4)
        filename = f"extra-{extra_region}.png"
        crop.save(crops_dir / filename)
        crop_manifest.append({
            "index": None,
            "region_key": extra_region,
            "display_name": extra_region,
            "file": filename,
        })

    manifest = {
        "case_slug": case_slug,
        "source_image": image_path.name,
        "basic_info": parsed.get("basic_info", {}),
        "palace_map": parsed.get("palace_map", {}),
        "crop_manifest": crop_manifest,
    }
    (case_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({
        "case_dir": str(case_dir),
        "crops_dir": str(crops_dir),
        "crop_count": len(crop_manifest),
        "case_slug": case_slug,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
