# 圖像生成功能部署指引（Logos / Fion）

## A) 目標
確保 Logos / Fion 都可以穩定用到圖像生成功能，並且每次出圖都可追溯（可重現）。

---

## B) 必須遵守輸出格式（每次出圖都要貼）
1. **Model**
2. **Exact Prompt**
3. **Output Path**
4. （可選）Aspect Ratio / 版本差異

### 標準回覆模板
- **Model**: `gemini-2.5-flash-image`
- **Prompt**: `...`
- **Output**: `/absolute/path/to/file.png`
- **Aspect Ratio**: `16:9`
- **Notes**: `v2 比 v1 更偏 enterprise tone`

---

## C) Logos 安裝與驗證（一步一步）

### 1) 環境檢查
```bash
python3 --version
```

### 2) 進入工作目錄
```bash
cd ~/.openclaw/workspace
```

### 3) 快速驗證腳本可用
```bash
python3 skills/nano-banana-flash/scripts/generate_image.py --help
python3 skills/nano-banana-pro/scripts/generate_image.py --help
```

### 4) 建立輸出資料夾
```bash
mkdir -p tmp
```

### 5) 先用 Flash 測試（建議）
```bash
python3 skills/nano-banana-flash/scripts/generate_image.py \
"A premium SaaS hero visual for Autopus.cloud, futuristic agent workspace, clean UI, no people, high contrast, 16:9" \
--output "tmp/logos-test-hero.png" --aspect-ratio "16:9"
```

### 6) 若要用 Pro（高質）
> 需要先有有效憑證（例如 `VERTEX_API_KEY`）

```bash
export VERTEX_API_KEY="<your_key>"
export VERTEX_PROJECT_ID="<your_project_id>"

python3 skills/nano-banana-pro/scripts/generate_image.py \
"A premium 4K product hero image with crisp typography for Autopus.cloud" \
--output "tmp/logos-pro-test.png" --aspect-ratio "16:9"
```

### 7) 驗收標準
- 成功輸出 png 檔案
- 能提供 Model + Prompt + Output Path
- 圖片方向符合需求（唔好跑題）

---

## D) Logos 實戰建議（高效率）
1. **Flash 先行**：一次出 3 張（v1/v2/v3）
2. 選最好構圖再 refine prompt
3. 文字精準要求高時，轉 **Pro**
4. 最終交付至少要有：主圖 + fallback 圖 + prompt 歷史

---

## E) Fion 使用指引（清晰版）

### Fion 日常用法（最簡版）
1. 用一句話講用途（例：landing hero / IG post / 海報）
2. 指定風格（例：premium、clean、科技感）
3. 指定比例（例：16:9、1:1、4:5）
4. 生成後一定附：Model + Prompt + Output Path

### Fion 參考 Prompt（可直接改字）
```text
為 Autopus.cloud 生成一張 16:9 landing hero 主視覺：
場景係未來感 AI 工作台，多個 agent 模組圍繞中央 workspace，
深藍到電青色漸變，乾淨、專業、可信賴，無人物、無雜物。
畫面左側預留文案空間。
```

---

## F) 能力與限制（要講清楚）

### 能力
- 文生圖（text-to-image）
- 以自然語言改圖（edit）
- 支援多風格（寫實、產品視覺、海報）
- 快速多版本迭代

### 限制
- 有時會只回文字唔出圖（要重試或改 prompt）
- 圖中文字偶爾有瑕疵，要短句+高對比
- 品牌 logo 精準重現通常要 reference image edit workflow
- Pro 需有效 Vertex 憑證

---

## G) 推薦模型策略
- **快測 / 多版本**：`gemini-2.5-flash-image`
- **最終成品 / 文字精準**：`gemini-3-pro-image-preview`
