# 总控自查核验（与 Codex 报告并行、独立抓取原文）

核查日期：2026-12-28。只读，无生成，无凭证写入。

## 1. OpenAI 官方提示词指南（Image prompting）

- URL：https://developers.openai.com/api/docs/guides/image-prompting
- 原文（Prompting fundamentals 第 7 条）：
  > Assign roles to references. Identify each input by number and purpose: subject, style, clothing, or background. Explain how the inputs should combine and which elements should move where.
- 同页存在独立章节 `Transfer a visual style`（Codex 报告 §2.3 引用）。

## 2. OpenAI Academy《Creating images with ChatGPT》（2026-04-10）

- URL：https://openai.com/academy/image-generation/
- 原文（Advanced guidance → Using multiple uploaded images）：
  > You can upload multiple images to guide generation or editing, but a small set is usually easier to manage than a large one. Refer to each image by order and explain how they relate to each other.
  > For example: “Image 1 is a photo of my desk setup. Image 2 is a style reference. Apply image 2’s clean, minimal illustration style to image 1, while keeping the same layout and objects.”
- 中文版（openai.com/zh-Hans-CN/academy/image-generation/）同样写“图 2 是风格参考图”。

## 3. OpenAI 官方 Cookbook（GPT Image Generation Models Prompting Guide，2026-04-21，固定 commit）

- URL：https://github.com/openai/openai-cookbook/blob/d310dfa05d20fb653caa9c1c4b89ac1a4aeeeae4/examples/multimodal/image-gen-models-prompting-guide.ipynb
- 原始 Notebook grep 命中 1 处 `style reference`：
  > **Multi-image inputs:** Reference each input by **index and description** (“Image 1: product photo… Image 2: style reference…”) and describe how they interact (“apply Image 2’s style to Image 1”). When compositing, be explicit about which elements move where (“put the bird from Image 1 on the elephant in Image 2”).

## 4. OpenAI API Reference — Create image edit

- URL：https://developers.openai.com/api/reference/python/resources/images/methods/edit
- 原文要点：
  - “For a standard edit, you can provide up to 16 images as URLs, base64 data URLs, or file IDs.”（minItems 1 / maxItems 16）
  - `input_fidelity`: “Legacy control for matching the style and features of input images. Omit this parameter for GPT Image 2 and later.”
  - 模型注释：`gpt-image-2` / `gpt-image-2-2026-04-21` 已公告停用日 2027-02-10；当前为 `gpt-image-2.6-flare` / `gpt-image-2.6-sunburst`。
  - 参数表中没有任何 `style_reference` / `style_strength` / 逐图权重字段。

## 5. OpenArt 实际表单（只读 `openart_model_form_get`）

| 模型 | 模式 | visualReferences 上限 | 字段 |
|---|---|---:|---|
| `gpt-image-2` | image2image | 16 | flat list，无角色/权重字段 |
| `gpt-image-2-6-sunburst` | image2image | 16 | 同上，另有 `variant` |

- 字段列表：`prompt, imageCount(1–8), aspectRatio, resolutionTier(1k/2k/4k), lockAspectRatio, quality, outputFormat, outputCompression, visualReferences, autoEnhancePrompt(默认 false), variant`。
- `visualReferences` 项为 `{type:"image"|"character"|"object"|"background"|"style" 句柄分支, id, label}`；保存资产分支（type 固定为 `character`，id 形如 `style:<id>`）由 Codex 在报告中展开，与本次一致。
- 顺手核对两个同名近似型号：`grok-imagine-image-2`（≤3 参考）、`muse-image-2`（≤10 参考）——都只是 flat `visualReferences`，没有独立风格槽。
- 当前积分余额：22,896（Pro）。

## 6. 与本项目现有提示词对照

`_ledger/_tools/d1_run_temple_clay_ab.py` `ANCHOR_ROLE`（B/F/H 组及 F_lock 沿用）：
> Image 2 is a photographic reference for real material appearance, outdoor sunlight behavior, atmospheric depth and film tonal response only. Do not copy the architecture, camera angle or layout of Image 2. If the references conflict, always keep the geometry and composition of Image 1.

已包含“职责限定 + 内容排除 + 冲突回退”三要素，与官方写法一致；唯一差异是未使用官方字面词 `style reference`。
