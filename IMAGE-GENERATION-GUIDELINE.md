# Image Generation Guideline (Autopus / KAITEN Station)

## 1) Standard Output Format (Mandatory)
Whenever an image is generated, always include:

1. **Model Used**
2. **Exact Prompt Used**
3. **Output Path / File Name**
4. **(Optional) Aspect Ratio + Variant Notes**

### Response Template
- **Model**: `<model-id>`
- **Prompt**: `<exact prompt text>`
- **Output**: `<absolute/local file path>`
- **Aspect Ratio**: `<e.g., 16:9>`
- **Notes**: `<v1/v2 differences, if any>`

---

## 2) Available Modes

### A) Nano Banana Flash (Fast iteration)
- Model: `gemini-2.5-flash-image`
- Best for: quick drafts, style exploration, social visuals, hero experiments
- Strength: speed + lower cost
- Tradeoff: text rendering/layout consistency may vary by prompt

### B) Nano Banana Pro (High quality / complex text)
- Model: `gemini-3-pro-image-preview`
- Best for: premium output, high-fidelity marketing visuals, complex text placement
- Strength: stronger prompt adherence and text rendering potential
- Tradeoff: requires `VERTEX_API_KEY`/proper credentials; slower and higher cost

---

## 3) Capabilities
- Text-to-image generation
- Image editing (mask-free conversational edits)
- Multiple style directions (cinematic, product, flat UI, poster, etc.)
- Branded marketing image generation (hero/banner/ads)
- Multi-variant exploration (v1/v2/v3)

## 4) Limits / Caveats
- Model may return text-only responses instead of image in some runs (retry/rephrase prompt)
- In-image text can still have minor artifacts; keep text short and high-contrast
- Strict logo fidelity is not guaranteed unless logo is provided as source/reference image for edit workflows
- Pro mode can fail without valid Vertex credentials
- Brand/legal: avoid trademark misuse and misleading claims in generated creatives

---

## 5) Prompt Design Framework (Recommended)
Use this structure:

1. **Objective**: what this image is for (landing hero/ad/poster)
2. **Scene**: what appears in image
3. **Style**: visual language (lighting, palette, realism level)
4. **Composition**: framing/aspect ratio/negative space
5. **Brand constraints**: no people / clean background / trust tone
6. **Text overlays**: exact phrases to render in image
7. **Quality target**: ultra-detailed / premium / enterprise-ready

---

## 6) Example Prompts for Logos

### Example 1 — Landing Hero (16:9)
"Premium SaaS website hero image for 'Autopus.cloud'. Scene: a clean futuristic command center with multiple AI agent cards orbiting around a central glowing workspace hub, subtle memory timeline streams connecting agents, and a minimal dashboard UI panel on the right. Visual style: Apple-level product marketing, cinematic soft rim light, volumetric glow, realistic 3D + UI hybrid, deep navy to electric cyan gradient, high contrast, polished reflections, no clutter, no people. Include crisp readable UI heading text inside the image: 'Your own agent space that keeps getting smarter over time'. Add a smaller label: 'Permanent memory • Multi-agent collaboration • Skills marketplace'. Composition: wide 16:9 with strong left-side negative space for web headline overlay and CTA buttons. Ultra-detailed, premium, trustworthy, enterprise-ready."

### Example 2 — Product Explainer Card (1:1)
"Create a square product explainer visual for Autopus.cloud showing three connected modules: Permanent Memory, Agent Collaboration, Skills Marketplace. Use a clean modern UI infographic style, dark navy background with cyan accent lines, minimalist icons, high legibility, no humans, no clutter. Add short labels only: 'Remember', 'Collaborate', 'Upgrade'. Premium SaaS branding, high contrast, social-media ready."

### Example 3 — App Store / Social Banner (4:5)
"Design a premium vertical campaign image for Autopus.cloud. Show a single glowing AI workspace panel with modular agent blocks snapping into place. Mood: confident, modern, enterprise trust. Colors: deep blue, teal, white highlights. Include headline text: 'Build your own AI agent space'. Subtext: 'From one agent to full team operations'. Keep typography sharp and readable."

---

## 7) How Logos Should Use This (Quick SOP)
1. Start with **Flash** to generate 3 variants quickly.
2. Pick best composition and iterate prompt once.
3. If text fidelity is critical, switch to **Pro**.
4. Keep every output logged with **Model + Prompt + Path**.
5. For production handoff, include: selected final, fallback variant, and exact prompt history.

---

## 8) Handoff Message Standard
When sending result back to Alton/team:
- What was generated
- Why this direction was chosen
- Model + Prompt + Path
- 1-line recommendation for next iteration
