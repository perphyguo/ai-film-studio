# 独立联网调研：Nano Banana（及同类图像模型）能否同时吃「资产参考 + 人物参考 + 风格参考」三张图，各有分工

## 提问背景（只作背景，不是你要评的图）
- 我们在做一部 AI 古装电影的静帧管线。目前用 OpenArt MCP 调 `nano-banana-3` / `gpt-image-2-6-sunburst` 的 `image2image`，每次给两张参考图：
  - Image 1 = 自建 Blender 白模底图（定几何、机位、构图）；
  - Image 2 = 一张真实古寺实拍照片（定材质、日光方向、胶片影调）。
  提示词里用 "Image 1 … Image 2 …" 编号指代，OpenArt 的 `visualReferences` 数组最多 14 项。
- 我们在网上看到有人说：**一张图做资产参考、一张图做人物参考、一张图做风格参考**，三种角色同时喂给 Banana。我们想知道：这是不是真的可行、是不是官方的能力、别人具体怎么做的。

## 你要研究的问题（请真的上网搜，给出可点击 URL 与来源日期；区分「官方文档 / 实测案例 / 博主转述或理论推测」）
1. **能力边界（官方口径优先）**
   - 「Banana / 香蕉 / nano banana」分别指哪些模型（Gemini 2.5 Flash Image / Nano Banana Pro / nano-banana-2 / nano-banana-3 等，如有），它们各自最多吃几张参考图、官方怎么说「参考图角色 / 多图融合（blend / compose / style transfer / character consistency）」。
   - 官方文档（Google AI / Gemini API / Vertex AI / Google AI Studio / 官方 cookbook / OpenArt 等平台文档）里，有没有对每张参考图**指定角色**的字段或约定：例如 Image 1/2/3 编号、label、@ 句柄、style reference / character reference / object reference 这类专门参数。还是说**角色只能靠提示词文字自己声明**。
   - 各家对比：Midjourney（--cref / --sref / --sw / --cw）、OpenAI GPT-Image（多图输入）、Seedream、Flux Kontext、Krea、Freepik、Leonardo、Higgsfield、Gemini app 等，谁原生支持「人物参考 + 风格参考 + 物体参考」分角色，谁只支持「多张图合并理解」。哪些是同一回事、哪些是营销话术。
2. **公开案例：有没有人真的用「资产 + 人物 + 风格」三张图？**
   - 中文（公众号、知乎、B站、小红书、CSDN、掘金）和英文（Reddit r/midjourney r/StableDiffusion r/BananaAI?、X/Twitter、YouTube、Medium、官方博客、cookbook）都找。给链接、日期、作者/平台性质。
   - 尽量摘到**原话或具体提示词片段**：他们怎么编号图片、怎么在提示词里分工（例如 "Image 1 is the character… Image 2 is the product… Image 3 defines the color grade and film grain…"）、用了什么平台/模型/参数。
   - 区分两种案例：(a) 真的三张不同角色各司其职；(b) 其实是同一主体多角度图（character sheet / turnaround）或同一风格多张图（style board）。后者不要混算成前者。
3. **实操配方与坑**
   - 多图时的通用写法：要不要显式写「图1 是…图2 是…图3 只提供…不要带入它的…」；顺序是否敏感；参考图 label 有没有语义；`autoEnhancePrompt`/平台改写是否会把角色声明洗掉。
   - 已知失败模式：风格图里的人/物/构图渗入主体；人物图背景污染场景；资产参考把产品 logo/文字带进来；参考图数量越多越「平均化」或第一张权重被稀释（reference collapse / dilution）；人物参考 + 风格参考打架时谁赢；超过 2–3 张后质量下降的实测。
   - 有没有量化的社区实测（同一 prompt 下 1 图 / 2 图 / 3 图 对比、通过率、盲测分）？有就引用数字。
4. **人物一致性专项**
   - 做「同一人物跨镜头保持一致」时，社区最常用的是哪几种参考结构：单张定妆照、三视图/character sheet、多表情多角度参考、保存的 character reference 句柄 + @ 引用、还是先训 LoRA / 用 IP-Adapter。
   - Nano Banana 系列在人物一致性上的公开评价（官方 README / 排行榜 / 对比帖）：强项弱项、适合「换场景不换脸」还是「换服装不换脸」。
5. **对我们架构的直接启示**
   - 我们现有「白模（几何）+ 实拍锚（材质/光/影调）」双图结构，如果再塞第三张「风格参考」（比如某部电影的调色剧照、或我们自己的后期颗粒/影调参考），有没有公开证据表明它会提升写实感、还是会让模型分心/稀释对白模的结构保真？
   - 如果要做人物（张生、崔莺莺、红娘）进这种白模/实拍场景，按社区经验该给什么参考（定妆照？三视图？放第几张？提示词怎么写？），以及已知在「人物 + 强风格锚」同场时最容易崩在哪。
   - 结论请落到「三张图分工」在什么条件下成立、什么条件下是伪需求。

## 输出要求
- 中文、结论先行、分节；每条关键结论尽量附 URL（及大致日期/出处性质：官方文档/论文/教程/论坛帖/视频/平台文档）；查不到就直说「未找到公开可靠来源」，不要编造 URL、数字或案例。
- 结尾给「一句话结论」+「最值得抄的 3 个配方」+「不推荐的做法及理由」。
- 只读调研，不写项目文件、不消耗任何生成额度；把完整报告作为 stdout 返回。
