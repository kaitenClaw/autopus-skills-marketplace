---
name: ziwei-chart-parser
description: Extract and organize text from 文墨天機 / 紫微斗數 chart screenshots before any explanation. Use when the user sends a fate chart, asks for chart reading from an image, wants OCR from a Ziwei chart, or wants chart text grouped by position/region instead of unreliable eyeballing.
---

# Ziwei Chart Parser

Run OCR first. Do not guess star names, palace labels, or chart content from the image itself.

## Quick start

1. If the skill venv does not exist, run:
   - `bash skills/ziwei-chart-parser/scripts/setup_env.sh`
2. Activate it:
   - `source .venvs/ziwei-chart-parser/bin/activate`
3. Extract the chart:
   - `python skills/ziwei-chart-parser/scripts/extract_ziwei_ocr.py <image-path> --outdir tmp/ziwei-ocr`
4. Read the generated `*.summary.md` first.
5. Only then explain the chart in simple language.

## Required workflow for every chart image

1. **Extract**
   - Run the OCR extractor on the image.
2. **Verify**
   - Read `summary.md` or `json` to confirm which text is actually present.
   - If OCR is messy, say which regions are uncertain.
3. **Structure**
   - Use the region layout (`top_left`, `center`, `timeline`, etc.) rather than freehand visual guesses.
   - If needed, query the SQLite file for exact tokens and coordinates.
4. **Explain**
   - Use plain Cantonese / plain Chinese.
   - Separate:
     - what the screenshot definitely shows
     - what is uncertain due to OCR quality
     - the interpretation
5. **Never do**
   - Never invent stars or palace labels that are not present in OCR output.
   - Never claim a region says something if it is not visible in the extracted text.

## Output files

See `references/output-format.md` for the JSON / SQLite / summary layout.

## Response style

When replying to the user:
- Start with what was extracted successfully.
- Quote key text from the OCR output when relevant.
- Keep the explanation beginner-friendly.
- If the chart is too blurry, say so and ask for a clearer crop instead of guessing.
