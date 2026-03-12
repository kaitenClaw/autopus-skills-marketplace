# Output format

The archive workflow writes a per-chart case folder per image.

Typical contents:
- original screenshot
- `*.json`
- `*.summary.md`
- `*.sqlite`
- `manifest.json`
- `crops/01-...png` through `crops/12-...png`
- extra crops for `center`, `header`, and `timeline`

Inside that case folder, the extractor writes three core data files:

1. `*.json`
   - `image`: original path + dimensions
   - `basic_info`: parsed center facts such as 命主 / 身主 / 真太陽時 / 水二局
   - `palace_map`: detected palace labels mapped to likely region + stars + confidence
   - `regions`: layout buckets keyed by position (`top_left`, `center`, `timeline`, etc.) with `main_stars`, `aux_stars`, `status_words`
   - `ocr_items`: every OCR token with confidence score and pixel coordinates
   - Final app-facing output should be normalized into a Traditional Chinese schema such as `基本資料`, `十二宮`, and `宮位關係`

2. `*.summary.md`
   - Human-readable region-by-region dump
   - Use this first before interpreting the chart

3. `*.sqlite`
   - `images` table: one row per source image
   - `regions` table: bounding box + merged text blob per region + detected stars/statuses
   - `palaces` table: detected palace label -> region -> likely stars -> confidence
   - `ocr_items` table: raw text items with region assignment and coordinates

## Ground truth

Store manually verified charts under `references/ground-truth/`.
Use them as regression baselines when improving OCR, layout parsing, or Ziwei rules.
Current stored example:
- `references/ground-truth/alton-test-chart-optimized.json`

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
