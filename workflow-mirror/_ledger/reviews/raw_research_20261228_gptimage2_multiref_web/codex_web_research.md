# GPT Image 2 系列多参考输入中的“风格参考”定向核查报告

**调研日期：2026 年 12 月 28 日**  
**调研范围：GPT Image 2、GPT Image 2.5 Flare / Sunburst、GPT Image 2.6 Flare / Sunburst、OpenArt image2image 接口。**

本次采用中英文独立联网检索，并额外只读核查了 OpenArt 五个模型的实际输入 JSON Schema。未写入项目文件，未调用生图、视频或 3D 生成工具，未进行付费生成测试。

---

# 一、核心结论

**GPT Image 2 系列的多参考输入明确包括“风格参考”（Style Reference），OpenAI 官方 Cookbook 和官方提示词指南均有直接原文证据，证据强度为最高级。**

与此同时，需要区分四个层面。

| 核查项目 | 结论 | 证据强度 |
|---|---|---|
| 官方是否承认风格参考这种用途 | **是** | OpenAI 官方原文 |
| 官方是否明确使用 `style reference` 一词 | **是** | OpenAI 官方 Cookbook 原文 |
| 是否可以同时输入主体图和风格图 | **是** | OpenAI 官方明确举例 |
| 是否可以让风格图只提供色调、纹理、介质 | **是** | OpenAI 官方提示词指南 |
| 是否可以指定光质、颗粒、摄影质感 | **可以通过提示词指定** | 官方指南及第三方案例 |
| OpenAI API 是否有独立风格参考参数 | **未找到** | 官方 API Schema |
| 是否有独立风格参考权重 | **未找到** | 官方 API Schema |
| 是否有类似 Nano Banana Pro 的风格图 ≤3 张预算 | **官方未给出** | 官方文档核查 |
| 标准 Images API 编辑输入上限 | **16 张** | OpenAI 官方 API Reference |
| OpenArt 五个模型参考输入上限 | **16 个参考项** | OpenArt 实际 JSON Schema |
| OpenArt 是否支持已保存的 Style 句柄 | **明确支持** | OpenArt 实际 JSON Schema |
| 普通上传图片的 `label` 能否填写 `style reference` | **Schema 允许** | OpenArt 实际 JSON Schema |
| `label` 是否会触发特殊风格处理 | **未找到证据** | 内部实现未公开 |
| 风格与内容是否可以完全隔离 | **没有保证** | 第三方实测存在污染案例 |

对于你们当前采用的：

- 图 1：灰白模
- 图 2：实拍照片锚图
- 模型：`gpt-image-2-6-sunburst`
- 模式：`image2image`

**这套双参考的设计有明确的官方依据，可以正式将图 2 定义为 Style Reference。**

其中最重要的补充发现是，OpenArt 还提供了已保存风格资产的专门引用机制。

---

# 二、OpenAI 官方原文核查

## 2.1 GPT Image 2 原版：官方 Cookbook 直接写出了 Style Reference

这是本次调研找到的最直接证据。

### 来源

- 页面标题：GPT Image Generation Models Prompting Guide
- 发布方：OpenAI 官方 Cookbook
- 发布日期：2026-04-21
- [官方 Cookbook 固定版本](https://github.com/openai/openai-cookbook/blob/d310dfa05d20fb653caa9c1c4b89ac1a4aeeeae4/examples/multimodal/image-gen-models-prompting-guide.ipynb)
- [官方原始 Notebook 文本](https://raw.githubusercontent.com/openai/openai-cookbook/d310dfa05d20fb653caa9c1c4b89ac1a4aeeeae4/examples/multimodal/image-gen-models-prompting-guide.ipynb)
- [官方 registry.yaml 发布日期记录](https://raw.githubusercontent.com/openai/openai-cookbook/d310dfa05d20fb653caa9c1c4b89ac1a4aeeeae4/registry.yaml)

该 Notebook 是当前 OpenAI 官方 Image prompting 页面为 GPT Image 2 原版提供的固定历史版本。

在 **Multi-image inputs** 条目中，官方原文直接写道：

> Reference each input by **index and description** (“Image 1: product photo… Image 2: style reference…”)

并进一步举例：

> “apply Image 2’s style to Image 1”

中文理解：

- 使用编号和描述明确说明每张输入图的职责。
- 图 1 可以是产品照片。
- 图 2 可以是风格参考。
- 明确要求将图 2 的风格应用到图 1。

### 判定

这条证据直接回答了三个问题：

1. GPT Image 2 原版官方明确使用了 **style reference**。
2. 官方明确允许主体图和风格参考图同时输入。
3. 官方明确推荐通过提示词编号指定参考职责。

证据等级：**A+，官方直接原文。**

---

## 2.2 GPT Image 2.5 和 2.6：官方明确列出参考图角色

### 来源

- 页面标题：Image prompting
- 发布方：OpenAI Developers
- 页面发布日期：未标注
- GPT Image 2.5 官方发布时间：2026-09-08
- GPT Image 2.6 官方发布时间：2026-11-04
- [GPT Image 2.6 官方提示词指南](https://developers.openai.com/api/docs/guides/image-prompting?model=gpt-image-2.6)
- [GPT Image 2.5 官方提示词指南](https://developers.openai.com/api/docs/guides/image-prompting?model=gpt-image-2.5)
- [OpenAI 官方 API 更新日志](https://developers.openai.com/api/docs/changelog)

在 2.5 和 2.6 两个版本的提示词指南里，都可以找到同样的第 7 条原则。

> Assign roles to references. Identify each input by number and purpose: subject, style, clothing, or background.

中文翻译：

> 给参考图分配角色。按照编号和用途识别每张输入图，包括主体、风格、服装或背景。

官方还要求说明各输入图之间如何组合、哪些元素应该移动到什么位置。

### 官方明确列出的角色

| 英文角色 | 中文含义 | 是否官方明确列出 |
|---|---|---|
| Subject | 主体参考 | 是 |
| Style | 风格参考 | 是 |
| Clothing | 服装参考 | 是 |
| Background | 背景参考 | 是 |
| Identity | 身份、人物外貌参考 | 官方示例明确使用 |
| Character | 角色参考 | 官方示例明确使用 |
| Product | 产品参考 | 官方示例明确使用 |
| Object | 物体参考 | 官方示例涉及 |
| Composition | 构图参考 | 官方示例涉及 |
| Geometry | 几何结构约束 | 官方示例涉及 |

需要注意，前四项是官方在参考图分工原则中直接列举的用途。后面几项来自官方其他示例和编辑指导，不能将这张表理解成 API 的正式角色枚举。

### 判定

GPT Image 2.5 和 2.6 的 Flare、Sunburst 均有官方参考图分工依据。

证据等级：**A+，官方直接原文。**

---

## 2.3 官方明确说明风格参考应该提取哪些信息

同一份 OpenAI 官方提示词指南设有独立章节：

**Transfer a visual style**

官方要求将参考图的用途限定到具体视觉属性，其中包含：

- Palette，色彩体系。
- Texture，纹理及质感。
- Visual medium，视觉介质。

并要求单独描述新主体。

官方案例使用一张像素艺术游戏画面作为风格参考，生成不同内容的摩托车骑手。

图片说明中也明确出现：

> style reference

该案例分别展示了 GPT Image 2.5 和 GPT Image 2.6 两个版本下 Flare、Sunburst 的结果。

来源：[OpenAI Image prompting — Transfer a visual style](https://developers.openai.com/api/docs/guides/image-prompting)

### 对实拍电影剧照的对应意义

| 风格属性 | 能否作为参考目标 | 依据 |
|---|---|---|
| 色彩体系 | 可以 | 官方明确列出 |
| 材质纹理 | 可以 | 官方明确列出 |
| 摄影、绘画等介质 | 可以 | 官方明确列出 |
| 光线软硬 | 可以指定 | 官方照明指导及第三方示例 |
| 光影对比 | 可以指定 | 官方照明指导 |
| 色温 | 可以指定 | 官方编辑示例 |
| 胶片颗粒 | 可以指定 | OpenArt 官方提示词指导 |
| 高光过渡 | 可以指定 | 摄影属性的应用性扩展 |
| 暗部层次 | 可以指定 | 摄影属性的应用性扩展 |
| 人脸、服装、建筑、构图 | 可以明确排除 | 官方编辑约束原则 |

最后几项属于将官方原则应用到电影摄影工作流的具体写法。官方没有为每项摄影属性分别提供可独立调节的模型参数。

---

## 2.4 官方还专门提供了草图转真实图像的指导

OpenAI 官方提示词指南另有一个与你们工作流高度相关的章节：

**Turn a drawing into a realistic image**

官方建议：

- 保持原始布局。
- 保持物体比例。
- 保持透视关系。
- 为画面补充合理的真实材质。
- 补充合理的灯光和环境。
- 明确禁止自行添加元素或文字。

来源：[OpenAI Image prompting](https://developers.openai.com/api/docs/guides/image-prompting)

虽然官方展示的输入是绘画草图，但其结构保持原则可以直接应用于灰白模转实拍。

因此你们的方案可以理解为组合了两种官方明确支持的提示词方法：

1. 保持原始几何与构图的写实化编辑。
2. 从独立风格图迁移视觉属性。

这两个方法的组合适合现有任务。官方没有专门发布针对你们这套古装白模工作流的稳定性测试。

---

# 三、各 API 最多允许多少张参考图

## 3.1 Images API 的 edits 接口

### 官方来源

- 页面标题：Create image edit
- 发布方：OpenAI API Reference
- 页面发布日期：未标注
- 核查日期：2026-12-28
- [官方 HTTP API Reference](https://developers.openai.com/api/reference/resources/images/methods/edit)
- [官方 Python SDK Reference](https://developers.openai.com/api/reference/python/resources/images/methods/edit)

接口：

```text
POST /v1/images/edits
```

官方 Python 接口文档原文：

> Supply up to 16 input images. Each must be a PNG, WebP, or JPEG file smaller than 50 MB.

当前 HTTP 接口的标准 JSON 编辑请求同样明确规定最多 16 张。

### 标准编辑输入限制

| 项目 | 官方规定 |
|---|---|
| 最多输入图片 | **16 张** |
| 文件格式 | PNG、WebP、JPEG |
| 单张上传文件大小 | 小于 50 MB |
| Multipart 文件字段 | `image[]` |
| Python SDK 文件字段 | `image` |
| JSON 图片字段 | `images` |
| JSON 图片来源 | URL、Base64 Data URL、File ID |
| 独立参考角色字段 | 未找到 |
| 独立风格权重字段 | 未找到 |

### 各模型对照

| OpenAI 模型 ID | 标准编辑输入上限 | 官方风格参考指导 |
|---|---:|---|
| `gpt-image-2` | 16 | 有 |
| `gpt-image-2.5-flare` | 16 | 有 |
| `gpt-image-2.5-sunburst` | 16 | 有 |
| `gpt-image-2.6-flare` | 16 | 有 |
| `gpt-image-2.6-sunburst` | 16 | 有 |

以上为标准编辑接口的统一限制。未找到按上述型号进一步划分的不同风格参考输入上限。

另需注意，GPT Image 2 原版已被官方标记为 Deprecated，计划于 2027-02-10 停用。本文仍按要求核查其原始能力。

来源：[GPT-Image-2 Model](https://developers.openai.com/api/docs/models/gpt-image-2)、[Create image edit](https://developers.openai.com/api/reference/resources/images/methods/edit)。

### 特殊情况：稳定多轮编辑

OpenAI 当前还提供稳定多轮编辑机制。

在使用 `encrypted_edit_state` 延续编辑的特定流程中，官方说明可以在待编辑图之后附加一张参考图。

这是特定的多轮状态延续机制，不能直接套用标准单轮编辑的 16 张输入规则。

来源：[OpenAI Image generation — Stable multi-turn edits](https://developers.openai.com/api/docs/guides/image-generation)

---

## 3.2 Responses API 的 image_generation 工具

### 官方来源

- [Image generation — Responses API 工具指南](https://developers.openai.com/api/docs/guides/tools-image-generation)
- [Image generation — 综合指南](https://developers.openai.com/api/docs/guides/image-generation)
- [Create a model response](https://developers.openai.com/api/reference/resources/responses/methods/create)
- [Responses API — List input items](https://developers.openai.com/api/reference/resources/responses/subresources/input_items/methods/list)

Responses API 可以同时提交文字和多张图片，并由主模型调用 `image_generation` 工具。

图片通常表示为：

```json
{
  "type": "input_image",
  "image_url": "<reference-image>"
}
```

或者使用文件 ID。

官方综合指南提供了使用四张输入图片组合生成礼品篮的示例。

### 输入数量核查

当前 OpenAI 通用视觉输入文档规定：

> Up to 1,500 images per request

总请求数据量上限为 512 MB。

来源：[Images and vision — Responses](https://developers.openai.com/api/docs/guides/images-vision?api-mode=responses)

但这里必须严格区分两件事：

- Responses API 外层请求可以接收的视觉输入数量。
- `image_generation` 工具一次实际可以使用的参考图数量。

**未找到 OpenAI 官方单独明确公布 Responses API 的 `image_generation` 工具一次最多实际使用多少张参考图。**

因此：

- 不能把外层的 1,500 张写成 GPT Image 可直接融合的参考图数量。
- 也不能在缺乏针对该工具的明确说明时，将 Images API 的 16 张直接认定为其正式独立上限。

另外，Responses API 官方工具指南明确说明，主模型可能自动改写生成提示词，结果中可通过 `revised_prompt` 查看改写后的文本。

对于依赖严格编号和排除约束的生产流程，这一点值得关注。

---

## 3.3 Chat Completions 的图像输入

官方文档：

[Images and vision — Chat Completions](https://developers.openai.com/api/docs/guides/images-vision?api-mode=chat)

当前通用视觉输入限制同样为：

- 最多 1,500 张图片。
- 每次请求总数据量最多 512 MB。

Chat Completions 的图像内容常见格式：

```json
{
  "type": "image_url",
  "image_url": {
    "url": "<reference-image>"
  }
}
```

该限制描述的是支持视觉理解的模型如何接收图像。

OpenAI 当前官方图像生成指南列出的图像生成和编辑入口为 Images API 与 Responses API。

**未找到 Chat Completions 直接调用这五个 GPT Image 模型进行多参考编辑的官方支持说明。**

因此 Chat Completions 的 1,500 张视觉输入额度不适用于你们当前的图生图数量预算。

---

## 3.4 接口数量汇总

| 接口 | 输入上限 | 是否可直接作为图像生成参考预算 |
|---|---:|---|
| Images API 标准 edits | **16 张** | 可以 |
| Responses API 外层视觉输入 | 1,500 张 | 不可以直接等同 |
| Responses API image_generation 工具 | 独立上限未找到 | 不应自行推定 |
| Chat Completions 视觉输入 | 1,500 张 | 不可以直接等同 |
| OpenArt GPT Image 2 系列 image2image | **16 个参考项** | 可以，平台表单明确规定 |

---

# 四、API 参数层面核查

## 4.1 是否存在风格参考专用参数

核查 OpenAI 官方 Images API 编辑接口、Responses API 工具接口和模型提示词指南后，结果如下。

| 参数 | GPT Image 2 系列原生支持情况 | 说明 |
|---|---|---|
| `style_reference` | 未找到 | 无独立风格图字段 |
| `style_image` | 未找到 | 无独立风格图字段 |
| `style_strength` | 未找到 | 无风格强度设置 |
| `style_weight` | 未找到 | 无风格图权重设置 |
| `reference_strength` | 未找到 | 无逐图参考强度设置 |
| `reference_weight` | 未找到 | 无逐图权重设置 |
| `image_weight` | 未找到 | 无逐图权重设置 |
| `strength` | 未找到 | 无传统图生图降噪强度字段 |
| `denoising_strength` | 未找到 | 同上 |
| `style` | 未找到适用于本系列的对应字段 | 不能套用其他模型的旧参数 |
| `input_fidelity` | 遗留字段，应省略 | 详见下节 |
| `quality` | 支持 | 控制输出质量及细节 |
| `complexity` | 2.6 支持 | 控制生成前规划复杂度 |
| `mask` | 支持 | 指定编辑区域 |
| `markup` | 2.5 / 2.6 支持 | 指定图像标注编辑区域 |

来源：[OpenAI Create image edit](https://developers.openai.com/api/reference/resources/images/methods/edit)、[OpenAI Image prompting](https://developers.openai.com/api/docs/guides/image-prompting)。

### 结论

在 OpenAI 原生 API 中，普通参考图片使用统一的图片输入结构。

不同参考图片的语义职责主要由提示词表达。

没有找到下列这种原生参数形式：

```text
image[0].role = structure
image[1].role = style
image[1].strength = 0.35
```

上述内容仅用于说明缺失的接口能力，不是可直接提交的 API 参数。

---

## 4.2 `input_fidelity` 能否控制风格强度

**不能。**

OpenAI 当前编辑接口对 `input_fidelity` 的官方说明明确要求：

> Omit it for GPT Image 2 and later.

来源：[OpenAI Create image edit](https://developers.openai.com/api/reference/resources/images/methods/edit)

对于原版 `gpt-image-2`，官方综合指南进一步解释，所有输入图像都会自动以高保真方式处理，API 不允许改变这一设置。

来源：[OpenAI Image generation — Image input fidelity](https://developers.openai.com/api/docs/guides/image-generation)

### 对各版本的处理建议

| 模型 | `input_fidelity` 应如何处理 |
|---|---|
| GPT Image 2 | 省略，官方明确自动高保真 |
| GPT Image 2.5 Flare | 省略 |
| GPT Image 2.5 Sunburst | 省略 |
| GPT Image 2.6 Flare | 省略 |
| GPT Image 2.6 Sunburst | 省略 |

对于 2.5 和 2.6，能够直接确认的是接口要求省略该参数。未找到与原版完全相同措辞的逐模型内部保真机制说明。

### 对双参考工作的意义

不能依靠以下方式控制两幅图的主次关系：

- 白模图设为高保真。
- 实拍风格图设为低保真。

没有找到这种逐图设置能力。

同样，输入图片被高保真处理，也不意味着模型必然严格保持其几何结构，或必然复制其中的全部内容。

---

## 4.3 图片顺序有没有特殊作用

OpenAI 官方能够明确确认的顺序规则包括：

1. 使用多图加 `mask` 编辑时，蒙版应用于第一张输入图。
2. 使用 `markup` 时，标注覆盖第一张输入图。
3. 特定的多轮编辑状态延续机制要求将上一轮编辑图放在第一位。

来源：[OpenAI Image generation](https://developers.openai.com/api/docs/guides/image-generation)、[Create image edit](https://developers.openai.com/api/reference/resources/images/methods/edit)。

但以下说法没有找到官方依据：

- 第一张图固定拥有最高视觉权重。
- 第二张图自动被识别为风格图。
- 第一张图自动被识别为结构控制图。
- 最后一张图固定拥有最高优先级。
- 第一张图保真度为 100%，第二张为 50%。

因此，将灰白模放第一张、实拍图放第二张是合理的工作流约定，仍然要在提示词中明确两者的职责。

---

# 五、与 Nano Banana Pro 的参考图预算对照

本次重新核查了 Google 官方参考图预算表。

### Google 官方来源

- 页面标题：Nano Banana image generation
- 章节：Use up to 14 reference images
- [Google 官方图像生成文档](https://ai.google.dev/gemini-api/docs/image-generation#use-14-images)
- [当前 AI Studio 文档](https://aistudio.google.com/docs/image-generation#use-14-images)

官方表格中，Gemini 3 Pro Image 的风格参考明确写道：

> Up to 3 images to be used as style references

### 对比表

| 参考类别 | Nano Banana Pro | Nano Banana 3 | GPT Image 2 系列 |
|---|---:|---:|---:|
| 总参考输入上限 | 14 | 14 | 16，标准 edits |
| 物体参考 | ≤6 | ≤10 | 官方未给出分类额度 |
| 角色参考 | ≤5 | ≤4 | 官方未给出分类额度 |
| 风格参考 | ≤3 | Not applicable | **官方未给出分类额度** |
| 风格参考提示词指导 | 有 | 需结合具体文档理解 | 有，官方明确 |
| 独立逐图风格强度 | 未找到 | 未找到 | 未找到 |

### 最重要的区别

Nano Banana Pro 官方文档给出了按参考用途分类的数量预算。

OpenAI 官方为 GPT Image 2 系列提供：

- 总输入图片上限。
- 参考图职责分工指导。
- 风格迁移案例。
- 图片组合案例。

**OpenAI 官方未给出按角色分类的参考图预算表。**

因此，目前没有官方依据声称：

- GPT Image 2 最多支持 3 张风格图。
- GPT Image 2 最多支持 5 张人物图。
- GPT Image 2 有 6 个物体参考槽。
- GPT Image 2 支持 16 张彼此独立、全部有效的风格参考图。

16 是标准编辑接口的输入限制，无法由此推导出不同角色各自的有效处理能力。

---

# 六、OpenArt 平台层核查

这一部分存在一个非常重要的发现。

本次除了检索公开网页，还通过 OpenArt 官方连接器的只读接口，直接获取了五款模型当前的 `image2image` 表单定义。

只调用了以下查询能力：

```text
openart_model_list
openart_model_form_get
```

未调用任何生成接口，也未读取或枚举你们的个人参考资产。

## 6.1 五个模型的实际表单结果

| OpenArt 模型 ID | `visualReferences` | 数量范围 | 保存的 Style 句柄 |
|---|---|---:|---|
| `gpt-image-2` | 支持 | 1–16 | 支持 |
| `gpt-image-2-5-flare` | 支持 | 1–16 | 支持 |
| `gpt-image-2-5-sunburst` | 支持 | 1–16 | 支持 |
| `gpt-image-2-6-flare` | 支持 | 1–16 | 支持 |
| `gpt-image-2-6-sunburst` | 支持 | 1–16 | 支持 |

五个模型的 `visualReferences` 字段定义经比对完全一致。

证据等级：**A+，平台正式运行时接口 Schema。**

平台公开入口：[OpenArt MCP & CLI](https://openart.ai/mcp/)

具体表单由 MCP 查询返回，未找到具有相同完整字段定义的公开静态网页。

---

## 6.2 `visualReferences` 实际支持两类输入

表单的参考项使用 `anyOf`，提供两种不同的数据结构。

### 第一类：普通上传图片

其核心结构为：

```json
{
  "type": "image",
  "id": "upload:<id>",
  "label": "style reference"
}
```

普通图片表单的必填项为：

```text
type
id
label
```

其中 `label` 的 Schema 定义只有：

```json
{
  "type": "string"
}
```

当 ID 为 `upload:<id>` 或 `resource:<id>` 形式的句柄时，可以省略 URL。

### 第二类：已经保存的参考资产

OpenArt 实际 Schema 对这一类的原文描述：

> A saved character, object, background or style, named by its handle.

支持四类句柄：

```text
character:<id>
object:<id>
background:<id>
style:<id>
```

其实际 ID 校验表达式为：

```regex
^(character|object|background|style):([A-Za-z0-9_-]+)$
```

**这里明确包含 `style`。**

---

## 6.3 保存的 Style 句柄应该如何填写

这是一个容易写错的细节。

根据 OpenArt 当前实际表单，保存的 Style 资产应使用：

```json
{
  "type": "character",
  "id": "style:<id>"
}
```

尽管外层 `type` 名称叫作 `character`，该分支实际统一接收保存的人物、物体、背景和风格资产。

真正区分资产类别的是 ID 前缀。

| 保存资产 | `type` | `id` |
|---|---|---|
| 人物 | `character` | `character:<id>` |
| 物体 | `character` | `object:<id>` |
| 背景 | `character` | `background:<id>` |
| 风格 | `character` | `style:<id>` |

当前表单不支持自行改写成：

```json
{
  "type": "style",
  "id": "style:<id>"
}
```

因为此处 `type` 的 Schema 固定值是 `character`。

此外，保存参考资产的分支只接收 `type` 和 `id`，不能自行额外添加普通图片使用的 `label`。

### 官方表单还确认了三件事

1. 平台会解析已保存参考资产的图片、名称和当前版本。
2. 一个已保存的参考资产按一个参考项计数。
3. 提示词中应通过 `@完整保存名称` 或 `@句柄` 引用该参考资产。

例如：

```text
@古装实拍电影质感
```

或者：

```text
@style:<id>
```

以上均为结构示例，不含真实资产 ID。

### 尚未确认的部分

OpenArt 将保存的 Style 资产解析后，具体如何传给 OpenAI 模型，未找到公开说明。

无法确认：

- 是否有额外的隐藏系统提示词。
- 是否自动提取风格特征。
- 是否预先生成风格描述。
- 是否会自动过滤原图主体。
- 是否具有高于普通上传图的风格隔离能力。
- 多张风格资产内部图片如何对应 OpenAI 原生图片输入数量。

所以可以确认 OpenArt 有正式的风格资产引用能力，对于后端具体实现仍应保持未确认状态。

---

## 6.4 普通上传图片的 `label` 是否具有语义

### 可以确认的内容

`label` 为必填字符串，Schema 没有限制其必须使用特定枚举。

因此这些写法在字段类型上均符合要求：

```json
"label": "style reference"
```

```json
"label": "STRUCTURE REFERENCE"
```

```json
"label": "Image 2 - photographic style only"
```

```json
"label": "实拍风格参考"
```

### 无法确认的内容

未找到任何官方说明证明：

- `label` 一定会被直接传给 GPT Image 模型。
- `label` 是否仅用于 OpenArt 前端显示。
- `label` 是否会被转换为提示词描述。
- 特定字符串是否触发特殊处理。
- 写入 `style reference` 是否能自动限制图片用途。

### 判定

**可以写 `style reference`，但不能把它当作已经生效的风格控制参数。**

建议同时在主提示词中重复明确职责。

---

## 6.5 OpenArt 有没有单独风格槽

需要分开理解。

| 层面 | 结果 |
|---|---|
| OpenArt 已保存资产类型 | 有 Style 类型 |
| OpenArt `visualReferences` | 可以接收 Style 句柄 |
| OpenArt 当前五个模型的独立 `styleReference` 参数 | 未找到 |
| OpenArt 当前五个模型的独立风格强度滑杆参数 | 未找到 |
| OpenArt 公开 GPT Image 2.6 模型页面 | 显示通用 Add image reference |
| OpenArt 所有网页界面是否均没有独立风格槽 | 无法完全确认 |

OpenArt 官方 2026-08-21 的图生图博客还特别指出，GPT Image 2 采用指令式编辑，不提供传统的强度滑杆，应通过提示词中的保持条件控制还原程度。

来源：

- [OpenArt — AI Image Generator From Image](https://openart.ai/blog/ai-image-generator-from-image/)
- [OpenArt — GPT Image 2.6 模型页](https://openart.ai/ai-model/gpt-image-2-6/)

---

## 6.6 OpenArt 官方博客对参考图分工的明确说明

### GPT Image 2.5

来源：[GPT Image 2.5 Prompt Guide](https://openart.ai/blog/gpt-image-2-5-prompt-guide/)

- 作者：Sameer Sohail
- 日期：2026-11-23

官方明确举例：

> use image 1 for the product and image 2 for the lighting.

这是与现有白模加实拍图相当接近的分工方法。

同一篇文章还给出了产品图、背景图、仅提供色彩的参考图三者组合的例子。

### GPT Image 2.6

来源：[GPT Image 2.6 Prompt Guide](https://openart.ai/blog/gpt-image-2-6-prompt-guide/)

- 作者：Sameer Sohail
- 日期：2026-12-12

官方原文：

> GPT Image 2.6 can take several reference images at once, so number them in your prompt and give each one a single job.

中文理解：

GPT Image 2.6 可以一次接收多张参考图，应在提示词中编号，并给每张图分配单一职责。

文章中的三图案例分别提供：

- 吉祥物主体。
- 街道环境。
- 单独的色彩体系。

文章还将镜头焦段、胶片颗粒及背景虚化列为描述摄影外观时可以使用的具体信息。

### 判定

OpenArt 自己明确推荐参考图分工，并且有将某一张图限定为灯光或色彩来源的官方示例。

证据等级：**A，平台官方博客。**

---

# 七、社区和第三方实测

以下案例按照证据类型区分。所有结果均来自原作者公开展示或自述，本次没有重新生成验证。

## 7.1 最接近你们工作流的成功案例

### Curious Refuge：视觉风格图＋三维构图图＋角色设定图

- 文章：[How Good Is GPT Image 2.5?](https://curiousrefuge.com/blog/open-ai-gpt-image-model-review)
- 发布方：Curious Refuge
- 作者：Mable Huang
- 日期：2026-09-11，[博客目录日期记录](https://curiousrefuge.com/blog)
- 模型：GPT Image 2.5 Sunburst
- 平台：Magnific
- 证据类型：**单组公开对照展示，附输入图及结果图**

作者在 Complex Multi-Reference Generation 章节明确提供了三类输入。

| 输入 | 原文名称 | 职责 |
|---|---|---|
| 图 1 | Reference Image for visual style | 视觉风格 |
| 图 2 | Reference 3D Composition | 三维构图 |
| 图 3 | Reference Character Sheet | 人物设定 |

随后分别使用 GPT Image 2.5 和 Nano Banana Pro 进行组合。

作者对 GPT Image 2.5 的评价是，它较好地保留了三维构图，同时将角色和视觉风格整合进结果。

### 对你们的价值

这是本次找到的工作流结构最匹配的第三方案例之一。

| 其测试流程 | 你们的流程 |
|---|---|
| Reference 3D Composition | 灰白模 |
| Reference Image for visual style | 实拍照片锚图 |
| Reference Character Sheet | 人物角色资产图 |

它直接证明已有创作者按这种职责拆分方法进行实际生成，并公开展示了结果。

但它只展示了特定案例，无法据此推断跨几十个镜头的稳定成功率。

---

## 7.2 GPT Image 2.5：内容图与纯风格图单独输入

- 文章：[GPT-Image-2.5 Review: I Tested on 40+ Use Cases!](https://promptslove.com/blog/gpt-image-2-5-review/)
- 作者：Ramanpal Singh
- 发布日期：2026-09-09
- 更新日期：2026-12-01
- 证据类型：**多用途评测文章，其中风格迁移任务为单组展示**

在 Style transfer with a reference 章节，作者使用了以下分工：

> Image 1: the content to transform. Image 2: the style reference.

并指定：

- 保留图 1 的透视、构图、主体位置和比例。
- 仅迁移图 2 的笔触、色彩、纹理及细节表现。
- 明确排除图 2 的主体和物品。

页面附有参考图片和生成结果。

同一文章的 Moodboard-driven creative 章节还分别使用：

- 图 1 提供照明。
- 图 2 提供色彩。
- 图 3 提供机位和取景。

随后要求生成新的写实产品摄影图。

### 判定

这说明第三方创作者确实在使用精细的参考语义分工。

文章标题中的 40 多个用途不能理解为同一项风格参考任务重复测试了 40 多次。

---

## 7.3 GPT Image 2 / 2.5 / 2.6 的独立风格参考对照实测

- 文章：[GPT Image 2.6 性能测评（内附提示词）](https://www.krene.com/blog/gpt-image-26-anime-art-review)
- 发布方：Krene
- 作者：小叶子
- 日期：2026-11-25
- 证据类型：**跨模型、跨复杂度的多组对照展示**

作者在渲染细化部分专门设置了两种条件：

1. 无风格参考。
2. 有风格参考。

有风格参考时：

- 图 1 提供角色内容与配色。
- 图 2 提供上色风格、光影、材质和完成度。
- 明确要求保持图 1 的人物造型和构图。

### 作者报告的结果

| 模型 | 作者观察 |
|---|---|
| GPT Image 2 | 较好保持原稿，风格迁移有效 |
| GPT Image 2.5 | 色调更接近风格图 |
| GPT Image 2.6 | 存在重阴影、高对比和原稿细节改变 |
| GPT Image 2.6 高复杂度 | 部分渲染改善，同时原稿细节改变更加频繁 |

该文章没有明确标出全部测试对应的 Flare / Sunburst 变体，因此不能进一步归因。

### 对你们的价值

这个测试显示：

- 纯风格参考的分工可以成立。
- 参考职责明确后仍然可能发生原始内容改变。
- 提高模型规划复杂度并不必然提高结构保持能力。

该案例属于二次元绘图，外推到实拍摄影领域时需要保留这一限制。

---

## 7.4 明确失败案例：GPT Image 2.6 Sunburst 将参考图人物带进结果

- 文章：[GPT Image 2.6 Flare vs Sunburst 实测：同价双版本，8组场景选型对比](https://302.ai/blog/302-ai-benchmark-lab-review-on-gpt-image-2-6-flare-and-sunburst-api/)
- 发布方：302.AI Test Team
- 日期：2026-11-06
- 证据类型：**8 类任务评测，其中相关任务为单组双模型对照**

重点查看文章的案例 7，图片编辑与定向修改。

原提示词：

> 将图1的人物和文字放到图2的环境中，保持图2的拍摄质感和光线氛围。

### 作者观察

| 模型 | 结果 |
|---|---|
| GPT Image 2.6 Flare | 人物表情与面部特征保留较好 |
| GPT Image 2.6 Sunburst | 图 2 中的部分人物被保留到背景 |
| GPT Image 2.6 Sunburst | 原有多个人物的面部特征出现轻微变化 |

这是与你们当前指定型号高度相关的公开失败案例。

### 证据边界

图 2 同时承担了环境与光线质感参考。

因此，该案例能够证明参考图中未要求的人物可能进入结果，但不能证明当图 2 被明确限定为纯风格时，一定发生相同的问题。

也不能由一次结果认定 Flare 整体比 Sunburst 更适合结构保真。

---

## 7.5 明确失败案例：风格图改变了主体结构

- 文章：[GPT Image 2 多图融合怎么用？多参考图组合出图教程](https://flux-art.net/blog/zh/tutorials/gpt-image-2-duo-tu-rong-he-zen-me-yong-duo-can-kao-tu-zu-he-chu-tu-jiao-cheng.html)
- 发布方：Flux Art 博客
- 作者：晚潮墨水瓶，化名投稿
- 日期：2026-07-06
- 证据类型：**单一商业案例，作者自述两轮各 4 张，缺少完整原始实验记录**

使用了三张参考：

1. 香薰机产品白底图。
2. 清晨卧室场景图。
3. 奶油色调插画风格图。

### 第一轮

作者自述生成 4 张，均出现明显问题：

- 写实产品被转成卡通形态。
- 香薰机外形改变。
- 出风口位置改变。
- 插画风格主导整体结果。

### 第二轮

作者加强了产品造型保持要求，并将第三张图的职责缩小到色调和光线氛围。

报告称重新生成 4 张，其中 3 张产品还原达到要求。

最终标志细节另行使用其他模型修复。

### 判定

这是一个具有参考价值的风格污染案例。

但其 0/4、3/4 是作者对同一任务的自述结果，不能视作经过独立复核的模型成功率统计。

---

## 7.6 批量经验来源：参考构图与风格互相污染

- 文章：[GPT Image 2 的 5 张参考图怎么用才不乱](https://tudingai.cn/blog/202604/gpt-image-2-5-reference-images-playbook/)
- 发布方：图叮 AI
- 作者：Amelia.Rebrand
- 日期：2026-04-24
- 证据类型：**作者声称进行数百轮实验，未公开完整实验数据**

文章总结了多参考图使用方式，其中有一类是：

- 一张构图骨架参考。
- 三至四张风格补充参考。

作者特别提醒，如果风格补充图片的构图过于强烈，可能反过来干扰原本需要保持的构图。

文章还讨论了多张图视觉语言冲突导致融合结果混乱的问题。

注意，该文提到的 5 张输入限制来自图叮 AI 当时的平台设置，不能套用到 OpenAI 或 OpenArt 的当前原生上限。

---

## 7.7 社区与第三方实测证据汇总

| 来源 | 模型 | 参考分工 | 结果 | 测试性质 |
|---|---|---|---|---|
| Curious Refuge | 2.5 Sunburst | 三维构图＋人物＋风格 | 成功展示 | 单组对照 |
| Promptslove | 2.5 | 内容＋风格 | 成功展示 | 单组展示 |
| Krene | 2 / 2.5 / 2.6 | 角色稿＋风格 | 有效但有细节漂移 | 多模型对照 |
| 302.AI | 2.6 Flare / Sunburst | 主体＋环境与摄影质感 | Sunburst 出现人物污染 | 单组双模型对照 |
| Flux Art | 2 | 产品＋环境＋风格 | 风格改变产品结构 | 自述两轮共 8 张 |
| 图叮 AI | 2 | 构图＋风格 | 报告构图干扰 | 自述数百轮经验 |

### 尚未找到的证据

在本次中英文检索范围内，未找到：

- GPT Image 2.6 Sunburst 专门针对古装电影灰白模转实拍的公开大规模测试。
- 固定灰白模、固定风格锚图、固定提示词，重复大量生成后报告污染率的研究。
- 对普通上传图与 OpenArt 保存 Style 句柄进行严格 A/B 对照的公开测试。
- 证明纯风格参考必然占据人物或主体专用槽位的官方技术说明。
- 证明某个固定图片顺序必然产生特定权重的可靠测试。

---

# 八、关于风格图“抢主体槽”的准确判断

目前能够确认的风险包括：

| 风险 | 是否有证据 | 证据性质 |
|---|---|---|
| 风格图人物进入结果 | 有 | 第三方 2.6 Sunburst 案例，兼有环境职责 |
| 风格图改变原主体外形 | 有 | 第三方作者自述 |
| 风格图影响构图 | 有 | 第三方经验总结 |
| 风格参考引起原图细节改变 | 有 | 跨版本对照展示 |
| 多张参考图互相混合 | 有 | OpenArt 官方指导及第三方经验 |
| 风格图占用一个总参考输入项 | 有 | OpenArt 表单 |
| 风格图占用专门的人物模型槽位 | 未找到 | 内部机制未知 |
| 风格图存在固定内部权重 | 未找到 | 内部机制未知 |

建议在技术文档中将这些现象描述为：

- 参考内容泄漏。
- 风格参考引起的主体漂移。
- 多参考图之间的构图干扰。
- 参考职责未能完全隔离。

“抢主体槽”可以作为日常现象描述，但目前无法将其认定为已证实的模型内部机制。

---

# 九、针对灰白模＋实拍锚图的提示词建议

以下是根据 OpenAI 官方 Cookbook、2.5 / 2.6 官方提示词指南以及第三方案例整理的应用模板。

**模板为本次调研归纳编写，并非 OpenAI 官方逐字发布的古装剧照模板。**

## 9.1 推荐的参考图职责分配

| 参考图 | 推荐角色名称 | 允许参考 | 明确排除 |
|---|---|---|---|
| Image 1 灰白模 | Structural and Composition Reference | 机位、透视、空间、比例、建筑结构、人物位置、动作 | 灰白材质、塑料感、模型渲染感 |
| Image 2 实拍锚图 | Photographic Style Reference Only | 调色、光质、对比、颗粒、摄影介质、真实质感 | 人物身份、姿势、构图、建筑、服装设计、道具、文字 |

其中，`Photographic Style Reference Only` 比单独使用 `Style Reference` 更能表达你们的具体目标。

`Only` 属于提示词中的职责限制，不具有 API 强制隔离效果。

---

## 9.2 推荐英文完整模板

```text
TASK

Transform Image 1 into a photorealistic live-action
Chinese historical period film still.

REFERENCE ASSIGNMENTS

Image 1 — STRUCTURE AND COMPOSITION REFERENCE

Use Image 1 as the authoritative source for:

- Camera position and viewing direction
- Camera height and framing
- Perspective and vanishing points
- Spatial layout and architectural geometry
- Relative scale and proportions
- Character positions, poses and blocking
- Object placement and depth relationships

Preserve the exact composition, layout, proportions
and perspective of Image 1.

Replace the gray prototype surfaces with believable,
physically plausible real-world materials.

Image 2 — PHOTOGRAPHIC STYLE REFERENCE ONLY

Use Image 2 exclusively as a reference for:

- Cinematic color grading
- Color temperature and tonal relationships
- Lighting softness and contrast
- Highlight roll-off and shadow density
- Photographic texture and fine film grain
- Natural material response to light
- Live-action photographic realism

CONTENT EXCLUSIONS

Do not transfer any people, facial identities,
poses, costumes, architecture, furniture, props,
background objects, text, camera angles, framing
or composition from Image 2.

Do not reproduce the scene depicted in Image 2.

CONFLICT RESOLUTION

If any visual information in Image 2 conflicts with
the geometry, composition or content of Image 1,
preserve Image 1.

Apply only the photographic appearance of Image 2
to the existing scene in Image 1.

FINAL OUTPUT

A convincing live-action historical film still
with realistic materials, natural photographic detail
and coherent lighting.

No gray clay-render appearance.
No miniature-model appearance.
No additional characters or objects.
No text or watermark.
```

### 模板中的关键设计

1. 明确图 1 是编辑主体。
2. 明确图 2 只有摄影风格职责。
3. 风格拆解成可见摄影属性。
4. 明确排除图 2 的全部内容信息。
5. 声明发生冲突时的处理优先级。
6. 明确图 1 中灰白表面属于需要替换的内容。

第 6 条尤其重要。

如果仅要求严格保持图 1 的全部视觉信息，模型可能连灰白模材质、假人表面、简单照明也一并保留。

---

## 9.3 对应中文模板

```text
任务

将图1的灰白模场景转化为真实摄影质感的中国古装电影剧照。

参考图职责

图1为唯一的结构、内容与构图依据。

严格保持图1的摄影机位置、摄影机高度、观察方向、取景范围、
透视关系、消失点、空间布局、建筑几何结构、物体比例、
人物站位、动作姿态、道具位置及前后景关系。

将灰白模表面替换成符合真实世界物理特性的材质，
保留原有模型的几何结构和空间关系。

图2仅作为电影摄影风格参考。

只提取图2的电影调色、色温关系、光线柔硬程度、
明暗对比、高光过渡、暗部密度、细腻胶片颗粒、
材质受光表现和真实摄影质感。

排除要求

禁止复制图2中的人物、面部身份、人物动作、
服装设计、建筑结构、家具、道具、背景物体、
文字、摄影机角度、镜头构图和空间布局。

禁止重新生成图2所描绘的场景。

冲突处理

当图2的任何视觉信息与图1的几何结构、内容或构图
发生冲突时，始终保持图1。

仅将图2的摄影外观应用于图1已有的场景。

最终画面

真实中国古装电影实拍剧照，材质自然可信，
光影符合现场空间关系，具有真实摄影细节。

去除灰白模渲染感、塑料感、微缩模型感。
禁止新增人物、道具、文字和水印。
```

---

## 9.4 适合批量镜头的精简模板

如果长提示词出现指令干扰，可以先采用更短的版本。

```text
Image 1 is the sole reference for scene content,
camera position, framing, geometry, perspective,
character blocking and object placement.

Image 2 is the photographic style reference only.
Extract only its color grading, lighting quality,
tonal contrast, highlight roll-off, shadow density,
fine film grain and photographic texture.

Do not copy any subjects, faces, costumes, objects,
architecture, backgrounds or composition from Image 2.

Transform the gray model in Image 1 into a realistic
live-action Chinese historical film still.

Preserve Image 1's exact layout and perspective.
Replace only the gray surfaces with realistic materials.

If the references conflict, preserve Image 1's structure.
```

这种版本最接近 OpenAI 官方所推荐的编号、职责、组合与保持条件写法。

---

# 十、OpenArt 实际参考输入写法

以下只展示符合本次查询结果的参数结构，不执行生成。

## 10.1 两张普通上传图

适用于目前的灰白模＋实拍锚图。

```json
{
  "model": "gpt-image-2-6-sunburst",
  "mode": "image2image",
  "params": {
    "prompt": "<包含明确参考职责的完整提示词>",
    "visualReferences": [
      {
        "type": "image",
        "id": "upload:<gray-model-id>",
        "label": "Image 1 - Structure and Composition"
      },
      {
        "type": "image",
        "id": "upload:<photo-anchor-id>",
        "label": "Image 2 - Photographic Style Reference Only"
      }
    ],
    "autoEnhancePrompt": false,
    "variant": "sunburst"
  }
}
```

说明：

- 示例中的 ID 为占位符。
- 两张图都使用普通图片输入。
- `label` 主要作为明确的标识信息。
- 提示词承担已验证的语义分工职责。
- `autoEnhancePrompt` 是本次实际表单存在的字段，默认值为 `false`。

建议在对照测试阶段保持自动提示词增强关闭，减少实验变量。尚未验证该开关对参考图污染率的具体影响。

---

## 10.2 一张灰白模＋一个已保存的 Style 资产

如果未来将电影摄影锚图保存为 OpenArt Style 资产，表单允许如下结构。

```json
{
  "model": "gpt-image-2-6-sunburst",
  "mode": "image2image",
  "params": {
    "prompt": "<明确引用已保存风格资产的提示词>",
    "visualReferences": [
      {
        "type": "image",
        "id": "upload:<gray-model-id>",
        "label": "Image 1 - Structure and Composition"
      },
      {
        "type": "character",
        "id": "style:<saved-style-id>"
      }
    ],
    "autoEnhancePrompt": false,
    "variant": "sunburst"
  }
}
```

提示词可以按以下方式表达：

```text
Use Image 1 as the sole reference for composition,
geometry, camera position and scene content.

Use @古装实拍电影质感 exclusively as the photographic
style reference.

Apply only its color grading, lighting quality,
tonal response, texture and fine film grain.

Preserve the original layout and perspective of Image 1.
```

这里应替换成实际保存的参考名称。

如果采用已保存 Style 资产，建议优先使用平台规定的 `@名称` 引用方式。由于保存资产可能包含多张内部图片，不宜未经验证就假设它始终在模型内部对应单独的 Image 2。

---

# 十一、与 Nano Banana 提示词写法的差异及容易踩的坑

## 11.1 写法上的共同点

两者都可以使用：

```text
Image 1: structural reference.
Image 2: style reference only.
```

都建议明确：

- 哪些信息需要保留。
- 哪些信息需要迁移。
- 哪些内容禁止复制。
- 多张参考如何组合。
- 冲突时优先保留什么。

---

## 11.2 实际差异

| 项目 | Nano Banana Pro | GPT Image 2 系列 |
|---|---|---|
| 多图编号分工 | 支持 | 官方明确推荐 |
| 风格参考用途 | 官方承认 | 官方承认 |
| 风格图预算 | 官方 ≤3 | 官方未给出 |
| 参考图总预算 | 14 | 标准编辑 16 |
| 官方给出主体图＋风格图直接示例 | Google 有相关多图指导 | OpenAI Cookbook 明确给出 |
| 逐图权重 | 未找到 | 未找到 |
| 逐图保真参数 | 未找到 | 未找到 |
| OpenArt 保存 Style 资产 | 本次未重新核查相应表单 | 本次五款全部确认 |

---

## 11.3 八个具体风险

### 风险一：只写“参考图 2 的风格”

```text
Use the style of Image 2.
```

其中“风格”过于宽泛，模型可能将构图、人物造型、环境也理解为整体视觉风格的一部分。

更明确的写法：

```text
Use only the photographic color grading,
lighting quality and film texture of Image 2.
```

### 风险二：将实拍锚图描述为整体视觉目标

```text
Make Image 1 look exactly like Image 2.
```

该表述可能增加复制图 2 场景内容和构图的风险。

### 风险三：要求严格保持白模全部外观

```text
Preserve every detail of Image 1.
```

这可能造成灰白模材质也被保留。

应分别说明保持几何、替换表面材质。

### 风险四：让光线方向与白模空间冲突

例如白模窗户位于左侧，实拍参考图的强主光来自右侧。

建议规定：

- 白模决定光源可能的位置。
- 风格图决定光线软硬、颜色、对比和摄影表现。
- 根据白模空间重新计算合理受光关系。

这样可以减少实拍参考图光照布局引起的空间变化。

此项属于摄影工作流建议，尚无专门对照实验验证。

### 风险五：把 `label` 当作独立风格开关

`label` 可以填写风格描述，其模型语义传递机制未公开。

应继续在主提示词中写清图 2 的职责。

### 风险六：直接套用 Nano Banana Pro 的三张风格图预算

GPT Image 2 官方没有这个数量规则。

对于稳定生产，可以从单张风格锚图开始，逐步评估增加参考图带来的实际收益。

这是一项控制实验变量的建议。

### 风险七：通过提高 `quality` 或 `complexity` 来增加结构权重

这两个参数没有被官方定义为参考图权重。

尤其是 GPT Image 2.6，OpenAI 官方还提醒，更高的规划复杂度可能引入额外的非预期变化。

来源：[OpenAI Image generation — Set image complexity](https://developers.openai.com/api/docs/guides/image-generation)

### 风险八：认定 Sunburst 一定比 Flare 更能避免参考污染

官方将 Sunburst 定位于细节要求和编辑精度更高的任务。

但现有 302.AI 单组对照结果说明，Sunburst 在某些场景中仍可能发生未要求的人物保留与面部漂移。

具体工作流仍需要使用自己的素材验证。

---

# 十二、针对现有生产流程的验证建议

以下为后续可执行的实验设计，本次没有执行任何生图。

如果目标是验证保存 Style 资产是否值得替换当前普通照片锚图，最有价值的比较是：

| 实验组 | 图 1 | 风格来源 | 想验证的问题 |
|---|---|---|---|
| A | 灰白模 | 无，仅文字 | 建立结构保持基线 |
| B | 同一灰白模 | 普通实拍图，简单分工 | 验证基本风格迁移 |
| C | 同一灰白模 | 普通实拍图，明确排除 | 验证内容隔离提示词效果 |
| D | 同一灰白模 | 同一图保存为 Style 资产 | 验证平台资产引用是否有额外收益 |
| E | 同一灰白模 | 同一风格的低内容干扰图片 | 验证参考素材内容的影响 |

建议记录以下指标：

| 指标 | 主要检查内容 |
|---|---|
| 构图保持 | 机位、景别、画面边界 |
| 几何保持 | 门窗、梁柱、建筑比例 |
| 人物保持 | 站位、动作、人数 |
| 内容泄漏 | 是否出现风格图人物或道具 |
| 风格一致 | 调色、光质、颗粒、介质 |
| 写实程度 | 灰模感、塑料感、CG 感 |
| 跨镜头一致性 | 同一场景不同镜头的外观稳定程度 |

如果开展正式对照，每组可以先使用同一批有代表性的镜头，固定模型、画幅、质量和其他设置，再比较各组结果。

这里的实验方案是基于本次调查提出的工程建议，不能当作已经获得的实验结论。

---

# 十三、来源清单

以下日期为文章发布日期、官方登记日期或本次核查日期。没有公开发布日期的页面明确标注为未标注。

## A. OpenAI 官方文档与 Cookbook

| 编号 | 来源 | 日期 | 来源性质 |
|---|---|---|---|
| A1 | [GPT Image Generation Models Prompting Guide — 官方 Cookbook](https://github.com/openai/openai-cookbook/blob/d310dfa05d20fb653caa9c1c4b89ac1a4aeeeae4/examples/multimodal/image-gen-models-prompting-guide.ipynb) | 2026-04-21 | 官方 Cookbook，直接写出 style reference |
| A2 | [官方 Cookbook 原始 Notebook](https://raw.githubusercontent.com/openai/openai-cookbook/d310dfa05d20fb653caa9c1c4b89ac1a4aeeeae4/examples/multimodal/image-gen-models-prompting-guide.ipynb) | 2026-04-21 登记 | 官方原始文本 |
| A3 | [OpenAI Cookbook registry.yaml](https://raw.githubusercontent.com/openai/openai-cookbook/d310dfa05d20fb653caa9c1c4b89ac1a4aeeeae4/registry.yaml) | 收录 2026-04-21 条目 | 官方发布日期记录 |
| A4 | [Image prompting — GPT Image 2.6](https://developers.openai.com/api/docs/guides/image-prompting?model=gpt-image-2.6) | 未标注，2026-12-28 核查 | 官方提示词指南 |
| A5 | [Image prompting — GPT Image 2.5](https://developers.openai.com/api/docs/guides/image-prompting?model=gpt-image-2.5) | 未标注，2026-12-28 核查 | 官方提示词指南 |
| A6 | [Create image edit](https://developers.openai.com/api/reference/resources/images/methods/edit) | 未标注，2026-12-28 核查 | 官方 HTTP API Reference |
| A7 | [Create image edit — Python](https://developers.openai.com/api/reference/python/resources/images/methods/edit) | 未标注，2026-12-28 核查 | 官方 SDK Reference |
| A8 | [Image generation](https://developers.openai.com/api/docs/guides/image-generation) | 未标注，2026-12-28 核查 | 官方生成与编辑指南 |
| A9 | [Image generation — Responses 工具](https://developers.openai.com/api/docs/guides/tools-image-generation) | 未标注，2026-12-28 核查 | 官方工具指南 |
| A10 | [Responses API — List input items](https://developers.openai.com/api/reference/resources/responses/subresources/input_items/methods/list) | 未标注，2026-12-28 核查 | 官方工具结构定义 |
| A11 | [Images and vision — Responses](https://developers.openai.com/api/docs/guides/images-vision?api-mode=responses) | 未标注，2026-12-28 核查 | 官方视觉输入限制 |
| A12 | [Images and vision — Chat Completions](https://developers.openai.com/api/docs/guides/images-vision?api-mode=chat) | 未标注，2026-12-28 核查 | 官方视觉输入限制 |
| A13 | [OpenAI API Updates](https://developers.openai.com/api/docs/changelog) | 2026-04-21、09-08、11-04 | 官方模型发布记录 |
| A14 | [GPT-Image-2 Model](https://developers.openai.com/api/docs/models/gpt-image-2) | 未标注，2026-12-28 核查 | 官方原版模型页 |
| A15 | [GPT-Image-2.6 Sunburst Model](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst) | 未标注，2026-12-28 核查 | 官方模型页 |
| A16 | [GPT-Image-2.6 Flare Model](https://developers.openai.com/api/docs/models/gpt-image-2.6-flare) | 未标注，2026-12-28 核查 | 官方模型页 |

## B. OpenArt 官方资料

| 编号 | 来源 | 日期 | 来源性质 |
|---|---|---|---|
| B1 | [OpenArt MCP & CLI](https://openart.ai/mcp/) | 2026-12-28 核查 | 官方连接器入口 |
| B2 | `openart_model_form_get`，五个 GPT Image 模型的 image2image JSON Schema | 2026-12-28 实际查询 | 官方实时接口定义，无独立公开静态 URL |
| B3 | [GPT Image 2.6 Prompt Guide](https://openart.ai/blog/gpt-image-2-6-prompt-guide/) | 2026-12-12 | 官方博客 |
| B4 | [GPT Image 2.5 Prompt Guide](https://openart.ai/blog/gpt-image-2-5-prompt-guide/) | 2026-11-23 | 官方博客 |
| B5 | [AI Image Generator From Image](https://openart.ai/blog/ai-image-generator-from-image/) | 2026-08-21 | 官方图生图指导 |
| B6 | [GPT Image 2.6 on OpenArt](https://openart.ai/ai-model/gpt-image-2-6/) | 未标注，2026-12-28 核查 | 官方模型公开页面 |

## C. Google 官方对照资料

| 编号 | 来源 | 日期 | 来源性质 |
|---|---|---|---|
| C1 | [Nano Banana image generation](https://ai.google.dev/gemini-api/docs/image-generation#use-14-images) | 未标注，2026-12-28 核查 | Google 官方参考图预算 |
| C2 | [AI Studio — Use up to 14 reference images](https://aistudio.google.com/docs/image-generation#use-14-images) | 未标注，2026-12-28 核查 | 当前官方文档 |

## D. 第三方及社区资料

| 编号 | 来源 | 日期 | 来源性质 |
|---|---|---|---|
| D1 | [Curious Refuge — How Good Is GPT Image 2.5?](https://curiousrefuge.com/blog/open-ai-gpt-image-model-review) | 2026-09-11 | 三维构图＋人物＋风格，单组公开对照 |
| D2 | [Promptslove — GPT-Image-2.5 Review](https://promptslove.com/blog/gpt-image-2-5-review/) | 2026-09-09，12-01 更新 | 多用途评测，风格任务单组展示 |
| D3 | [Krene — GPT Image 2.6 性能测评](https://www.krene.com/blog/gpt-image-26-anime-art-review) | 2026-11-25 | 多模型与复杂度对照 |
| D4 | [302.AI — GPT Image 2.6 Flare vs Sunburst 实测](https://302.ai/blog/302-ai-benchmark-lab-review-on-gpt-image-2-6-flare-and-sunburst-api/) | 2026-11-06 | 双模型对照，包含参考人物泄漏 |
| D5 | [Flux Art — GPT Image 2 多图融合](https://flux-art.net/blog/zh/tutorials/gpt-image-2-duo-tu-rong-he-zen-me-yong-duo-can-kao-tu-zu-he-chu-tu-jiao-cheng.html) | 2026-07-06 | 投稿者自述，两轮各 4 张 |
| D6 | [图叮 AI — GPT Image 2 的 5 张参考图怎么用才不乱](https://tudingai.cn/blog/202604/gpt-image-2-5-reference-images-playbook/) | 2026-04-24 | 自述数百轮参考实验，未公开完整数据 |

---

# 十四、最终结论

**GPT Image 2、2.5 Flare / Sunburst、2.6 Flare / Sunburst 的多参考能力明确包含风格参考，OpenAI 官方明确推荐通过编号和职责描述使用 Style Reference，OpenArt 还正式支持 `style:<id>` 保存风格资产句柄，但 OpenAI 未公布独立风格强度参数或类似 Nano Banana Pro 的风格参考分类额度，也未承诺风格与内容完全隔离。**

证据强度：

- **风格参考的存在：A+，OpenAI 官方直接原文。**
- **多图分角色使用：A+，OpenAI 官方 Cookbook 和提示词指南。**
- **OpenArt 保存 Style 句柄：A+，实际官方接口 Schema。**
- **风格参考用于三维构图转目标视觉风格：B，第三方公开成功展示。**
- **风格污染及人物泄漏风险：B，第三方公开案例。**
- **普通图片 `label` 的内部语义处理：未找到。**
- **独立风格权重及分类预算：官方未给出。**

对你们当前的灰白模转实拍工作流，建议继续采用双参考方案，将灰白模明确设为结构与构图依据，将实拍锚图明确设为 **Photographic Style Reference Only**，并将风格图的内容排除条件写入主提示词。
