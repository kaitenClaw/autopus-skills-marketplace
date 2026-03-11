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
