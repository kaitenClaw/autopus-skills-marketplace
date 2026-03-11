# Output format

The extractor writes three files per chart image:

1. `*.json`
   - `image`: original path + dimensions
   - `regions`: layout buckets keyed by position (`top_left`, `center`, `timeline`, etc.)
   - `ocr_items`: every OCR token with confidence score and pixel coordinates

2. `*.summary.md`
   - Human-readable region-by-region dump
   - Use this first before interpreting the chart

3. `*.sqlite`
   - `images` table: one row per source image
   - `regions` table: bounding box + merged text blob per region
   - `ocr_items` table: raw text items with region assignment and coordinates

## Region map

The chart body is treated as a 4x4 frame around a center block.

Top row:
- `top_left`
- `top_mid_left`
- `top_mid_right`
- `top_right`

Middle ring:
- `mid_left_top`
- `center`
- `mid_right_top`
- `mid_left_bottom`
- `mid_right_bottom`

Bottom row:
- `bottom_left`
- `bottom_mid_left`
- `bottom_mid_right`
- `bottom_right`

Non-chart areas:
- `header`
- `timeline`

## Interpretation rule

Do not interpret a chart from the screenshot directly.
Always run OCR first, then base the explanation on `summary.md` / `json` / `sqlite` output.
If OCR is unclear or garbled, say that plainly and quote the extracted text instead of guessing.
