# Nano Banana 多参考图分工（资产 / 人物 / 风格）三方联网调研 · 总控裁定 v1

- 触发：用户提问「banana 是否支持有一张图作为风格参考？我看有的人用一张图做资产参考、一张图做人物参考、一张图做风格参考。你们 3 个上网看看有没有人这么做」
- 日期：2026-12-28 18:20–18:36 ｜ 只读联网调研，**0 credits、0 生成、未改 `approved/`、未改任何既有表/锁/锚**
- 方式：三方独立检索同一题面（`prompt_shared.md`）
  - 总控（Claude）：WebSearch/WebFetch + 直接拉官方文档原始 HTML 核对 + 只读查 OpenArt MCP schema/账号引用库
  - Codex（`gpt-6.3-astra`，`--web-search live`，44,632 字，`codex_web_research.md`）
  - Gemini（Antigravity，`--mode=plan`，47,567 字符，`gemini_web_research.md`）
- 产物目录：`_ledger/reviews/raw_research_20261228_nanobanana_multiref_web/`
- 台账：`B-20261228-NanoBananaMultiRefWebResearch-01`

---

## 0. 一句话裁定

**支持；但"风格参考"在 Banana 家族里分三层，三层机制不同，"资产+人物+风格"三图分工是 Google 官方明确写进提示词指南的写法，也确实有很多人在这么干——只是没人拿它做过对照实验。**

1. **API 层**：没有"风格参考"专用参数，所有图都是同一种 image 输入，分工全靠提示词按顺序指称（Image 1 / 2 / 3…）。官方参考图预算表里，**只有 Gemini 3 Pro Image（Nano Banana Pro）单列"最多 3 张风格参考"**；Nano Banana 3 / 2.1 / 3.1 Flash Image 这一栏写的是 Not applicable。
2. **Gemini App（消费端）**：2026-12-09 随 Nano Banana 3 上线 **custom styles**——传几张参考图或存配色/字体成命名风格，提示词 `@stylename` 调用，可分享。
3. **OpenArt（我们的平台）**：`visualReferences` 里可放已保存引用句柄，分 character / object / background / **style** 四类，各算 1 张参考，`@名字` 调用；建引用免费。我们账号里已有 **5 个 character 句柄**（法本长老、红娘、崔莺莺、张生、ANNIE），style / object / background 均为 0。

对我们管线：**"白模 + 实拍锚"本来就是两图分工，第三张再放电影风格图 = 与锚图抢同一个风格槽，三方一致不推荐**；第三张最值得放的是**人物定妆/三视图**，且优先"先空镜、再植人"两步法。

---

## 1. 官方硬证据（一手，均逐字核对）

### 1.1 "给每张图分工"是 Google 官方原话（此前只见到转引，这次找到原文）

Google 官方博客《7 tips to get the most out of Nano Banana Pro》（2025-11-20，
`https://blog.google/products-and-platforms/products/gemini/prompting-tips-nano-banana-pro/`）原文：

> "**Reference inputs:** When using uploaded images, clearly define the role of each. (e.g., "Use Image A for the character's pose, Image B for the art style, and Image C for the background environment.")"

这就是"人物姿势 / 风格 / 背景"三图各司其职的官方出处（总控已 WebFetch 页面核实存在与原话）。

### 1.2 参考图预算表（Gemini API 文档，总控 2026-12-28 拉原始 HTML 核对）

来源：`https://ai.google.dev/gemini-api/docs/image-generation` → "Use up to 14 reference images"

| 类别 | Nano Banana 3 / 2.1 / 3.1 Flash Image | Gemini 3 Pro Image（Nano Banana Pro） |
|---|---:|---:|
| 物体（高保真保留进成图） | 10 | 6 |
| 人物（保持一致） | 4 | 5 |
| **风格参考** | **Not applicable** | **3** |
| 合计 | 14 | 14 |

同页 Limitations 原文：`gemini-2.5-flash-image works best with up to 3 images as input, while gemini-3-pro-image supports 5 images with high fidelity, and up to 14 images in total. gemini-nano-banana-3, gemini-nano-banana-2.1, and gemini-3.1-flash-image support character resemblance of up to 4 characters and the fidelity of up to 10 objects in a single workflow.`

注意：Pro 的"6+5+3"与 Limits 章节"5 张高保真、14 张上限"表述并不完全一致（Codex 与总控都发现），**不能推导成"6 物 + 5 人 + 3 风格同时满额且同样保真"**。

### 1.3 官方博文与消费端

- Nano Banana Pro 发布（2025-11，`blog.google/innovation-and-ai/products/nano-banana-pro/`）："blend more elements than ever before, using up to 14 images and maintaining the consistency and resemblance of up to 5 people"；示例为 5 人 + 1 狗（6 张输入）、14 个毛绒角色、连衣裙 + 人台 + 植物 + 椅子。
- Nano Banana 3 + Gemini App 新体验（2026-12-09/10，`blog.google/innovation-and-ai/products/gemini-app/nano-banana-3-gemini-app`）："Upload a few reference images or save your favorite colors and fonts in Gemini to build a custom style. Then @mention it using tags like @stylename or @mybrand…"（繁体版同）。
- Google Cloud 限制页：2.5 Flash 建议 ≤3 张；3 Pro Image / 3.1 Flash Image / 2.1 / Nano Banana 3 建议 ≤14 张。

### 1.4 API 层到底怎么"分工"

- 无 `role` / `style_reference` / `character_reference` 字段；多图就是一个扁平输入列表，按上传顺序被称作 "Image 1 / image 1 / first image"。官方示例："Image 1 is the clean original photo. Image 2 has a red box…"；"Take the blue floral dress from the first image and let the woman from the second image wear it."
- 真正有"强类型参考槽"的不是 Nano Banana，而是：Vertex AI **Imagen 3**（`SubjectReferenceImage` / `StyleReferenceImage` / `ControlReferenceImage` + `reference_id`）、**Midjourney** V6/V7 的 `--cref/--sref`、`--oref/--sref`、**Leonardo** 的 Character/Style/Content Reference、**Krea** 的风格权重滑杆、**Google Whisk** 的 Subject/Scene/Style 三槽（Whisk 是先生成语义再重绘）。这些是 Codex / Gemini 各自检索所得，总控未逐条复核，引用时降权。
- 另一个和我们相关的例外：**NB3 在 Gemini API 里支持 hard mask 编辑**（白区可改、黑区逐像素锁定），但 **OpenArt 的 NB3 表单没有 mask 字段**——想"像素级锁结构"目前只有直连 Gemini API 这条路。

---

## 2. 我们手里的 OpenArt 实际是什么样（总控只读实测）

| 项 | 实测 |
|---|---|
| 参考数组 | 所有模型都只有 `visualReferences` 一个列表，**无角色/风格字段**；`label` 是自由文本，官方无任何"label 有语义"的保证 |
| 上限 | `nano-banana-3` 14、`nano-banana-pro` 14、`nano-banana-2-1` 14、`byte-plus-seedream-5-pro` 10、`gpt-image-2-6-sunburst` 16 |
| 条目形态 | ① 普通图 `{type:"image", id, label, url…}`；② 已保存引用 `{type:"character", id:"character:<id>\|object:<id>\|background:<id>\|style:<id>"}`，服务端展开为一组资产图、算 1 张参考，提示词里写 `@保存名` |
| 建引用 | `openart_reference_create(type=character\|object\|background\|style, name, mainImage, angles…)`，**免费**；`openart_reference_find/list` 可查 |
| 账号现状 | **character 5 个**：法本长老、红娘、崔莺莺、张生、ANNIE；style / object / background 各 0 |
| 现行价格 | NB3 30（1K）/ 38（2K）；NB Pro 35 / 35；NB2.1 27 / 37；余额 22,896 credits |

---

## 3. "有没有人这么干"——案例分级

### A 级 · 官方示范（证明写法被官方认可，不证明成功率）

| 来源 | 三张图分工 |
|---|---|
| Google《7 tips》2025-11-20 | 图 A 人物姿势 / 图 B 艺术风格 / 图 C 背景环境 |
| Google Pro 发布博文 2025-11 | 5 人 + 1 狗（6 图）→ 一张时尚大片；多元素合成 |
| FLUX.2 官方（BFL docs，Codex 检索） | 图 1 墨镜兔（主体）/ 图 2 抽象画（风格）/ 图 3 葡萄与酒杯（物体） |
| Seedream 官方提示词指南（BytePlus，Codex 检索） | 图 1 新人物 / 图 2 待替换场景 / 图 3 风格 |
| Leonardo 官方 Image Guidance（Codex 检索） | 人物参考 / 产品参考 / 风格参考三槽 |

### B 级 · 有输入、提示词、观察的实跑（都不是对照实验）

| 来源 / 日期 | 三张图 | 观察到的结果与失败点 |
|---|---|---|
| **Skiaform** 2026-11-22（`skiaform.com/nano-banana-architecture/`，总控已 WebFetch 核实） | Blender 建筑 **平涂分色底图 + 同机位线稿 + 深度图**；NB2.1 / NB Pro，16 次付费 | 3 图方案 6/6 把主色转成目标材质；加**第 4 张**伪彩材质图例 → 6 次里 2 次图例颜色泄漏（粉棕榈、青草坪、荧光绿平台）、1 次机位漂移；深灰混凝土旁边米色洞石常被并成洞石（约 1/6 存活），把混凝土底色调浅偏冷后 4/4 保住；边缘检查：好结果 1.4–2 px，机位变化 6.6–7 px |
| **WeShop**（NB 2.1 自测） | 图 1 人物身份 / 图 2 整套服装平铺 / 图 3 京都雨街地点与光线 | 脸、美人痣、5 件衣物、店/灯笼/冷暖对比都在；**取景从 3/4 偏成近全身**；作者注明单次观察非成功率 |
| **Zeemo** 2026-12-04 核对规格 | 教程例："Image 1: Mia's face and hair. Image 2: her jacket only. Image 3: the color and light of the scene, ignore the people in it."；另有 Pro 的 `@Style1/2/3` 模板 | 实测 NB2.1 塞 5 张人物参考（标称 4 人上限）→ 5 人全出现（单次）；"只给每张图一个职责、给人物起名" |
| **302.AI / 掘金** 2025-09-11（Codex 检索） | 图 1 人物 / 图 2 穿搭服装配饰 / 图 3 环境背景；NB 初代 vs Seedream 4.0 | 两者都能三图融合；Nano Banana 出现服装局部残留；作者认为该例 Seedream 更好 |
| **302.AI / 知乎** ~2026-07（Codex 检索） | 图 1 场景构图 / 图 2 飞艇资产 / 图 3 新角色；NB 2 Lite | 三来源风格统一尚可 |
| **Nexfield** 2026-12-09（NB3 in Gemini App，Codex 检索） | 图 1 Pinterest 场景 / 图 2 自建人物设定表 / 图 3 宠物猫 | 人物、猫辨识度尚可；角色设定表全身图面部有轻微漂移 |
| **getimg.ai** 六模型对比（Codex 检索） | 图 1 人物肖像 / 图 2 橘色缎面大衣 / 图 3 薄荷色皮包，每模型 1 次 | 各模型各有小毛病（多余文字、站位/包姿态偏差）；单次不构成性能证明 |
| **AI4ELAB** 2026-02-28 建筑测试（Codex 检索） | 场地红线图 + 建筑参考图 → 鸟瞰 | Pro 一次基本完成；NB2 四张均有位置/布局/比例偏差 |
| **Reddit r/generativeAI Seedance 2.5 帖** 2026-09-10 | Image2/3 = 两个角色设定，Image4 "sets the show's palette, surface finish, lighting and medium; match its look throughout" | 视频模型的同款分工写法（人 + 人 + 风格锚），说明"人物+风格"分工已是多参考模型的通用惯例；但那是 Seedance，不是 Banana |

### C 级 · 教程/模板（证明写法流行，不证明有效）

- **e2x.ai**（API 代理）：给出 Pro 的 5 角色 / 6 物体 / 3 风格预算；四图示例 = 同一女人 2 张脸 + 1 个瓶子 + 1 张"只管调色与光线氛围"的风格图；并警告"**风格参考不带排除句，情绪板会把它的家具漏进你的场景**"。
- **DreamTo**：模板 "Image 1 is the product… Image 2 is a rough layout sketch… Image 3 is a style reference: use only its colour palette and the softness of its light, not its subject."
- **PixelDojo**：Pro 指南 "Image 1 是人物。Image 2 是洋装。Image 3 是风格……色调比照图片 3"。
- **jiangren wiki**：Subject / Style / Composition 三职责。
- **GitHub `awesome-nano-banana-3-prompts`**（NB3 同步 100 条 X 帖）：`[Reference Image 1: person's face and hairstyle]` + `[Reference Image 2: ceramic travel tumbler]` + `[Reference Image 3: sunlit Nordic bakery counter]`，明确要求"Label each input image's role explicitly"。
- 中文 SEO 站（nanobanana-ai.us、nanobananapro.cloud、nano-banana.cn 等）：多图融合"人物与服装 / 产品与场景 / 主体与风格 / 构图与环境"，"风格参考只负责配色、光线或材质表现，不默认复制其中的主体"，"图片越多不等于控制越强"。互相抄袭痕迹明显，只当社区通行说法。

### 反证 / 量化（"越多≠越好"）

- **MultiBanana**（arXiv 2511.22989，2025-11-28 投，v2 2026-03-26，**CVPR 2026 接收**；总控已核实摘要）：专测多参考（最多 8 张）、域不匹配（照片 vs 动漫）、尺度差异等。Codex 摘补充材料 Table 14（GPT + Gemini 均分，10 分制）：Nano Banana 多物体组合 3 张 5.27 → 8 张 3.85；多主体+背景 3 张 4.85 → 8 张 2.87。**注意**：这是旧版 Nano Banana、3→8 张的区间，**不能外推成"2 张→3 张一定下降"**；Gemini 报告里"超过 2–3 张就是拐点"属于它的推断，不是论文结论。
- **Skiaform 的第 4 张参考**是"多一张图反而引入新失败"的干净实例（图例颜色泄漏）。
- **没有找到**任何"同一场景、同一提示词、只改参考图数量、重复多次、分别盲评几何/身份/实拍感"的公开对照；也没有可靠来源支持"两张比三张稳 30%""第三张稀释第一张 20%"之类流传数字（Codex 专门核过，未找到）。

---

## 4. 写法与翻车（三方收敛，几乎逐条一致）

**写法五条**
1. 逐张声明职责，一张只给一个职责；按上传顺序称 Image 1/2/3，前面先写"共有三张参考图，各司其职"。
2. 点名要保留的具体特征（脸型、发型、痣、瓶身比例、标签位置、外套口袋数、围巾图案），不写"保持一致"。
3. 给风格图加**排除句**："use only its palette / light softness / contrast / grain — not its subjects, layout or architecture"；给人物图加"不要带入其背景、姿势、棚拍平光"。
4. 冲突时指定谁赢（"保留 Image 1 的几何"）。
5. `autoEnhancePrompt: false`；尺寸/比例走参数；2K 起对五官和纹样更稳。

**翻车六类**
1. **风格图内容渗出**：图例/家具/人物/构图被当"要画进画面"的东西（Skiaform、e2x、Leonardo 官方都警告）。
2. **人物图的背景与光污染场景**：棚拍平光 vs 实拍强侧光 → 人物像贴纸，或被拉平整个画面。
3. **构图/取景最先被牺牲**：WeShop 三图脸和衣服都在，取景漂了；AI4ELAB NB2 布局偏。
4. **越多越平均**：MultiBanana 趋势 + 社区共识"图片越多不等于控制越强"。
5. **上限是软约束**：Zeemo 5 人 > 4 人标称仍全出——能出图 ≠ 每个都像。
6. **label 无保证、别递归**：不要用上一张生成图反复当下一张的身份参考（漂移累积，nano-banana.cn、jiangren 都提）。

---

## 5. 三方分歧与总控裁定

| 议题 | Codex | Gemini | 总控裁定 |
|---|---|---|---|
| 三张图分工是否成立 | 成立，但第三张必须提供"独立、必要、不冲突"的信息 | 成立但"软分工"，要求职责 100% 正交 | 同：**正交即成立，重叠即伪需求** |
| 白模+实拍锚 再加第三张"电影风格图" | 不建议；两份摄影参考争光影/影调决定权 | 不要塞；属职责重叠型伪需求 | **采纳**：锚图已兼任"材质锚+风格参考"，第三张风格图抢同一槽 |
| 第三张该放什么 | **人物定妆照**（张生/莺莺/红娘）最值得测 | **两步法**：先双图出空镜，再"成图+人物三视图"植人；单步三图只限预演 | **两者合并**：目标按人物做；默认两步法，单步三图作为待验证备选 |
| "2–3 张是拐点" | 明确反对外推（论文是旧模型 3→8 张） | 写作"超过 2–3 张显著上升" | **采 Codex**：只能写"3→8 张有下降趋势，2→3 无直接证据" |
| 模型选择 | NB3 可做多图，但无独立风格槽 | 同；Pro 是唯一官方列风格参考的 | 同；若按官方口径做"风格参考"，用 `nano-banana-pro`（35 cr） |

**未逐条复核（降权）**：Midjourney V6/V7/V8/V9 版本细节、Vertex AI Imagen 3 类型名、Krea/Leonardo/Higgsfield/Freepik 参数、Whisk 机制（Codex / Gemini 单方检索）；Gemini 报告链接多为 vertexaisearch 重定向，未保留原始 URL。Skiaform、Google 7 tips、arXiv 2511.22989、官方文档预算表 4 条已由总控独立 WebFetch/抓 HTML 核实。

---

## 6. 对我们管线的结论与下一步

1. **"要让 Banana 把某张图当风格参考"目前唯一可控的做法是提示词分工 + 排除句**；在 NB3 上它只是"14 张里的普通一张"，没有官方风格槽。要官方意义上的风格参考槽（≤3），得换 `nano-banana-pro`（OpenArt 35 cr，1K/2K 同价）。
2. **纯环境镜头继续用双图**（白模 + 实拍锚），不动。风格图这条不立项——颗粒/调色我们已有 0 成本的 L1 后期（seed 20261228，73/27 luma/chroma），比塞图可控。
3. **人物镜头是真正值得测的三图分工**：我们账号已有张生/莺莺/红娘等 5 个 character 句柄（`@张生 (Zhang Sheng)` 等）可直接调用，不必每次重传图。但按三方一致意见，优先两步法（先出空镜，再"空镜 + 人物三视图/句柄"植人）；单步三图（白模含人偶占位 + 实拍锚 + 人物）只作预演备选。
4. **Skiaform 的路线值得和我们的"分区底"区分开记**：他们是**平涂分色底图（每块材质一个接近成品的颜色）+ 同机位线稿 + 深度图**，6/6 材质转换成功；第 4 张伪彩图例反而漏色。我们上轮 `CLAY_PARTITION` 是"低饱和 12 色上色"且当时是伪分区底（bug），不能用它证伪"分色底"，也不能拿 Skiaform 直接证明它有效——要试需按 Skiaform 的做法重做（纯平涂、色差拉开、同机位线稿 + 深度）。
5. 若要花额度验证，最小设计（待批，不擅自跑）：
   - **T1 三图=人物**（最推荐）：`nano-banana-3` 1K ×2 seeds，白模（加人偶占位）+ 实拍锚 + `@张生` 句柄，60 cr；对照现成 F 路双图数据。
   - **T2 三图=风格**（验证是否伪需求）：同底同锚 + 一张调色/颗粒参考（带排除句），NB3 1K ×2 = 60 cr；或 `nano-banana-pro` ×2 = 70 cr（用官方风格槽）。
   - **T3 0 cr**：先给 F_lock 两张补三方盲评 / 叠 L1 颗粒。
6. 另记一个平台缺口：NB3 的 hard mask 逐像素锁结构在 Gemini API 有、OpenArt 没有；若 F 路结构 lp 0.75 的问题继续无解，这是比"再加参考图"更对症的方向（需直连 Gemini API 与单独批准）。

---

## 7. 文件清单

| 文件 | 说明 |
|---|---|
| `prompt_shared.md` | 三方共用题面 |
| `zongkong_web_research.md` | 总控独立报告（14 KB） |
| `codex_web_research.md` | Codex 独立报告（78 KB，2,314 行，含 16 节 + 配方 A–D + 实验设计） |
| `gemini_web_research.md` | Gemini 独立报告（47.5 KB，6 节 + 三配方） |
| `../_tools/run_nanobanana_multiref_web_study.py` | 三方调研启动脚本 |

`approved_by: null`（独立调研；0 生成；未修改任何主链口径）
