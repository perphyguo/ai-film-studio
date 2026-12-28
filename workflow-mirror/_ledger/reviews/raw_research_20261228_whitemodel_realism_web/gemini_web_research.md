# 独立联网调研报告：基于「详尽 3D 白模」获取实拍电影静帧质感（避开 CG / 动画感）

> **调研范围与证据分级说明**
> - 本报告为纯只读联网检索成果，未写入任何项目文件、未调用生图接口。
> - 每条关键结论标注出处性质与证据等级：**[官方/论文]**（模型厂商文档、arXiv 技术报告）、**[社区实证]**（含实图/参数复现的论坛帖、开源节点讨论）、**[教程/经验]**（公开工作流教程与行业文章）。
> - 凡公开渠道未查到可靠对照实证的环节，均直接标注「未找到公开可靠来源」。

---

## 核心结论（先行）

1. **为什么「彩色 Cycles 成图 → 单图参考 `nano-banana-3`」必然锁死在游戏 CG / 动画感？**
   - 图生图与多模态编辑模型会强继承输入图的**色彩分布、微表面反射规律与光影频率**。当输入是「全彩 Cycles 渲染」时，模型看到的先验是「带均匀材质、锐利计算机倒角、无光学色散与无脏污的 3D 渲染像素」，于是只在原 CG 材质上做高光锐化或局部微调，即便提示词写满 `35mm film, halation, worn stone`，也难以推翻原图的高置信度 CG 像素先验（**[社区实证]** [Reddit r/comfyui 讨论](https://www.reddit.com/r/comfyui/comments/1jt1bcc/whats_the_best_current_technique_to_make_a_cgi/)、[Chaos 官方工作流分析](https://blog.chaos.com/ai-renders-vs-traditional-renders-workflow)）。
2. **「详尽白模」只是入场券，真正破除 CG 感要靠三件事叠加**：
   - **去 CG 像素污染**：用**中性灰白模（带定向日光 + 轻度 AO）**或直接用 **Depth / Lineart / Material ID 通道**替代彩色渲染，把「几何与光向」交给 Blender，把「材质微瑕疵与光学成像」完全交还给图像模型（**[教程/经验]** [ArchiVinci 白模指南](https://www.archivinci.com/blogs/what-is-clay-rendering)、[Sandner 3D-to-SD 教程](https://sandner.art/how-to-render-blender-3d-models-in-stable-diffusion/)）。
   - **引入「真实实拍锚图（Material / Photo Anchor）」做多图联合条件**：只喂白模 + 文本，Nano Banana / GPT-Image / Flux 仍容易滑向「建筑效果图 / 虚幻引擎 CG」；**同时输入 1 张几何白模 + 1–2 张同光线/同年代的真实古寺实拍照片**（只借材质、颗粒、光比与色彩科学），是目前社区最稳定跨过「CG 恐怖谷」的做法（**[官方/论文]** [Gemini 图像生成官方文档](https://ai.google.dev/gemini-api/docs/image-generation)、[Google Cloud Nano Banana 提示词指南](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana)）。
   - **剔除「CG 毒词」并避免「粉红大象」否定句**：提示词里删掉 `8k, photorealistic, cinematic, hyper-detailed, masterpiece` 等会激活 CG/商业渲染先验的词；在 Gemini / Flux 等自然语言模型中，不要写 `ignore the clay render / no 3D render`，而要用**正向物理成像语言**（胶片型号、实拍镜头焦段光圈、具体风化脏污分布、不完美光比）覆盖潜空间（**[官方/论文]** [Gemini 官方最佳实践：Semantic Negative Prompts](https://ai.google.dev/gemini-api/docs/image-generation)、[arXiv 2404.15154 扩散模型否定词反噬研究](https://arxiv.org/html/2404.15154v2)）。
3. **后期介质（胶片颗粒、Halation、色散、调色）不是救命稻草**：Dehancer / DaVinci Resolve 只能完成「最后 10%–15% 的光学胶合」；如果底层材质频段与光照仍是塑料/游戏感，重手加颗粒和红晕只会变成「套了复古滤镜的 CG」（**[教程/经验]** [Dehancer 官方文档](https://www.dehancer.com/shop/davinci-resolve)、[VFX Halation 剖析视频](https://www.youtube.com/watch?v=ma1g9_W6hNY)）。

---

## 一、行业与社区的真实做法（按模型 / 工具拆解）

> 注：经检索，目前**未找到公开可靠来源**对「中国古建筑详尽白模 → 实拍电影静帧」做过跨模型盲测对比；以下汇总来自建筑可视化（ArchViz）、影视概念与 AI 社区公开的「3D 白模/灰模转实拍」实测与官方文档。

| 模型 / 工具 | 典型输入与是否多图 | 提示词与参数核心 | 实拍感表现 | 常见失败模式 | 主要来源与性质 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Nano Banana / Gemini 图像系列**（`gemini-2.5-flash-image` / `gemini-3-pro-image` / `gemini-nano-banana-2.1` / OpenArt `nano-banana-3`） | 支持**多图输入**：官方文档注明 `2.5-flash-image` 最佳 ≤3 张，`3-pro-image` 支持 5 张高保真（最多 14 张），`2.1/3.1` 支持多主体与多物体组合；OpenArt 同样开放多参考图角色分工 | 自然语言叙事式指令（拒绝关键词堆砌）；**明确指定「图 1 提供严格几何/透视/构图，图 2 提供真实摄影材质/光影/胶片颗粒」**；支持原生 2K/4K 输出与多轮对话局部修材质 | 几何保持力极强、语义理解（能区分屋檐/香炉/石阶并分别赋予材质）居第一梯队；配合实拍锚图后极易出电影静帧感 | ① 单图只喂白模易出「干净建筑渲染图」；② 喂彩色 CG 图会锁死 CG 质感；③ 多图未明确角色分工时，图 2 构图会污染图 1 机位 | **[官方]** [Gemini API 图像生成文档](https://ai.google.dev/gemini-api/docs/image-generation)、[Google Cloud 提示词指南](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana)、[DeepMind Nano Banana](https://deepmind.google/models/nano-banana/)；**[平台]** [OpenArt Nano Banana 3](https://openart.ai/ai-model/nano-banana-3/)、[OpenArt 2.1 综述](https://openart.ai/blog/nano-banana-2-1-overview/)；**[社区实证]** [Reddit r/nanobanana 3D 转实拍帖](https://www.reddit.com/r/nanobanana/comments/1i3g124/what_is_the_best_prompt_for_nano_banana_pro_to/) |
| **FLUX 生态：FLUX.1 Depth + FLUX.1 Redux / FLUX.1 Kontext** | **路线 A（ComfyUI 本地）**：Blender 深度图（或白模提取 Depth/Canny）+ 实拍锚图走 Redux；<br>**路线 B（Kontext）**：单图或多图上下文编辑 | Depth 负责锁结构；**Redux 必须大幅压低权重至 `0.04–0.15`**（配合 `KJNodes` 或 `AdvancedRefluxControl`），否则会直接覆盖文本和结构；Flux Guidance `3.5–5.0`；Kontext 采用 `[保留锚定]+[目标材质替换]+[摄影介质]` 公式 | **本地可控性天花板**。纯 Depth 通道完全不带白模 RGB 像素污染，配合胶片摄影 LoRA（权重 `0.3–0.5`）极易脱离 CG 感 | ① 默认 `Apply Style Model` 权重 `1.0` 时完全忽略提示词并照搬锚图构图；② 深度图权重过高（`1.0` 全程）会让表面纹理显得生硬、缺乏真实做旧边缘 | **[官方/论文]** [BFL FLUX.1 Tools（Depth/Redux）](https://bfl.ai/blog/24-11-21-tools)、[BFL FLUX.1 Kontext 博客](https://bfl.ai/blog/flux-1-kontext)、[Kontext 官方文档](https://docs.bfl.ml/kontext/kontext_overview)、[Kontext 技术报告 arXiv:2506.15742](https://arxiv.org/html/2506.15742v1)；**[社区实证]** [ComfyUI Redux 降变体讨论](https://www.reddit.com/r/comfyui/comments/1gxfa55/flux_redux_reduce_variation/)、[AdvancedRefluxControl GitHub](https://github.com/kaibioinfo/ComfyUI_AdvancedRefluxControl) |
| **Seedream 4.0 / 4.5（字节 / 即梦）** | 原生统一 DiT + VLM 架构，支持**多图参考（最多 10+ 张）**与多轮编辑，支持原生 2K/4K | 可同时传「白模图 + 材质/摄影风格参考图 + 局部古建细节图」，适合中式古建语境（中文与东方建筑先验较强） | 空间结构保持度高、原生 2K/4K 细节锐利，对中式瓦片、木构、彩绘风化理解往往优于部分欧美模型 | 在单图无锚图时同样容易偏「精修商业棚拍 / 宣传片感」，需要通过实拍锚图压低光滑度与饱和度 | **[官方/论文]** [ByteDance Seedream 4.0](https://seed.bytedance.com/en/seedream4_0)、[Seedream 4.5](https://seed.bytedance.com/en/seedream4_5)、[Seedream 4.0 技术报告 arXiv:2509.20427](https://arxiv.org/abs/2509.20427)；**[社区实证]** [Reddit Seedream 4 vs Nano Banana 实测](https://www.reddit.com/r/singularity/comments/1nf5b3a/seedream_4_vs_nano_banana_on_editing_with_examples/) |
| **GPT-Image 系列（OpenAI）** | 单图或多图参考上传（SketchUp/Blender 线框、白模 + 实拍参考） | 偏向建筑师式分区域材质指令；推理能力强，能严格执行窗口、台阶数量与比例 | 几何与体块保真度极高（有建筑工具评测称其体块像素保持率领先），适合精准建筑方案可视化 | 画面默认偏向「干净的商业/建筑效果图」与轻微偏暖磨皮质感，电影实拍颗粒感与沧桑感默认弱于 Midjourney/Flux，需强摄影锚图矫正 | **[测评/教程]** [Fenestra：ChatGPT Render vs Nano Banana 3 建筑对比](https://www.fenestra.app/blog/chatgpt-render-vs-nano-banana-3)、[Artificial Analysis 图像编辑榜](https://artificialanalysis.ai/image/leaderboard/editing) |
| **Midjourney（Web Editor Retexture + `--sref` + `--raw`）** | Web 端 **Retexture** 上传白模为结构底图 + `--sref [实拍照片URL]` 做质感锚定 | 必须开 **`--raw`** 抑制默认美化插画味；`--sw 100–350` 控制实拍锚图强度；文本侧重胶片/自然光/风化 | **影调、空气透视、自然杂乱感与胶片实拍氛围公认极强** | **几何漂移最严重**：Retexture 倾向于「创意重译」，容易篡改古建飞檐数量、栏杆节数、香炉造型，难以满足严格 3D 机位/连续镜头资产锁定 | **[官方]** [Midjourney Editor 文档](https://docs.midjourney.com/hc/en-us/articles/32764383466893-Editor)、[Edit Model / Retexture 文档](https://docs.midjourney.com/hc/en-us/articles/48495453462797-Edit-Model)、[Style Reference 文档](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference)；**[社区实证]** [Reddit 白模进 MJ Retexture 实测](https://www.reddit.com/r/midjourney/comments/1k6ythq/take_white_box_image_and_render_it_out_in_mj/)、[Reddit `--raw` 写实讨论](https://www.reddit.com/r/midjourney/comments/1b6uq1z/how_do_you_get_super_realistic_images_like_these/) |
| **Stable Diffusion (SDXL) + ControlNet + IP-Adapter Plus** | Blender 导出原生 **Depth（Mist Pass）+ Lineart/SoftEdge** 进 ControlNet（Preprocessor 设为 `None`）+ 实拍照片进 **IP-Adapter Precise Style Transfer** | ControlNet 权重 `0.75–0.95`，**`end_percent` 设为 `0.60–0.75`**（后半程放开让模型长出真实瑕疵）；IP-Adapter 用 **`style transfer precise`**，权重 `0.4–0.7`；img2img 时 `denoise 0.55–0.75` | 搭配实拍写实系底模（而非动漫/插画底模）时可高度可控且零云端成本 | ① 传统 SDXL 对复杂中式古建（斗拱、碑刻）语义理解弱于 Nano Banana / Seedream / Flux；② IP-Adapter 权重过高会产生构图渗漏（Layout Bleed） | **[开源/文档]** [ComfyUI_IPAdapter_plus GitHub](https://github.com/cubiq/comfyui_ipadapter_plus)、[Precise Style Transfer 讨论 #607](https://github.com/cubiq/ComfyUI_IPAdapter_plus/discussions/607)、[IPAdapterPreciseStyleTransfer 节点文档](https://comfy.icu/node/IPAdapterPreciseStyleTransfer)；**[社区实证]** [Reddit r/archviz 本地 8K 白模工作流](https://www.reddit.com/r/archviz/comments/1xysq3k/testing_a_local_ai_workflow_up_to_8k_to_turn/)、[Sandner Blender-SD 教程](https://sandner.art/how-to-render-blender-3d-models-in-stable-diffusion/) |
| **Krea AI / Magnific AI（Relight / Style Transfer / Creative Upscaler）** | 白模先经首轮生成（或直接进 Magnific Style Transfer / Relight）→ 再做高精度纹理增强/放大 | Magnific 侧重 Precision vs Creativity 平衡；Style Transfer 传实拍参考图；Relight 用参考光图或方向光重打光 | Magnific 的微表面高频纹理（青苔、石材毛孔、木纹剥落）增强能力极强，常被当作白模出图后的「第二道实拍化精修」 | ① **高 Creativity 下几何幻觉严重**，直边变波浪、建筑构件被瞎改；② 若原白模阴影与 Relight 光向冲突，会出现「双阴影」；③ 逐帧用于视频必然严重闪烁 | **[教程/经验]** [YouTube：Blender Clay → Magnific/AI 流程与局限](https://www.youtube.com/watch?v=YB5Jp9_WN78)、[Chaos AI vs 传统渲染局限分析](https://blog.chaos.com/ai-renders-vs-traditional-renders-workflow) |

---

## 二、跨过「CG / 动画感」的关键变量

### 2.1 为什么白模比彩色渲染更容易出实拍？白模自身怎么渲？
- **核心机理（彩色渲染的「CG 像素锚定效应」）**：全彩 Cycles 渲染自带完美的程序化贴图、均匀粗糙度与无色散锐利边缘，模型在编码参考图时，会将其判定为「已完成渲染的 3D 动画/游戏画面」，因此倾向于保留其渲染器画风。白模抹除了错误/偏 CG 的色彩与反射信息，迫使模型从「真实世界照片分布」中重新生成表面微结构（**[社区实证]** [Reddit r/comfyui](https://www.reddit.com/r/comfyui/comments/1jt1bcc/whats_the_best_current_technique_to_make_a_cgi/)、[ArchiVinci](https://www.archivinci.com/blogs/what-is-clay-rendering)）。
- **白模本身的打光方式（至关重要）**：
  - **纯平 Workbench / 无方向光纯 AO**：优点是边缘清晰；缺点是**缺少太阳光矢量**，AI 不知道主光从哪来，容易乱打「平光」或「棚拍柔光」，导致画面像塑料微缩模型（**[教程/经验]** [ArchiVinci](https://www.archivinci.com/blogs/what-is-clay-rendering)）。
  - **带真实定向日光（Sun / Nishita Sky）+ 适度环境天光 + 轻度 AO**：社区公认的最佳白模输入。它已经为画面确立了符合真实物理的明暗交界、长投影与体块遮蔽，同时不锁死材质贴图；模型只需顺着光影方向「长出」真实材质（**[教程/经验]** [ArchiVinci](https://www.archivinci.com/blogs/what-is-clay-rendering)）。
  - **避坑**：白模材质切忌纯白 `RGB(1,1,1)` 或低粗糙度高光（容易过曝死白或像瓷器），推荐 **50%–70% 中性哑光灰白（Roughness 0.75–0.85）**；不要开启强反光 MatCap。
- **白模走「参考图」还是「底图重绘（Img2Img）」？**
  - 在 **Nano Banana / Seedream / FLUX Kontext** 等原生多模态编辑模型中，本质都是**条件上下文输入**，不存在传统 SD 的 `denoise` 滑块；此时必须在提示词首句明确白模的角色是「结构与光影蓝图（untextured 3D clay layout reference）」，并要求**完全替换所有灰白黏土表面为真实风化材质**。
  - 在 **SDXL / Flux ComfyUI** 中，最稳的做法**不是低 denoise 的 Img2Img**（`denoise < 0.4` 会锁死白模塑料感），而是 **Text2Img + ControlNet（原生 Depth/Lineart）**，或 **Img2Img `denoise 0.65–0.85` + ControlNet `end_percent 0.60–0.70`**（**[社区实证]** [Sandner 教程](https://sandner.art/how-to-render-blender-3d-models-in-stable-diffusion/)）。
- **分辨率与裁剪**：输入白模的画幅比例必须与目标输出（如 16:9）**严格一致**，避免模型因裁切/补边破坏透视；分辨率建议至少 **1920×1080（或 2K）** 输入，否则古寺栏杆、瓦垄、灯笼流苏等高频结构会糊成一片，诱发 AI 涂抹感。

### 2.2 真实摄影锚图（Style Reference / Material Anchor）怎么用？
- **要不要上传真实照片？强烈建议上传。**
  单靠文本很难让模型精确校准「1990年代/当代国产实拍古装电影的真实光学质感 vs 虚幻引擎5古风CG」的细微分布边界；一张真实摄影照片可以直接在视觉特征空间里锁死**宽容度、暗部抬升、色温偏移、空气雾气、颗粒形态与材质脏污频率**（**[官方]** [Gemini 多图风格迁移文档](https://ai.google.dev/gemini-api/docs/image-generation)、[Midjourney `--sref` 文档](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference)）。
- **选什么样的实拍锚图？（决定成败）**
  1. **必须是真相机实拍电影剧照或纪实建筑摄影**（例如真实古寺实景外拍、华语实拍古装电影剧照、35mm 胶片建筑实拍），**绝对不能用 AI 生成的「写实图」或游戏截图当锚图**（否则会叠加 AI/CG 味）。
  2. **光线时段与天气尽量与白模日光一致**：白模是低角度侧逆光，实拍锚图就选低角度侧逆光或阴天散射光，避免「锚图光向 vs 白模投影方向」打架。
  3. **材质语汇同源**：包含真实的灰瓦青苔、风化木柱掉漆、起灰石阶、香炉铜锈、真实树叶透光——哪怕构图完全不同，材质微频段也能被模型准确迁移。
- **两图冲突（构图渗漏 / 视角偏移）怎么解？**
  - **Nano Banana / Seedream / GPT-Image**：在提示词中用**显式索引隔离职责**——例如：`"Image 1 is the strict 3D structural and camera blueprint (preserve 100% of its geometry, perspective, object placement, and shadow direction). Image 2 is ONLY a photographic medium, color science, and weathered material texture reference (ignore all layout, buildings, and objects in Image 2)."`（**[官方]** [Gemini 多图组合示例](https://ai.google.dev/gemini-api/docs/image-generation)）。
  - **ComfyUI（SDXL）**：使用 `ComfyUI_IPAdapter_plus` 的 **`IPAdapter Precise Style Transfer`**（或 `weight_type = style transfer precise`），权重 `0.4–0.65`，并可延后 `start_at = 0.1–0.2`，避开潜空间早期构图决定阶段（**[社区实证]** [cubiq GitHub 讨论 #607](https://github.com/cubiq/ComfyUI_IPAdapter_plus/discussions/607)）。
  - **ComfyUI（Flux）**：用 `FLUX.1 Depth` 锁结构 + `FLUX.1 Redux` 传实拍锚图时，必须通过 `ComfyUI-KJNodes`（`Style Model Apply Advanced`）或 `ComfyUI-AdvancedRefluxControl` 将 Redux 强度压至 **`0.04–0.15`**（**[社区实证]** [Reddit r/comfyui Redux 讨论](https://www.reddit.com/r/comfyui/comments/1gxfa55/flux_redux_reduce_variation/)、[ReduxPromptStyler 文档](https://comfy.icu/node/ReduxPromptStyler)）。

### 2.3 提示词结构：哪些有效？哪些有害？要不要写 `ignore the clay render look`？
- **不要写 `ignore the clay render look` / `no CGI` / `not a 3D render` 在正向提示词里！**
  - **依据**：Google 官方 Gemini 图像生成指南明确提出要使用 **「Semantic Negative Prompts（语义负向提示词）」**——不要写 `"no cars"`，而要正面描述 `"an empty, deserted street"`（**[官方]** [Gemini Best Practices](https://ai.google.dev/gemini-api/docs/image-generation)）。学术界亦验证了文本到图像模型中的**「粉红大象悖论 / 否定词反噬效应」**（**[论文]** [arXiv:2404.15154](https://arxiv.org/html/2404.15154v2)）：在自然语言指令里提及 `clay render`、`3D render`、`CGI`，会激活对应的视觉先验 token，反而增加残留灰模或 CG 感的概率。
  - **正确替代写法**：需要指代图 1 时，称其为 `"the architectural layout and camera framing of Image 1"`，并正面下达转化指令 `"rendered as a raw, unretouched 35mm on-location motion picture still"`；仅在支持独立负向框的模型（如 SDXL Negative Prompt、Midjourney `--no`）中才放 `3d render, cgi, unreal engine, clay, plastic`。
- **社区公认「有害/易触发 CG 感」的毒词（务必删除）**：
  - `photorealistic`, `hyper-realistic`, `8k`, `4k`, `UHD`, `ultra-detailed`, `masterpiece`, `best quality`, `cinematic lighting`, `epic`, `unreal engine`, `octane render`, `ray tracing`, `flawless`。这些词在训练集中高度绑定于 CG 作品站（ArtStation）、游戏宣传图与过度磨皮的商业图（**[社区实证/教程]** [Reddit r/midjourney 写实讨论](https://www.reddit.com/r/midjourney/comments/1b6uq1z/how_do_you_get_super_realistic_images_like_these/)）。
- **社区公认「有效拉向实拍」的正向物理词**：
  - **成像载体与镜头**：`captured on ARRI Alexa / 35mm Kodak Vision3 500T motion picture film`, `vintage Cooke Panchro / 35mm anamorphic prime lens`, `on-location film still`, `unedited camera plate`, `subtle chromatic aberration at frame edges`, `natural lens falloff`。
  - **打破几何与材质完美度（古寺最关键）**：`uneven hand-laid grey clay roof tiles with slipped and chipped edges`, `patchy moss and lichen in crevices`, `water stains and soot streaks on weathered stone steps`, `peeling faded vermilion lacquer revealing dry cracked timber grain`, `oxidized bronze patina with ash residue`, `wind-scattered dry leaves and fine dust in corners`, `irregular organic foliage`。
  - **真实光比与空气感**：`natural overcast diffused daylight` 或 `low-angle afternoon sun with realistic atmospheric haze`, `lifted imperfect shadows (not crushed black)`, `gentle highlight roll-off`, `subtle incense smoke drifting across light shafts`。

### 2.4 模型选择（对比帖与榜单证据）
- **公开榜单参考**：截至目前，[Artificial Analysis Image Editing Leaderboard](https://artificialanalysis.ai/image/leaderboard/editing) 与 [Open-Weights Editing Leaderboard](https://artificialanalysis.ai/image/leaderboard/editing/open-weights)（**[官方基准平台]**）中，闭源编辑第一梯队长期由 **GPT-Image 系列、Google Nano Banana 系列（2.1 / 3 / Pro）、ByteDance Seedream 系列（4.0 / 4.5 / 5.x）与 FLUX Kontext** 占据；开源本地可控生态则是 **FLUX.1（Dev / Depth / Kontext）** 绝对领先。
- **针对「中国古寺白模 → 实拍电影静帧」的适配排序（综合社区实测）**：
  1. **Google Nano Banana（2.1 / Pro / 3）多图模式**：推理与几何锁定极稳，只要**改用白模 + 实拍锚图双图输入**，就能摆脱你们上一轮单图全彩 Cycles 锁死 CG 的问题（**[官方/社区实证]** [OpenArt Nano Banana 3](https://openart.ai/ai-model/nano-banana-3/)、[Fenestra 评测](https://www.fenestra.app/blog/chatgpt-render-vs-nano-banana-3)）。
  2. **ByteDance Seedream 4.5（多图参考）**：在中式古建语境（青砖灰瓦、木构榫卯、香炉灯笼）的真实文化先验与原生 2K/4K 锐度上表现突出，社区有大量「Seedream 4.5 + Nano Banana Pro」混用工作流（**[社区实证]** [Reddit Seedream vs Nano Banana](https://www.reddit.com/r/singularity/comments/1nf5b3a/seedream_4_vs_nano_banana_on_editing_with_examples/)、[Reddit 混合工作流讨论](https://www.reddit.com/r/AgentsOfAI/comments/1p2hcfb/is_combining_seedream_45_and_nano_banana_pro_the/)）。
  3. **ComfyUI + FLUX.1 Depth（原生深度图）+ FLUX.1 Redux（实拍锚图）+ 摄影 LoRA**：完全绕过 RGB 像素污染，最适合需要大批量固定机位出图且有本地显卡的团队（**[官方/社区实证]** [BFL Tools](https://bfl.ai/blog/24-11-21-tools)、[Reddit r/comfyui](https://www.reddit.com/r/comfyui/comments/1gxfa55/flux_redux_reduce_variation/)）。
  4. **Midjourney Retexture + `--sref` + `--raw`**：质感最像真电影，但几何易漂移，仅适合做「气氛锚图（再反喂给 Nano Banana/Flux）」或对几何容忍度高的空镜（**[社区实证]** [Reddit r/midjourney](https://www.reddit.com/r/midjourney/comments/1k6ythq/take_white_box_image_and_render_it_out_in_mj/)）。

### 2.5 后期介质（颗粒、Halation、镜头像差、调色）的位置与上限
- **正确位置**：永远放在整条链路的**最后一步**（AI 出图定稿之后），用于**统一多镜头的摄影机色彩科学**、柔化 AI 生成高频边缘的数字锐度、提供真实动态范围肩部滚落（Highlight Roll-off）（**[教程/经验]** [Dehancer](https://www.dehancer.com/shop/davinci-resolve)）。
- **硬上限（不能解决的问题）**：
  1. **救不了几何与微材质塑料感**：如果屋瓦太整齐、石阶无积灰与崩边、树木呈规则球团状，加再重的 35mm 颗粒也只是「带噪点的 3D 动画」（**[教程/经验]** [VFX Halation 分析](https://www.youtube.com/watch?v=ma1g9_W6hNY)）。
  2. **警惕「AI 假颗粒 + 后期真颗粒」双重叠加**：如果提示词已经让 AI 画出了粗糙伪颗粒，再套重度 Dehancer 颗粒与 Halation，会导致画面发脏、出现「廉价复古 MV 感」；正确做法是让 AI 输出干净自然的胶片质感，后期仅施以**微弱颗粒（10%–20%）、轻微边缘色散（0.5–1px）与克制的暗部抬升/色调统一**。

### 2.6 关键参数参考表
- **云端多模态模型（Nano Banana / Seedream / GPT-Image）**：
  - **分辨率**：优先用 **2K**（1K 在复杂古建场景中瓦片、栏杆、树叶像素不足，极易糊成绘画/动画感；OpenArt/Gemini 官方均已支持 2K/4K，见 [Gemini 文档](https://ai.google.dev/gemini-api/docs/image-generation)）。
  - **OpenArt `nano-banana-3` 内部强度/seed 参数**：**未找到公开可靠来源**证实 OpenArt 后台对 `nano-banana-3` 的 `image2image` 做了何种隐式强度映射；若 OpenArt 单图接口不支持独立双图角色权重，建议直接测试**支持多图上传的入口**（OpenArt Multi-Reference / Google AI Studio / Gemini API）或切换 Seedream 4.5 / Flux。
- **本地 ComfyUI（Flux / SDXL）**：
  - ControlNet Depth 权重：`0.75–0.90`，`start_percent = 0.0`，`end_percent = 0.60–0.70`（后 30%–40% 放手生成真实表面做旧与边缘微破损）。
  - Img2Img Denoise（若用白模作底图）：`0.65–0.85`（纯白模需高重绘，否则透出灰泥味）。
  - IP-Adapter `style transfer precise` 权重：`0.45–0.65`；Flux Redux 权重：`0.04–0.15`。
  - **固定 Seed**：用于同机位换材质/调时间变量的 A/B 对照测试；一旦确认配方有效，再用不同 seed 抽卡选最优物理细节。

---

## 三、「白模保几何 + 真实照片供材质」与 3D 多通道（Depth / Lineart / Material ID）深度拆解

### 3.1 社区验证过的 3 种组合模式
1. **双图上下文直出（云端最省事）：`[Blender 灰白模] + [实拍古寺电影锚图] → Nano Banana / Seedream 4.5`**
   - 白模给透视、体块、光影方向；实拍锚图给色彩科学、曝光宽容度、微表面纹理频段。
   - **可选加挂第 3 张图（Material ID / 彩色语义分区图）**：如果古寺元素太多（琉璃瓦 vs 灰瓦、红柱 vs 原木柱、青石阶 vs 夯土地），可在 Blender 额外导出一张**扁平色块分区图（Color Blockout / Cryptomatte 转换色块）**，在提示词里写清 `"Refer to Image 3 color zones only for material assignment: red = weathered vermilion wood, grey = mossy bluestone, yellow = brass incense burner"`（**[教程/经验]** [YouTube：Blender 多通道+Gemini 流程](https://www.youtube.com/watch?v=837kKRVKMIs)）。*注：对多模态模型，彩色分区图仅作辅助，若色块渗色进成图，应立即改回纯文字分区指派。*
2. **纯通道去噪（本地最稳）：`[Blender 原生 Mist/Depth] + [可选 SoftEdge/Lineart] + [实拍锚图 via Redux/IP-Adapter] → FLUX.1 / SDXL`**
   - **优势**：画面潜空间从纯高斯噪声起步（Text2Img），**完全不经过白模 RGB 像素编码**，根治白模塑料感/灰泥残留（**[社区实证]** [Sandner 教程](https://sandner.art/how-to-render-blender-3d-models-in-stable-diffusion/)、[Reddit r/archviz](https://www.reddit.com/r/archviz/comments/1xysq3k/testing_a_local_ai_workflow_up_to_8k_to_turn/)）。
   - **关键细节**：Blender 导出的 Depth 图本身已是精确深度，进 ControlNet 时务必把 Preprocessor 设为 **`None`**，不要让 AI 深度估计器再猜一次（**[教程/经验]** [Sandner 教程](https://sandner.art/how-to-render-blender-3d-models-in-stable-diffusion/)）。
3. **两段式解耦：`[白模] → Nano Banana/Flux 出结构准确的初稿 → [高写实摄影模型 / Magnific Precision / 低 Denoise 实拍精修]`**
   - 第一步只求几何 100% 对、大材质和光影逻辑对；第二步用低重绘（`denoise 0.25–0.35`）或 Magnific Precision + 实拍风格图，把偏干净的材质「打毛、做旧、加光学像差」（**[教程/经验]** [YouTube：Blender → AI → Upscaler 流程](https://www.youtube.com/watch?v=YB5Jp9_WN78)）。

### 3.2 四大已知坑与对应修复

| 失败模式 | 典型表现 | 根因 | 修复办法 |
| :--- | :--- | :--- | :--- |
| **1. 灰泥残留 / 材质贴不上** | 建筑还像涂了一层半透明水彩的石膏模型，远山/树叶像泥塑 | ① Img2Img `denoise` 太低；② 提示词误写了 `clay render` 触发粉红大象；③ 缺少具体风化材质词 | 提高重绘幅度（`0.70+`）或改纯 Depth 通道；删掉 `clay` 字眼；逐部位写死物理材质与做旧状态 |
| **2. 构图渗漏 / 贴纸 P 图感** | 实拍锚图里的无关屋顶/行人/电线杆被「幽灵叠加」进画面，或纹理像扁平照片硬贴在 3D 表面不随透视转折 | 锚图权重过高（Redux `>0.2` / IP-Adapter 用了 `linear` 而非 `precise`），或云端模型未明确隔离图 1/图 2 职责 | 云端在提示词首段严格声明 `Image 2 is strictly for film color, grain, and surface weathering; discard its composition`；本地改用 `style transfer precise` 或压低 Redux 权重至 `0.05–0.12` |
| **3. 双阴影 / 光向打架** | 白模有向左的长投影，成图却按实拍锚图打出向右的高光，导致「假合图」感 | 白模日光方向与实拍锚图光线/天气不一致 | **先定锚图光线，再回 Blender 旋转 Sun Lamp 角度与色温去匹配锚图**（只需 30 秒，收益极大） |
| **4. 远景与植被暴露 CG 感** | 建筑主体像实拍，但背景远山太光滑、树木呈规则复制粘贴团块 | Blender 程序化树/远山白模轮廓本身太几何化、太对称，ControlNet 全程死锁轮廓把 AI 逼成 CG 树 | ① 白模里的树与远山尽量用高随机度/不规则剪影，或留作低频远景体块；② ComfyUI 降低 ControlNet `end_percent` 至 `0.60`；③ 云端在提示词里明确允许模型对树叶剪影与远山山脊做自然有机细化（`"replace simplified foliage and mountain silhouettes with dense, irregular natural pine branches and atmospheric mountain ridges"`） |

---

## 四、白模之外的替代路线（可控机位 / 构图 → 实拍质感）

| 替代路线 | 核心原理与做法 | 优势与实证 | 代价与局限 | 来源与性质 |
| :--- | :--- | :--- | :--- | :--- |
| **路线 A：纯 3D 通道（Depth + Normal + Lineart，不喂白模图）→ ControlNet** | Blender 直接导出 Mist(Depth)、Normal、Freestyle/Lineart 与 Cryptomatte，不输出 RGB 白模，交由 FLUX.1 Depth / SDXL ControlNet Union 从纯噪声生成 | **彻底杜绝白模/Cycles 像素的 CG 先验污染**；机位与透视 100% 锁定 | 需本地 GPU 或云端 ComfyUI 算力；工作流搭建门槛高于直接传图给 Nano Banana | **[官方/社区实证]** [BFL FLUX.1 Tools](https://bfl.ai/blog/24-11-21-tools)、[Sandner 教程](https://sandner.art/how-to-render-blender-3d-models-in-stable-diffusion/)、[Reddit r/archviz](https://www.reddit.com/r/archviz/comments/1xysq3k/testing_a_local_ai_workflow_up_to_8k_to_turn/) |
| **路线 B：真实勘景照片作底图 → AI 改季节 / 改天光 / 加角色与道具** | 先找真实古寺实拍照片（或剧组勘景图）做 Base Plate，再用 Nano Banana / Kontext / Seedream 局部加角色、挂灯笼、换清晨/暮色/雪景 | **实拍感天然 4.5–5/5**，因为基底 100% 是真实物理光学照片，无须「从零编造现实」 | 机位和建筑布局受限于现有实拍照片，**无法像 3D 场景那样自由打任意反打/俯拍/连续多机位**（适合关键确立镜头，不适合全片自由运镜） | **[教程/经验]** [YouTube 实拍底图改季节与加角色工作流](https://www.youtube.com/watch?v=EXGMSA5Fl8C)（*注：该视频为通用流程演示，非古寺专项盲测*） |
| **路线 C：实景扫描（3DGS 高斯泼溅 / Photogrammetry）渲染底图 → AI 精修** | 对真实古建筑拍视频/多角度照片重建为 **3D Gaussian Splatting（3DGS）** 或摄影测量网格，在引擎里自由摆机位渲染底图，再用低重绘 AI 补细节、改天光、加人物 | 同时兼顾**任意机位自由度**与**真实物理光学纹理底子**，渲染速度极快 | 需要实景扫描素材或购买实景扫描资产；3DGS 在极端新视角会有飞点伪影，需 AI 修补；对你们「已有完整 Blender 程序化古寺」而言属于重做资产，前期成本高 | **[论文/教程]** [arXiv:2508.07483 3DGS 相机控制研究](https://arxiv.org/html/2508.07483v1) |
| **路线 D：视频模型（Kling / Veo / Sora / Seedance）生成后抽帧** | 把白模/初稿图喂给顶级视频模型生成一段缓慢推拉或微风拂动的短视频，再逐帧提取最自然的一帧作静帧 | 社区观察到视频模型因必须计算时间连续性、微动态模糊与空气流动，抽出单帧常比静态图模型少一些「过度摆拍与塑料味」 | **未找到公开严谨盲测证明其能稳定胜过「白模+实拍锚图」静帧方案**；视频抽帧易受压缩与动态模糊拖累清晰度、成本高，且视频模型容易在运动中悄悄篡改复杂古建构件细节 | **[行业报道/经验]** [CineD Kling 3.0 报道](https://www.cined.com/kling-3-0-ai-video-model-introduced-native-4k-enhanced-photorealism-multi-shot-sequencing-and-integrated-audio/)、[Astorie 抽帧教程](https://astorie.ai/how-to/extract-frames-from-video/kling-3) |

---

## 五、可直接抄的配方（针对古寺「详尽白模」现场）

### 5.1 最值得先试的 4 条实操流程（按优先级排序）

#### 配方 1（首选，最快验证破局）：「日光灰白模 + 实拍古寺电影锚图」双图喂给 Nano Banana（2.1 / Pro / 3）或 Seedream 4.5
- **适用场景**：保留你们现有的云端工作流，零本地部署，直接验证「去全彩 Cycles + 加实拍锚图」能否跨过实拍门槛。
- **操作顺序**：
  1. **先选锚图**：挑 1 张你们认可的「5/5 实拍电影感」真实古寺剧照/摄影图（记住它的光线方向、天气、色温）。
  2. **再渲白模**：在 Blender 里给古寺全局套中性哑光灰白材质（详见 5.3 清单），把太阳光方向调到与锚图一致，输出 16:9 的 **2K（2048×1152 或 1920×1080）PNG**。
  3. **双图生成**：进入支持多图输入的 Nano Banana 入口（Google AI Studio / Gemini API / OpenArt Multi-Reference）或即梦 Seedream 4.5，上传 **图 1（白模）+ 图 2（实拍锚图）**，输出选 **2K、16:9**，套用 5.2 节的英文提示词骨架。
  4. **单轮定向微调**：若几何对但局部偏干净（如台阶太新或树叶发假），直接在多轮对话里补一句物理做旧指令（例如只做旧前景石阶和树叶边缘，不重画全局）。
- **预计消耗与耗时**：单镜头验证 **4–6 张图**（含换 2 张不同锚图做对照），耗时 **15–25 分钟**。
- **验收标准**：
  - 几何：屋檐层数、台阶数、栏杆、香炉、灯笼位置与白模叠图误差极小。
  - 实拍感（三项必检）：① **放大到 100% 看石阶接缝与木柱**，有不规则崩角、水渍、灰尘而非平滑贴图；② **看树叶与远山**，无明显 3D 球团/网格重复感；③ **看暗部与高光**，暗部有空气灰与细节、高光自然滚落而非 CG 荧光反光。

#### 配方 2（最高可控性，适合批量多机位）：ComfyUI 本地「Blender 原生 Depth（+轻度 Lineart）+ FLUX.1 Redux 实拍锚图 + 摄影感 LoRA」
- **适用场景**：配方 1 验证通过后，如果要出几十上百个严格机位锁定且零云端抽卡费的镜次，或配方 1 仍残留轻微灰模平滑感。
- **操作顺序**：
  1. Blender 同一机位同时输出 **Mist/Depth 16-bit PNG**（归一化近白远黑）与 **SoftEdge/Lineart（仅保留建筑大轮廓，不含树叶杂线）**。
  2. ComfyUI 加载 `FLUX.1-dev` + `FLUX.1-Depth`（或 ControlNet Union Pro），Depth Preprocessor 设为 `None`，权重 `0.85`，`end_percent = 0.65`。
  3. 接入 `Style Model Apply Advanced`（KJNodes）挂载 `FLUX.1-Redux`，喂入同款实拍锚图，强度设为 **`0.06–0.12`**。
  4. 可选叠加 1 个「35mm 胶片实拍/现实主义」Flux LoRA（权重 `0.35–0.5`）。
  5. 以纯噪声（Text2Img 模式）采样，彻底隔绝白模 RGB 像素。
- **预计消耗与耗时**：本地算力零 credits，调通单张工作流约 **1–2 小时**，后续每张出图 **15–40 秒**（视显卡而定），每镜抽 **4 张**挑优。
- **验收标准**：与白模线框叠层对齐率 >95%，同时皮肤/木石/植被完全脱离平滑渲染感。

#### 配方 3（专门解决「大场面对位准，但画面还是有点干净」）：两段式「白模出结构（Nano Banana / Seedream）→ 实拍纹理打毛精修（Magnific Precision / Flux 低重绘）→ 轻度 DaVinci 胶片收口」
- **适用场景**：结构已经完美，但肉眼看评分卡在 3.8/5（像高预算剧照精修过头，差一口真实粗粝感）。
- **操作顺序**：
  1. 先用配方 1 拿到结构完全准确的 2K 初稿。
  2. 送入 **Magnific（低 Creativity、偏 Precision，附带实拍参考）** 或 **ComfyUI Flux Img2Img（`denoise 0.22–0.32` + 实拍胶片 LoRA）**，专门把过于均匀的瓦片、墙面和树叶「打毛」出微米级真实纹理。
  3. 进 DaVinci Resolve / Dehancer：仅做**统一色温/胶片曲线 + 10%–15% 细颗粒 + 极轻微边缘色散**收口。
- **预计消耗与耗时**：在配方 1 基础上每镜额外消耗 **1–2 次精修**，约 **5–10 分钟**。
- **验收标准**：盲测给第三方看时，不会第一反应判断为「3D 渲染/虚幻引擎/精修壁纸」，而是「实景外拍电影截帧」。

#### 配方 4（先造专属锚图再统一全片）：「白模 → Midjourney Retexture (`--raw`) 抽 1 张气氛神图 → 把这张神图当实拍锚图喂回配方 1/2」
- **适用场景**：手上找不到与古寺体量、季节、光向完全匹配的现成真实照片作锚图。
- **操作顺序**：
  1. 把白模传进 Midjourney Web Editor 的 **Retexture**，加 `--raw` 和真古建实拍 `--sref`，抽 1–2 组（允许几何轻微漂移，只要材质和电影氛围达到 4.5/5）。
  2. 把这张 MJ 生成的最具实拍感的成图作为**图 2（材质/光影锚图）**，连同精确的 Blender 白模（**图 1**）一起喂给 Nano Banana 或 Seedream 4.5，实现「MJ 的实拍气氛 + Blender 的精确几何」。
- **预计消耗与耗时**：MJ 抽 **1–2 组（4–8 张）** + 配方 1 出 **2–3 张**，约 **20 分钟**。
- **验收标准**：几何严格贴合 Blender 白模，影调与材质粗粝感继承 MJ 锚图。

---

### 5.2 白模 → 实拍「示例提示词骨架」（英文，古寺场景定制）

#### 版本 A：适用于 Nano Banana / Gemini / Seedream / FLUX Kontext（自然语言多图模式，**严禁在正文写 `no CGI / ignore clay`**）

```text
[ROLE & IMAGE MAPPING]
Create a raw, unretouched live-action 35mm cinema still based strictly on the exact architectural geometry, camera angle, focal length, object placement, and directional shadow layout of Image 1. Use Image 2 solely as a photographic reference for film color science, exposure latitude, natural overcast/sunlight falloff, fine analog grain, and weathered surface patina—discard the layout and objects of Image 2 completely.

[SCENE & WEATHERED REAL-WORLD MATERIALS]
An ancient Chinese mountain temple courtyard captured on location during [late afternoon / misty overcast morning]. Every architectural surface shows decades of natural outdoor aging:
- Roofs: hand-laid dark grey earthenware roof tiles, slightly uneven alignment, chipped edges, patchy dry moss and windblown pine needles settled in the valleys.
- Timber & Pillars: heavily weathered dark wood beams and faded, peeling vermilion lacquer with fine vertical cracks, dust in carved joints, and dull matte patina.
- Stonework & Steps: worn bluestone courtyard slabs and carved stone balustrades with chipped corners, dark damp water stains, lichen in mortar gaps, and scattered dry leaves along the edges.
- Props: an oxidized dark bronze incense burner crusted with grey ash and subtle wisps of pale smoke; aged silk/paper temple lanterns with slight fabric creasing and gentle warm glow inside.
- Foliage & Distant Mountains: replace simplified tree and mountain silhouettes with dense, irregular wild cypress and pine branches with organic leaf translucency, receding into layered, hazy natural mountain ridges under realistic atmospheric perspective.

[OPTICS, LIGHTING & FILM MEDIUM]
Shot on location with an ARRI cinema camera / 35mm Kodak Vision3 250D motion picture film using a vintage 35mm prime lens at f/4. Natural directional sunlight matching Image 1's shadows, realistic bounce light from stone ground, gentle highlight roll-off, lifted natural shadow detail (never crushed black), subtle edge chromatic aberration, authentic micro-contrast, and fine organic 35mm film grain. Candid documentary-grade cinematography, unpolished real-world physical texture.
```

#### 版本 B：仅用于支持独立负向框的模型（如 ComfyUI SDXL / Midjourney `--no`）
- **Positive**：复用上面 `[SCENE & WEATHERED REAL-WORLD MATERIALS]` + `[OPTICS, LIGHTING & FILM MEDIUM]`。
- **Negative Prompt（独立负向框）**：
  ```text
  3d render, cgi, unreal engine, octane render, blender cycles, clay render, matte sculpture, plastic sheen, video game screenshot, stylized animation, anime, overly clean surfaces, symmetrical perfection, airbrushed, HDR oversaturation, digital painting, smooth glossy foliage
  ```

---

### 5.3 Blender 白模渲染设置清单（专供 AI 实拍化输入）

| 设置项 | 推荐配置 | 避坑说明 |
| :--- | :--- | :--- |
| **渲染引擎** | **Cycles（低采样 32–64 + OpenImageDenoise）** 优先；快速预览可用 **EEVEE** | 不要只用无真实阴影的 Workbench 纯平视图；Cycles 64 采样白模只需几秒到十几秒，却能给出真实物理的漫反射反弹光与精准接触阴影 |
| **全局白模材质（Material Override）** | 在 View Layer → Override 挂单一 `Principled BSDF`：**Base Color `HSV (0, 0, 0.55–0.65)` 中性浅灰**，`Roughness = 0.80–0.85`，`Specular IOR Level = 0.2`，`Metallic = 0` | **切忌纯白 `1.0`**（亮部易死白丢失瓦片/栏杆结构）和低粗糙度（像陶瓷/塑料）；透明玻璃或镂空窗格可单独排除覆写，或保持镂空几何 |
| **光源与天光** | 使用 **Nishita Sky Texture**（或单一 `Sun` 灯 + 柔和灰蓝天光 World）；**太阳方位角与高度角先对齐实拍锚图**；适当降低对比度避免暗部死黑 | 绝对不要开高饱和彩色灯光；也不要完全无主光的平光（模型会猜错投影方向） |
| **AO（环境光遮蔽）** | 保持 Cycles 自然 GI 反弹为主；如需加强石阶/斗拱缝隙辨识度，可在 Compositor 以 `Multiply` 叠 **15%–25%** 的 AO Pass | AO 切忌拉过重（`>50%` 会让画面发黑发脏，反而像游戏烘培贴图） |
| **色彩管理（Color Management）** | **AgX**（Look: `None` 或 `Low Contrast`），曝光确保整图直方图落在 `10%–90%` 之间，无死黑无死白 | 不要用高对比 `Very High Contrast`，留给图像模型完整的明暗灰度层次去填充真实材质 |
| **植被与远山处理** | 建筑、台阶、香炉、栏杆保持详尽几何；**树冠与远山避免规则球体或过度平滑表面**，尽量给松散剪影/真实树枝轮廓 | 规则球状树模是暴露「白模转 AI 动画感」的头号元凶 |
| **分辨率与导出格式** | **2048×1152 或 1920×1080（严格 16:9）**，无损 **PNG（8-bit sRGB）** 给云端模型；若走 ComfyUI 本地链路，同步导出 **Mist Pass（16-bit PNG，线性映射近白远黑）** 与可选 **Cryptomatte / Object ID** | 切勿用低分辨率（<1024px）或高压缩 JPG，否则细密瓦垄与栏杆会触发 AI 涂抹 |

---

## 六、总结：我的推荐顺序 & 不推荐的流行做法

### 我的推荐执行顺序
1. **第 1 步（成本最低、直击你们上一轮失败根因）**：立即停用「全彩 Cycles 成图 + 单图参考」，改用 **Blender 日光中性灰白模（2K）+ 1 张同光向真实古寺电影锚图**，双图喂给 **Nano Banana（支持多图的 2.1/Pro/3 入口）** 与 **Seedream 4.5** 做小样本对照（各跑 3–4 张），用 5.2 的去毒词提示词骨架检验是否跨过 4.0/5 实拍门槛。
2. **第 2 步（若云端多图仍差最后一口粗粝感）**：接上 **配方 3（Magnific Precision / Flux 低重绘微表面打毛）+ 轻度 DaVinci 胶片曲线与细颗粒**收口。
3. **第 3 步（进入多镜头量产或严格控死结构）**：切到 **配方 2（ComfyUI 本地：Blender 原生 Mist/Depth + FLUX.1 Depth + FLUX.1 Redux 低权重 `0.06–0.12` + 摄影 LoRA）**，实现完全零 CG 像素污染的工业化稳定输出。
4. **第 4 步（空镜/关键定调镜头补强）**：若某些大远景白模植被实在太假，可用 **配方 4（MJ Retexture `--raw` 造锚图）** 或 **真实古寺底图局部重绘**补足。

### 我不推荐的流行做法及理由
1. **不推荐：继续把「全彩 Cycles 渲染」降权重喂给图生图并狂堆 `35mm film, photorealistic, 8k` 提示词**
   - **理由**：全彩 CG 渲染的均匀材质与无瑕疵倒角已经在视觉编码端锁死了模型的 CG 先验，且 `8k / photorealistic / cinematic` 属于典型的 CG 毒词，叠加后只会产出「更高清的 3D 动画/游戏宣传图」（这也是你们上一轮 10 张图被判 2.3–3.4/5 的直接原因）。
2. **不推荐：在 Gemini / Flux / GPT-Image 正向提示词里写 `ignore the clay render look, no 3D, not CGI, no animation`**
   - **理由**：违反 Google 官方语义负向提示词准则并触发「粉红大象悖论」（[Gemini 官方文档](https://ai.google.dev/gemini-api/docs/image-generation)、[arXiv:2404.15154](https://arxiv.org/html/2404.15154v2)），反而增加模型激活灰模/CG 潜空间特征的概率。
3. **不推荐：在 ComfyUI 里用默认权重 `1.0` 直接挂 FLUX Redux 或标准 `linear` IP-Adapter 叠 Depth**
   - **理由**：社区大量实证表明这会导致严重的构图渗漏（锚图物体强行覆盖白模建筑）与提示词失效（[Reddit r/comfyui](https://www.reddit.com/r/comfyui/comments/1gxfa55/flux_redux_reduce_variation/)、[IP-Adapter 讨论 #607](https://github.com/cubiq/ComfyUI_IPAdapter_plus/discussions/607)）。
4. **不推荐：用高 Creativity 的 Magnific 或重手 Dehancer 颗粒/Halation 去「抢救」一张底层像 CG 的图**
   - **理由**：高 Creativity 会毁掉古寺精确建筑结构，重手后期滤镜无法修复塑料级材质与错误光影物理，只会产出「套了廉价复古滤镜的 CG」（[Chaos 官方分析](https://blog.chaos.com/ai-renders-vs-traditional-renders-workflow)、[VFX Halation 剖析](https://www.youtube.com/watch?v=ma1g9_W6hNY)）。
5. **不推荐：直接用 Midjourney Retexture 跑需要连续多机位资产一致性的主镜头**
   - **理由**：Midjourney 的创意重译倾向会导致屋檐、栏杆、香炉在不同机位间发生结构漂移，只适合用来产「气氛锚图」而不适合直接承担严格 3D 机位锁定（[Reddit r/midjourney](https://www.reddit.com/r/midjourney/comments/1k6ythq/take_white_box_image_and_render_it_out_in_mj/)）。
