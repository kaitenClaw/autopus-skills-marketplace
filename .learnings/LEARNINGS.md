## [LRN-20260312-001] correction

**Logged**: 2026-03-11T16:40:00Z
**Priority**: high
**Status**: pending
**Area**: docs

### Summary
Do not analyze 文墨天機 / 紫微斗數 screenshots by eyeballing; always OCR first, then map text to palace positions before explaining.

### Details
A direct visual read produced incorrect star/palace claims. The better recurring workflow is OCR-first, then structured parsing, then optional comparison against a trusted reference report before user-facing interpretation.

### Suggested Action
Maintain and improve `skills/ziwei-chart-parser/`; prefer structured `basic_info` + `palace_map` outputs and reference-report comparison when available.

### Metadata
- Source: conversation
- Related Files: skills/ziwei-chart-parser/SKILL.md
- Tags: ziwei, ocr, chart-reading, correction
- Pattern-Key: ziwei.ocr-first-chart-analysis
- Recurrence-Count: 1
- First-Seen: 2026-03-12
- Last-Seen: 2026-03-12

---

## [LRN-20260312-002] correction

**Logged**: 2026-03-11T17:21:00Z
**Priority**: high
**Status**: pending
**Area**: docs

### Summary
For Ziwei chart reading, a palace may be 無主星 even when multiple secondary stars are present; do not force a main-star pair from nearby OCR fragments.

### Details
Alton corrected the command interpretation for the top-left 命宮: it has no fourteen main stars and instead contains 祿存、地劫、地空. The correct reading pattern is to distinguish 主星 absence from secondary-star presence.

### Suggested Action
Update future chart interpretations to explicitly allow 無主星 palaces and treat nearby fragments as neighboring palaces unless the crop clearly shows a main-star pair.

### Metadata
- Source: conversation
- Related Files: skills/ziwei-chart-parser/scripts/extract_ziwei_ocr.py
- Tags: ziwei, correction, palace-reading, no-main-star
- Pattern-Key: ziwei.allow-empty-main-star-palace
- Recurrence-Count: 1
- First-Seen: 2026-03-12
- Last-Seen: 2026-03-12

---

## [LRN-20260312-003] correction

**Logged**: 2026-03-12T00:20:00Z
**Priority**: high
**Status**: pending
**Area**: docs

### Summary
For Alton's chart, 疾厄宮 should be read as 巨門、天福 rather than 巨門、天同.

### Details
Current OCR/parser heuristics overfit the fragment `巨天...` and incorrectly resolved the second star as 天同. User correction indicates the correct reading is 巨門、天福 for this palace, highlighting the need to distinguish main-star area from nearby auxiliary-star text and to avoid naive substring expansion.

### Suggested Action
Tighten per-cell field parsing for 疾厄宮 and other palaces, separating main-star zone from auxiliary-star zone before dictionary matching.

### Metadata
- Source: conversation
- Related Files: skills/ziwei-chart-parser/scripts/extract_ziwei_ocr.py
- Tags: ziwei, correction,疾厄宮, main-star-parsing
- Pattern-Key: ziwei.separate-main-vs-aux-zones
- Recurrence-Count: 1
- First-Seen: 2026-03-12
- Last-Seen: 2026-03-12

---

## [LRN-20260312-004] correction

**Logged**: 2026-03-12T06:38:00Z
**Priority**: high
**Status**: pending
**Area**: docs

### Summary
Do not hardcode absolute palace-to-grid mapping for all charts; detect 命宮 anchor first, then derive the other 11 palaces by the fixed 12-palace order.

### Details
Alton corrected the assumption that top-left always equals 命宮. In 文墨天機 charts, the 12-palace order is fixed, but the starting palace location changes by chart. The parser must locate 命宮 first and rotate palace labels from that anchor.

### Suggested Action
Replace absolute region mapping with anchor-based rotation logic. Keep fixed cell geometry, but map palace names dynamically from detected 命宮.

### Metadata
- Source: conversation
- Related Files: skills/ziwei-chart-parser/scripts/extract_ziwei_ocr.py
- Tags: ziwei, layout, correction, palace-anchor
- Pattern-Key: ziwei.dynamic-minggong-anchor
- Recurrence-Count: 1
- First-Seen: 2026-03-12
- Last-Seen: 2026-03-12

---

## [LRN-20260312-002] correction

**Logged**: 2026-03-12T14:58:00Z
**Priority**: high
**Status**: resolved
**Area**: config

### Summary
Ziwei skill mis-classified 11:00 as 巳時 due to incorrect fixed true-solar-time offset for China cities.

### Details
User corrected output as "唔岩" with reference chart showing 1996-11-23 11:00 男 should be 午時, 水二局, 命主武曲, 子斗酉. Root cause: `getTrueSolarTimeIndex` applied a fixed `-4 minutes` offset for all China-region cities, pushing boundary times (11:00) into the previous 時辰.

### Suggested Action
Do not apply fixed minute offset for China-region cities; preserve boundary behavior and parse minute precision from inputs. Also support dotted date input (`1996.11.23`).

### Metadata
- Source: user_feedback
- Related Files: skills/ziwei-destiny/skills/ziwei-destiny/index.js
- Tags: ziwei, time-boundary, parser, correction

### Resolution
- **Resolved**: 2026-03-12T14:58:00Z
- **Notes**: Updated parser to (1) remove fixed -4 minute adjustment for China cities, (2) parse HH:mm minutes, (3) accept dot-separated dates. Re-tested with `1996.11.23 11:00 男 香港` and got 午時/水二局/命主武曲/子斗酉.

---
