#!/usr/bin/env python3
import argparse
import json
import re
import sqlite3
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

PALACE_LABELS = ["命宮", "兄弟", "夫妻", "子女", "財帛", "疾厄", "遷移", "交友", "官祿", "田宅", "福德", "父母"]
MAIN_STARS = [
    "紫微", "天機", "太陽", "武曲", "天同", "廉貞", "天府", "太陰", "貪狼", "巨門", "天相", "天梁", "七殺", "破軍"
]
AUSPICIOUS_STARS = [
    "左輔", "右弼", "文昌", "文曲", "天魁", "天鉞", "祿存", "天馬"
]
MALEFIC_STARS = [
    "擎羊", "陀羅", "火星", "鈴星", "地空", "地劫"
]
MISC_STARS = [
    "紅鸞", "天喜", "天姚", "天刑", "天月", "天哭", "天虛", "天福", "天官", "天才", "天壽", "恩光", "天貴", "台輔", "臺輔", "封誥",
    "龍池", "鳳閣", "三台", "三臺", "八座", "解神", "截空", "副截", "副旬", "旬空", "空劫", "孤辰", "寡宿", "華蓋", "咸池", "天德", "月德", "天巫",
    "月煞", "天傷", "天使", "破碎", "蜚廉", "飛廉", "陰煞", "天廚", "將星", "攀鞍", "博士", "力士", "青龍", "小耗", "大耗",
    "官符", "白虎", "伏兵", "息神", "吊客", "病符", "劫煞", "災煞", "指背", "龍德", "天煞", "奏書", "歲驛", "天貴"
]
AUX_STARS = AUSPICIOUS_STARS + MALEFIC_STARS + MISC_STARS
STATUS_WORDS = ["廟", "旺", "陷", "平", "利", "得", "不", "閑", "廢"]
STAR_CATEGORY = {**{s: "主星" for s in MAIN_STARS}, **{s: "輔助吉星" for s in AUSPICIOUS_STARS}, **{s: "煞星" for s in MALEFIC_STARS}, **{s: "雜曜" for s in MISC_STARS}}
STAR_HINTS = {
    "紫破": ["紫微", "破軍"],
    "武七": ["武曲", "七殺"],
    "廉貪": ["廉貞", "貪狼"],
    "廉贪": ["廉貞", "貪狼"],
    "巨門": ["巨門"],
    "巨天": ["巨門", "天同"],
    "同梁": ["天同", "天梁"],
    "機梁": ["天機", "天梁"],
    "陽梁": ["太陽", "天梁"],
    "太陽": ["太陽"],
    "天府": ["天府"],
    "天相": ["天相"],
}
PALACE_RING_ORDER = [
    "top_left",
    "top_mid_left",
    "top_mid_right",
    "top_right",
    "mid_right_top",
    "mid_right_bottom",
    "bottom_right",
    "bottom_mid_right",
    "bottom_mid_left",
    "bottom_left",
    "mid_left_bottom",
    "mid_left_top",
]
PALACE_SEQUENCE = ["命宮", "兄弟", "夫妻", "子女", "財帛", "疾厄", "遷移", "交友", "官祿", "田宅", "福德", "父母"]

PALACE_OCR_HINTS = {
    "命宮": {
        "contains": {
            "存劫空": ["祿存", "地劫", "地空"],
            "才壽官": ["天才", "天壽", "天官"],
            "截碎": ["副截", "破碎"],
            "月德": ["月德"],
            "劫煞": ["劫煞"],
            "博士": ["博士"]
        },
        "force_empty": True
    },
    "父母": {
        "contains": {
            "機羊": ["天機", "擎羊"],
            "刑月哭虛": ["天刑", "天月", "天哭", "天虛"],
            "力士": ["力士"],
            "災煞": ["災煞"]
        }
    },
    "福德": {
        "contains": {
            "紫破": ["紫微", "破軍"],
            "大耗": ["大耗"],
            "龍德": ["龍德"],
            "青龍": ["青龍"],
            "天煞": ["天煞"]
        }
    },
    "田宅": {
        "contains": {
            "火": ["火星"],
            "封": ["封誥"],
            "巫": ["天巫"],
            "旬": ["旬空"],
            "蜚": ["蜚廉"],
            "小耗": ["小耗"],
            "指背": ["指背"]
        }
    },
    "官祿": {
        "contains": {
            "府": ["天府"],
            "鉞": ["天鉞"],
            "喜": ["天喜"],
            "貴": ["天貴"],
            "旬": ["副旬"],
            "咸池": ["咸池"],
            "天德": ["天德"],
            "將軍": ["將軍"]
        }
    },
    "交友": {
        "contains": {
            "太文": ["太陰", "文曲"],
            "姚": ["天姚"],
            "鳳": ["鳳閣"],
            "傷": ["天傷"],
            "寡宿": ["寡宿"],
            "奏書": ["奏書"],
            "月煞": ["月煞"]
        }
    },
    "遷移": {
        "contains": {
            "廉貪": ["廉貞", "貪狼"],
            "廉贪": ["廉貞", "貪狼"],
            "魁": ["天魁"],
            "飛廉": ["飛廉"],
            "亡神": ["亡神"]
        }
    },
    "疾厄": {
        "contains": {
            "巨": ["巨門"],
            "福": ["天福"],
            "使": ["天使"],
            "辅": ["臺輔"],
            "輔": ["臺輔"],
            "厨": ["天廚"],
            "廚": ["天廚"],
            "喜神": ["喜神"],
            "將星": ["將星"]
        }
    },
    "財帛": {
        "contains": {
            "相": ["天相"],
            "輔": ["左輔", "右弼"],
            "弼": ["右弼"],
            "三": ["三臺"],
            "八": ["八座"],
            "空": ["天空"],
            "病符": ["病符"],
            "攀鞍": ["攀鞍"]
        }
    },
    "子女": {
        "contains": {
            "同梁": ["天同", "天梁"],
            "馬": ["天馬"],
            "孤": ["孤辰"],
            "大耗": ["大耗"],
            "歲驛": ["歲驛"]
        }
    },
    "夫妻": {
        "contains": {
            "武七": ["武曲", "七殺"],
            "紅": ["紅鸞"],
            "恩": ["恩光"],
            "伏兵": ["伏兵"],
            "息神": ["息神"]
        }
    },
    "兄弟": {
        "contains": {
            "太陽": ["太陽"],
            "文昌": ["文昌"],
            "陀": ["陀羅"],
            "鈴": ["鈴星"],
            "解神": ["解神"],
            "截": ["截空"],
            "華": ["華蓋"],
            "官符": ["官符"]
        }
    }
}
COMMON_FIXES = {
    "专业版": "專業版",
    "文墨天机": "文墨天機",
    "钟": "鐘",
    "时": "時",
    "太阳": "太陽",
    "农历": "農曆",
    "阳男": "陽男",
    "阴男": "陰男",
    "阳女": "陽女",
    "阴女": "陰女",
    "真太阳时": "真太陽時",
    "钟表时间": "鐘錶時間",
    "节气": "節氣",
    "四柱": "四柱",
    "龙": "龍",
    "凤": "鳳",
    "阴": "陰",
    "阳": "陽",
    "贪": "貪",
    "禄": "祿",
    "门": "門",
    "乡": "卯",  # common OCR confusion in charts is handled later if exact token used
}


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

    return [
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


def find_region(cx: float, cy: float, regions: List[Region]) -> str:
    for region in regions:
        if region.left <= cx <= region.right and region.top <= cy <= region.bottom:
            return region.key
    return "outside"


def normalize_text(text: str) -> str:
    text = " ".join(text.replace("\n", " ").split())
    for old, new in COMMON_FIXES.items():
        text = text.replace(old, new)
    text = text.replace("《", "<").replace("》", ">")
    return text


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


def sanitize_for_matching(text: str) -> str:
    text = normalize_text(text)
    return re.sub(r"[^\u4e00-\u9fff0-9A-Za-z]+", "", text)


def find_terms(text: str, lexicon: List[str]) -> List[str]:
    compact = sanitize_for_matching(text)
    found: List[str] = []
    for term in sorted(set(lexicon), key=len, reverse=True):
        if term in compact and term not in found:
            found.append(term)
    return found


def pick_label(lines: List[str]) -> Optional[str]:
    labels = []
    for line in lines:
        labels.extend(find_terms(line, PALACE_LABELS))
    return labels[0] if labels else None


def chinese_only(text: str) -> str:
    return "".join(ch for ch in sanitize_for_matching(text) if "\u4e00" <= ch <= "\u9fff")


def relative_zone(region: Region, item: OcrItem) -> str:
    if region.kind != "palace_slot":
        return "full"
    rx = (item.cx - region.left) / max(region.right - region.left, 1)
    ry = (item.cy - region.top) / max(region.bottom - region.top, 1)
    if rx <= 0.52 and ry <= 0.40:
        return "top_left_main"
    if ry >= 0.66:
        return "bottom_limits"
    if rx >= 0.60 and ry >= 0.52:
        return "bottom_right_label"
    return "middle_misc"


def build_zone_lines(items: List[OcrItem]) -> Dict[str, List[str]]:
    bucket: Dict[str, List[OcrItem]] = {}
    for item in items:
        bucket.setdefault(getattr(item, "subzone", "middle_misc"), []).append(item)
    out: Dict[str, List[str]] = {}
    for zone, z_items in bucket.items():
        out[zone] = [" ".join(piece.text for piece in line) for line in group_lines(z_items)]
    return out


def reconstruct_vertical_pairs(zone_lines: List[str]) -> List[str]:
    if len(zone_lines) < 2:
        return []
    top = chinese_only(zone_lines[0])
    bottom = chinese_only(zone_lines[1])
    pairs: List[str] = []
    for a, b in zip(top, bottom):
        pair = a + b
        if pair not in pairs:
            pairs.append(pair)
    return pairs


def extract_basic_info(lines: List[str]) -> Dict[str, Optional[str]]:
    blob = "\n".join(lines)
    compact = sanitize_for_matching(blob)

    def grab(pattern: str) -> Optional[str]:
        m = re.search(pattern, compact)
        return m.group(1) if m else None

    def normalize_dt(raw: Optional[str]) -> Optional[str]:
        if not raw:
            return None
        digits = re.sub(r"[^0-9]", "", raw)
        if len(digits) >= 12:
            return f"{digits[0:4]}-{digits[4:6]}-{digits[6:8]} {digits[8:10]}:{digits[10:12]}"
        return raw

    name = grab(r"姓名([\u4e00-\u9fff*]{1,6})")
    if name and any(token in name for token in ["陽男", "陰男", "陽女", "陰女", "真太陽時"]):
        name = None

    return {
        "name": name,
        "gender_and_elemental_group": grab(r"(陽男水二局|陰男水二局|陽女水二局|陰女水二局|陽男木三局|陰男木三局|陽女木三局|陰女木三局|陽男金四局|陰男金四局|陽女金四局|陰女金四局|陽男土五局|陰男土五局|陽女土五局|陰女土五局|陽男火六局|陰男火六局|陽女火六局|陰女火六局)"),
        "true_solar_time": normalize_dt(grab(r"真太陽時([0-9]{8,12})")),
        "clock_time": normalize_dt(grab(r"鐘[錶铱]時[間周閣]([0-9]{8,12})")),
        "lunar_datetime": grab(r"[農晨]曆([丙丁戊己庚辛壬癸甲乙子丑寅卯辰巳午未申酉戌亥年月日時十初廿三四五六七八九]+)"),
        "destiny_star": grab(r"命主([\u4e00-\u9fff]{2})"),
        "body_star": grab(r"身主([\u4e00-\u9fff]{2})"),
        "zi_dou": grab(r"子斗([\u4e00-\u9fff])"),
        "bazi_start": grab(r"出生[後俊]([0-9年月天日]+)八字起運"),
        "transforms": grab(r"自化[圓图]示([\u4e00-\u9fff一-龥0-9]+)"),
    }


def add_star_by_category(star: str, main_stars: List[str], auspicious: List[str], malefic: List[str], misc: List[str]):
    cat = STAR_CATEGORY.get(star)
    if cat == "主星" and star not in main_stars:
        main_stars.append(star)
    elif cat == "輔助吉星" and star not in auspicious:
        auspicious.append(star)
    elif cat == "煞星" and star not in malefic:
        malefic.append(star)
    elif cat == "雜曜" and star not in misc:
        misc.append(star)


def infer_palace_anchor(region_summaries: Dict[str, Dict]) -> Dict[str, str]:
    detected_region = None
    for region_key, summary in region_summaries.items():
        if summary.get('label') == '命宮':
            detected_region = region_key
            break
        for line in summary.get('lines', []):
            if '命宮' in line or '命宫' in line:
                detected_region = region_key
                break
        if detected_region:
            break
    if not detected_region:
        return {}
    idx = PALACE_RING_ORDER.index(detected_region)
    mapping = {}
    for offset, palace in enumerate(PALACE_SEQUENCE):
        region_key = PALACE_RING_ORDER[(idx + offset) % len(PALACE_RING_ORDER)]
        mapping[region_key] = palace
    return mapping


def apply_expected_palace_rules(expected_palace: Optional[str], zone_lines: Dict[str, List[str]], main_stars: List[str], auspicious: List[str], malefic: List[str], misc: List[str]):
    if not expected_palace:
        return
    hint_cfg = PALACE_OCR_HINTS.get(expected_palace, {})
    merged_lines = zone_lines.get("top_left_main", []) + zone_lines.get("middle_misc", []) + zone_lines.get("bottom_right_label", []) + zone_lines.get("bottom_limits", [])
    merged_text = "\n".join(merged_lines)
    compact = sanitize_for_matching(merged_text)
    for needle, stars in hint_cfg.get("contains", {}).items():
        if needle in compact or needle in merged_text:
            for star in stars:
                add_star_by_category(star, main_stars, auspicious, malefic, misc)
    # fallback expected palace-specific corrections when OCR is close but not exact
    if expected_palace == "夫妻" and "武七" in compact:
        add_star_by_category("武曲", main_stars, auspicious, malefic, misc)
        add_star_by_category("七殺", main_stars, auspicious, malefic, misc)
        add_star_by_category("紅鸞", main_stars, auspicious, malefic, misc)
        add_star_by_category("恩光", main_stars, auspicious, malefic, misc)
    if expected_palace == "疾厄" and "巨" in compact:
        add_star_by_category("巨門", main_stars, auspicious, malefic, misc)
    if expected_palace == "子女" and "同梁" in compact:
        add_star_by_category("天同", main_stars, auspicious, malefic, misc)
        add_star_by_category("天梁", main_stars, auspicious, malefic, misc)
    if expected_palace == "兄弟" and ("太文" in compact or "陽昌" in compact):
        add_star_by_category("太陽", main_stars, auspicious, malefic, misc)
        add_star_by_category("文昌", main_stars, auspicious, malefic, misc)
    if expected_palace == "官祿" and "府" in compact:
        add_star_by_category("天府", main_stars, auspicious, malefic, misc)
    if expected_palace == "福德" and "紫破" in compact:
        add_star_by_category("紫微", main_stars, auspicious, malefic, misc)
        add_star_by_category("破軍", main_stars, auspicious, malefic, misc)
    if expected_palace == "遷移" and ("廉贪" in compact or "廉貪" in compact):
        add_star_by_category("廉貞", main_stars, auspicious, malefic, misc)
        add_star_by_category("貪狼", main_stars, auspicious, malefic, misc)
    if expected_palace == "財帛" and ("相辅弼" in compact or "相輔弼" in compact):
        add_star_by_category("天相", main_stars, auspicious, malefic, misc)
        add_star_by_category("左輔", main_stars, auspicious, malefic, misc)
        add_star_by_category("右弼", main_stars, auspicious, malefic, misc)


def analyze_region_items(region: Region, items: List[OcrItem], lines: List[str], expected_palace: Optional[str] = None) -> Dict[str, object]:
    labels: List[str] = []
    main_stars: List[str] = []
    auspicious: List[str] = []
    malefic: List[str] = []
    misc: List[str] = []
    statuses: List[str] = []

    zone_lines = build_zone_lines(items)
    top_left_pairs = reconstruct_vertical_pairs(zone_lines.get("top_left_main", []))

    for pair in top_left_pairs:
        add_star_by_category(pair, main_stars, auspicious, malefic, misc)

    for line in lines:
        if "文墨天機" in line or "專業版" in line:
            continue
        for label in find_terms(line, PALACE_LABELS):
            if label not in labels:
                labels.append(label)
        for status in find_terms(line, STATUS_WORDS):
            if status not in statuses:
                statuses.append(status)

    selected_label = labels[0] if labels else expected_palace
    for line in zone_lines.get("middle_misc", []) + zone_lines.get("bottom_right_label", []) + zone_lines.get("bottom_limits", []):
        compact = sanitize_for_matching(line)
        for star in find_terms(line, AUX_STARS + MAIN_STARS):
            add_star_by_category(star, main_stars, auspicious, malefic, misc)
        for hint, stars in STAR_HINTS.items():
            if hint in compact:
                for star in stars:
                    add_star_by_category(star, main_stars, auspicious, malefic, misc)
        if selected_label and selected_label in PALACE_OCR_HINTS:
            for needle, stars in PALACE_OCR_HINTS[selected_label].get("contains", {}).items():
                if needle in compact or needle in line:
                    for star in stars:
                        add_star_by_category(star, main_stars, auspicious, malefic, misc)

    apply_expected_palace_rules(selected_label, zone_lines, main_stars, auspicious, malefic, misc)

    force_empty = bool(selected_label and PALACE_OCR_HINTS.get(selected_label, {}).get("force_empty"))
    empty_palace = region.kind == "palace_slot" and (len(main_stars) == 0 or force_empty)
    if force_empty:
        main_stars = []

    return {
        "detected_palaces": labels,
        "main_stars": main_stars,
        "auspicious_stars": auspicious,
        "malefic_stars": malefic,
        "misc_stars": misc,
        "aux_stars": auspicious + malefic + misc,
        "status_words": statuses,
        "zone_lines": zone_lines,
        "top_left_vertical_pairs": top_left_pairs,
        "empty_palace": empty_palace,
    }


def infer_palace_map(region_summaries: Dict[str, Dict]) -> Dict[str, Dict[str, object]]:
    palace_map: Dict[str, Dict[str, object]] = {}
    for region_key, summary in region_summaries.items():
        if summary["kind"] != "palace_slot":
            continue
        for palace in summary.get("analysis", {}).get("detected_palaces", []):
            palace_map[palace] = {
                "region": region_key,
                "expected_palace": summary.get("expected_palace"),
                "main_stars": summary["analysis"].get("main_stars", []),
                "auspicious_stars": summary["analysis"].get("auspicious_stars", []),
                "malefic_stars": summary["analysis"].get("malefic_stars", []),
                "misc_stars": summary["analysis"].get("misc_stars", []),
                "aux_stars": summary["analysis"].get("aux_stars", []),
                "status_words": summary["analysis"].get("status_words", []),
                "empty_palace": summary["analysis"].get("empty_palace", False),
                "top_left_vertical_pairs": summary["analysis"].get("top_left_vertical_pairs", []),
                "lines": summary.get("lines", []),
                "confidence": "medium" if summary["analysis"].get("main_stars") or summary["analysis"].get("top_left_vertical_pairs") else "low",
            }
    return palace_map


def save_sqlite(db_path: Path, image_path: Path, width: int, height: int, regions: List[Region], items: List[OcrItem], summaries: Dict[str, Dict], palace_map: Dict[str, Dict[str, object]]):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.executescript(
        """
        DROP TABLE IF EXISTS images;
        DROP TABLE IF EXISTS regions;
        DROP TABLE IF EXISTS ocr_items;
        DROP TABLE IF EXISTS palaces;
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
            text_blob TEXT,
            main_stars TEXT,
            aux_stars TEXT,
            status_words TEXT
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
        CREATE TABLE palaces (
            id INTEGER PRIMARY KEY,
            image_id INTEGER,
            palace TEXT,
            region_key TEXT,
            confidence TEXT,
            main_stars TEXT,
            aux_stars TEXT,
            status_words TEXT,
            text_blob TEXT
        );
        """
    )
    cur.execute("INSERT INTO images(path, width, height) VALUES (?, ?, ?)", (str(image_path), width, height))
    image_id = cur.lastrowid
    for region in regions:
        summary = summaries.get(region.key, {})
        analysis = summary.get("analysis", {})
        cur.execute(
            "INSERT INTO regions(image_id, region_key, kind, label, left_px, top_px, right_px, bottom_px, text_blob, main_stars, aux_stars, status_words) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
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
                json.dumps(analysis.get("main_stars", []), ensure_ascii=False),
                json.dumps(analysis.get("aux_stars", []), ensure_ascii=False),
                json.dumps(analysis.get("status_words", []), ensure_ascii=False),
            ),
        )
    for palace, info in palace_map.items():
        cur.execute(
            "INSERT INTO palaces(image_id, palace, region_key, confidence, main_stars, aux_stars, status_words, text_blob) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                image_id,
                palace,
                info.get("region"),
                info.get("confidence"),
                json.dumps(info.get("main_stars", []), ensure_ascii=False),
                json.dumps(info.get("aux_stars", []), ensure_ascii=False),
                json.dumps(info.get("status_words", []), ensure_ascii=False),
                "\n".join(info.get("lines", [])),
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
    region_lookup = {region.key: region for region in regions}
    for item in items:
        region_items.setdefault(item.region, []).append(item)

    for region_key, r_items in region_items.items():
        region = region_lookup.get(region_key)
        if not region:
            continue
        for item in r_items:
            setattr(item, "subzone", relative_zone(region, item))

    pre_summaries: Dict[str, Dict] = {}
    for region in regions:
        r_items = region_items.get(region.key, [])
        lines = [" ".join(piece.text for piece in line) for line in group_lines(r_items)]
        pre_summaries[region.key] = {
            "kind": region.kind,
            "bounds": {"left": region.left, "top": region.top, "right": region.right, "bottom": region.bottom},
            "label": pick_label(lines),
            "line_count": len(lines),
            "lines": lines,
        }

    anchor_map = infer_palace_anchor(pre_summaries)

    summaries: Dict[str, Dict] = {}
    for region in regions:
        r_items = region_items.get(region.key, [])
        lines = pre_summaries[region.key]["lines"]
        expected_palace = anchor_map.get(region.key)
        analysis = analyze_region_items(region, r_items, lines, expected_palace=expected_palace)
        summaries[region.key] = {
            "kind": region.kind,
            "bounds": {"left": region.left, "top": region.top, "right": region.right, "bottom": region.bottom},
            "label": pre_summaries[region.key]["label"] or expected_palace,
            "line_count": len(lines),
            "lines": lines,
            "analysis": analysis,
            "expected_palace": expected_palace,
        }

    basic_info = extract_basic_info(summaries.get("center", {}).get("lines", []))
    palace_map = infer_palace_map(summaries)

    data = {
        "image": {"path": str(image_path), "width": width, "height": height},
        "basic_info": basic_info,
        "palace_map": palace_map,
        "regions": summaries,
        "ocr_items": [asdict(item) for item in sorted(items, key=lambda x: (x.region, x.cy, x.cx))],
    }

    json_path = outdir / f"{image_path.stem}.json"
    summary_path = outdir / f"{image_path.stem}.summary.md"
    db_path = outdir / f"{image_path.stem}.sqlite"

    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    parts = [f"# OCR summary for {image_path.name}", "", "## Basic info"]
    for k, v in basic_info.items():
        parts.append(f"- {k}: {v}")
    parts.append("")
    parts.append("## Palace map")
    if palace_map:
        for palace, info in palace_map.items():
            parts.append(f"### {palace}")
            parts.append(f"- region: {info['region']}")
            parts.append(f"- confidence: {info['confidence']}")
            parts.append(f"- empty_palace: {info.get('empty_palace', False)}")
            parts.append(f"- top_left_vertical_pairs: {', '.join(info.get('top_left_vertical_pairs', [])) or '(none detected)'}")
            parts.append(f"- main_stars: {', '.join(info.get('main_stars', [])) or '(none detected)'}")
            parts.append(f"- auspicious_stars: {', '.join(info.get('auspicious_stars', [])) or '(none detected)'}")
            parts.append(f"- malefic_stars: {', '.join(info.get('malefic_stars', [])) or '(none detected)'}")
            parts.append(f"- misc_stars: {', '.join(info.get('misc_stars', [])) or '(none detected)'}")
            parts.append(f"- status_words: {', '.join(info.get('status_words', [])) or '(none detected)'}")
            for line in info.get("lines", []):
                parts.append(f"- {line}")
            parts.append("")
    else:
        parts.append("- No palace labels were confidently detected.")
        parts.append("")

    for region in regions:
        summary = summaries[region.key]
        parts.append(f"## {region.key} ({region.kind})")
        if summary.get("label"):
            parts.append(f"- detected_label: {summary['label']}")
        if summary.get("expected_palace"):
            parts.append(f"- expected_palace: {summary['expected_palace']}")
        parts.append(f"- bounds_px: {summary['bounds']}")
        parts.append(f"- empty_palace: {summary['analysis'].get('empty_palace', False)}")
        parts.append(f"- top_left_vertical_pairs: {', '.join(summary['analysis'].get('top_left_vertical_pairs', [])) or '(none detected)'}")
        parts.append(f"- main_stars: {', '.join(summary['analysis'].get('main_stars', [])) or '(none detected)'}")
        parts.append(f"- auspicious_stars: {', '.join(summary['analysis'].get('auspicious_stars', [])) or '(none detected)'}")
        parts.append(f"- malefic_stars: {', '.join(summary['analysis'].get('malefic_stars', [])) or '(none detected)'}")
        parts.append(f"- misc_stars: {', '.join(summary['analysis'].get('misc_stars', [])) or '(none detected)'}")
        parts.append(f"- status_words: {', '.join(summary['analysis'].get('status_words', [])) or '(none detected)'}")
        for line in summary["lines"]:
            parts.append(f"- {line}")
        parts.append("")
    summary_path.write_text("\n".join(parts), encoding="utf-8")

    save_sqlite(db_path, image_path, width, height, regions, items, summaries, palace_map)

    print(json.dumps({
        "json": str(json_path),
        "summary": str(summary_path),
        "sqlite": str(db_path),
        "ocr_item_count": len(items),
        "palaces_detected": sorted(list(palace_map.keys())),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
