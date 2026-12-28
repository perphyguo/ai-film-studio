# 独立联网调研报告｜Nano Banana 能否同时使用资产、人物、风格三张参考图？

**调研日期：2026 年 12 月 28 日**  
**调研范围：** Google Gemini / Nano Banana、OpenArt MCP、GPT Image、Midjourney、Seedream、FLUX Kontext、Krea、Leonardo、Freepik、Higgsfield 等。

本次进行了中英文联网检索，并只读查询了你们正在使用的两个 OpenArt 模型的实际输入 Schema。没有写入项目文件，没有调用生图、视频或 3D 生成，没有消耗生成额度。

---

# 一、结论先行

## 1. 网上说的「一张资产、一张人物、一张风格」是真的

而且有相当明确的官方依据。

Google 在 **2025 年 11 月 20 日**发布的 Nano Banana Pro 官方提示词指南中，直接给出了这样的三图分工示例：

> “Use Image A for the character's pose, Image B for the art style, and Image C for the background environment.”

即：

- 图 A 提供人物姿势。
- 图 B 提供艺术风格。
- 图 C 提供背景环境。

原文还明确要求，上传多张参考图时，应当清楚定义每张图片的职责。

**来源：[Google 官方 — 7 tips to get the most out of Nano Banana Pro](https://blog.google/products-and-platforms/products/gemini/prompting-tips-nano-banana-pro/)，2025-11-20。**

所以，你们目前使用的 `Image 1 ... Image 2 ...` 编号指代方式完全有官方依据，也可以扩展到第三张、第四张。

但这里需要区分三个不同层次。

| 能力 | 是否成立 |
|---|---|
| 一次输入三张甚至更多参考图 | ✅ 官方支持 |
| 在提示词中分别指定资产、人物、风格职责 | ✅ 官方明确推荐 |
| 每张图片都有独立、严格隔离、可数值控制的语义通道 | ⚠️ 取决于模型和平台，Banana 普通多图接口没有这种保证 |
| 第一张永远控制结构，第二张永远控制材质，第三张永远控制风格 | ❌ 未找到这种固定优先级的官方保证 |
| 加入第三张风格图必然比两张更写实 | ❌ 未找到可靠证据 |
| 加入第三张人物定妆照能够为画面提供独立的身份信息 | ✅ 有官方支持及多组公开案例 |
| 参考图越多，最终效果越好 | ❌ 有公开论文支持相反的风险趋势 |

## 2. 对你们现有管线，最重要的判断

你们当前的结构已经相当合理。

```text
Image 1 = Blender 白模
          几何、构图、机位、空间关系

Image 2 = 古寺实拍
          材质、光向、自然光表现、摄影质感
```

**纯场景镜头，我建议继续以双图为默认方案。**

如果人物进入镜头，第三张最值得放的是人物定妆照。

```text
Image 1 = Blender 白模
Image 2 = 古寺实拍
Image 3 = 张生 / 崔莺莺 / 红娘的定妆照
```

如果一定要加入第三张电影风格图，应先把第二张实拍的职责缩减到材质与物理光照，再让第三张专门负责调色、反差和颗粒。

否则，两张摄影参考都在争夺光影和影调的决定权。

## 3. 本次调研最值得注意的四个发现

- **Nano Banana Pro 官方确实把参考图分为 Object、Character、Style 三类，并分别列出数量。**
- **Nano Banana 3 是真实存在的 Google 官方模型**，2026 年 12 月发布，不能再简单地把它理解成第三方平台的营销别名。
- 你们使用的 **OpenArt MCP 已经支持保存的人物、物体、背景、风格引用句柄**，比单纯的图片数组多了一层可复用的资产管理能力。
- 已经有 **CVPR 2026 论文专门研究多参考图生成**，确认随着参考数量增加，整体生成表现存在下降趋势。但没有找到针对你们这套白模管线的严格双图与三图对照实验。

---

# 二、Nano Banana 到底有哪些版本？

## 2.1 官方模型名称与参考图数量

依据现行 [Google AI Studio / Gemini API 图像生成文档](https://aistudio.google.com/docs/image-generation) 及 [Google Cloud 图像生成限制文档](https://docs.cloud.google.com/gemini/platform/models/capabilities/gemini-image-generation-limitations)，整理如下。

| 常用称呼 | Google 官方模型 ID | 参考图数量 | 官方定位及特殊说明 |
|---|---|---:|---|
| Nano Banana、初代香蕉 | `gemini-2.5-flash-image` | 3 张 | 初代多图编辑模型 |
| Nano Banana Pro、香蕉 Pro | `gemini-3-pro-image` | 14 张 | 单独列出物体、人物、风格参考额度 |
| Nano Banana 2 | `gemini-3.1-flash-image` | 14 张 | 强调多参考图一致性 |
| Nano Banana 2 Lite | `gemini-3.1-flash-lite-image` | 14 张 | 支持输入，但官方明确表示没有针对复杂多参考图优化 |
| Nano Banana 2.1 | `gemini-nano-banana-2.1` | 14 张 | 增强多轮编辑及人物一致性 |
| Nano Banana 3 | `gemini-nano-banana-3` | 14 张 | 精细编辑、多轮一致性、透明背景、分层等 |

这里的 14 张对部分 Google API 路径属于推荐上限，对部分 Studio、平台或特定任务则是强制上限。你们使用的 OpenArt MCP Schema 本身明确限制了数组长度。

相关官方来源：

- [Gemini 2.5 Flash Image 官方规格](https://docs.cloud.google.com/gemini/platform/models/gemini/2-5-flash-image)，2026-12-25 更新。
- [Nano Banana Pro 官方提示词指南](https://blog.google/products-and-platforms/products/gemini/prompting-tips-nano-banana-pro/)，2025-11-20。
- [Nano Banana 2 官方发布](https://blog.google/innovation-and-ai/technology/ai/nano-banana-2/)，2026-02。
- [Nano Banana 2 Lite 官方规格](https://docs.cloud.google.com/gemini/platform/models/gemini/3-1-flash-lite-image)，2026-12-25 更新。
- [Nano Banana 2.1 官方模型卡](https://deepmind.google/models/model-cards/nano-banana-2-1/)，2026-10。
- [Introducing Nano Banana 3](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)，2026-12-08 发布。
- [Nano Banana 3 官方模型卡](https://deepmind.google/models/model-cards/nano-banana-3/)，2026-12-08。

以下未标注单独发布日期的动态产品文档，均以本次检索日 2026-12-28 为核对日期。

---

## 2.2 最关键的官方证据：Google 真的有三类参考图划分

Google 现行图像生成文档的 **Use up to 14 reference images** 一节，给出了以下分类。

| 参考图类别 | Nano Banana 3 / 2.1 / 2 | Nano Banana Pro |
|---|---:|---:|
| Object，物体高保真参考 | 最多 10 张 | 最多 6 张 |
| Character，人物一致性参考 | 最多 4 张 | 最多 5 张 |
| Style，风格参考 | 官方表格标记 Not applicable | 最多 3 张 |
| 总数量 | 14 张 | 14 张 |

**原始来源：[Google AI Studio — Use up to 14 reference images](https://aistudio.google.com/docs/image-generation#use-14-images)。**

这很可能就是网上「资产参考＋人物参考＋风格参考」说法的官方来源之一。

尤其是 Nano Banana Pro：

```text
6 个物体参考
5 个人物参考
3 个风格参考
────────────
14 张参考图
```

但官方另一个限制章节还将 Pro 的高保真输入描述为 5 张、总输入为 14 张。两个章节的表述并不完全统一。

因此，不能进一步推导出同时上传 6 个物体、5 个人物、3 张风格图，就能保证全部对象达到相同的高保真程度。

### Nano Banana 3 的 Style 栏为什么写 Not applicable？

这个细节很重要。

Google 2026 年 12 月 8 日的 Nano Banana 3 发布文章，又明确介绍了利用多张参考图保持品牌和视觉风格一致的能力。

[Google 官方 — Introducing Nano Banana 3](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)

与此同时，Google 的官方 API 文档仍然提供了：

- 多图组合；
- 风格迁移；
- 人物一致性；
- 保留高保真细节；
- 跨场景编辑。

所以，目前最稳妥的解读是：

**Nano Banana 3 可以理解并使用风格图片，但没有在上述参考图额度表中获得与 Pro 相同的独立 Style 类别声明。**

没有公开证据证明它完全不能使用风格图，也不能反过来宣称它拥有三个独立风格控制槽。

---

# 三、参考图角色究竟如何传给模型？

这是整个调研中最容易混淆的地方。

## 3.1 Gemini API 普通多图输入

Google 官方代码的普通多图输入，本质上是多模态内容序列。

简化示意：

```python
input = [
    {"type": "text", "text": prompt},
    {"type": "image", "data": image_1},
    {"type": "image", "data": image_2},
    {"type": "image", "data": image_3},
]
```

然后通过提示词说明图片用途。

例如：

```text
Image 1 defines the spatial layout.
Image 2 provides the character identity.
Image 3 provides the photographic style.
```

Google 官方资料：

- [Gemini API 图像生成指南](https://aistudio.google.com/docs/image-generation)
- [Google Gemini 官方 Cookbook — Get Started Nano Banana](https://github.com/google-gemini/cookbook/blob/main/quickstarts/Get_Started_Nano_Banana.ipynb)
- [Google Developers — How to prompt Gemini 2.5 Flash Image](https://developers.googleblog.com/how-to-prompt-gemini-2-5-flash-image-generation-for-the-best-results/)，2025-08-28。

在这些普通融合接口中，未找到以下这类公开、通用的参数：

```json
{
  "role": "character",
  "weight": 0.9,
  "preserveIdentity": true
}
```

也没有找到这类固定字段：

```json
{
  "geometryReference": "...",
  "materialReference": "...",
  "styleReference": "..."
}
```

也就是说，官方承认了不同参考图的用途和能力边界，但普通 API 中大部分角色分工依然通过提示词表达。

---

## 3.2 重要例外：Nano Banana 3 已支持明确的底图与遮罩角色

这个能力值得你们单独关注。

现在的 Nano Banana 3 支持二值遮罩编辑，Google 官方 SDK 中出现了真正的参考类型字段：

```text
BASE_IMAGE
MASK
REFERENCE_TYPE_UNSPECIFIED
```

Google Cloud 文档还明确说明，当同时提供遮罩、底图和其他参考图时，必须明确指定哪张是编辑底图。

这意味着可以构造：

```text
BASE_IMAGE = 已确认的古寺空镜
MASK       = 人物允许出现的区域
Reference  = 张生定妆照
```

这是比纯文字要求“不要改变建筑结构”更明确的编辑机制。

但要注意：

- `BASE_IMAGE` 需要配合 `MASK` 使用。
- 遮罩边缘存在软过渡。
- 官方仍不保证所有未编辑像素绝对相同。
- 遮罩外需要新增的投影可能不会自动更新。
- 你们当前查询到的 OpenArt `image2image` 表单没有直接暴露这两个字段。

来源：

- [Google Cloud — Edit images with binary masks](https://docs.cloud.google.com/gemini/platform/models/capabilities/mask-edit-images)
- [Google GenAI SDK — ImageReferenceType 枚举](https://googleapis.github.io/js-genai/release_docs/enums/types.ImageReferenceType.html)

**对电影静帧生产而言，这个能力可能比再加入一张风格图更有实际价值。**

---

# 四、你们正在用的 OpenArt MCP，实际支持什么？

## 4.1 本次直接读取了两个实际模型的输入 Schema

使用的是只读 `openart_model_form_get`，没有提交生成任务。

| 参数 | `nano-banana-3` | `gpt-image-2-6-sunburst` |
|---|---|---|
| 模式 | `image2image` | `image2image` |
| visualReferences 最少 | 1 | 1 |
| visualReferences 最多 | **14** | **16** |
| 普通图片 label | 必填字符串 | 必填字符串 |
| 保存的 Character | 支持 | 支持 |
| 保存的 Object | 支持 | 支持 |
| 保存的 Background | 支持 | 支持 |
| 保存的 Style | 支持 | 支持 |
| autoEnhancePrompt | 默认 false | 默认 false |
| 每张图独立 weight | 未提供 | 未提供 |
| 每张图独立 styleStrength | 未提供 | 未提供 |
| 原生 BASE_IMAGE / MASK 字段 | 当前表单未提供 | 当前表单未提供 |
| 默认画幅 | 1:1 | 4:3 |

所以你们之前认为的 14 张上限，对 Nano Banana 3 是准确的。GPT Image 2.6 Sunburst 当前则为 16 张。

这一点也得到 OpenArt 公开文档印证：

- [OpenArt — Nano Banana 3 Prompt Guide](https://openart.ai/blog/nano-banana-3-prompt-guide/)，Sameer Sohail，2026-12-14。
- [OpenArt — GPT Image 2.6 Overview](https://openart.ai/blog/gpt-image-2-6-overview/)，Sameer Sohail，2026-12-12。

## 4.2 普通图片 label 是否有语义？

普通图片目前类似：

```json
{
  "type": "image",
  "id": "upload:xxxx",
  "label": "Image 1"
}
```

Schema 确认 `label` 是必填字符串，但没有说明：

- 它是否会原样传给底层模型；
- 是否会自动插入提示词；
- 是否具有语义分类能力；
- 是否能够决定参考权重。

所以这种写法：

```json
{"label": "Geometry Reference"}
```

可以用于人工管理和提高脚本可读性。

**未找到公开可靠来源证明，把 label 改成 Geometry Reference 就会自动触发模型的结构控制。**

真正的角色声明应继续明确写在 `prompt` 里面。

## 4.3 OpenArt 官方明确推荐按上传顺序编号

OpenArt 在 Nano Banana 3 官方提示词文章中明确建议：

> “Label references by the order you upload them”

接着给出了产品正面、背面分别作为 Image 1 和 Image 2 的例子。

[OpenArt 官方教程，2026-12-14](https://openart.ai/blog/nano-banana-3-prompt-guide/)

更直接的是它对 Nano Banana 2.1 的教程：

> “image 1 is the woman, image 2 is the jacket, image 3 is the room.”

这已经是非常明确的三图分工。

[OpenArt — Nano Banana 2.1 Prompt Guide，2026-10-14](https://openart.ai/blog/nano-banana-2-1-prompt-guide/)

因此，你们现有脚本不需要因为网上出现了“三图分工”说法，就彻底改变参考图组织方式。

## 4.4 OpenArt 已经有更实用的 Saved References

这是本次查询实际 Schema 时发现的一个重要细节。

OpenArt 已支持四种保存资产的句柄：

```text
character:<id>
object:<id>
background:<id>
style:<id>
```

而且当前 MCP 有一个比较特殊的序列化约定。

四种资产在 `visualReferences` 中统一使用：

```json
{
  "type": "character",
  "id": "style:xxxx"
}
```

也就是说，外层 `type` 仍然是 `"character"`，实际资产类别由 `id` 前缀决定。

下面是根据本次读取的 Schema 编写的示意结构，ID 均为占位符。

```json
{
  "visualReferences": [
    {
      "type": "image",
      "id": "upload:BLOCKOUT",
      "label": "Image 1"
    },
    {
      "type": "image",
      "id": "upload:TEMPLE_PHOTO",
      "label": "Image 2"
    },
    {
      "type": "character",
      "id": "character:ZHANGSHENG"
    }
  ],
  "autoEnhancePrompt": false
}
```

提示词里可以通过保存后的完整名称引用：

```text
@张生
```

也可以使用对应的完整句柄引用。

Schema 表示服务端会补全保存资产的图片、名称和当前版本，并将其计为一个引用项。

但仍有两个未知点：

1. 保存资产内部包含多张图片时，OpenArt 最终如何组织给底层模型，未找到公开详细说明。
2. 保存资产是否经过某种训练、特征提取或特殊加权，不能从表单本身推断。

**建议将保存句柄视为资产管理与稳定引用机制，不要直接等同于训练好的 LoRA 或严格身份锁。**

## 4.5 autoEnhancePrompt 应该开吗？

建议你们默认保持：

```json
"autoEnhancePrompt": false
```

理由有两层。

第一，本次两个模型的实际 Schema 默认都是 `false`。

第二，OpenArt 2026-12-14 的 Nano Banana 3 指南明确建议，自己编写详细提示词时关闭 Auto Polish，以便保留原始表达。

[OpenArt 官方教程](https://openart.ai/blog/nano-banana-3-prompt-guide/)

不过，没有找到公开 A/B 测试证明 `autoEnhancePrompt` 一定会删掉图号、打乱职责或造成多少百分比的质量损失，也未找到 Auto Polish 与该 MCP 字段完全一一对应的技术说明。

关闭它是为了减少不可控变量，尤其适合你们这种结构化电影提示词。

---

# 五、各家模型和平台横向比较

可以把市场上的参考图机制分成三类：

1. 多图片输入，通过语言分配任务。
2. 平台提供可命名、可复用的参考资产。
3. 提供专门的参考类别、权重、遮罩或控制通道。

它们之间可能同时存在。

| 模型 / 平台 | 多参考图 | 专门角色机制 | 独立强度 | 实际判断 |
|---|---|---|---|---|
| Nano Banana 初代 | 3 | 提示词分工 | 无公开参数 | 普通多图融合 |
| Nano Banana Pro | 14 | 官方列出物体、人物、风格额度 | 无公开逐图权重 | 有明确角色能力描述 |
| Nano Banana 3 | 14 | 提示词分工，另有底图与遮罩 | 无普通逐图权重 | 多图融合＋局部编辑 |
| GPT Image 2.6 | 16 | 官方明确推荐编号和用途 | 无普通逐图权重 | 多图编辑 |
| Midjourney V6 | 多张 | Character / Style / Image Prompt | 有 | 明确分通道 |
| Midjourney V7 | 1 张 Omni＋其他参考 | Omni / Style / Inspiration | 有 | 人物或物体共用 Omni |
| Midjourney V8.X / V9 | 4 张 Edit＋其他参考 | Edit / Style / Inspiration | 部分 | 新版多参考编辑 |
| Seedream 4.0 / 4.5 | 14 | 提示词分工 | 未见通用逐图权重 | 官方明确展示三图写法 |
| Seedream 5.5 | 10 | 多图输入 | 未见通用逐图权重 | 版本限制不同 |
| FLUX.1 Kontext Max | 4，实验性多图 | 编号输入 | 未见逐图角色权重 | 支持实验性多参考 |
| FLUX.2 | API 8，网页 10 | 提示词编号 | 依具体功能 | 有真正三图分工案例 |
| Leonardo | 依模式，4 或 6 | Character / Content / Style 等 | 支持 | 专门参考机制较丰富 |
| Krea 2 | 多张 | 风格参考、Moodboard | 支持风格强度 | 多风格调配能力明确 |
| Freepik / Magnific | 依模型 | 人物、物体、风格等资产 | 依模型 | 平台级资产体系 |
| Higgsfield Soul 2.0 | 有条件组合 | Soul ID、Moodboard、HEX | 部分 | 存在互斥条件 |
| Runway Gen-4 Image | 3 | 命名 Reference、@ 引用 | 非普通逐图权重 | 非常适合三图工作流 |
| OpenArt | 依模型 | 保存人物、物体、背景、风格 | 当前两个表单无 | 对连续剧资产管理有价值 |

下面重点说明几个容易误解的产品。

---

## 5.1 Midjourney：真正有独立参考类别的代表

### V6

传统写法：

```text
<场景图片URL>
a scholar walking through an ancient temple courtyard
--cref <人物图片URL>
--cw 80
--sref <风格图片URL>
--sw 120
--v 6
```

相关参数：

| 参数 | 含义 |
|---|---|
| `--cref` | 人物参考 |
| `--cw` | 人物参考覆盖范围，低值更集中于脸部 |
| `--sref` | 风格参考 |
| `--sw` | 风格强度，0–1000，默认 100 |
| `--iw` | 普通图片提示的影响程度 |

来源：

- [Midjourney — Legacy Features](https://docs.midjourney.com/hc/en-us/articles/33329788681101-Legacy-Features)
- [Midjourney — Style Reference](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference)
- [Midjourney — Inspiration Images](https://docs.midjourney.com/hc/en-us/articles/32040250122381-Inspiration-Images)

### V7

V7 主要使用：

```text
--oref <图片URL>
--ow 100
--sref <图片URL>
--sw 100
```

其中 Omni Reference 可以用于人物、物体等主体，但一次只能使用一张 Omni Reference。

`--ow` 为 1–1000，默认 100。

官方还明确提醒，Omni Reference、Stylize 和其他视觉参数会竞争影响力。

[Midjourney 官方 — Omni Reference](https://docs.midjourney.com/hc/en-us/articles/36285124473997-Omni-Reference)

### V8.X / V9

目前官方已经进一步引入 Edit Model：

- 一次最多 4 张 Edit 图片。
- 可以结合 Style References。
- 可以结合 Inspiration Images。
- 第一张 Edit 图片会影响默认画面比例。

[Midjourney 官方 — Edit Model](https://docs.midjourney.com/hc/en-us/articles/48495453462797-Edit-Model)

所以，如果看到博主把 `--cref`、`--oref`、`--edit` 当成同一版本都能使用的参数，需要先确认版本。

---

## 5.2 OpenAI GPT Image：编号＋职责是官方推荐

OpenAI 当前 GPT Image 官方指南明确写道：

> “Assign roles to references. Identify each input by number and purpose”

并列举了主体、风格、服装和背景等职责。

来源：[OpenAI 官方 — Image prompting](https://developers.openai.com/api/docs/guides/image-prompting)

普通图片编辑接口最多可接收 16 张图片。

[OpenAI 官方 — Create image edit](https://developers.openai.com/api/reference/resources/images/methods/edit)

所以，你们使用的 GPT Image 2.6 Sunburst 完全可以使用类似写法：

```text
Image 1 is the base environment.
Image 2 is the material and daylight reference.
Image 3 is the only identity reference for the actor.
```

需要特别注意：

- 官方支持遮罩和标注等专门编辑机制。
- 某些编辑机制明确以第一张图为编辑对象。
- 普通多图生成没有公开的每张图片独立权重参数。
- 不能将旧版 GPT Image 的首图高保真规则无条件套用到 2.6。

---

## 5.3 Seedream：官方直接给出三图角色分工范例

BytePlus ModelArk 官方提示词指南中，专门讨论了 Multi-image input。

示例原文：

> “replace the character in Image 2 with the character from Image 1, and generate the result in the style of Image 3.”

即：

```text
图1 = 人物身份
图2 = 原始场景及编辑对象
图3 = 风格
```

这是与本次问题非常接近的官方案例。

来源：

- [BytePlus — Seedream 4.0–4.5 Prompt Guide](https://ai.byteplus.com/ark/region%3Aap-southeast-1/docs/seedream-4-0-5-0-prompt-guide)，2026-12-27 更新。
- [BytePlus — Image Generation API](https://ai.byteplus.com/ark/region%3Aap-southeast-1/docs/image-generation-api)
- [字节跳动 Seedream 4.5 中文官网](https://seed.bytedance.com/zh/seedream4_5)

当前 API 参考图上限还存在版本差异：

- Seedream 4.0、4.5、5.0 Lite：14 张。
- Seedream 5.0 Pro、5.0 Flash、5.5：10 张。

这说明新版本并不必然拥有更高的参考图数量上限。

---

## 5.4 FLUX Kontext 与 FLUX.2

早期不少教程将 FLUX Kontext 描述为单图编辑模型。

但目前 Black Forest Labs 的 FLUX.1 Kontext Max 官方 API 已经列出：

```text
input_image
input_image_2
input_image_3
input_image_4
```

第二至第四张标记为 Experimental Multiref。

[Black Forest Labs — FLUX.1 Kontext Max API](https://docs.bfl.ai/api-reference/models/edit-or-create-an-image-with-flux1-kontext-%5Bmax%5D)

FLUX.2 的多图能力更加明确。

官方说明：

- API 最多 8 张。
- Playground 最多 10 张。
- 建议在提示词中直接引用 Image 1、Image 2 等。

[FLUX.2 Image Editing](https://docs.bfl.ai/flux_2/flux2_image_editing)

而且官方真的展示了三图分工的输入与结果，后面案例部分会单独说明。

---

## 5.5 Leonardo：比较接近真正的多通道控制

Leonardo 传统 Image Guidance 提供：

- Style Reference
- Content Reference
- Character Reference
- Depth
- Edge
- Pose
- Normals
- Lineart

部分模型允许同时使用四种参考控制，并支持独立调整影响程度。

其较新的 Omni 编辑流程则允许上传最多六张图片，再通过自然语言说明如何组合。

官方甚至给出了这样一个例子：

> “Have this character hold this product, in the colour scheme of this image”

即人物、产品、颜色风格。

来源：[Leonardo 官方 — Image Guidance](https://intercom.help/leonardo-ai/en/articles/8497988-image-guidance)

这也是本次发现的与原始问题最吻合的官方描述之一。

不过，各参考控制器存在底模兼容性限制，不能默认任意四个控制器都能组合。

---

## 5.6 Krea、Freepik、Higgsfield、Runway

### Krea 2

Krea 官方展示了多个风格参考图不同强度的混合。

其中一个三图案例使用：

- 线描参考 80%；
- 绘画参考 60%；
- 骑士参考 44%。

[Krea 官方 — Krea 2 Prompting Guide](https://www.krea.ai/blog/krea-2-deep-dive-walkthrough)，2026-05-21，2026-08-27 更新。

这里是三个风格影响来源，不能直接认定为资产、人物、风格三个严格隔离的通道。

### Freepik / Magnific

平台提供自定义 Character、Object、Style、Composition 等功能，部分人物资产采用 LoRA 训练。

[官方 — How to use the Magnific AI Image Generator](https://www.magnific.com/ai/docs/your-first-ai-image)

根据公开文档检索摘要可以确认资产类型存在，但没有充分证据证明所有底层模型都允许同时使用这些独立控制。

### Higgsfield Soul 2.0

官方支持：

```text
Prompt
+ Soul ID
+ Moodboard / Preset
+ Soul HEX
```

但当选择普通 Reference Image 时，Prompt 输入框会不可用，仍然可以结合 Soul ID 和 HEX 配色。

这是一个典型的功能互斥案例。

[Higgsfield 官方 — How to Use Soul](https://higgsfield.ai/creator-hub/help-center/ai-models/how-do-i-use-soul-to-generate-images)

### Runway Gen-4 Image References

Runway 是三图参考工作流最明确的产品之一。

- 最多三个活动参考。
- 可以保存并命名参考图。
- 可以使用 `@` 引用。
- 支持人物、物品、环境、风格等多种用途。
- 推荐使用自然光、中性表情的人物底图。

[Runway 官方 — Creating with Gen-4 Image References](https://help.runwayml.com/hc/en-us/articles/40042718905875-Creating-with-Gen-4-Image-References)

### Gemini App

2026 年 12 月 8 日，Google 还发布了 Gemini App 自定义风格功能。

可以上传参考图片或者保存配色、字体，并通过：

```text
@stylename
@mybrand
```

在以后生成时调用。

[Google 官方 — Nano Banana 3 brings new image tools to Gemini](https://blog.google/innovation-and-ai/products/gemini-app/nano-banana-3-gemini-app/)

这属于 Gemini App 的产品功能，不能直接推断 Gemini API 或 OpenArt MCP 也识别同一种句柄。

---

# 六、公开案例：有没有人真的使用三张不同职责的图片？

以下按照证据强度分类：

- **A级**：官方文档、官方示例、论文。
- **B级**：公开输入、提示词、输出或具体观察的实测。
- **C级**：提供配方的博客、社区经验、未受控制的案例。

## 6.1 A级：真正符合三种职责的官方案例

### 案例 A1：Google 官方的姿势＋风格＋背景

**模型：Nano Banana Pro**

- 图 A：人物姿势。
- 图 B：艺术风格。
- 图 C：背景环境。

来源：[Google 官方，2025-11-20](https://blog.google/products-and-platforms/products/gemini/prompting-tips-nano-banana-pro/)

这证明官方明确鼓励三图语义分工。

但它是官方提示词示范，不能据此推导通过率。

---

### 案例 A2：FLUX.2 官方的主体＋风格＋物体

这是本次找到的最清晰的三图输入和输出展示之一。

| 参考图 | 内容 | 职责 |
|---|---|---|
| Image 1 | 戴墨镜的兔子 | 主体身份 |
| Image 2 | 抽象绘画 | 艺术风格 |
| Image 3 | 葡萄与酒杯 | 物体资产 |

最终结果是一幅带有酒杯的兔子绘画。

官方页面明确展示了三张参考图及融合结果。

[Black Forest Labs — Multi-Image Referencing and Compositing](https://docs.bfl.ai/guides/usecases_editing_multi_image_compositing)

在这个页面中还能看到：

- 浴缸＋咖啡＋人物；
- 街景＋情侣；
- 不同服装组合；
- 人物＋水晶球＋树木。

这是非常值得参考的官方案例库。

---

### 案例 A3：Seedream 的人物＋底图＋风格

```text
Image 1 = 新人物
Image 2 = 需要替换人物的场景
Image 3 = 风格
```

[BytePlus 官方提示词指南，2026-12-27](https://ai.byteplus.com/ark/region%3Aap-southeast-1/docs/seedream-4-0-5-0-prompt-guide)

与古装电影场景中的演员替换任务高度接近。

---

### 案例 A4：Leonardo 的人物＋产品＋配色

```text
人物参考 → 谁在画面里
产品参考 → 拿着什么
风格参考 → 画面采用什么配色
```

[Leonardo 官方 Image Guidance](https://intercom.help/leonardo-ai/en/articles/8497988-image-guidance)

是明确的三职责产品示例，但官方没有提供可据此计算成功率的批量实验。

---

## 6.2 B级：中文互联网实测

### 案例 B1：302.AI，人物＋服装＋环境

**平台：掘金**  
**作者：302AI**  
**日期：2025-09-11**  
**模型：Nano Banana 初代、Seedream 4.0**

[AI生图新王登基？Seedream 4.0 对决 Nano Banana 六轮实测全揭晓](https://juejin.cn/post/7548649287799734282)

案例 5 就是三图融合。

原文：

> 图1是人物，图2是穿搭的服装配饰，图3是环境背景。

作者提供了输入图、英文提示词、各模型结果和主观评价。

观察结果包括：

- 两者均能完成三图融合。
- 滑雪镜遮挡眼睛和发型，影响身份判断。
- Nano Banana 出现服装局部残留问题。
- 作者认为 Seedream 在这个案例中表现更好。

这属于真正的三图分工，但第三张是环境，未单独提供风格。

**对你们的启示：** 人物佩戴头饰、披风、遮脸配饰时，不能仅靠整体轮廓判断身份一致性。

---

### 案例 B2：302.AI，底图＋飞艇资产＋人物

**平台：知乎**  
**作者：302.AI**  
**日期：约 2026 年 7 月**  
**模型：Nano Banana 2 Lite**

[302.AI 基准实验室｜Nano Banana 2 Lite 实测](https://zhuanlan.zhihu.com/p/2057525534616203541)

公开检索内容中的案例 7：

> 将图1中女性角色替换为图3的角色；在图1左侧天空部分加入图2的飞艇。

职责为：

```text
图1 = 目标构图与场景
图2 = 飞艇资产
图3 = 新角色
```

作者认为 Gemini 能够较好统一三个来源的视觉风格。

本次通过可检索正文核对到案例和评价，知乎原页面直接读取受限，证据强度略低于全文可访问的掘金案例。

---

### 案例 B3：建筑师测试复杂场景多图输入

**平台：AI4ELAB**  
**作者：Connor 秦明及参与建筑师**  
**日期：2026-02-28**

[深度实测 Nano Banana 2：一半的钱，做 Pro 90% 的事，建筑师的八条真实思考](https://ai4elab.com/6687.html)

其中一个测试使用：

```text
场地红线图
+
建筑参考图
→
完整鸟瞰效果
```

文章报告：

- Pro 一次基本完成。
- Nano Banana 2 的四张结果均出现不同程度的位置、布局方向或比例偏差。

这对你们很有参考价值。

因为它意味着，即使模型可以识别参考图中的建筑，也不一定能够严格遵守空间定位和投影关系。

---

### 案例 B4：CSDN 的 GPT Image 2.6 三图换装配方

**平台：CSDN**  
**作者账号：JonaHu**  
**日期：2026-12-05**

[GPT Image 2.6 多参考图改穿搭：输入分工与参考污染排查](https://blog.csdn.net/JonaHu/article/details/171884326)

文章将输入分成：

- 图1固定人物及姿态；
- 图2只借用夹克特征；
- 图3只借用环境和柔光。

尤其值得借鉴的是限制语句：

> 不借用图2的模特、脸、身体、姿态、内搭或背景。

文章提供了提示词和接口示例，也建议分阶段验证。

但没有足够完整的批量实验数据，因此归类为实操教程，不作为定量能力证明。

---

## 6.3 B级：英文真实案例

### 案例 B5：Nexfield，Nano Banana 3 的三图人物场景合成

**作者：Nikita Pyrkh**  
**日期：2026-12-09**  
**平台：Gemini App**

[Nano Banana 3 in Gemini: Hands-On Test and 7 Prompts](https://nexfield.academy/en/knowledge/nano-banana-3/)

这是本次最值得你们直接打开看的案例之一。

作者实际输入：

| 图片 | 内容 |
|---|---|
| Image 1 | Pinterest 场景照片，提供构图、机位、姿势、房间 |
| Image 2 | 自己的人物设定表 |
| Image 3 | 自己宠物猫的照片 |

提示词片段：

> “Match the composition, camera angle, pose, wardrobe, room and lighting of Image 1.”

作者要求替换照片中的人物和猫，同时保留场景安排。

页面展示了：

- 三张原始参考图；
- 第一次生成结果；
- 应用 Direct Flash 风格后的结果；
- 后续服装和物体替换。

作者认为人物和宠物辨识度较好，但也承认前面生成角色设定表时，全身视图的面部存在轻微漂移。

这个案例与古装电影的场景复用需求高度相关。

不过，风格是通过额外预设加入的，三张输入中的职责是场景、人物、宠物。

---

### 案例 B6：getimg.ai，六个 Banana 模型使用同一组三图

**作者：Agnieszka Zablotna / getimg.ai**  
**页面标注日期：2026-12-04**

[Nano Banana 3 vs 2.1 vs Pro vs 2: All 6 Models Tested](https://getimg.ai/blog/nano-banana-3-2-1-vs-2-vs-pro-comparison)

文章的 Test 4 使用：

```text
Reference 1 = 人物肖像
Reference 2 = 橘色缎面大衣
Reference 3 = 薄荷色皮包
```

测试参数：

- 16:9；
- 1K；
- 关闭提示词增强；
- 相同提示词；
- 每个模型一次生成；
- 不进行重新抽卡。

结果按照作者评价：

| 模型 | 观察 |
|---|---|
| Nano Banana 3 | 人物、大衣、包的形状较好，但生成了不需要的泳池深度文字 |
| Nano Banana 2.1 | 较好完成要求，没有额外文字 |
| Nano Banana 2 | 人物相似度好，但站位和包的姿态有偏差 |
| 初代 Nano Banana | 空间位置基本正确，闪光灯效果不足 |
| Nano Banana 2 Lite | 保留人物和服装，但物体摆放偏离要求 |

同一平台另有 [Nano Banana 3 Review，2026-12-10](https://getimg.ai/blog/nano-banana-3-review)，展示了四图实验。

需要披露一个日期疑点：六模型比较页标注的日期早于 Google 12 月 8 日公开发布 Nano Banana 3，可能存在文章更新后保留原发布日期的情况，未找到完整修订记录。

因此将其作为平台公开案例，不把发布日期或一次生成结果作为独立的性能证明。

---

### 案例 B7：Reddit 用户直接在 OpenArt 遇到人物贴图感

**社区：r/GeminiAI**  
**作者：u/slept_in_again**  
**日期：2026-05-18**  
**模型：Nano Banana Pro / OpenArt**

[How make character fit with world? NBPro](https://www.reddit.com/r/GeminiAI/comments/1th0cgn/how_make_character_fit_with_world_nbpro/)

用户原话：

> “the character just looks pasted onto the background.”

他的具体任务就是使用人物参考加背景参考，生成类似电影静帧的画面。

评论用户建议：

- 增加由同一类型电影画面组成的风格参考板；
- 明确让风格图只提供气氛和灯光；
- 在提示词中描述最终镜头的灯光和摄影方式。

这与你们未来人物进入古寺时的潜在问题非常接近。

但评论没有提供受控的前后对照数据，不能证明增加风格图一定解决贴图感。

---

### 案例 B8：短剧群戏出现身份复制

**社区：r/aifilmmaking**  
**作者：u/OverTimeTrilogy**  
**日期：约 2026 年 12 月上旬**  
**模型：Nano Banana 2.1**

[Duplicate faces in crowd shots](https://www.reddit.com/r/aifilmmaking/comments/1ye25kc/duplicate_faces_in_crowd_shots_nano_banana_keeps/)

作者正在制作一部短剧，约六个固定角色，每个角色都准备了正面、四分之三和侧面参考。

当生成多人厨房场景时：

- 主演基本正确；
- 背景群众复用了主演的脸；
- 同一角色在画面里重复出现；
- 分步编辑又导致已经放好的演员发生变化。

作者后来通过限制单轮人物参考及明确人物数量减少重复，之后开始考虑在固定空镜上分层合成人物。

这个公开案例对《西厢记》的多人戏非常值得警惕。

---

### 案例 B9：Midjourney 的角色＋风格连续绘本

**社区：r/midjourney**  
**作者：u/Bubbly_Table_1294**  
**日期：2025-05-13**

[v7 consistency with an SREF and an OREF is insane - Storybook Use Case](https://www.reddit.com/r/midjourney/comments/1klmu9l)

用户公开的系列参数包含：

```text
--sref 3069696566
--sv 4
--sw 1000
--ow 100
--stylize 250
```

展示了角色与狼在不同情境下的连续画面。

这是确实使用人物主体控制与风格参数的社区案例。

但它使用的是风格代码，属于人物＋风格的连续生成，并没有证明第三张资产图的独立控制效果。

---

## 6.4 C级：最接近你们提问原话的民间教程

### E2X：人物、瓶子、调色参考

**作者：E2X Team**  
**日期：2026-08-22，2026-12 更新**

[Consistent Image Generation With the Nano Banana API](https://e2x.ai/blog/nano-banana-consistent-image-generation)

这篇文章可能是最接近你们网上看到的说法的资料之一。

原文直接写道：

> “Image 1 is the person, image 2 is the bottle, image 3 is colour grading only”

即：

```text
图1 = 人物
图2 = 产品资产
图3 = 调色
```

它随后还给出了四图版本：

```text
图片1、2 = 同一个人的不同参考
图片3    = 产品
图片4    = 影调与灯光情绪
```

并明确提醒，风格参考中的物体和构图可能渗入最终画面。

这个教程的文字配方非常值得借鉴。

但它是一家 API 服务商的技术营销文章，未提供严格的对照实验，而且其部分参考额度表述主要适用于 Pro，不能直接推广至所有 Banana 型号。

---

### DreamTo 中文教程：产品＋布局草图＋风格

**日期：约 2026 年 12 月**

[Nano Banana 提示词指南：生图、改图与图中文字](https://www.dreamto.ai/zh-CN/blog/prompts/nano-banana-prompt-guide)

公开检索正文给出了非常接近白模方案的配方：

```text
Image 1 = 产品，保留外观和比例
Image 2 = 粗略布局草图，提供位置与留白
Image 3 = 风格，提供配色和柔光
```

教程特别强调第三张不要带入主体。

这是产品＋结构＋风格三职责示例，但没有找到足够完整的生成成功率数据。

---

## 6.5 哪些案例不能混算成三角色分工？

| 情况 | 属于多图输入 | 属于三角色分工 |
|---|---|---|
| 同一个人的正脸、侧脸、背面 | 是 | 否 |
| 同一件产品的正面、侧面、背面 | 是 | 否 |
| 三张同风格电影剧照 | 是 | 否 |
| 三张不同角度的古寺实拍 | 是 | 通常否 |
| 人物＋衣服＋建筑背景 | 是 | 是，但没有独立风格 |
| 白模＋实拍＋人物定妆照 | 是 | 是 |
| 人物＋产品＋独立调色图 | 是 | 是 |
| 白模＋线稿＋深度图 | 是 | 属于结构辅助分工 |

例如 Reddit 这篇：

[Prompt: How to create a reference grid from a single image，2026-02-11](https://www.reddit.com/r/nanobanana2pro/comments/1r1vvbk)

作者使用 Nano Banana Pro 从一张照片生成多角度人物参考板，再将参考板用于巴黎铁塔自拍场景。

这是一个有价值的人物一致性案例，但帖子中展示的 Image 1、Image 2、Image 3 是多个工作阶段，不能误读为同时上传三张不同职责的参考图。

---

## 6.6 中文及英文平台检索覆盖与缺口

本次检索了公众号、知乎、B站、小红书、CSDN、掘金、Reddit、YouTube、Medium、X/Twitter 等。

另外找到：

- [B站：Nano Banana 2.1 vs GPT Image 2.5，12轮游戏美术实测](https://www.bilibili.com/video/BV1nAn56FEcF)，约 2026-10，搜索摘要显示包含多图道具组合和风格迁移。
- [YouTube：The ULTIMATE Nano Banana Tutorial](https://www.youtube.com/watch?v=pwlxCFtaBSg)，约 2025-09，介绍连续场景、多图合成和摄影风格。
- [YouTube：Consistent Character Sheets in Nano Banana](https://www.youtube.com/watch?v=f4HcdR3cd4M)，约 2026-01，介绍角色设定表复用。

以上视频仅核对到公开描述或可检索摘要，没有将其作为已验证完整实验的依据。

**未找到公开可靠来源的部分：**

- 小红书、公众号、X 上，同时提供三张原始输入、全部提示词、生成结果、明确模型版本和重复实验的「人物＋资产＋纯风格」完整案例。
- 专门针对 Nano Banana 3 的大样本三职责成功率统计。
- 与你们完全相同的“中国古寺 Blender 白模＋真实古寺实拍＋电影调色剧照”的公开控制实验。

有明确的方法论和相近实验，但不存在足够证据证明这一特定组合有稳定的收益。

---

# 七、最重要的量化证据：参考图越多，真的会变差吗？

## 7.1 CVPR 2026：MultiBanana

**论文：MultiBanana: A Challenging Benchmark for Multi-Reference Text-to-Image Generation**

作者：Yuta Oshima 等。

- [arXiv 论文页面](https://arxiv.org/abs/2511.22989)，2025-11。
- [CVPR 2026 正式论文 PDF](https://openaccess.thecvf.com/content/CVPR2026/papers/Oshima_MultiBanana_A_Challenging_Benchmark_for_Multi-Reference_Text-to-Image_Generation_CVPR_2026_paper.pdf)
- [CVPR 2026 补充实验 PDF](https://openaccess.thecvf.com/content/CVPR2026/supplemental/Oshima_MultiBanana_A_Challenging_CVPR_2026_supplemental.pdf)

这是本次调研中最有价值的独立技术研究之一。

它专门研究多参考图片的生成问题，覆盖：

- 参考图数量；
- 不同主体组合；
- 背景替换；
- 局部及整体编辑；
- 参考图之间的尺度差异；
- 视角差异；
- 视觉风格和领域差异；
- 内容保真与最终画面协调程度。

数据集包含 3,769 组参考图片与指令，其中：

- 单参考 264 组；
- 双参考 907 组；
- 多参考 2,598 组。

### 论文量化结果

下表提取自补充材料 Table 14，评分为 10 分制，采用 GPT 和 Gemini 评估结果的平均值。

| 参考图数量 | Nano Banana 多物体组合 | Nano Banana 多主体＋背景 | GPT-Image-1 多物体组合 |
|---:|---:|---:|---:|
| 3 | 5.27 | 4.85 | 5.78 |
| 4 | 4.70 | 4.03 | 5.80 |
| 5 | 4.39 | 3.56 | 5.19 |
| 6 | 4.35 | 3.22 | 4.96 |
| 7 | 4.16 | 2.92 | — |
| 8 | 3.85 | 2.87 | — |

从三张增加到八张：

- Nano Banana 多物体组合评分从 5.27 降到 3.85。
- 多主体加背景的评分从 4.85 降到 2.87。

这对参考信息过多可能造成损失，提供了较强的公开研究支持。

### 但这里必须有四个限制

1. 论文测试的是当时的 Nano Banana，不能视为 2026 年 12 月的 Nano Banana 3。
2. 任务复杂度会随参考对象数量一起增长。
3. 评分并非人工电影制作通过率。
4. 三张图片与八张图片的差异，不能直接推导成两张与三张之间的差异。

因此：

**论文支持“复杂多参考存在性能下降风险”，没有证明“第三张参考图就是崩坏临界点”。**

论文还发现，参考图之间存在较大的视角、尺度和画风差异时，模型更容易为了统一画面而牺牲独立参考特征。

对白模＋真人摄影＋强风格图这种跨视觉域组合，尤其值得重视。

---

## 7.2 最接近你们项目的建筑量化案例

### Skiaform：真实 Blender 建筑模型＋多参考图

**日期：2026-11-22**  
**模型：Nano Banana 2.1、Nano Banana Pro**

[Nano Banana for Architecture: Tested on a Real 3D Model](https://skiaform.com/nano-banana-architecture/)

这篇文章非常建议你们重点阅读。

作者使用 Blender 建筑模型，通过 Gemini API 进行了 16 次付费生成。

项目名为 Casa Sombra。

### 三张参考图

```text
Image 1 = 平涂分色的建筑基础渲染
Image 2 = 相同机位的真实建筑线稿
Image 3 = 相同机位的深度图
```

随后增加第四张：

```text
Image 4 = 伪彩色材质分区图＋图例
```

### 实验结果

| 测试 | 数量 | 作者报告结果 |
|---|---:|---|
| 基础三图 | 6 次 | 6 次均完成主要颜色到目标材质的转换，但相近材质仍有混淆 |
| 增加伪彩材质图 | 6 次 | 其中 2 次出现图例颜色泄漏 |
| 增加伪彩材质图 | 同上 | 其中 1 次出现机位或取景变化 |
| 修改基础材质分色后追加测试 | 4 次 | 4 次均较好保留此前容易消失的混凝土材质 |

问题包括：

- 棕榈树变成粉色；
- 草坪变成图例中的青绿色；
- 原本属于标签的颜色进入成片；
- 水池向前景延伸；
- 墙面被错误覆盖。

这说明哪怕额外参考图明确承担的是工程上的辅助信息，模型仍有可能把它理解成应该真实出现在画面里的视觉内容。

### 对你们尤其重要的结论

如果 Blender 纯白模经常发生：

- 木构件和石构件识别不清；
- 柱子和墙面材质互换；
- 屋檐层次混淆；
- 不同建筑区域材质串色；

可以优先测试**接近最终材质色系的低饱和分色白模**。

例如：

```text
木构件 → 浅暖褐色
石材   → 中性灰
瓦面   → 深灰
粉墙   → 米白
地面   → 灰褐色
```

这项调整直接改善了第一张图的信息表达，不需要额外占用一张风格参考。

但上述实验没有比较“白模＋实拍”和“白模＋实拍＋电影剧照”，不能据此证明第三张电影风格图有效或无效。

---

## 7.3 有没有严格的 1 图、2 图、3 图盲测？

**未找到公开可靠来源**，能够同时满足以下要求：

- 同一个古装场景；
- 同一个机位；
- 同一个提示词；
- 同一个模型版本；
- 只改变参考图数量；
- 每组重复多次；
- 对几何保真、人物身份和摄影质感分别盲评。

也未找到可靠资料证明以下流传数字：

- 两张参考图比三张稳定 30%；
- 第三张参考图会稀释第一张 20%；
- 三张以内一定稳定，超过三张一定恶化；
- Banana 自动按照 50%、30%、20% 分配注意力。

这些数字不应该写进正式工作流规范。

---

# 八、多参考图的具体失败模式

## 8.1 风格图中的人物污染目标人物

**证据强度：较强。**

Leonardo 官方明确警告，Style Reference 有时会带入不想要的面部特征。

[Leonardo Image Guidance](https://intercom.help/leonardo-ai/en/articles/8497988-image-guidance)

例如你们提供：

```text
图1 = 古寺白模
图2 = 崔莺莺定妆照
图3 = 电影中另一位女性演员的近景
```

模型可能同时受到两张人脸的影响。

潜在表现：

- 五官比例变化；
- 妆容被替换；
- 年龄变化；
- 发型混合；
- 服装颜色跟随电影剧照。

### 建议

风格参考尽量使用：

- 无人物的环境镜头；
- 空镜；
- 无明显面部的材质及光影部分；
- 已经批准的本剧成片。

Higgsfield 官方甚至在创建 Moodboard 时建议尽量使用同一审美体系且不含人脸的图像。

[Higgsfield Soul 官方说明](https://higgsfield.ai/creator-hub/help-center/ai-models/how-do-i-use-soul-to-generate-images)

---

## 8.2 人物定妆照的背景、光照和姿势污染场景

**证据强度：有官方限制说明及社区案例。**

Nano Banana 3 官方模型卡承认，编辑过程中存在少量原始姿势持续保留、空间定位混乱的情况。

[Google DeepMind 模型卡，2026-12-08](https://deepmind.google/models/model-cards/nano-banana-3/)

如果人物定妆照是在摄影棚拍摄：

```text
白色背景
正面柔光
站立姿势
固定表情
```

模型有可能把这些特征一并带到古寺里。

结果就是：

- 人脸像影棚照；
- 背景像室外实拍；
- 皮肤反差不匹配；
- 人物像贴上去；
- 不肯按照新的机位转身。

解决重点：

```text
Preserve identity.
Replace pose and lighting.
Relight the character for the target environment.
```

光照需要重新适应目标环境。

---

## 8.3 资产上的 Logo、文字、现代物体进入画面

**证据强度：有官方能力描述及相近实测。**

Google、OpenArt 都将保留产品包装、商标、标签等作为模型能力进行宣传。

这意味着上传实拍寺庙照片时，如果包含：

- 景区标牌；
- 消防设备；
- 二维码；
- 导览牌；
- 现代电线；
- 游客；
- 金属护栏；

它们都有机会成为模型认为值得保留的细节。

公开案例中，getimg.ai 的 Nano Banana 3 测试甚至在要求无文字的情况下加入了泳池深度标记。

[实测文章](https://getimg.ai/blog/nano-banana-3-review)

对古装电影，最好在准备参考资产时就尽量排除这些视觉信息。

---

## 8.4 参考图之间发生平均化、混合或结构偏移

**证据强度：论文支持总体风险，具体机制未公开。**

常见表现：

```text
白模的柱子位置
+
实拍寺院的柱子位置
+
剧照里的建筑构图
↓
输出一个与三者都相似的新建筑
```

可能出现：

- 柱子间距变化；
- 屋顶形状偏向实拍；
- 门洞数量变化；
- 透视消失点偏移；
- 为了模仿电影剧照改变构图。

这种现象经常被称为 reference dilution、reference conflict 或 reference collapse。

目前没有发现 Google 公开资料明确披露它在内部采用何种权重分配机制，因此这些词更适合作为失败现象的描述。

[MultiBanana 论文](https://arxiv.org/abs/2511.22989)支持多参考任务中存在保真与整体协调之间的矛盾。

---

## 8.5 人物参考与风格参考打架，谁赢？

没有找到 Banana 或 GPT Image 的固定优先级保证。

下面这些因素可能影响结果：

- 参考图的人物是否占据画面大部分；
- 两张人脸是否明显冲突；
- 风格图中有没有强辨识度服装；
- 提示词是否明确限制用途；
- 画面是否发生大幅度视角变化；
- 目标人物在最终画面里是否足够大。

这些是工程上的合理判断，尚未找到覆盖所有模型的统一定量公式。

对于 Midjourney 或 Leonardo，可以通过专门权重控制一部分竞争关系。

对于你们当前的 OpenArt Banana / GPT 表单，只能通过参考图准备、职责说明、编辑策略和结果筛选来控制。

---

## 8.6 多轮编辑的累积损失

Google 官方曾经建议，在人物经过多轮编辑后发生漂移时，重新使用原始人物参考。

[Google Developers Blog，2025-08-28](https://developers.googleblog.com/how-to-prompt-gemini-2-5-flash-image-generation-for-the-best-results/)

另有一则较新的 Google 开发者论坛报告：

[Compounding Mosaic / Grid Artifacts on Every Edit Pass](https://discuss.ai.google.dev/t/bug-nano-banana-3-compounding-mosaic-grid-artifacts-on-every-edit-pass-100-repro-via-3x-keep-unchanged-test/213377)

作者 YIXI，2026-12-13。

该用户报告 Nano Banana 3 在对暗色、平滑背景进行连续编辑时，出现逐步增强的网格及马赛克纹理。

这是用户提交的故障报告，尚不能当成官方确认的普遍缺陷。

你们拍摄古寺暗部、夜景、薄雾、低照度长廊时，应留意这一类问题。

---

# 九、人物一致性专项调研

## 9.1 社区主要使用哪些人物参考结构？

没有找到具有代表性的用户使用比例统计，但公开教程、产品文档和社区实践反复出现以下几种方案。

| 人物参考结构 | 适合用途 | 潜在不足 |
|---|---|---|
| 单张正面或四分之三定妆照 | 半身、近景、换背景 | 背面及大侧脸信息不足 |
| 全身定妆照 | 控制服装、体型 | 面部有效像素较少 |
| 三视图 | 服装结构、背面、全身连续性 | 单个视角脸部缩小 |
| 多角度独立照片 | 大幅转身、复杂姿势 | 增加参考数量及冲突 |
| 表情参考板 | 哭、笑、惊讶等表情 | 身份可能与表情绑定 |
| 保存 Character / @ 句柄 | 长篇连续剧资产复用 | 底层控制机制依平台 |
| LoRA | 高频出现的固定人物 | 需要训练、数据和维护 |
| IP-Adapter / FaceID | 局部身份控制、开放模型工作流 | 与具体底模、节点和参数绑定 |

---

## 9.2 官方如何建议人物参考？

Google 官方的 360° 人物一致性章节建议：

- 用不同角度的编辑指令逐步生成；
- 在后续请求中重新提供已经生成的人物参考；
- 遇到复杂动作时提供姿势参考。

[Google 官方 — Character consistency: 360 view](https://aistudio.google.com/docs/image-generation#7-character-consistency-360-view)

OpenArt 官方则推荐先制作 Character Sheet，再按不同场景复用。

包括：

```text
FRONT
3/4
SIDE
BACK
```

并且建议可以将高分辨率设定表中的各个姿势裁切为单独参考图。

[OpenArt Nano Banana 3 Prompt Guide，2026-12-14](https://openart.ai/blog/nano-banana-3-prompt-guide/)

这个建议很重要。

**制作一张完整设定表，并不意味着每个镜头都必须上传完整设定表。**

对于具体镜头，可以从已经批准的人物资产中选择最匹配当前视角的一张。

---

## 9.3 Character Sheet 和 LoRA 哪种更常用？

在开放模型社区中，两种都普遍存在。

Reddit 有一个针对性的讨论：

[Character Sheet Workflow or Lora? — r/StableDiffusion](https://www.reddit.com/r/StableDiffusion/comments/1tf19vr/character_sheet_worflow_or_lora/)，2026-05-16。

社区用户报告：

- 多视角人物设定表在某些模型中仍会出现不一致。
- 单独使用一个与目标姿势接近的参考角度，有时更容易获得较好结果。
- 即使训练人脸 LoRA，不同角度也不保证稳定。

技术资料：

- [Hugging Face Diffusers — IP-Adapter](https://huggingface.co/docs/diffusers/using-diffusers/ip_adapter)
- [Hugging Face Diffusers — DreamBooth](https://huggingface.co/docs/diffusers/training/dreambooth)

IP-Adapter 可以通过附加图像条件引导扩散模型，对人物和风格进行控制。

LoRA 可以通过微调学习特定人物或风格。

但当前你们使用的 OpenArt 两个商业模型表单，未暴露原生 IP-Adapter 或自定义 LoRA 参数。

因此我不建议仅仅为了加入第三张人物参考，就切换整套生成架构。

---

## 9.4 Nano Banana 的人物一致性到底有多强？

Google DeepMind 公开了人物一致性的官方人类偏好评测。

### Nano Banana 2.1 官方模型卡

2026 年 10 月的编辑任务评测：

| 模型 | 单人人物一致性 Elo | 多人人物一致性 Elo |
|---|---:|---:|
| Nano Banana 2.1 Thinking | 1028 ± 14 | 1106 ± 14 |
| Nano Banana 2.1 无 Thinking | 1021 ± 14 | 1068 ± 14 |
| Nano Banana 2 Thinking | 981 ± 10 | 978 ± 10 |
| Nano Banana Pro | 991 ± 9 | 1011 ± 10 |

来源：[Google DeepMind — Nano Banana 2.1 Model Card PDF，第5页](https://storage.googleapis.com/deepmind-media/Model-Cards/Nano-Banana-2-1-Model-Card.pdf#page=5)

### Nano Banana 3 官方模型卡

2026 年 12 月的新一轮评测：

| 模型 | 人物一致性 | 产品一致性 | 风格化 |
|---|---:|---:|---:|
| Nano Banana 3 Thinking | **1053 ± 14** | **1053 ± 15** | 1040 ± 17.5 |
| Nano Banana 2.1 Thinking | 960 ± 20 | 979 ± 12 | **1098 ± 13** |
| GPT Image 2.5 Sunburst | 1016 ± 9 | 1003 ± 11 | 970 ± 11.5 |

来源：[Google DeepMind — Nano Banana 3 Model Card](https://deepmind.google/models/model-cards/nano-banana-3/)，2026-12-08。

这组数据有三个重要含义：

1. 在 Google 此次测试中，Nano Banana 3 的人物一致性表现较强。
2. Nano Banana 2.1 在风格化项目中得分更高。
3. 模型更新可能在不同任务上产生不同取舍。

注意，两张表的 Elo 来自不同评测池，不能直接横向比较绝对分值。它们也不是人脸识别相似度或生成通过率。

此外，第二张表使用的是 GPT Image **2.5** Sunburst，没有覆盖你们正在使用的 **2.6** Sunburst。

---

## 9.5 换场景不换脸，与换服装不换脸，哪种更适合？

官方明确支持两者。

Google 早期提示词指南就展示了让第二张图中的人物穿上第一张图中服装的例子。

[Google 官方多图换装示例](https://developers.googleblog.com/how-to-prompt-gemini-2-5-flash-image-generation-for-the-best-results/)

Nexfield 的 Nano Banana 3 实测也展示了在相同人物场景中更换衣服。

[实际换装案例](https://nexfield.academy/en/knowledge/nano-banana-3/)

从你们的制作角度，我会采用以下风险分类。

| 任务 | 建议风险等级 |
|---|---|
| 同一人物、同一服装、换背景 | 低至中 |
| 同一人物、同一服装、改变动作 | 中 |
| 同一人物、换服装、保留头脸 | 中 |
| 同一人物、换服装且大幅转头 | 中高 |
| 同一人物、换服装、换姿势、换强画风 | 高 |
| 多位主演、多人互动、复杂遮挡、群众 | 很高 |

这是根据任务复杂度与公开案例做出的制作风险判断，不是实测通过率排名。

---

# 十、针对《西厢记》现有架构的直接建议

## 10.1 现有双图方案是否应该默认升级成三图？

我的结论是：**不要全局升级。按镜头类型切换。**

你们目前两张图的职责：

| 视觉信息 | 白模 | 古寺实拍 |
|---|---|---|
| 机位 | 主控制 | 排除 |
| 焦距与透视 | 主控制 | 排除 |
| 建筑结构 | 主控制 | 排除 |
| 构图 | 主控制 | 排除 |
| 真实材质 | 辅助或无 | 主控制 |
| 自然光表现 | 按现有约定 | 主控制 |
| 颜色与影调 | 辅助或无 | 主控制 |
| 摄影质感 | 无 | 主控制 |

本身已经覆盖绝大多数静帧需求。

新增电影风格图之后：

| 视觉信息 | 古寺实拍 | 电影风格图 |
|---|---|---|
| 材质 | 有 | 有 |
| 色温 | 有 | 有 |
| 主光方向 | 有 | 有 |
| 反差 | 有 | 有 |
| 摄影构图 | 有 | 有 |
| 建筑视觉特征 | 可能有 | 可能有 |
| 胶片颗粒 | 可能有 | 有 |

参考信息大量重叠。

如果不重新划分职责，第三张图的作用可能是新增冲突，而不是补充缺失信息。

---

## 10.2 推荐按镜头建立参考图配置

| 镜头类型 | 推荐参考结构 | 数量 |
|---|---|---:|
| 普通古寺空镜 | 白模＋实拍 | 2 |
| 强调结构的建筑镜头 | 分色白模＋实拍＋同机位线稿或深度图，择一测试 | 3 |
| 特定色调空镜 | 白模＋材质实拍＋纯影调参考 | 3 |
| 张生单人中景 | 白模＋实拍＋张生定妆照 | 3 |
| 崔莺莺近景 | 确认场景＋崔莺莺面部定妆照 | 2 |
| 红娘全身动作镜头 | 白模＋实拍＋红娘全身参考 | 3 |
| 张生与崔莺莺双人戏 | 已确认场景＋张生＋崔莺莺 | 3 |
| 三位主演同框 | 已确认场景＋三位独立人物 | 4 |
| 主演与大量群众 | 已确认空镜＋分组人物生成或分层合成 | 分阶段 |
| 已完成画面统一胶片颗粒 | 后期处理 | 无需新增生成参考 |

这里有一个很关键的架构思路：

**先把白模和实拍生成的结果确认为正式场景，再把这个场景作为后续人物镜头的一张综合底图。**

这样可以释放参考图容量，也减少模型重复理解建筑结构的负担。

---

## 10.3 推荐的两阶段电影静帧管线

```text
                     ┌─ Blender 白模
                     │
阶段 A：环境生成 ────┤
                     │
                     └─ 古寺真实摄影参考
                              │
                              ▼
                  经人工确认的写实场景空镜
                              │
                   ┌──────────┴──────────┐
                   │                     │
阶段 B：人物进入   场景空镜           人物定妆照
                   │                     │
                   └──────────┬──────────┘
                              ▼
                     已完成的人物静帧
                              │
                              ▼
                 整剧统一调色、反差、颗粒
```

这条路径尤其适合：

- 同一座寺院多次出现；
- 同一个房间反复正反打；
- 同一条长廊多个演员进入；
- 对窗户、柱子和门洞位置要求严格的镜头。

### 但需要防止阶段 B 重新绘制环境

建议在阶段 B 中明确：

```text
Preserve all existing architecture and camera framing.
Only introduce the specified actor and physically necessary shadows.
```

如果背景必须严格保持已有像素，优先采用真正的局部编辑、遮罩或分层合成。

单纯依靠多图提示词达不到工程意义上的绝对锁定。

---

# 十一、第三张风格参考图应该怎么准备？

## 推荐程度排序

| 风格图来源 | 推荐程度 | 理由 |
|---|---|---|
| 本剧已经批准的同场景成片 | ★★★★★ | 美术、摄影和色彩体系天然一致 |
| 本剧无人物空镜 | ★★★★★ | 不会提供额外身份信息 |
| 相近时代、相近材质的无人物摄影 | ★★★★☆ | 视觉冲突较少 |
| 专门准备的光影和色彩参考 | ★★★★☆ | 容易明确职责 |
| 具有类似光照的电影空镜 | ★★★☆☆ | 可能影响构图 |
| 其他电影中带主演的完整画面 | ★★☆☆☆ | 人脸、服装、姿势污染风险 |
| 强烈不同建筑和灯光的电影场景 | ★☆☆☆☆ | 与白模和实拍冲突明显 |
| 多部电影混合的风格拼贴板 | ★☆☆☆☆ | 容易产生风格平均化 |

### 第三张图最好只负责这些内容

```text
Color palette
Tonal response
Highlight roll-off
Shadow density
Saturation
Subtle film grain
```

明确排除：

```text
Architecture
People
Faces
Costumes
Objects
Camera position
Perspective
Composition
Light direction
```

其中颗粒、黑位、曲线、全局饱和度等效果，如果最终必须全剧统一，优先放到后期完成。

因为它们可以在后期精确控制，而模型每张重新生成时存在随机差异。

---

# 十二、张生、崔莺莺、红娘的人物参考应该怎么建？

## 12.1 建议每个角色准备以下资产

```text
张生
├─ 正面面部定妆照
├─ 左四分之三面部
├─ 右四分之三面部
├─ 左右侧脸
├─ 全身服装定妆
├─ 背面服装及发型
├─ 完整人物设定表
├─ 常用表情参考
└─ 不同剧情阶段的服装版本
```

崔莺莺和红娘同样处理。

建议所有角色的基础身份参考保持：

- 自然、中性的照明；
- 相对单纯背景；
- 清晰面部；
- 稳定年龄与骨相；
- 轻微自然表情；
- 可识别的发际线、耳部及发型；
- 避免强烈后期调色；
- 避免复杂遮挡；
- 避免其他人物同时入镜。

### 关键问题：人物参考到底给一张还是三视图？

按目标镜头选择。

| 目标镜头 | 推荐提供 |
|---|---|
| 正面特写 | 单张高质量正脸 |
| 四分之三近景 | 对应方向的四分之三定妆照 |
| 侧脸 | 对应侧脸资产 |
| 中景 | 半身定妆照 |
| 远景 | 全身服装及体型参考 |
| 背影 | 背部服装和发型参考 |
| 需要大幅转身 | 清晰多视角设定表或两张对应方向参考 |

完整三视图适合做资产母版。

具体生成时应按需要选择，防止每个镜头都输入太多视角信息。

---

## 12.2 人物参考放第几张？

对于你们当前管线，建议沿用已有稳定顺序：

```text
Image 1 = 空间和机位
Image 2 = 材质和光照
Image 3 = 人物身份
```

依据是 OpenArt 官方推荐按照上传顺序编号，保持固定顺序也便于脚本管理及故障定位。

**没有找到可靠证据证明人物放第三张必然比第一张或第二张更差。**

同样，没有找到 Nano Banana 3 当前存在固定的首图最高权重规则。

当任务改为“以某一人物半身特写为主体，背景可以适当变化”时，则可以单独测试：

```text
Image 1 = 人物身份
Image 2 = 场景
Image 3 = 风格
```

因为此时任务核心已经发生变化。

---

# 十三、可直接用于你们工作流的英文提示词

以下均为我根据公开资料和你们现有管线整理的新模板，不是已经实际生成验证过的结果。

## 配方 A：白模＋实拍，纯环境

```text
Create a photorealistic live-action historical film still
of an ancient Chinese Buddhist temple.

REFERENCE ASSIGNMENTS

Image 1 — GEOMETRY AND CAMERA
Use Image 1 as the sole spatial and compositional blueprint.
Preserve its exact camera position, viewing direction,
perspective, framing, architectural proportions,
column spacing, roof silhouettes, doorways and depth relationships.

Image 2 — MATERIALS AND NATURAL LIGHTING
Use Image 2 for realistic aged timber, stone surfaces,
roof tiles, plaster texture, surface weathering,
natural daylight direction, shadow softness
and photographic tonal response.

Do not import the architecture, layout, camera position,
people, signage or modern objects from Image 2.

CONFLICT RESOLUTION

For any spatial or architectural conflict, follow Image 1.
For surface appearance and natural lighting, follow Image 2.

FINAL IMAGE

Render one coherent live-action photograph.
Preserve the original architectural layout.
No additional buildings, openings, columns or people.
```

适合你们现有管线的基准版本。

---

## 配方 B：白模＋实拍＋张生定妆照

```text
Create one photorealistic live-action historical film still
of Zhang Sheng standing in an ancient Chinese temple courtyard.

REFERENCE ASSIGNMENTS

Image 1 — ENVIRONMENT GEOMETRY AND CAMERA
Preserve the architectural layout, perspective,
camera position, framing, scale and depth relationships.
Keep every visible column, doorway and roofline in place.

Image 2 — MATERIALS AND PHYSICAL LIGHTING
Use the aged timber, stone paving, roof tiles,
natural daylight direction, bounced light,
shadow softness and realistic surface response.

Do not copy its architecture, people or composition.

Image 3 — ZHANG SHENG
This is the only identity reference for Zhang Sheng.
Preserve his facial structure, eye shape, nose,
mouth, jawline, hairline, hairstyle, age,
body proportions and approved costume design.

Replace the pose, background and studio lighting
of Image 3 with those required by the target scene.

PLACEMENT AND INTEGRATION

Place Zhang Sheng in the specified position
within the courtyard, at the correct perspective scale.

His feet must make natural contact with the stone paving.
Match the environment's light direction, color temperature,
ambient occlusion, reflected light and contact shadows.

Preserve the camera and architecture of Image 1.
Preserve the identity of Image 3.
Relight the character according to Image 2.

One actor only.
No duplicate faces or additional people.
```

实际使用时，再根据镜头增加明确站位、视线方向和动作。

例如：

```text
He stands between the second and third columns
on the left side of the corridor,
looking toward the courtyard gate.
```

如果 Blender 白模里已经有人体占位，可以进一步加入：

```text
Replace the human placeholder in Image 1
with Zhang Sheng from Image 3,
preserving the placeholder's position, scale and pose.
```

这对固定人物在白模中的站位尤其有帮助，但仍需要实际测试位置保真。

---

## 配方 C：白模＋实拍＋纯电影风格

```text
Create one photorealistic live-action historical film still.

REFERENCE ASSIGNMENTS

Image 1 — SPATIAL BLUEPRINT
Use Image 1 exclusively for geometry, camera position,
perspective, framing, scale and architectural layout.

Image 2 — PHYSICAL SURFACES AND LIGHTING
Use Image 2 exclusively for realistic material properties,
surface weathering, wood grain, stone texture,
natural daylight direction and physically plausible shadows.

Image 3 — COLOR GRADING ONLY
Use Image 3 only for its photographic color palette,
tonal contrast, highlight roll-off, shadow density,
muted saturation and subtle film grain.

Do not transfer any architecture, characters, faces,
costumes, props, object silhouettes, camera angle,
composition or light direction from Image 3.

PRIORITY

Geometry and camera must follow Image 1.
Material properties and physical light must follow Image 2.
Image 3 may influence only the final photographic treatment.

Preserve the original spatial arrangement.
Produce a natural, coherent period-film photograph.
```

这张配方有一个前提。

第二张参考中的影调职责要移交给第三张，否则仍然会产生冲突。

---

## 配方 D：已批准空镜＋双角色

```text
Edit the existing temple courtyard photograph in Image 1.

Image 1 is the approved environment.
Preserve all existing architecture, framing,
camera perspective, materials and lighting.

Image 2 is the sole identity and costume reference
for Zhang Sheng.

Image 3 is the sole identity and costume reference
for Cui Yingying.

Place Zhang Sheng on the left, facing right.
Place Cui Yingying on the right, facing left.

Keep their identities completely distinct.
Preserve each person's facial structure, hairstyle,
age and assigned costume.

Match both actors to the existing scene's daylight,
perspective, ground contact and cast shadows.

Exactly two people are visible.
No additional people, duplicated faces or exchanged costumes.

Keep the temple environment unchanged
except for physically necessary occlusion and shadows.
```

对于双人戏，这通常比白模、实拍、张生、崔莺莺、电影风格五张图全部一次输入更容易定位问题。

---

# 十四、如何用最少的成本验证第三张图是否值得加入？

既然未找到与你们项目完全一致的公开对照实验，最合理的方法是安排一次小规模受控测试。

以下只是实验设计，本次没有执行任何生成。

## 14.1 实验一：增加第三张风格图

选择四种代表性空镜：

1. 古寺外景大全景；
2. 长廊透视镜头；
3. 室内窗光镜头；
4. 暗部或夜景镜头。

分成两组：

| 组别 | 输入 |
|---|---|
| A 组 | 白模＋实拍 |
| B 组 | 白模＋实拍＋独立风格参考 |

每个镜头每组生成三次。

```text
4 个镜头 × 2 组 × 3 次 = 24 张
```

每个模型单独比较。

如果 Nano Banana 3 和 GPT Image 2.6 都做，则共 48 张。

固定以下变量：

- 模型版本；
- 分辨率；
- 画幅；
- 参考图顺序；
- 基本场景描述；
- `autoEnhancePrompt=false`；
- 每组生成次数；
- 不进行选择性重试。

B 组只增加第三张图及必要的角色声明，并把第二张中的调色职责移交出去。

## 14.2 评价维度

建议权重如下。这是针对你们电影项目制定的建议评分，不是行业统一标准。

| 评价项目 | 建议权重 |
|---|---:|
| 白模几何和机位保真 | 35% |
| 建筑材质真实性 | 20% |
| 物理光照合理性 | 15% |
| 真实摄影感 | 15% |
| 整剧色彩和影调符合度 | 10% |
| 无污染与异常物体 | 5% |

建议设置独立的结构否决条件。

例如：

- 门窗数量变化；
- 柱子新增或消失；
- 大幅改变屋顶形状；
- 透视方向错误；
- 人物站位与镜头调度矛盾。

发生此类问题，即使画面漂亮，也不能作为结构保真的通过样本。

### 结构如何检查？

你们拥有 Blender 底图，这是很大的优势。

可以采用：

- 白模边缘叠加；
- 建筑关键点定位；
- 屋脊、门框、柱线对照；
- 消失点和主要地平线对照；
- 门窗和构件数量人工检查。

Skiaform 实测已经说明，单纯边缘相似仍可能漏掉水池延伸或材质分区错误。

因此边缘对齐需要与人工语义检查结合。

---

## 14.3 实验二：第三张放定妆照还是 Character Sheet？

同样选取四种人物镜头：

```text
正面近景
四分之三中景
侧面行走
全身远景
```

比较：

| 方案 | 输入 |
|---|---|
| A | 白模＋实拍＋单张标准定妆照 |
| B | 白模＋实拍＋完整人物设定表 |
| C | 白模＋实拍＋与镜头角度匹配的定妆照 |

每组每镜头三次，共 36 张。

重点检查：

- 眼睛与眉形；
- 鼻梁、嘴唇、下颌；
- 发际线及头饰；
- 服装结构；
- 身体比例；
- 人物站位；
- 接触阴影；
- 背景建筑是否被重画。

在没有实测数据前，我会优先选择 C 作为生产候选方案。

---

# 十五、证据强度总结

| 关键判断 | 结论 | 证据强度 |
|---|---|---|
| Banana 可以同时输入三张职责不同的图片 | 成立 | 高，Google 官方指南 |
| Pro 单独列出人物、物体、风格参考额度 | 成立 | 高，Google API 文档 |
| Banana 3 支持多图风格一致性 | 成立 | 高，Google 发布文章 |
| Banana 3 有独立的三种语义角色参数 | 未找到 | 当前通用 API 与 MCP 表单未见 |
| OpenArt 支持保存人物、物体、背景和风格 | 成立 | 高，实际 MCP Schema |
| 普通图片 label 自动决定语义角色 | 未找到 | 无官方保证 |
| 编号引用是推荐方式 | 成立 | 高，Google、OpenAI、OpenArt、BFL |
| 输入越多越容易出现组合损失 | 有研究支持 | 高，但旧模型及任务范围有限 |
| 两张升级三张一定下降 | 未证实 | 缺少针对性对照实验 |
| 第三张纯风格图可以提高古寺写实度 | 未证实 | 缺少针对性数据 |
| 人物＋风格容易发生面部或构图污染 | 有公开依据 | 中高 |
| 分阶段生成和固定资产复用值得采用 | 有实操依据 | 中高，仍需项目验证 |

---

# 十六、最终建议

## 一句话结论

**三张参考图各司其职是 Google 官方认可、社区确实在使用的多图生成方法，但它依靠清晰的职责声明和相互兼容的视觉信息实现，不能保证像 Blender 图层一样严格隔离；对《西厢记》而言，第三张图优先用来补充人物身份，通常比重复提供摄影风格更值得测试。**

## 最值得抄的 3 个配方

### ① 纯环境镜头

```text
白模几何
+
真实寺院材质与自然光
=
写实古寺空镜
```

保留当前双图方案，建立稳定基准。

### ② 单人剧情镜头

```text
白模几何
+
真实寺院材质与自然光
+
对应角度的人物定妆照
=
特定演员进入特定场景
```

这是我认为你们最值得优先测试的三图方案。

### ③ 多人连续剧情

```text
已经批准的写实空镜
+
张生人物参考
+
崔莺莺人物参考
=
保持场景连续性的双人镜头
```

需要红娘时增加对应人物参考，群戏复杂时考虑分层合成。

统一影调和颗粒尽可能交给后期。

---

## 不推荐的做法及理由

| 不推荐做法 | 理由 |
|---|---|
| 所有镜头强制使用三张参考图 | 没有证据说明第三张始终带来收益 |
| 实拍定影调，电影剧照又定影调 | 两个参考来源争夺同一视觉属性 |
| 使用其他演员的大特写充当风格图 | 可能污染目标人物五官与妆造 |
| 把标签名称当作模型控制参数 | 未找到 label 具备这种能力的证明 |
| 每次上传完整人物图库 | 增加身份混合、视角冲突和信息负担 |
| 把 14 张理解成最佳输入数量 | 这是容量指标，不是最佳质量指标 |
| 使用带大量文字、图例的工程参考 | 有公开颜色和标记泄漏案例 |
| 用上一张生成图不断递归生成下一张 | 可能积累人物漂移、结构误差和纹理问题 |
| 依赖提示词实现绝对像素级结构锁定 | 普通多图编辑没有这种保证 |
| 未控制变量就比较不同模型的漂亮程度 | 无法判断改善来自模型、参考图还是随机抽样 |

**最终判断：三图分工在第三张提供独立、必要且不冲突的信息时成立。如果第三张只是重复第二张已有的光影和摄影风格，它很可能是一项伪需求。**
