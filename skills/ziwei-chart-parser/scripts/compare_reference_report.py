#!/usr/bin/env python3
import argparse
import json
import re
from pathlib import Path
from typing import Dict, Optional

TARGETS = {
    "命宮": r"命宮[^。；\n]*?主星為([\u4e00-\u9fff]{2})與([\u4e00-\u9fff]{2})",
    "官祿": r"官祿宮[^。；\n]*?主星為([\u4e00-\u9fff]{2})與([\u4e00-\u9fff]{2})",
    "財帛": r"財帛宮[^。；\n]*?主星為([\u4e00-\u9fff]{2})與([\u4e00-\u9fff]{2})",
    "夫妻": r"夫[妻婦]宮[^。；\n]*?主星為([\u4e00-\u9fff]{2})與([\u4e00-\u9fff]{2})",
    "疾厄": r"疾厄宮[^。；\n]*?主星為([\u4e00-\u9fff]{2})與([\u4e00-\u9fff]{2})",
}

CENTER_PATTERNS = {
    "destiny_star": r"命主[星]?[為:]?([\u4e00-\u9fff]{2})",
    "body_star": r"身主[星]?[為:]?([\u4e00-\u9fff]{2})",
    "gender_and_elemental_group": r"(陽男水二局|陰男水二局|陽女水二局|陰女水二局|陽男木三局|陰男木三局|陽女木三局|陰女木三局|陽男金四局|陰男金四局|陽女金四局|陰女金四局|陽男土五局|陰男土五局|陽女土五局|陰女土五局|陽男火六局|陰男火六局|陽女火六局|陰女火六局)",
}


def clean_text(text: str) -> str:
    return re.sub(r"\s+", "", text)


def parse_report(report_text: str) -> Dict[str, Dict[str, object]]:
    compact = clean_text(report_text)
    out: Dict[str, Dict[str, object]] = {"basic_info": {}, "palaces": {}}
    for key, pattern in CENTER_PATTERNS.items():
        m = re.search(pattern, compact)
        if m:
            out["basic_info"][key] = m.group(1)
    for palace, pattern in TARGETS.items():
        m = re.search(pattern, compact)
        if m:
            out["palaces"][palace] = [m.group(1), m.group(2)]
    return out


def main():
    parser = argparse.ArgumentParser(description="Compare extracted chart JSON with a reference textual report.")
    parser.add_argument("parsed_json", help="Path to extractor JSON")
    parser.add_argument("report_text_file", help="Path to plain text reference report")
    args = parser.parse_args()

    parsed = json.loads(Path(args.parsed_json).read_text(encoding="utf-8"))
    report = parse_report(Path(args.report_text_file).read_text(encoding="utf-8"))

    comparison = {"basic_info": {}, "palaces": {}}
    parsed_basic = parsed.get("basic_info", {})
    for key, report_value in report.get("basic_info", {}).items():
        comparison["basic_info"][key] = {
            "reference": report_value,
            "parsed": parsed_basic.get(key),
            "match": parsed_basic.get(key) == report_value,
        }

    parsed_palaces = parsed.get("palace_map", {})
    for palace, report_stars in report.get("palaces", {}).items():
        parsed_entry = parsed_palaces.get(palace, {})
        parsed_stars = parsed_entry.get("main_stars", [])
        comparison["palaces"][palace] = {
            "reference": report_stars,
            "parsed": parsed_stars,
            "all_match": sorted(report_stars) == sorted(parsed_stars),
            "overlap": [s for s in report_stars if s in parsed_stars],
            "region": parsed_entry.get("region"),
            "confidence": parsed_entry.get("confidence"),
        }

    print(json.dumps(comparison, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
