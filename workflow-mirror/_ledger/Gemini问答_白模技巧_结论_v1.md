# Gemini 联网调研「banana 利用白模的技巧」· 结论合订（v1，2026-12-22 14:32–14:41）

> 触发：用户 14:32「你能否让gemini自己上网研究一下 banana利用白模的技巧 然后报告给你」。
> 性质：**纯调研问答**，不生图、不切通道、不改产物、不消耗生图批次、`approved/` 未动。
> 提问稿 `_ledger/Gemini问答_白模技巧联网调研_v1.md`；回包 `_ledger/Gemini问答_白模技巧_回包_v1.txt`（30,398 B，5m27s，EXIT=0）。
> 与 13:22 那次问答的区别：上次明令「不要执行任何工具调用」，回包 9,325 B 且**零 URL/来源**；**本次明确要求联网检索并给可核验来源**。

---

## 一、它确实联网了（且自报能力边界，可信）

回包开头「检索执行情况」自报 **34 次工具调用**：
- `gemini_search_docs`（Gemini 官方文档检索）**6 次**，命中 `image-generation.md` / `files.md` / `deprecations.md` / `changelog.md` / `robotics-overview.md`；
- `gemini_get_doc`（官方文档原文读取）**11 次**，读到完整文档切片；
- `search_web`（公网检索）**17 次**，覆盖中/英/日技术博客、Google 官方博客、建筑 AI 渲染社区、ControlNet/Blender 讨论。

**诚实边界（回包自述，值得肯定）**：本环境**未配备通用网页正文抓取/浏览器打开工具**，故 `search_web` 得到的是搜索引擎实时聚合摘要与来源域名/重定向引用，**未逐页抓取第三方网站完整 HTML 原文**；只有 Gemini API 官方指南是完整原文。它明确写「未抓取到直链的第三方站点均如实标注站点名，绝不编造链接或参数」，并逐条标注「检索所得」/「未联网·知识推断」。

**证据强度分级**（我方判）：官方文档与官方博客＝**强**（明文 URL + 原文可核验）；约 30 个社区站点＝**中弱**（仅搜索摘要与站点名，未读原页）；回包中标「经验推断/未检索到」的部分＝**推断**，不可当事实引用。

## 二、我方独立核验（不采信回包自评）

用 WebFetch 逐一打开回包给出的 3 个明文 URL，**全部真实存在，引用原文逐字准确**：

| URL | 核验结果 |
|---|---|
| `https://ai.google.dev/gemini-api/docs/image-generation` | 真实。确有「Use up to 14 reference images」、配额表、`gemini-2.5-flash-image works best with up to 3 images as input`、`gemini-3-pro-image supports 5 images with high fidelity, and up to 14 images in total`；`#6 Bring something to life`、`#3 Style transfer`、`#2 Inpainting (Semantic masking)` 三个模板与 Best Practices（Semantic Negative Prompts / Step-by-Step Instructions / Iterate and Refine / Control the Camera）均在；型号含 `gemini-nano-banana-3`、`gemini-nano-banana-2.1`、`gemini-3.1-flash-image`、`gemini-3.1-flash-lite-image` |
| `https://developers.googleblog.com/en/how-to-prompt-gemini-2-5-flash-image-generation-for-the-best-results/` | 真实，2025-08-28，作者 Philipp Schmid / Logan Kilpatrick / Alisa Fortin。除回包所引模板外，**另发现两条关键官方原文**：①「**If you upload multiple images with different aspect ratios, the model will adopt the aspect ratio of the last image provided**」＝回包第 3/5 节「Last Image Rule」的**官方出处**；②「When editing, Gemini 2.5 Flash Image **generally preserves the input image's aspect ratio**」，且「best practice is to provide a reference image with the correct dimensions」 |
| `https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana` | 真实，2026-12-09，标题《The ultimate Nano Banana 3 prompting guide》。**回包未充分引用的高价值条目**：①「**End every edit with a keep clause**」（官方支持尾收口）；②「**Label reference images by role, and what not to copy**」（官方支持多图分工）；③「Nano Banana 3 handles ... **seamless CAD wireframe-to-photo architectural splits**」＝**直接命中白模/CAD 线框转实拍**；④「Keep faces, products, and **room geometry** steady across long editing sessions」；⑤ Thinking levels：high 用于 complex layouts；⑥ 14 种预设画幅（含 16:9 / 9:16）、native 1K/2K + upscale 至 8K |

## 三、对我方台账的实质修正（最重要）

**本地旧口径**：`_ledger/Gemini问答_参考图能力_结论_v1.md` 记「至少 3 张，**硬上限未实测**」（依据 `capability_test` 验 1 张、`C2_串脸验收_总控初验.md` §3 与 `API_回退包_v1.md` §3.2 各记 3 图实测可行）。

**官方新口径（检索所得，URL 已核验）**：Nano Banana 系列**最多混用 14 张参考图**；`gemini-2.5-flash-image`（初代）才是「works best with up to 3 images」，`gemini-3-pro-image` 为 6 高保真物体 + 5 角色 + 3 风格，`gemini-nano-banana-3/2.1`、`gemini-3.1-flash-image` 为 10 高保真物体 + 4 角色；`gemini-3.1-flash-lite-image` 明示「Not optimized for multiple reference inputs or multi-turn sequential editing」。官方**不硬编码结构图/风格图枚举**，由自然语言逐图指派角色。

**合订口径**：本地「3 图实测可行」仍然成立且是**内置通道的实测证据**，但「硬上限未实测」只对**内置 `ImagePaths`** 成立；**14 张是官方 API 文档口径，不能直接套到内置通道**。此前「不建议一次全传 8 张多机位静帧」的判断不因此作废（回包第 5 节亦强调多图角色隔离、防串透视），但「多图分工（结构图＋母图＋道具图）」从经验推断升格为**有官方依据的候选路径**。

## 四、与我方 v4/v5 实跑诊断的对照（外部验证）

| 我方实跑结论 | 回包对应条 | 判定 |
|---|---|---|
| v4 根因 2「文字权重压倒参考图」，v5 压缩中段（删几何/绝对米数） | §3 **Omission Method**（删光与参考图重复的位置/布局/几何，只留材质/光/色/氛围）、**Over-Specification Drift** / **Override Trap** | **外部验证我方做法正确**，且社区称已验证有效；官方 Best Practices 亦支持 |
| v5 根因「显大＝底图构图问题，参考图自身主体约 1/3 决定上限」 | §4「camera distance / subject size / framing / ceiling 被**烘焙进** 3D Blockout 视口」「文字拧不动参考图比例，须先修改源结构图（Pre-processing）」 | **完全一致**，并给正解＝**在 Blender 相机端把主体调到 ~2/3**（＝我方待裁的 A′ 方案），2D 裁切为快速对照但削弱广角仰角张力 |
| v5「陈设口径回潮」 | §5 成因＝灰盒留白区无几何约束 + 依赖重摇；解法＝**Blockout Placeholders 占位几何**（供器/幡帐/主佛简模+色块）＋多图分工「Isolate Variables」＋语义蒙版单点修补 | **解释并给出解法**，此前 C 选项只是经验推断 |
| v5 三段式「头部结构锁＋尾部 FINAL RECHECK」 | §2「头定角色、尾做收口」；官方「End every edit with a keep clause」 | **符合**，但可把禁令式锁句改为**逐项点名可见构件的正向清单** |
| 三步显式剥离灰模质感（C3-06 连续两批 PASS） | §2「AO/Cavity/单向主光/Color-coded 色块 + 每个可见大面显式物理材质与微表面粗糙度 + 显式色彩重置」 | 我方靠**文字**解决，官方/社区建议**灰盒端也补信息**；可作为下一步增强项 |

## 五、可落地增量（候选，未启用）

1. **灰盒渲染增强**：Blender 静帧加 AO / Cavity / 单向主光阴影 / Color-coded 色块，并放陈设占位几何 → 同时打「底图信息量」与「道具回潮」。
2. **Blender 相机端把主体调到中上 ~2/3 再重导静帧**（A′ 方案），不靠文字喊「显大」；2D 裁切只作快速对照。
3. **提示词改「正向」**：官方 Semantic Negative Prompts 建议用正向场景描写替代「no cars」式禁令 —— 我方 `Avoid:` 第 6 块属风格锁逐字保留块，**改动需用户授权**，列候选。
4. **多图分工**：Image 1 灰盒锁结构/机位/摆位、Image 2 已审定写实母版锁彩绘质感、Image 3–5 单品图锁道具；官方明确「Label reference images by role」。注意「Last Image Rule」＝多图不同画幅时输出采用**最后一张**的画幅，我方须实测灰盒放第 1 位还是最后 1 位更能锁机位。
5. **验收分流**：大结构过关即止损，禁止整图重摇，改用语义蒙版单点修陈设；官方模板 `Using the provided image, change only [element]... Keep everything else in the image exactly the same`。

## 六、冲突与未验证点（回包自列 5 条 + 我方补充）

1. 官方最新型号为 `gemini-nano-banana-3/2.1`/`gemini-3.1-flash-image`/`gemini-3-pro-image`，公网「Nano Banana 3 原生深度/法线图输入与图层分解」未在官方 API 指南查到对应接口文档 —— **以我方实际可用模型版本为准**。
2. 「绝对米数压倒单张参考图」**无官方定量实证**，回包诚实标为推断；删光米数后在佛殿单图灰盒上能提升多少，仍需 A/B 对照。
3. ControlNet `Ending Step ≈ 0.75` 去塑料感机制在 Nano Banana 原生链路**不可配置**，须验证「Blender 加 AO/色块 + 文本重置材质光影」能否等效。
4. 2D 裁切与贴地强仰角透视可能冲突，优先实测 Blender 推近机位方案。
5. 多图参考中「多张实景图会否稀释 1 张灰盒的结构权重」未验证；官方建议单图置于文本前，社区有 Last Image Rule。
6. **我方补充**：`files.md`「单图输入把图片放在文本前」是 API 提示词排布建议，我方经 `ImagePaths` 传参，**顺序不由提示词控制**，不适用待验。
7. **我方补充**：官方 Nano Banana 3 有 native 1K/2K + upscale 至 8K，与「内置通道无档位参数、默认 2:3→832×1248」不是一回事，**不构成 2K 例外的依据**；2K 例外仍待用户裁。
8. **我方补充**：约 30 个社区站点仅搜索摘要与域名、未读原页，其技巧性结论证据强度低于官方文档，采用时应标「待本地实测」。

## 七、画幅核查（同批用户提问「为啥用竖屏」）

用户记忆中的「横屏」**确有其事**，但属**《取件码》试点**：`plans/pilot_01/A0_立项卡.md` §5（用户 12-21 拍板 16:9 横屏覆盖 9:16）、`pilot_01/manifest.yaml:25`、`plans/exp_01/reviews/A1a_review_by_workbuddy.md`，以及工作区 memory `2026-12-21.md` 第 9/15/19 行「用户偏好 16:9 横屏」——均为**旧主线**痕迹。

当前《西厢记》21集工作流已通过的 `00_全剧/approved/A0_立项卡_v2.md`（批准人 Pengfei Guo、2026-12-21）§3 定 **竖屏 9:16**，依据栏明写「与取件码试点的 16:9 无关」，§2 三处「竖屏 9:16（红果漫剧，从未改过）」，§5「画幅按 9:16」；`manifest.yaml:45` A0 note 同样注明；`B0_导演阐述_v1.md` §画幅与体量竖屏 9:16，§2 机位立场更把「竖屏 9:16 用上下／前后层次代替横屏的左右对峙」写进方法论。

实测：佛殿 v1–v5 与 04 夜景 6 张成图均 **756×1344**（1344×756，9:16）；T3 静帧主视角/人尺度/候选 6 张与「结构可读」底图均 756×1344，仅俯视/剖面为 1400×900、1100×1500；开场指令 v16–v20 全固定 `AspectRatio='9:16'`；提示词包首行 `Vertical 9:16 live-action...`。**结论：竖屏符合已通过的 A0/B0，非擅自选择。**

若用户现在要改口径为横屏＝**A0 参数变更，触发铁律 2**（A0 是下游全部关卡上游）：A0/B0/A1a/B7/D1/D3 全须按 16:9 重述；C3 佛殿 6 张竖幅成图、T3 竖幅静帧（含 `SR-T3-R1` 结构可读底图）作废或重出横幅；开场指令 v16–v20 的 `AspectRatio` 全改；并与回包 §4「Blender 相机画幅比须与输出 `aspect_ratio` 严丝合缝」叠加。**需用户明确点头才动，本批未改任何画幅口径。**
