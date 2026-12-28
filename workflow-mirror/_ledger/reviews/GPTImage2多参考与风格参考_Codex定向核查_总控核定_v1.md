# GPT Image 2（"image2"）多参考是否包含风格参考 —— Codex 定向核查 · 总控核定 v1

日期：2026-12-28　｜　核查对象：OpenAI GPT Image 2 / 2.5 / 2.6（Flare、Sunburst），OpenArt `image2image` 实际表单
性质：0 生成、0 credits，只读联网调研 + 只读接口查询
下游：`_ledger/reviews/raw_research_20261228_gptimage2_multiref_web/{prompt_shared.md, codex_web_research.md, zongkong_verification.md}`
台账：`B-20261228-GPTImage2StyleRefWebResearch-01`

> 命名说明：用户说的“image2”按 **OpenAI GPT Image 2 系列**（OpenArt 上 `gpt-image-2`、`gpt-image-2.5-sunburst/flare`、`gpt-image-2.6-sunburst/flare`，本项目 B/F/H 用的就是 2.6 Sunburst）理解。OpenArt 上另有 `grok-imagine-image-2`（≤3 参考）和 `muse-image-2`（≤10 参考），顺手查了表单，同样只有 flat `visualReferences`，没有独立风格槽。如果你指的是这两个，再说。

---

## 0. 一句话结论

**包含。** GPT Image 2 系列的多参考输入明确包括“风格参考”，而且 OpenAI 官方在三处白纸黑字用了 `style reference` 或 `style` 作为参考图角色：

1. **官方提示词指南**把参考图角色写成 `subject, style, clothing, or background`；
2. **官方 Cookbook** 直接给示例 `Image 1: product photo… Image 2: style reference…` 并写 `apply Image 2's style to Image 1`；
3. **OpenAI Academy** 上手示例原话 `Image 2 is a style reference`。

但它是**提示词层面的角色分工**，不是 API 参数：没有 `style_reference` 字段、没有逐图权重、没有类似 Nano Banana Pro 的“风格图 ≤3 张”分类预算。OpenArt 平台层则有一个真正命名的 **Style 保存资产**（`style:<id>` 句柄）可放进 `visualReferences`。

---

## 1. OpenAI 官方原文（均已抓原始页面核对）

| 来源 | 日期 | 关键原文 | 证据 |
|---|---|---|---|
| [Image prompting（GPT Image 2.5 / 2.6 指南）](https://developers.openai.com/api/docs/guides/image-prompting) | 未标注，2026-12-28 查 | “Assign roles to references. Identify each input by number and purpose: subject, style, clothing, or background.” 另有独立章节 `Transfer a visual style` | A+ 官方原文 |
| [OpenAI Cookbook — GPT Image Generation Models Prompting Guide](https://github.com/openai/openai-cookbook/blob/d310dfa05d20fb653caa9c1c4b89ac1a4aeeeae4/examples/multimodal/image-gen-models-prompting-guide.ipynb) | 2026-04-21（固定 commit） | “**Multi-image inputs:** Reference each input by index and description ('Image 1: product photo… Image 2: style reference…') and describe how they interact ('apply Image 2's style to Image 1').” | A+ 官方原文（总控 grep 原始 Notebook 确认命中 1 处 `style reference`） |
| [OpenAI Academy — Creating images with ChatGPT](https://openai.com/academy/image-generation/) | 2026-04-10 | “For example: 'Image 1 is a photo of my desk setup. Image 2 is a style reference. Apply image 2's clean, minimal illustration style to image 1, while keeping the same layout and objects.'” | A+ 官方原文（中文版同义） |
| [API Reference — Create image edit](https://developers.openai.com/api/reference/python/resources/images/methods/edit) | 未标注，2026-12-28 查 | “For a standard edit, you can provide up to 16 images…”; `input_fidelity`：“Legacy control for matching the style and features of input images. **Omit this parameter for GPT Image 2 and later.**” | A+ 官方原文 |

补充：`gpt-image-2` 原版已标记 Deprecated，公告停用日 **2027-02-10**，官方推荐 `gpt-image-2.6-sunburst / flare`。我们用的就是 2.6 Sunburst，不受影响。

## 2. 数量与参数边界

| 项目 | 结论 |
|---|---|
| 标准 edits 输入上限 | **16 张**（PNG/WebP/JPEG，单张 <50 MB）——2 / 2.5 / 2.6 全部相同 |
| Responses API `image_generation` 工具 | 外层可收大量图（1,500 张视觉输入 / 512 MB），但工具实际可用参考图数官方未公布，**不能把 16 或 1,500 当它的上限** |
| 风格参考专用参数 | **无**：找不到 `style_reference`、`style_image`、`style_strength`、`style_weight`、`reference_strength`、`strength`、`denoising_strength` 等字段 |
| 逐图权重 / 逐图保真 | **无**；`input_fidelity` 是遗留字段，2 及以后要求省略；2 原版所有输入图自动高保真，不可调 |
| 顺序规则 | 官方仅确认：多图 + `mask` 时蒙版作用于第一张；`markup` 覆盖第一张；多轮 `encrypted_edit_state` 续编要求上一轮图在第一位。**“第一张权重最高 / 第二张自动识别为风格图”没有官方依据**，是工作流约定 |
| 按角色分类的预算表 | **官方未给出**（不存在“≤3 张风格图 / ≤5 张人物图”这类表述） |

## 3. 与 Nano Banana Pro 对照

| 参考类别 | Nano Banana Pro | Nano Banana 3 | GPT Image 2 系列 |
|---|---:|---:|---:|
| 总参考上限 | 14 | 14 | 16（edits） |
| 物体参考 | ≤6 | ≤10 | 官方未给分类额度 |
| 人物 / 角色参考 | ≤5 | ≤4 | 官方未给分类额度 |
| **风格参考** | **≤3**（官方表格原话 “Up to 3 images to be used as style references”） | Not applicable | **官方未给分类额度**（但承认并可写） |
| 风格参考写法指导 | 有 | 弱 | **有**（Cookbook、Academy、`Transfer a visual style`） |
| 逐图权重 | 无 | 无 | 无 |

一句话：**“风格参考”在 GPT Image 2 上是“官方承认且教你怎么写”的能力，在 NB Pro 上是“有独立配额的功能”；两边都没有权重参数。**

## 4. OpenArt 平台层（本次直接读表单 schema，A+）

- `gpt-image-2`、`2.5-flare/sunburst`、`2.6-flare/sunburst` 五款的 `visualReferences` 字段定义完全一致：1–16 项，flat 列表，没有每项角色/权重字段；另有 `autoEnhancePrompt`（默认 false）与 `variant: sunburst`。
- 列表项 `anyOf` 两条分支：
  1. 普通上传图 `{type:"image", id, label}`，`label` 是任意字符串（写 `"Image 2 - Photographic Style Reference Only"` 合法，但**是否传给模型、是否有特殊语义，官方未说明**，别当开关用）。
  2. 已保存参考资产：`{type:"character", id:"style:<id>"}`——**外层 `type` 必须写 `character`**（schema 固定值），真正区分人物/物体/背景/风格的是 `id` 前缀（正则 `^(character|object|background|style):([A-Za-z0-9_-]+)$`）。一个保存资产算 1 个参考项，提示词用 `@名称` 引用。保存资产内部如何映射到模型输入、是否有额外风格隔离，官方未公开。
- OpenArt 官方博客也有分工原话：GPT Image 2.5 guide（2026-11-23）“use image 1 for the product and image 2 for the lighting”；GPT Image 2.6 guide（2026-12-12）“GPT Image 2.6 can take several reference images at once, so number them in your prompt and give each one a single job.”

## 5. 社区与第三方实测（全部为公开展示，无盲评，不能当成功率）

| 来源 | 日期 | 分工 | 结果 |
|---|---|---|---|
| Curious Refuge《How Good Is GPT Image 2.5?》 | 2026-09-11 | **视觉风格图 + 3D 构图 + 人物设定**（GPT Image 2.5 Sunburst，Magnific） | 最贴近我们工作流的案例：较好保留 3D 构图，把人物和风格融进去了 |
| Promptslove《GPT-Image-2.5 Review》 | 2026-09-09 | Image 1 待转化内容 + Image 2 风格参考，明确排除图 2 主体 | 展示成功；另有“图 1 照明 / 图 2 色彩 / 图 3 机位”三图分工 |
| Krene《GPT Image 2.6 性能测评》 | 2026-11-25 | 角色稿 + 风格参考，分“无风格参考/有风格参考” | 2 与 2.5 有效；**2.6 出现重阴影、高对比、原稿细节改动**；加大 complexity 后改动更频繁 |
| 302.AI《2.6 Flare vs Sunburst 实测》 | 2026-11-06 | 图 1 人物放进图 2 环境并“保持图 2 拍摄质感和光线氛围” | **Sunburst 把图 2 里未要求的人物保留到了背景**——参考污染实例 |
| Flux Art 多图融合教程 | 2026-07-06 | 产品白底 + 卧室场景 + 奶油色插画风格 | 第一轮 4 张全被风格图主导（写实产品变卡通、外形变）；把风格职责收窄到色调/氛围后 4 张过 3 张 |
| 图叮 AI 参考图经验 | 2026-04-24 | 构图骨架 + 3–4 张风格补充 | 风格图构图过强会反过来干扰构图 |

## 6. 对我们现有工作流意味着什么

**我们的 B/F/H 组双图本来就是官方意义下的“结构参考 + 风格参考”分工。** 现有 `ANCHOR_ROLE` 原文：

> Image 2 is a photographic reference for real material appearance, outdoor sunlight behavior, atmospheric depth and film tonal response only. Do not copy the architecture, camera angle or layout of Image 2. If the references conflict, always keep the geometry and composition of Image 1.

三要素（职责限定 / 内容排除 / 冲突回退）与官方写法一致，唯一差别是没用官方字面词 `style reference`，也没有把“风格”拆到具体属性词。据此得到三条结论：

1. **不必为了“支持风格参考”去换模型**。GPT-2.6 Sunburst 在官方口径下已有风格参考角色；之前 F 组 4.05–4.07、lp 0.70–0.78 的瓶颈不在“模型没有风格槽”，而在 i2i 对源结构低频的继承。
2. **第三张“风格参考图”与现有锚图抢职责的问题，在 GPT Image 2 上同样存在**（Flux Art 与 302.AI 两个反例佐证）。若真要加，应把锚图职责收窄成“材质 + 光向”，第三张只放“调色 + 颗粒 + 光质”，并双向写排除句。
3. **一个 0 成本的写法更新**：下一轮任何 GPT-2.6 提示词可把 `ANCHOR_ROLE` 升级为官方字面 + 具体属性列表，例如：
   `Image 2 is the photographic style reference only — take from it only the color grading, lighting softness, tonal contrast, highlight roll-off, shadow density and fine film grain; do not take its people, architecture, framing or objects.`
   这属于提示词措辞变体，是否有效需 A/B 验证，**目前未生成、未验证**。

**待批（都没动手）**：

| 选项 | 内容 | 成本 |
|---|---|---|
| G1 | 0 cr：把上面官方字面版 `ANCHOR_ROLE` 作为候选提示词写入草案（不动已用提示词、不生成） | 0 |
| G2 | 单变量 A/B：同灰模同锚，官方字面版 vs 现 `ANCHOR_ROLE`，GPT-2.6 Sunburst 1K high ×2 seeds | ~92 cr（上轮实测 46/张） |
| G3 | 把南禅寺锚图存为 OpenArt Style 资产，测 `style:<id>` 句柄 vs 普通上传图（同底同理 ×2） | ~92 cr + 建引用（免费） |
| G4 | 三图=灰模 + 锚（收窄为材质/光向）+ 独立调色颗粒参考，看是否比双图好 | ~92 cr |

---

## 7. 记账与零越权

- 本轮：**0 生成、0 credits、余额 22,896 不变**；只读接口仅 `openart_model_list`、`openart_model_form_get`、`openart_account_get`。
- 新增文件：`raw_research_20261228_gptimage2_multiref_web/{prompt_shared.md, codex_web_research.md(58 KB), codex_web_stderr.txt, zongkong_verification.md}`、`_tools/run_gptimage2_multiref_web_study.py`、本报告、台账条目。
- 未触碰 `approved/`、`shots/`、源 3D 工程、既有 16 张与 2 张 F_lock 成图及分数、任何表/锁/冻结锚与 manifest；全部新产物 `approved_by: null`。
- 局限：Codex 报告为单方联网调研（用户指定只问 Codex），总控已对 4 条官方证据自行抓原文复核一致；社区案例均无盲评、无重复实验。
