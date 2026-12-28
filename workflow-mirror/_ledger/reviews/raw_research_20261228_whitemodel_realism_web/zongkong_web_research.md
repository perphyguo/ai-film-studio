# 总控独立联网调研：有「详尽白模」时，如何让图片模型出实拍感、不落动画感

日期：2026-12-28｜性质：只读联网调研（0 生成、0 额度）｜检索：WebSearch + WebFetch
检索词覆盖中英文：白模/灰模/白模渲染 → 图生图 写实；clay render → photoreal（Flux.2 / nano-banana / GPT Image）；white model → live-action still；SU 白模 转 实景；白模 + ControlNet；去 CGI 塑料感；白模关键帧实测。

---

## 0 一句话总纲

公开实践已经形成一种近乎标准的做法：**白模交给模型的是几何与构图，不是「底图」；材质、光、介质三件事必须由「可核对的具体描述 + 真实感参考图」供给，而不是由白模本身或「cinematic / photorealistic」这类形容词供给。** 我们上一轮失败，恰好是把一张带颜色、带发光、带 AgX 压缩影调的 CG 成图当底图、只给一张图、只靠形容词，还要强锁全部构件——正好落进公开实测总结的全部雷区。

---

## 1 主流三条路线（按公开证据强度排序）

| 路线 | 代表来源 | 做法 | 说明 |
|---|---|---|---|
| **A. 白模 + 多模态编辑模型（nano-banana / GPT-Image / Seedream / Flux.2）** | fal.ai 博客（2026-07-13）、Flick《In 'twixt Vows》复盘（2026-10）、Evolink（Nano Banana 3 + 灰模首帧）、memoryoffish skill（gpt-image-2.6 白模关键帧）、Lovspark、solarsystem3d、Rerender/ReRoom | 白模首帧作 Image 1 锁几何；真实感参考图（1–3 张）作 STYLE ONLY；单次编辑出关键帧；叠加 50% 校验 | **当前最成熟、最适合我们（无本地 GPU）的路**；nano-banana-3 正是此路线主力 |
| **B. 白模 / 深度 / 线稿 → ControlNet 重绘** | flowpixai、ipipp、smzdm、3dbank、qq news 等 | Blender 导 depth / lineart / normal → SDXL 写实底模 + ControlNet（权重 0.6–0.8，重绘 0.35–0.5）；或高重绘全换材质 | 需要本地/云 GPU 与写实底模；改一个 B 图不如改 A 图快；适合「只要白模控结构、材质全换」 |
| **C. 白模 → 视频模型（Seedance 2.5 / 3DREAL LTX）** | fal.ai 3DREAL（开源 LoRA）、arminkao Seedance 灰模运镜、dreamega | 白模片作运动参考、关键帧作外观参考 | 只解决动态；**静态先要过实拍线**（Codex 上一轮已指出：先让静帧到 4.2 分再谈动态） |

---

## 2 跨来源高度一致的「提示词五段式」

fal 博客明确说「关键帧提示词由同五种配料按序组成」；Flick、solarsystem3d、memoryoffish、Evolink 的骨架实质相同。合并后的可复用骨架：

1. **任务句（一句话定介质）**：`Turn Image 1 (a 3D white-model blocking render) into a photorealistic live-action film still, 16:9.`
   - 变体：`Transform this 3D clay gray-box camera blockout into a photorealistic cinematic 16:9 film frame`（Evolink 实测 Nano Banana 3 用句）
2. **锁几何**：只锁「构图/机位/透视/画幅/主结构位置」，**不锁材质与表面**：
   `Image 1 is the ONLY source of truth for camera position, perspective, framing and the placement of every object. Repaint surfaces only. Do not reframe, recenter or zoom.`
   - Flick 写法：`Keep composition 100% unchanged. Keep camera position 100% unchanged. Keep framing 100% unchanged. Keep the entire architectural layout, platform structure, ... and all object placement 100% unchanged.`
   - **反面教训**：Fal 实测「编辑模型本能是把画面变漂亮：拉远、居中、美化」；我们的上一轮把 20+ 个构件逐件写死并写 `do not add, remove, move or redesign`，等于把重绘幅度按到 0。
3. **交代其余参考图职责**：`Images 2–4 are STYLE ONLY — ignore their composition entirely.`（Fal 原句；solarsystem3d 同义中文：`若有提供参考图片，仅参考其材质､色彩与氛围，不複製其他空间的格局`）
4. **空间清点 + 光/材质/焦点写成可核对的事实**（见 §3）
5. **收尾介质行 + 自检句**：
   `Live-action realism. Include subtle film grain, slight sensor noise, mild lens softness, very slight chromatic aberration, soft bloom on small highlights, and natural imperfect real-camera rendering.`（Flick 每条 prompt 末尾原句）
   `overlaid at 50% on image 1, no double edges on ...`（Fal 自检句，实测能提高贴合度）

另外两条**白模专用防串味句**：
- `The mannequins and boxes in Image 1 are only position markers: do not draw any mannequin, flat plastic white-model shading...`（memoryoffish）
- `图 1 仅作为姿态、身高与体型围度的结构参考，将整个白模彻底渲染为有血有肉的真实人物……不残留任何灰色雕塑材质、深灰打底或黑色关节线`（jxxy 资产卡实测）
- `消除三维软件线框黑边，转化为真实物理材质倒角接缝与自然建筑摄影照片`（nanoai，针对 SketchUp 白模带边线的情况）

---

## 3 「像被拍摄而不是被渲染」的具体写法（Flick / kompozy / genimagepro / aitoolsguidebook 交叉）

- **光**：写「主光来自哪、打到什么、什么留在暗部、有没有小灯具」——Flick：`The main light source is cool gray-white natural daylight from an overcast sky... Timber edges ... receive brighter cool light. Deeper work areas, spaces beneath the roof, ... remain distinctly darker.` 原文还用了 `One work area contains a very small oil lamp. The lamp creates only a small local pool of warm light`。
  - 通用共识（kompozy）：AI 图「像 AI」的头号原因是**平、匀、无影的默认棚光**；写方向、硬度、光比。
  - 反例禁用词（aitoolsguidebook）：`studio lighting / perfect lighting / three-point lighting` → 换 `available natural light`、`window light only`、`motivated practical lamps`。
  - genimagepro：真照片有暗区、曝光不匀、阴影；要求「每处都完美打光」会得到商业 CGI。
- **材质要写「经历过什么」**：Flick：`The wood has been exposed to damp air ... natural wear, slight warping, small cracks, repeated repair marks, and reinforcement pieces of slightly different ages.` 并且**用排除式短语**：`rather than fresh bright silver`、`remain distinctly darker`。
- **去 CG 词库**（aitoolsguidebook，2026-06 共识）：把 `octane render / unreal engine / blender / 3d render / ray tracing / pbr / subsurface scattering / hyperrealistic / 8k / masterpiece / cinematic 4k` 从 prompt 里删掉；它们在高频出现在 3D 渲染图描述里，会把图拉回 CGI。加相机/胶片锚：`35mm film photograph, RAW photo, Kodak Portra 400, documentary style, candid shot`。
  - 注意：我们上一轮 prompt 没有这些禁忌词，但也没有真实相机/胶片型号（只有 `35mm cinema prime lens`）；而且 `photorealistic live-action cinema still` 这类抽象词在强大 CG 参考前权重极低（aitoolsguidebook：光写 photorealistic / 8k 不行）。
- **镜头/光学的最后一行**：Flick 强调「restrained finishing details, not a substitute for lighting and materials」；颗粒放在光与材质之后、整片统一复用。
- **必须显式写「把占位低模换成真东西」**：Lovspark 实测：提示词写了「把低多边形树换成成年乔木，草坪是真实不平整的草」，成图才换；不写就保留。我们上一轮的树冠纸片、后山三角松、卡通脊兽，白模里若还是那个形状，模型会老实继承——**必须在白模阶段删掉/替换，或在 prompt 里点名替换**。
- **你没写的地方它会自己补**（Lovspark）：「没提地面，它可能加平台或绿化；要嘛把场地写清楚，要么写『地面按模型保持不变』」。

---

## 4 白模本身怎么准备（各家实测的共识与分歧）

**共识**
- **必须是无材质、无自发光、无彩色材质的素模**：flat grey/white 材质，靠 AO/形体明暗显体积；不要玻璃、不要发光灯笼、不要彩色贴图、不要人偶塑料高光（memoryoffish、Evolink、fal：`flat grey values to separate elements by tone`，`deliberately ugly... pure motion information`）。
- **白模要干净、轮廓清楚，不要导览线/操纵器/网格/线框黑边**（dreamega、nanoai）。若用 SketchUp/Workbench，关掉边线或明写「消除线框黑边」。
- **相机与构图是白模唯一要拍对的东西**；Fal 的硬规则值得抄：首帧必须清晰看到每个关键元素；一镜一个可读的镜头意图；主体在所有镜头可见；物理运动。
- **分辨率**：白模底图不低于最终输出需求；nano-banana 1K 输出 1344×756，细节（织纹/颗粒/微材质）会被压掉。公开实测常用 2K（Evolink 2720×1530；ImageGPT 2K；gptimagehub 1K 起草 → 2K/4K 定稿）。**1K 只适合选方案，定稿应 2K+**。

**分歧（建议做 A/B 消融）**
- Fal 用「deliberately ugly」的平灰盒（几乎无光影），靠 prompt 给光和材质 → 适合纯构图锁。
- Flick / Evolink 用「Soft ambient shading / 灰模」带 AO 与体积感 → 模型对体积理解更好。
- 我们的前一轮数据（源→01 庭院分块亮度相关 0.9996）：**i2i 会继承亮度布局**。所以若白模带真实单太阳硬光与檐下压黑，这种高对比影调会被带进成图；若白模是平 AO 灰模，模型要从零给光，风险是回到均匀补光。→ 建议 **白模用「单一太阳硬光 + AO」**，并另出一版「平灰素模」做 A/B。
- Codex 上轮建议：太阳角直径 0.53°–1.0°、高度角 25°–40°、方位侧前/侧后 50°–80°、AgX 先试 Base/Medium High Contrast、曝光按受光石阶和红柱高光留层次；**先三版对比（High / Medium High / Base）**。这一条与公开做法不冲突，可直接用。

---

## 5 最重要的一条：白模 + 「真实感参考图」的多参考配方

Fal 已验证流程（33 个关键帧、132 段视频的同源做法）：**Image 1 = 白模首帧；Image 2–4 = 3 张已验证的「真实感参考」（车、火车、环境，各约 10 张候选里挑出）；prompt 写明 IMAGES 2–4 只供风格、忽略其构图。**
- 环境参考图本身是用 nano-banana-pro 文生图生成的「同一时期/同一光线/同一胶片」的参考——不是随便找的图；然后「同一段 Style Block 逐字复用」贯穿全项目。
- Flick 的 16 分钟实拍片：白模布局用 GPT Image 2，终帧用 Nano Banana Pro；**每个角色再给一张独立参考（一图一职）**；最终 903 张终帧里挑。
- 画幅陷阱：`edit model matches the MAJORITY aspect of its inputs`——参考图若是 16:9、白模若是 2.39:1，会被参考图拉走；**所有参考图必须裁成与白模完全相同的宽高比**（Fal 因此浪费一整轮）。
- 反面：solarsystem3d「参考图仅作材质、色彩与氛围，不复制其布局」；Evolink 实测 Nano Banana 3 用 1 张灰模首帧 + 文本出 2K，海平线/护栏走向与 Blender 首帧基本一致，但**模型会新增行李架改变了车顶轮廓**——参考也会被「改进」。

**对我们的含义**：上一轮我们每张图只有 1 张 CG 源图，模型唯一风格锚就是那张 CG；而白模方案里「Image 1 白模 + Image 2–3 真实古寺/古装电影实拍静帧（裁 16:9）」才同时给了几何与实拍锚。最值得先测这一条。

---

## 6 模型选择与参数（公开实测）

- **fal 同场对比（白模→实拍）**：Nano Banana Pro = 指令遵循最好、多图条件最顺（默认）；**Seedream 5.0 Pro = 「raw photoreal push」最强**（把方块几何推得最远像老照片），但要用自然语言写透视、必须显式给 `image_size` 否则自动构图；GPT Image 2 = 世界知识与情境最强；FLUX.2 klein 9B = 开源、快、适合批量 20–40 张海选。
- **Nano Banana 3 实测**：更保原视角/构图（胜 GPT Image 2.5 在草图/3D 模型渲染场景）；支持最多 14 张参考图、原生 8K；「自然光、真实肤质、纪实风格」是官推强项（gptimagehub）；但早期测试者认为 2.1 的写实近脸更自然（同上）。
- **老款/便宜款对白模易漂移**：Lovspark 实测 Nano Banana 2 给白模「加泳池、改平面轮廓」，而 Pro 保留了体量和机位 → 白模锁几何要选更强/更新的模型。
- **关键帧批量与验收（Fal）**：每镜 20–40 张候选、4 张一批；自动边缘检测 + PSNR 排序（镜像/白模型，≥17 好）；人工看「候选与白模并排 + 50% 叠图」。我们自己上一轮只做 1 张/变量、拿相位/边缘相关做事后统计——**应改成先筛后定**。
- **同 seed 同 prompt 只改一个变量**（kompozy）；生成失败/被拒可重试。
- 公共实测的常见漂移（memoryoffish）：人偶姿势被照抄（T 字）；人占画面比例被放大（6%→9.5%、37%→51%）；写百分比无效，要用「画面里已有的东西当尺子」；从主帧派生的帧会把主帧物件带回；参考图里别人的配件会串到本镜人物身上。→ 我们的白模里不要把细节画死到「会被照抄的卡通形」。

---

## 7 我们上一轮 10 张为什么全落 2.3–3.4：逐条对上公开实测

| 我们上一轮 | 公开做法 | 来源 |
|---|---|---|
| 输入是带颜色、贴图、发光、AgX 压缩影调的 CG 成图 | 输入应是素模/灰模；颜色与发光由 prompt + 参考图给；不然模型只能继承 | Fal、Evolink、3dart.it、flick |
| 单图参考 | 白模 + 1–3 张真实感参考图，各司其职 | Fal、Flick、memoryoffish、solarsystem3d |
| 强锁每个构件 + `do not add, remove, move or redesign` | 只锁构图/机位/布局；材质与表面允许重写 | Fal（「编辑模型只被几何锁语言拦住」）、Flick（「改变现有对象的渲染方式，而不是到处加东西」） |
| 用「photorealistic live-action cinema still / 35mm film」等抽象词撑风格 | 写可核对的光/材质/焦点 + 具体相机胶片名；深 CM 词删掉 | Flick、kompozy、genimagepro、aitoolsguidebook |
| 白模（源 3D）里本来就有卡通脊兽、纸片叶、锯齿远山、橡皮泥苔球 | 白模里卡通几何会被原样继承；应删掉/换成真资产，或 prompt 点名替换 | Lovspark、Codex 上轮、Evolink 新增行李架 |
| 只用 1K 输出 | 1K 起草、2K/4K 定稿 | Evolink、gptimagehub、imagegpt |
| 每变量只出 1 张 | 关键帧每镜 10–40 张海选，自动评分 + 叠图验收 | Fal |
| 把「不从白模继承 CG 风格」寄望于形容词 | 实拍感来自光的物理逻辑 + 材质经历 + 参考图 + 介质后期，不来自形容词 | flick、genimagepro、aitoolsguidebook |

---

## 8 「分层改」vs「一遍出」：两种流派

- **Rerender/ReRoom 的 6 步分层法**：白模 →（1）保持体量加材质 →（2）放进环境 →（3）加人物建立尺度 →（4）加光影 →（5）加薄雾 →（6）最后加 glow。原则：**一次性只解决一个问题，避免 AI 同时改材质、背景、光影、氛围**；并且「过早加入 realistic city / night scene / crowds / cinematic atmosphere 会让模型重新设计建筑」；「过早加 glow 会让 AI 把灯当主设计特征，甚至改窗比例」。
- **Fal / Flick 的一遍出法**：白模首帧 + 风格参考 + 一条完整五段式 prompt 一次成型；失败靠「更精确的空间清点 / 裁对参考画幅 / 改 Blender 机位」，而非「prompt 写更狠」。
- 折中（我的建议）：先一遍出「材质+光」的母帧（master still），**此后所有昼夜/季节/人物变体都以这张母帧为底做二次编辑**（而不是回到 CG 源图）。Flick 的「主帧 → 派生帧」和 08 僧人实证（底图是照片时，模型保留机制反而保真实）都支持这条。

---

## 9 建议的下一轮试验（未批准，未执行；0 额度先做 3D）

**3D 端（0 credits）**
1. 渲染 `CLAY_SUN`（素模/灰白哑光 + 单一太阳硬光 + 天空，关全部灯笼/石灯/格栅透光；sun angle 0.53°、alt 25–40°、az 50–80°；AgX 先出 Base / Medium High / High 三版对比）与 `CLAY_FLAT`（平 AO 素模）两套 `middle`、`wide`、`eaves`。
2. 白模清理三处会被继承的卡通资产：远山锯齿松（改雾/删）、银杏纸片叶（改真实树冠或留空让模型补）、五脊兽（改形或此机位先放弃）。这是「白模→实拍」能否过 4.0 的前置条件。
3. 把白模视口导览线/线框关掉；输出 PNG 16:9 与最终同画幅。

**生成端（每张 30 credits，1K 试 2K 定稿）**
- 组 A（纯白模，测「去贴图」单独贡献）：`CLAY_SUN` middle + 五段式 prompt（锁构图、放开材质、写光/材质历史、收尾介质行、自检句）→ 2 张不同 seed。
- 组 B（白模 + 真实锚，测多参考）：同上 + Image 2/3 = 两张真实古寺实拍（裁 16:9、与白模同光线方向），prompt 标 `STYLE ONLY — ignore their composition`。
- 组 C（对照上轮结果）：原 `middle` 彩图 + 同新 prompt（收敛锁），验证是「白模」还是「放宽锁」起主要作用。
- 合计 6 张（180 credits）+ 2 张复用上轮 07 作对照。
- 验收（先写死，避免事后改口）：① 总控/Codex/Gemini 三方实拍分 ≥4.0；② 50% 叠图与白模无双重边（phase shift 0、边缘相关 ≥0.95）；③ 影调测量：高光截断 >0 且 p99≥0.93，白昼暗部 ≥12%，饱和度均值 ≤0.33；④ 画面无明显卡通资产残留。三组都不过 3.5 → 转路线 B（ControlNet）或路线 C（实拍底图）。

**若 2K 才能定稿**：OpenArt `nano-banana-3` 是否有 2K/更高分辨率档需先查成本（上轮只用 1K 30 credits/张；不能假设）。

---

## 10 来源清单（检索日 2026-12-28）

- Fal.ai《From clay 3d render to a real action short: a 3D-to-AI pipeline with total control》2026-07-13：https://blog.fal.ai/from-clay-3d-render-to-a-real-action-short-a-3d-to-ai-pipeline-with-total-control
- Flick《How to make realistic AI videos that don't look like AI slop: 5 fixes from a real film》2026-10：https://flick.art/blog/how-to-make-realistic-ai-videos
- memoryoffish/film-director-skill-plugin《白模转关键帧:图像模型怎么调》（gpt-image-2.6 实测）：https://github.com/memoryoffish/film-director-skill-plugin/blob/main/skills/film-director/blender-previz/refs/gpt-image.md
- michaelheina/threejs-cinematic-skill-for-agents《The AI-reference loop》：https://github.com/michaelheina/threejs-cinematic-skill-for-agents/blob/036ee2a878f27991a8a3116c3a365f62e2813811/skills/threejs-cinematic-scenes/references/ai-reference-loop.md
- Evolink《如何用 GPT-6.3 Astra + Blender 灰模预演生成电影级 AI 视频》（含 Nano Banana 3 灰模→2K 首帧实测）：https://evolink.ai/zh/blog/gpt-6-3-blender-ai-animation-workflow
- Lovspark《Nano Banana Pro 做建築渲染圖：6 組實測與提示詞》：https://lovspark.ai/zh-hant/articles/nano-banana-pro-architecture
- solarsystem3d《SketchUp 白模如何變成 AI 擬真圖? Nano Banana 五大重點》：https://www.solarsystem3d.com.tw/blog-detail/179
- ReRoom AI《如何将 3D 白模转化为逼真渲染图》（六步分层法）：https://zh.reroom.ai/tutorial/how-to-turn-3d-clay-model-into-realistic-render
- 3dart.it《Editing Images with Flux … Clay Render to Photo》2026：https://www.3dart.it/en/flux-tutorial-05-editing-en
- flowpixai《AI修效果图怎么做?室内与建筑渲染图的四步处理》：https://flowpixai.com/ai-art/ai-architecture-render-retouch.html
- ipipp《AI 3D模型如何生成建筑方案效果图》（Blender 导 depth/edge + ControlNet）：https://www.ipipp.com/html/1025/71051.html
- Kompozy《How to make AI images look less generic》2026：https://kompozy.io/how-to/make-ai-images-look-less-generic
- aitoolsguidebook《AI 图片渲染感太重像 3D：消除 CGI 塑料感》（2026-06）：https://aitoolsguidebook.com/zh/articles/ai-image-overprocessed-cg
- GenImagePro《如何让AI图片更逼真自然》《为什么AI图片看起来不真实》：https://genimagepro.com/zh/blog/如何让AI图片看起来更逼真
- nanoai《SU 白模秒出写实大片：Nano Banana 建筑渲染提示词大全》：https://www.nanoai.cn/articles/nano-banana-architecture-landscape-rendering-prompts
- jxxy《给 AI 生图加上确定性：4 张资产卡》（身材白模/姿态白模 + 防白模串味）：https://www.jxxy.net/ai/articles/vastxie-2130306833642557548
- gptimagehub《3D灰模转写实用餐场景》（Seedream 5.0 Lite）：https://www.gptimagehub.com/zh-CN/library/realistic-dining-scene-from-3d-blockout
- gptimagehub《Nano Banana 3 模型指南》：https://www.gptimagehub.com/zh-CN/models/nanobanana3
- imagegpt《Nano Banana 3 使用教程：建筑渲染中保持相机视角》：https://imagegpt.org/zh/blog/nano-banana-3-shiyong-jiaocheng
- arminkao《拿 Blender 當線稿:運鏡不用抽卡》（Seedance 2.5 灰模运镜）：https://tools.arminkao.com/research/blender-lineart.html
