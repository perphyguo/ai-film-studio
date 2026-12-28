# 总控（Claude）独立联网调研：Nano Banana 能不能「一张资产 + 一张人物 + 一张风格」三图分工

调研日期：2026-12-28 ｜ 只读联网检索，未生图、未花 credits、未改 `approved/`
配套文件：`prompt_shared.md`（三方共用题面）、`codex_web_research.md`、`gemini_web_research.md`

## 0. 一句话结论

**能。** 但"风格参考"在 Banana 家族里要分三层看，三层都成立、机制完全不同：

1. **API 层**：没有"风格参考"专用参数，所有图都是一样的 image 输入，分工只能靠提示词按顺序指称（Image 1 / Image 2 / Image 3…）。官方文档给各模型划了"参考图预算"：**Gemini 3 Pro Image（Nano Banana Pro）明确列了"最多 3 张风格参考图"**，Nano Banana 3 / 2.1 / 3.1 Flash Image 这一栏写的是 "Not applicable"。
2. **消费端（Gemini App）**：2026-12-09 随 Nano Banana 3 上线了 **custom styles**——上传几张参考图或存配色/字体，存成一个命名风格，之后提示词里 `@stylename` 调用，还能分享。风格参考在 App 里是一等公民。
3. **平台层（我们用的 OpenArt）**：`visualReferences` 除了普通图片，还能放**已保存的引用对象**，分 character / object / background / **style** 四种，各算 1 张参考，提示词里 `@名字` 调用。你账号里已经存了 **5 个 character 引用**（法本长老、红娘、崔莺莺、张生、ANNIE），**style / object / background 都是 0 个**。

"有人这么干吗"：**有，而且三种分工（人物 / 资产 / 风格或场景）已经是社区和平台教程的标准写法**；但绝大多数是工具站、API 代理的教程示例与单次演示，**没有找到任何独立第三方、带盲评或可复现指标的"三图分工"对照实验**。找到的最接近"实测观察"的只有平台自测（WeShop 三图、Zeemo 五人超限），且都只跑了一次。

---

## 1. 官方口径：数量与"槽位"（一手，2026-12-28 拉取）

来源：Google Gemini API 文档 `https://ai.google.dev/gemini-api/docs/image-generation`（章节 "Use up to 14 reference images"，原文表格为 markdown，已核对原始 HTML）。

| 参考图类别 | Nano Banana 3 / 2.1 / 3.1 Flash Image | Gemini 3 Pro Image（Nano Banana Pro） |
|---|---|---|
| 物体（高保真保留进成图） | 最多 10 张 | 最多 6 张 |
| 人物（保持角色一致） | 最多 4 张 | 最多 5 张 |
| **风格参考** | **Not applicable（未列出）** | **最多 3 张** |
| 合计上限 | 14 张 | 14 张 |

同一页 "Limitations" 原文：
> "`gemini-2.5-flash-image` works best with up to 3 images as input, while `gemini-3-pro-image` supports 5 images with high fidelity, and up to 14 images in total. `gemini-nano-banana-3`, `gemini-nano-banana-2.1`, and `gemini-3.1-flash-image` support character resemblance of up to 4 characters and the fidelity of up to 10 objects in a single workflow."

Google Cloud 限制页（`docs.cloud.google.com/gemini/platform/models/capabilities/gemini-image-generation-limitations`）同样写：2.5 Flash 建议 ≤3 张；3 Pro Image / 3.1 Flash Image / 2.1 / Nano Banana 3 建议 ≤14 张。

Google 官方博客（Nano Banana Pro，2025-11，`blog.google/innovation-and-ai/products/nano-banana-pro/`）：
> "you can blend more elements than ever before, using up to 14 images and maintaining the consistency and resemblance of up to 5 people."

官方给的示例本身就是"多角色各司其职"：14 个毛绒角色、5 个人 + 1 只狗（来自 6 张输入照片）同框；连衣裙 + 人台 + 植物 + 椅子合成一张（"change the dress on the mannequin to the dress in the image"）。

**官方文档里怎么让模型分工**：没有任何"role 字段"或"style 槽"参数；靠提示词按图序指称。官方示例原文：
- "Image 1 is the clean original photo. Image 2 has a red box around one specific bottle. Extract ONLY the bottle indicated by the red box from Image 1…"
- "Take the blue floral dress from the first image and let the woman from the second image wear it."

关于"清晰定义每张图的角色（图 A 作姿势、图 B 作画风、图 C 作背景），并按下图顺序指称"这句被广泛转引的 Google 提示词指南原话，我在 API 文档页里**没有找到逐字原文**（页面只在示例中体现该写法），属于多家教程（SeedRouter、PixelDojo、Zeemo、DreamTo）转引，标为"转引，未逐字核实"。

---

## 2. "风格参考"在三个层面分别是什么

| 层面 | 有没有"风格参考"这个东西 | 形式 | 出处 |
|---|---|---|---|
| Gemini API | 有，但只写在 Pro 的预算里（≤3 张"style references"）；NB3/2.1 一栏 Not applicable | 仍是普通 image 输入；语义靠提示词声明 | Gemini API 文档；DreamTo / Zeemo 均核对过同一张表 |
| Gemini App | 有，**custom styles**（2026-12-09/10 随 NB3 上线） | 上传几张参考图或存配色/字体 → 命名风格 → 提示词 `@stylename`、`@mybrand` 调用，可分享 | Google 博客 `Introducing Nano Banana 3 and a fresh new image experience in Gemini`；繁体版 `blog.google/intl/zh-tw/.../-nano-banana-3` |
| OpenArt 平台 | 有，**保存的 style 引用句柄**（`style:<id>`） | `visualReferences` 里放 `{type:"character", id:"style:<id>"}`，算 1 张参考，提示词 `@名字`；`openart_reference_create(type="style")` 免费 | 本地 MCP：`openart_generate_image` / `openart_reference_create` / `openart_reference_find` 描述 |

OpenArt 各模型 `visualReferences` 上限（本地读 schema，2026-12-28）：
- `nano-banana-3`：14 项，图片条目字段只有 `id/label/url/source/name`，或保存引用句柄；**没有任何角色/风格槽位字段**，label 是自由文本
- `nano-banana-pro`：14 项，同上；报价 1K 35 / 2K 35 credits
- `nano-banana-2-1`：27（1K）/37（2K）；`nano-banana-3`：30（1K）/38（2K）
- `byte-plus-seedream-5-pro`：10 项；`gpt-image-2-6-sunburst`：16 项 —— 同样只有 `visualReferences` 列表，没有分角色字段
- 账号余额 22,896 credits；已存 character 引用 5 个、style/object/background 各 0

一个值得记的缺口：Gemini API 的 NB3 支持 **hard mask 局部编辑**（白区可改、黑区逐像素锁定），但 OpenArt 的 NB3 表单没有 mask 字段——如果以后要"结构逐像素锁死"，只有直连 Gemini API 才有这条通道。

---

## 3. 网上有没有人这么干：案例表

| 来源（性质 / 日期） | 三张图分别是什么 | 写法 / 结果 | 可信度 |
|---|---|---|---|
| **Google 官方博客**（一手，2025-11） | 5 人 + 1 狗（6 张输入）；人物、服装、场景元素混合 | 官方示例只做到"多人物+场景"，**没有**"人物+资产+风格"三分工示例 | 一手，但是展示性案例，无指标 |
| **WeShop** 三参考工作流（平台自测，NB 2.1） | 图1 身份（人物肖像）；图2 服装（整套平铺）；图3 地点与光线（京都雨街） | 结果：脸、美人痣、5 件衣物、店/灯笼/冷暖对比都在；**取景从 3/4 偏成近全身**。作者注明"单次实际运行观察，非成功率声明" | 平台自测，有具体失败点，可引用 |
| **Zeemo** NB 提示词指南（平台教程，2026-12-04 核对规格） | 示例："Image 1: Mia's face and hair. Image 2: her jacket only. Image 3: the color and light of the scene, ignore the people in it."；Pro 另有 `@Style1/2/3` 模板 | 实测 NB 2.1 塞 5 张人物参考（官方标称 4 人上限），5 人全部出现（单次）；给出"只给每张图一个职责、给人物起名"的规则 | 平台教程 + 一次实跑，非对照实验 |
| **e2x.ai** API 代理文章（教程） | 图1–2 同一女人两张脸；图3 产品瓶；图4 只管调色和光线氛围 | 直接给出"角色≤5 / 物体≤6 / 风格≤3"预算与四图提示词；强调"风格参考必须带排除项，否则情绪板会把家具漏进场景" | 厂商科普，四图为示例非盲评；与官方预算一致 |
| **PixelDojo** Nano Banana Pro 指南（平台教程） | "Image 1 是人物。Image 2 是洋装。Image 3 是风格……色调比照图片 3" | 原话："每张参考图只指定一个用途，例如人物、产品、姿势或风格" | 平台教程 |
| **DreamTo** 提示词指南（API 代理，引官方 6/5/3 表） | 图1 产品、图2 布局草图、图3 风格参考 | 模板："Image 3 is a style reference: use only its colour palette and the softness of its light, not its subject." | 教程；规格与官方文档一致 |
| **jiangren** wiki（社区百科） | Subject / Style / Composition 三种角色 | "Reference 1 supplies the character. Reference 2 supplies the visual style. Reference 3 supplies the composition." | 社区整理 |
| **GitHub `awesome-nano-banana-3-prompts`**（社区提示词库，NB3） | `[Reference Image 1: person's face and hairstyle]`, `[Reference Image 2: ceramic travel tumbler]`, `[Reference Image 3: sunlit Nordic bakery counter]` | "Label each input image's role explicitly before describing the action"；同步了 100 个 X 上的 NB3 帖子 | 社区，模板为主 |
| **nanobanana-ai.us / nanobananapro.cloud 等中文站** | 人物与服装 / 产品与场景 / 主体与风格 / 构图与环境 | "主体参考负责外观，风格参考只负责配色、光线或材质表现，不默认复制其中的主体"；"图片越多不等于控制越强" | SEO 教程站，无实测数据 |
| **Reddit r/generativeAI（2026-09-10，Seedance 2.5 帖）** | Image2=Isaac 角色设定、Image3=Dana 角色设定、Image4="sets the show's palette, surface finish, lighting and medium" | 这是**视频模型** Seedance 2.5 的实操提示词：角色设定图 + 一张定影调/介质/光照的"风格锚" | 真实用户帖（但非 Banana）。说明"人物+风格"分工是多参考视频模型的通行惯例，Banana 只是沿用同样写法 |

**结论**：用户看到的"一张资产参考 + 一张人物参考 + 一张风格参考"这种说法，在中文/英文教程与社区里确实成体系存在，**实质是提示词层面的角色分配写法**；平台侧（Gemini App 的 custom styles、OpenArt 的 style 句柄、MJ 的 --cref/--sref 系）则把"风格参考"做成了功能。但**"三图分工 vs 两图 / 单图"的量化对照，公开资料里没有**；所有"成功"都是单次展示。

---

## 4. 写法要点与翻车点（多来源收敛）

写法（三条几乎人人一致）：
1. **逐张交代职责**，且只给一个职责；顺序即编号（Image 1…），照上传顺序指称。
2. **点名要保留的具体特征**（脸型、发型、美人痣、瓶身比例、标签位置、外套口袋数、围巾图案），不要写"保持一致"这种空话。
3. **给风格图加排除项**："use only its palette / light softness / grain / contrast, not its subjects, layout or architecture"；给人物图加"don't copy its background/pose"。

翻车点：
- **风格图渗出内容**：不带排除句的情绪板会把它的家具、人物、构图带进画面（e2x）。
- **参考越多越平均 / 身份被稀释**：nanobanana-ai.us、nanobananapro.cloud、jiangren 都提到"图片越多不等于控制越强""冲突参考要减少数量并指定主导参考"。
- **上限是软约束**：Zeemo 实测 NB2.1 5 人 > 标称 4 人仍全出现——能出图≠每个都像。
- **构图/取景约束最容易被牺牲**：WeShop 三图里脸和衣服都在，偏偏取景漂了。→ 对我们是提示：结构/构图这类"低频约束"在多图里最不稳。
- **只跑一次不能当结论**：WeShop / Zeemo 都明说单次观察。我们自己上一轮 16 张矩阵也证明单张样本噪声很大。

---

## 5. 对我们项目（白模 + 实拍锚）的映射

- 我们现在的双图结构**本来就是"两图分工"**：Image 1 = 白模（几何/机位/构图，属于"物体+构图"职责），Image 2 = 实拍锚（材质 + 光向 + 影调，属于"材质锚 + 风格参考"二合一）。
- 若再加一张"风格参考"，它会和 Image 2 **抢同一个风格槽**（调色/光质/颗粒），除非把 Image 2 的职责重新切分：锚图只留"材质 + 太阳方向 + 阴影"，第三张只留"调色 + 对比 + 颗粒 + 光晕"，并在提示词里明确排除第三张的建筑/人物/构图。否则就是教程里警告的"两张参考抢同一个职责"。
- 模型侧：官方把"风格参考"预算（≤3 张）写在 **Nano Banana Pro** 上，不在 NB3 上。如果真要按官方口径做"三张风格参考"，应换 `nano-banana-pro`（OpenArt 1K 35 / 2K 35 cr），而不是 NB3（30/38 cr）。
- 我们自己的历史数据给了一个反向提示：i2i 对源图低频继承极强（源→成图亮度相关 0.9996），且多数失败不是"风格不够"而是"结构/实拍感"。多加一张带强内容的风格图，按社区经验更容易把内容渗进来、把结构挤出去。**颗粒/调色这类"风格"我们已经有 0 成本的 L1 后期（seed 20261228），比塞第三张图可控得多。**
- 人物线我们其实已经走在正确姿势上：OpenArt 账号里已有 5 个 character 引用（张生、崔莺莺、红娘、法本长老、ANNIE），可以先当 `@名字` 句柄用，而不是每次重新传图；但按社区经验，单张定妆照 + 三视图/多表情更稳，且多人物同框时要写"角色 A 在左、角色 B 在右，不交换服装和发型"。

## 6. 未核实 / 局限

- "清晰定义每张图的角色"这句 Google 提示词指南原话未在 API 文档页逐字找到，系多家教程转引。
- Gemini App 的 custom styles 我未实测（无入口），只有官方博客与科技媒体报道。
- 中文 SEO 站（nanobanana-ai.us、nanobananapro.cloud、nano-banana.cn 等）互相抄袭痕迹明显，只当"社区通行说法"，不当证据。
- 没有任何公开的"三图 vs 双图"对照指标；要结论只能自己跑小样本。
