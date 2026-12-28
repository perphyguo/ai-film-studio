# 详尽白模 → 实拍电影静帧：图像生成工作流调研报告

**调研日期：2026 年 12 月 28 日**  
**适用项目：《西厢记》古寺场景，Blender 程序化建模，16:9 横构图**  
**调研方式：独立检索中英文公开资料、模型官方文档、技术论文、建筑可视化案例及社区讨论。**

本次仅进行只读联网调研，未读取或修改项目文件，未调用任何生图、视频生成或 3D 生成服务，未消耗生成额度。以下配方属于基于公开证据设计的现场试验方案，尚未在你们的古寺场景上实测。

---

# 一、结论先行

## 1.1 最值得尝试的方向

**建议保留现有详尽几何，停止把完整彩色 Cycles 成图作为唯一视觉参考，优先测试「自然光灰模 + 真实古建筑照片」双图输入。**

同时准备一条更可控的备用路线，直接从 Blender 输出 Depth、边缘图和材质分区，交给 ControlNet 与 IP-Adapter。

按你们现在的资产条件，我的优先级如下。

| 优先级 | 工作流 | 实拍感潜力 | 几何控制能力 | 上手成本 |
|---|---|---|---|---|
| **P0** | 自然光灰模 + 实拍古寺照片 → Nano Banana 3 | 高 | 中至高 | 很低 |
| **P0** | 同一灰模 + 同一照片 → GPT Image 2.6 | 高 | 中至高 | 很低 |
| **P1** | 低饱和材质分区模型 + 实拍照片 → NB3 / Seedream | 高 | 中至高 | 低 |
| **P1** | Blender Depth + Canny / Lineart + 实拍 IP-Adapter → SDXL / FLUX | 高 | 高 | 中至高 |
| **P2** | 实拍照片底图 + 3D 结构定位 + 局部重绘合成 | 很高 | 取决于底图匹配程度 | 中至高 |
| P3 | Midjourney、Krea、Magnific 辅助探索或增强 | 视输入而定 | 低至中 | 低 |

这些等级是我根据公开案例和你们的需求做出的工程判断，并非公开模型跑分。

## 1.2 对你们上一轮失败的判断

你们已有的实测记录非常有价值。

- 彩色 Cycles 成图作为参考。
- OpenArt `nano-banana-3`，单图编辑。
- 16:9、1K。
- 10 张，实拍感 2.3–3.4/5。
- 已经使用电影镜头、胶片、颗粒、手工瓦片、旧石材等提示词。
- 三方一致判断为高端游戏 CG 或写实向三维动画。

这组结果至少说明，**继续在相同输入条件下堆叠摄影提示词，优先级应该很低。**

我认为有四个值得验证的原因。

| 可能原因 | 具体机制 | 建议验证方式 |
|---|---|---|
| 原始 CG 外观继承 | 模型同时保留了几何、材质、光照和渲染特征 | 同机位换灰模 |
| 缺少真实照片参照 | 模型只能依靠训练经验理解文字中的真实感 | 增加实拍照片 |
| 几何过于理想化 | 台阶、瓦片、栏杆、树冠等重复规律仍会显露建模特征 | 允许表面与局部轮廓产生自然不规则性 |
| 输出细节不足 | 1K 下瓦片、枝叶、木纹等容易简化或出现生成纹理 | 优胜方案再做 2K 对照 |

以上是待验证的解释。**未找到公开可靠来源证明，仅仅把彩色 Cycles 输入换成白模，就必然显著提升 Nano Banana 3 的实拍感。**

但公开资料对另一件事提供了较强支持：将空间结构和真实材质分别提供给模型，是一条已经有人实际使用的路线。

## 1.3 最重要的三个研究发现

### 发现一：实拍感与几何保真是两个独立指标

Autodesk Platform Services 在 2026 年 4 月使用同一个带楼梯、夹层和栏杆的建筑场景，比较了 Nano Banana、FLUX + ControlNet、Qwen + ControlNet。

作者认为 Nano Banana 的输出看起来最像照片，同时发现它改动了楼梯几何、栏杆形式和空间比例。使用深度控制的模型更好地保留了结构。

这与你们古寺的台阶、栏杆、香炉和建筑群关系高度相关。

来源：[Autodesk 官方技术博客，2026-04-02，含同场景输入与输出](https://aps.autodesk.com/blog/do-you-still-need-controlnet-testing-next-gen-models-viewer-scenes)

### 发现二：建筑图纸定结构、真实材料照片定外观，已有商业项目案例

35milimetre 工作室公开过一个实际建筑可视化项目。

- 输入建筑立面图。
- 客户提供已建成建筑的实拍材料照片。
- 使用 Nano Banana 和 Seedream。
- 让图纸决定结构，真实照片决定材料。
- 最后在 Photoshop 核对板块数量、台阶、门、栏杆与曲面。
- 作者报告每个视图含检查在内用时低于 30 分钟。

来源：[35milimetre 项目复盘，2026-10-13](https://www.35milimetre.com/blog/ai-architectural-visualization-vs-3d-rendering)

这是本次检索中最接近你们“双图路线”的商业案例之一。它使用的是建筑立面图，尚不能直接证明详尽古寺灰模也会取得同样效果。

### 发现三：灰模有一个经常被低估的副作用

灰模消除了 CG 材质，也消除了真实材料在空间中的分区信息。

如果屋顶、木柱、墙面、石阶、香炉、树木全部是同一种灰色，模型需要自行推断什么地方应该使用什么材料。

建筑可视化工具 Raya 的教程甚至明确建议，在需要准确还原材料时保留原始贴图，因为纯白模容易造成材料误判。

来源：[Raya.design，SketchUp 输入准备指南，约 2026-09](https://www.raya.design/en/articles/how-to-prepare-a-model-in-sketchup-for-ai-visualizations-framing-edges-shadows-and-export)

因此我推荐同时准备两个版本。

- **A 版**：统一中性灰、自然光、完整几何。
- **B 版**：没有写实纹理、只有少量材料分区底色的模型。

B 版可能成为你们最终更稳定的生产输入。

---

# 二、证据分级与资料适用范围

为避免把营销文章、教程和论文混为一谈，以下采用四级标记。

| 等级 | 含义 |
|---|---|
| **A** | 论文、官方技术文档、可检查的技术实现 |
| **B** | 有输入输出、操作过程或参数的实际案例与对照测试 |
| **C** | 社区经验、作者陈述、厂商演示或视频说明 |
| **D** | 本报告针对古寺项目提出的推断及建议参数 |

A级来源通常能证明技术能力，却未必能证明某个具体模型在古建筑电影场景中表现最好。

B级案例更贴近生产，但样本通常很小，也可能存在商业利益和筛选成图的问题。

**本次没有找到覆盖全部目标模型、使用同一套详尽古寺白模与实拍参考、采用盲评实拍感的权威基准。** 因此不提供虚构的成功率或综合评分。

---

# 三、行业与社区真实做法，按模型和工具整理

## 3.1 Nano Banana / Gemini Image 系列

### 先核实模型身份

你们使用的 OpenArt `nano-banana-3` 可以在平台公开页面核实。

Google 在 2026 年 12 月 8 日发布 Nano Banana 3，主打精确编辑、区域控制、分层和保留其他图像内容。

OpenArt 公开界面支持最多 14 张视觉参考，接受 JPEG、PNG、WEBP，单图文件限制显示为 20 MB。平台提示词指南建议对参考图编号并分别说明用途，手写详细提示词时关闭 Auto Polish。

来源：

- [Google 官方发布，2026-12-08](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)
- [OpenArt Nano Banana 3 模型页，2026-12](https://openart.ai/ai-model/nano-banana-3/)
- [OpenArt Nano Banana 3 实际创建界面，2026-12-28 查阅](https://openart.ai/suite/create-image/nano-banana-3)
- [OpenArt 官方提示词指南，2026-12](https://openart.ai/blog/nano-banana-3-prompt-guide/)

早期 Gemini 2.5 Flash Image、Nano Banana Pro、Nano Banana 2、Nano Banana 3 的实测不能直接互相替代。后续引用会尽可能保留原始版本信息。

### 案例 A：白模直接生成建筑照片

**来源等级 B，平台自测。**

Lovspark 在 2026 年 11 月公开了六组 Nano Banana Pro 建筑测试，每组 2K、生成一次，包含两组建筑外观白模、一个带材质的 SketchUp 模型、室内白模等。

其中一组住宅白模的操作逻辑如下。

| 项目 | 公开做法 |
|---|---|
| 输入 | 两层悬挑建筑白模 |
| 参考数量 | 单图 |
| 输出 | 2K |
| 材质描述 | 下层清水混凝土，上层暖色橡木，玻璃柔和反射 |
| 光照 | 阴天、柔光、轻雾 |
| 环境 | 前景野草、白桦树、人物 |
| 结构约束 | 保持体量、比例、机位 |
| 作者评价 | 主体与机位得到保留 |

另一组农舍白模明确指定了外墙、窗框、屋顶、砖烟囱、雨后湿润车道以及阴天光线。

作者还报告，Nano Banana 2 在部分白模测试中增加了原图不存在的游泳池。

来源：[香蕉模型建筑效果图：6 组实测与提示词，2026-11-30](https://lovspark.ai/zh/articles/nano-banana-pro-architecture/)

**对你们的启发**

它的提示词主要解决了三个问题。

1. 每个建筑部位是什么材料。
2. 现场处于什么天气和光照状态。
3. 哪些结构与机位必须不变。

公开样本没有证明胶片颗粒或电影镜头关键词是成功的关键。

### 案例 B：白模 + 建筑材质参考图

**来源等级 B/C，中文建筑行业测试，部分依据搜索索引中可核实的正文。**

AI4ELAB 在 2026 年 2 月 28 日发布 Nano Banana 2 与 Pro 的建筑测试。

其中一组：

- 输入简单白模截图。
- 第二张图为带彩色 LED 幕墙的建筑参考图。
- 要求迁移其材料风格，生成夜景。
- 作者称 Pro 对原始建筑体量保持较好，NB2 也生成了多张具有较强氛围感的结果。
- 其他测试中，NB2 出现过角度漂移、细节被重写和复杂场地关系错误。

来源：[AI4ELAB，深度实测 Nano Banana 2，2026-02-28](https://ai4elab.com/6687.html)

这是直接对应“白模 + 第二张材质风格图”的中文案例。该页面本次直接访问受限，以上依据可检索正文，未独立逐张核验原图。

### 案例 C：Nano Banana 3 多图材质替换

**来源等级 B，商业平台自测。**

MeltFlex 在 2026 年 12 月公开了 40 组建筑提示词与 NB3、NB2.1 对照。

与本任务最相关的是第 33–35 组。

- 图一是需要编辑的建筑。
- 图二是木饰面照片、石墙照片或另一栋建筑的外立面。
- 明确要求替换指定墙面。
- 保留原建筑的形体、门窗、道路和机位。

其中一组双图测试里，作者报告 NB2.1 改成了鸟瞰角度，NB3 保留了原始街道视角。

来源：[MeltFlex，40 Nano Banana 3 Architecture Prompts，2026-12](https://www.meltflexai.com/blog/nano-banana-3-architecture-prompts)

这篇文章对你们最有用的内容是材质区域绑定方法。其“40 次测试”的总体成绩属于平台自评，不能解释为电影实拍感通过率。

### 案例 D：中性灰庭院模型 + 材料参考板

**来源等级 C，操作指南，非严格对照实验。**

Astria 的建筑工作流使用中性灰庭院建筑，搭配石材、青铜和铺地材料参考板。

它要求：

- 灰模决定建筑几何与相机。
- 材料板只决定表面外观。
- 保留原有阴影方向。
- 检查开口数量、楼层、阳台、屋顶和地面高度。

来源：[Astria，Nano Banana Architecture in Photoshop，2026-10-14](https://www.astria.ai/articles/nano-banana-photoshop-architecture/)

这套结构非常适合迁移到你们的古寺。

### Gemini 官方提示词指导

Google 在 Gemini 2.5 Flash Image 的官方教程中明确推荐：

- 使用连贯的自然语言描述场景。
- 写明摄影角度、光线和细节。
- 支持多图组合与风格迁移。
- 对于不希望出现的内容，尽量描述期望看到的实际状态。
- 通过连续编辑逐步修正。

来源：[Google Developers Blog，2025-08-28](https://developers.googleblog.com/en/how-to-prompt-gemini-2-5-flash-image-generation-for-the-best-results/)

### 我的判断

**现有 NB3 值得再试，但应该改变输入信息。**

最优先改变的是灰模外观、真实照片锚点以及两张图的职责划分。

暂时没有充分证据支持直接换掉 NB3，也没有找到可靠资料证明 NB3 的电影写实能力必然优于早期 Pro。

---

## 3.2 GPT Image / ChatGPT Images

### 最值得关注的跨模型建筑对照

**来源等级 B，商业平台公开实验。**

Fenestra 在 2026 年 12 月 21 日公开了 GPT Image 2.5、GPT Image 2.6 与 Nano Banana 3 的建筑测试。

实验设置：

- 四类建筑任务。
- 每种模型每个任务重复三次。
- 相同输入和提示词。
- 2K、16:9。
- 总计 36 张输出。
- 计算原始边缘在输出中的保留率，取三次结果的中位数。

| 任务 | Nano Banana 3 | GPT Image 2.5 | GPT Image 2.6 |
|---|---:|---:|---:|
| SketchUp 建筑视图转效果图 | 83.9% | 89.2% | **93.3%** |
| 手绘建筑草图转效果图 | **72.1%** | 62.0% | 71.7% |
| 参考材料替换外立面 | 98.2% | 97.3% | **98.5%** |
| 室内局部替换家具 | **99.0%** | 89.5% | 90.1% |

来源：[Fenestra，ChatGPT Render vs Nano Banana 3，2026-12-21](https://www.fenestra.app/blog/chatgpt-render-vs-nano-banana-3)

值得特别注意的是，作者自己说明了该测量方法的局限：

- 不衡量材质、光照、色彩或实拍感。
- 不惩罚模型添加的新物体。
- 复杂画面里可能有大量边缘偶然重合。
- 部分场景即使把结果水平翻转，仍能取得 70%–82% 的重合率。

因此不能据此断言 GPT Image 2.6 的建筑效果全面优于 NB3。

不过，它足以支持把 **GPT Image 2.6 纳入你们第一轮同输入对照**。

### GPT Image 官方建议

OpenAI 的图像提示词指南直接提供了草图转写实图、指定材料、保留透视、限制新增物体等工作流。

官方也指出，相机参数主要提供外观线索，无法保证严格模拟真实光学系统。对于电影感、低照度、雨景等任务，应进一步明确尺度、空气感和色彩。

来源：[OpenAI 官方 Image Prompting 指南，2026-12-28 查阅](https://developers.openai.com/api/docs/guides/image-prompting?model=gpt-image-2.6)

### 推荐用法

- 首先传入古寺中性灰模。
- 第二张传真实古建筑局部或照片。
- 在提示词中明确结构、材质、照明的优先级。
- 每次生成一张，先比较基础照片感。
- 局部漂移使用遮罩编辑或传统合成解决。

**主要风险**：全局重绘可能造成相机轻微移动、柱距改变、栏杆消失、背景重构。

---

## 3.3 Seedream / 即梦系列

字节跳动 Seed 官方在 2025 年 9 月发布 Seedream 4.0 时，重点展示了多图融合、结构特征提取、参考图生成、高分辨率输出等能力。

官方说明支持最多约十二张参考图，具体平台和后续模型版本可能不同。

来源：

- [ByteDance Seed，Seedream 4.0 官方发布，2025-09-09](https://seed.bytedance.com/en/blog/seedream-4-0-officially-released-beyond-drawing-into-imagination)
- [Seedream 4.0 官方案例页](https://seed.bytedance.com/en/seedream4_0/)
- [BytePlus，Seedream 参考与编辑提示词指南，2026-12 查阅](https://docs.byteplus.com/en/docs/modelark/seedream-4-0-5-0-prompt-guide)

前面提及的 35milimetre 商业项目也实际采用了 Seedream 和 Nano Banana，把图纸与客户的实拍材料照片组合使用。

### 对古寺项目的推荐

可以测试三图输入。

| 参考图 | 内容 | 职责 |
|---|---|---|
| 图一 | 灰模全景 | 几何、透视、构图、遮挡 |
| 图二 | 真实古寺外景 | 现场照片感、环境色、自然光 |
| 图三 | 真实灰瓦、木柱、石阶局部材料 | 表面细节和材料尺度 |

建议从双图开始，第三张仅在明确存在材质问题时加入。

### 证据边界

未找到公开可靠来源证明：

- Seedream 在中国古建筑白模转实拍任务上优于 GPT Image 或 NB3。
- 因为是国产模型，就必然更擅长唐宋古建筑实拍。
- 某个 Seedream 版本对详尽白模存在通用最佳参考强度。

这些都是可以现场验证的假设。

---

## 3.4 FLUX Kontext 与 FLUX + Depth

这里要区分两类技术路线。

### 路线一：FLUX.1 Kontext 图像编辑

Black Forest Labs 于 2025 年 5 月发布 FLUX.1 Kontext，用于结合文本和图像执行上下文编辑、局部修改及风格变化。

来源：

- [Black Forest Labs 官方发布，2025-05-29](https://bfl.ai/blog/flux-1-kontext)
- [FLUX.1 Kontext 技术论文，2025-06](https://arxiv.org/abs/2506.15742)

建筑师 Fadi H. Kacem 在 2025 年 6 月公开视频中，明确列出白模、手绘图和粗略贴图 SketchUp 模型等输入形式，使用 ComfyUI 与 Kontext API 迭代修改材料及灯光，也提醒连续修改会造成质量下降。

来源：[YouTube，Flux KONTEXT_USE CASE2.0，2025-06-19](https://www.youtube.com/watch?v=_CncYQAwsyE)

该视频本次可核验的是公开说明，未进行逐帧独立检查。

### 路线二：FLUX + 深度结构控制

这条路线有更扎实的技术证据。

NVIDIA 于 2025 年 4 月发布 Blender + ComfyUI + FLUX.1-dev 的 3D 引导生成方案。

流程如下。

1. Blender 内布置粗略 3D 场景。
2. 从目标相机生成深度图。
3. 深度信息与文本共同引导 FLUX 生成。
4. 修改 3D 相机或物体位置，重新获取对应的结果。

官方特别强调不需要精细贴图，因为输入会转为深度信息。

来源：[NVIDIA 官方，AI Blueprint for 3D-Guided Generative AI，2025-04-30](https://blogs.nvidia.com/blog/rtx-ai-garage-3d-guided-generative-ai-blueprint/)

### 对你们的意义

你们已经有完整 3D 场景，甚至具备建筑群、栏杆、台阶、树木和远山。

这些资产最有价值的部分正是可以稳定、批量地导出不同机位的空间描述。

**如果普通双图编辑仍然持续继承 CG 质感，FLUX Depth 应当成为重点备用路线。**

---

## 3.5 Stable Diffusion / SDXL + ControlNet + IP-Adapter

这是当前公开资料中，能够最清楚拆分“空间结构”和“参考外观”的技术方案。

### 技术依据

ControlNet 支持用额外条件控制生成，包括深度、边缘、法线、语义分割等，也支持组合多种条件。

IP-Adapter 可以引入图片外观参考，并与文本和 ControlNet 配合使用。

来源：

- [ControlNet 原始论文，2023-02-10](https://arxiv.org/abs/2302.05543)
- [IP-Adapter 原始论文，2023-08-13](https://arxiv.org/abs/2308.06721)
- [Hugging Face Diffusers 官方文档，含 Depth + IP-Adapter 示例](https://huggingface.co/docs/diffusers/using-diffusers/ip_adapter)
- [ControlNet 1.1 官方实现与输入规范](https://github.com/lllyasviel/ControlNet-v1-1-nightly)

### 案例 A：Blender 灯塔白模 → 深度图 → 写实海岸画面

**来源等级 B，操作教程，包含参数。**

Anton Tenitsky 在 2026 年 10 月公开了用简单 Blender 体块制作灯塔场景的流程。

| 参数 | 作者实际使用 |
|---|---|
| Blender | 4.3 |
| 输入 | 简单灯塔、悬崖、海岸体块 |
| Blender 输出 | Z Depth → Map Range → Invert |
| 深度方向 | 近白远黑 |
| 深度保存 | 16-bit PNG，Raw |
| 生成方式 | AUTOMATIC1111，txt2img + ControlNet |
| 模型 | epiCPhotoGasm |
| 分辨率 | 960 × 540 |
| Seed | 10 |
| Depth 权重 | 最终采用 0.75 |
| 高分修复 | 2 倍 |

作者还记录了具体失败情况。

- 权重太低，场景偏离。
- 权重过强，出现异常轮廓或新增地形。
- 放大后部分细节改变。
- 同一深度条件下，地理环境提示词显著改变自然景物。

来源：[Anton Tenitsky，Blender blockout to finished AI render，2026-10-13](https://tenitsky.com/guides/blockout-to-render-blender-stable-diffusion/)

有一点值得修正。这篇教程对已经导出的深度图再次使用了深度估计预处理器。你们拥有 Blender 精确深度，建议优先直接输入符合模型规范的深度图，关闭重复估深，再比较两者差异。

### 案例 B：中文建筑白模，Lineart + Depth 双控制

公开的中文 AIGC 课程 PDF 在第 3.1 节展示了建筑白模生成案例。

其中包括：

- SD1.5 的建筑模型。
- `lineart_realistic`。
- `control_v11p_sd15_lineart`。
- 初始权重 1。
- 一个后续示例使用权重 0.55，结束时机 0.62。
- 单用 Lineart 时建筑外框保留，但内部结构变化明显。
- 随后增加 Depth ControlNet 约束内部结构。

来源：[IDVX Lab 中文课程 PDF，约 2023 年，第 3.1 节](https://idvxlab.com/course/2023AI/01AIGC/11.pdf#page=35)

这套参数属于较早的 SD1.5 工作流，不应原封不动移植到 SDXL 或 FLUX。不过，**外轮廓与深度分别控制**的思路仍然值得采用。

### 案例 C：社区公开 SDXL 参数

2026 年的 ComfyUI 社区讨论中，有用户分享 SketchUp 线稿与灰模的工作流：

- Lineart 权重 0.8。
- Depth 权重 0.6。
- SDXL img2img denoise 0.7。
- Ultimate SD Upscale 放大 1.5 倍。

来源：[Reddit /r/comfyui，约 2026-08](https://www.reddit.com/r/comfyui/comments/1vm9ymj)

这属于社区自述，没有独立对照验证，适合作为参数扫描起点。

### 案例 D：真实历史建筑保护研究

2025 年发表在《Electronics》上的文化遗产研究，使用 NeRF 场景、虚拟相机、ComfyUI、ControlNet Depth、IP-Adapter、区域遮罩以及 SDXL / AnimateDiff，模拟历史建筑立面的修复外观。

其中：

- Depth 约束原有建筑结构。
- IP-Adapter 引入参考外观与材料信息。
- 遮罩限制参考作用区域。
- 文本尽可能中性，避免与图片提供的风格相互冲突。

来源：[Leveraging NeRF for Cultural Heritage Preservation，2025 年，论文第 4.3 节](https://www.mdpi.com/2079-9292/14/19/3785)

这是本次研究中与古建筑、多视角和材料迁移关系最密切的论文之一。

---

## 3.6 Midjourney

Midjourney 有三项值得关注的能力。

1. 普通图像参考，影响构图和内容。
2. Style Reference，影响色彩、介质、纹理与光照。
3. 旧版 Editor 的 Retexture，基于既有图像改变表面表现。

官方文档：

- [Inspiration Images 与 `--iw`](https://docs.midjourney.com/hc/en-us/articles/32040250122381-Inspiration-Images)
- [Style Reference 与 `--sw`](https://docs.midjourney.com/hc/en-us/articles/32180011136653-Style-Reference)
- [Raw Mode](https://docs.midjourney.com/hc/en-us/articles/32634113811853-Raw)
- [旧版 Retexture 功能及版本限制](https://docs.midjourney.com/hc/en-us/articles/33329788681101-Legacy-Features)

以上为 2026-12-28 查阅的动态文档。

当前官方资料中，普通参考图权重在 V8.X、V9 为 0–3，默认 1。风格权重 `--sw` 为 0–1000，默认 100。Retexture 需要兼容的旧版本，官方注明适用于 V7 及更早版本。

### 实际建筑案例

2025 年 2 月的建筑项目文章记录了：

- 用 SketchUp / V-Ray 导出简单基础渲染。
- 使用 Retexture 尝试多种材质与照明。
- 从多个结果中分别挑选木屋顶、地板和石墙。
- 在 Photoshop 合成符合客户要求的版本。

来源：[Architectural Prompting，Midjourney Retexture 实际项目，2025-02-14](https://www.albertaconstructionmagazine.com/architectural-prompting-midjourney-with-retexture-field-tests-for-a-real-project/)

Unity Architects 也公开过真实项目的模型体块输入测试，认为普通 Midjourney 图像参考难以保持原建筑几何。

来源：[Unity Architects，York Road 项目复盘，约 2024 年](https://www.unityarchitects.co.uk/news/ai-yorkroad-leamingtonspa)

### 我的建议

可以将灰模用作普通参考，实拍照片用作风格参考。

建议试验参数：

```text
--ar 16:9 --raw --iw 1.5 --sref [PHOTO_URL] --sw 100 --s 50
```

这是我的试验起点，需要使用支持相应参数的模型版本。

如果任务重视漂亮氛围和电影美术概念，Midjourney 值得尝试。如果台阶数量、建筑位置、连续镜头机位必须保持一致，我不会把它作为主流程。

---

## 3.7 Krea 与 Magnific

### Krea

Krea 官方建筑页面已经直接展示草图、模型、灰模、工作视图到写实建筑效果图的流程，以及使用 Nodes 组合多种参考、编辑和放大的方式。

来源：[Krea for Architecture，官方案例页，2026-12 查阅](https://www.krea.ai/solutions/architecture)

适合：

- 在建模过程中快速探索光线和材料。
- 批量测试不同天气。
- 使用 Blender 视图辅助寻找美术方向。
- 将已经较好的输出进一步增强。

Krea 的旧版增强 API 明确区分了几种参数。

| 参数 | 官方范围 | 作用 |
|---|---:|---|
| `ai_strength` | 0.1–1 | 新增细节的程度 |
| `clarity_strength` | 1–12 | 对提示词的遵从 |
| `resemblance_strength` | 0–2.5 | 保留原图结构的程度 |

来源：[Krea Enhance Legacy 官方 API 文档](https://www.krea.ai/docs/api-reference/image-enhance/krea-enhance-legacy)

这些数值仅对应该旧版增强 API，不能假设所有 Krea 版本的滑块完全相同。

### Magnific

Magnific 公开说明将放大处理区分为 Creative 和 Precision 两类。前者允许生成额外细节，后者偏向保留原始内容。

来源：[Magnific 官方 Image Upscaler API，2026-12 查阅](https://www.magnific.com/api/image-upscaler)

### 我的建议

两者都更适合位于流程后半段。

如果输入是明显的 CG，增强器还可能让它变成更加精细的 CG。

**没有找到可靠对照证据证明，用 Magnific 或 Krea 对详尽灰模直接放大，就能稳定实现实拍电影质感。**

---

# 四、跨过 CG 感的关键变量

## 4.1 为什么彩色渲染容易延续 CG 外观

你们原来的输入事实上包含五大类信息。

```text
彩色 Cycles 成图
    ├── 相机、构图与透视
    ├── 建筑形体、空间位置及遮挡
    ├── 原始着色与程序化纹理
    ├── 原始灯光与全局照明
    └── 原始渲染外观
```

当图像编辑模型被要求保持场景不变，它有理由同时保留上述多种可见特征。

灰模路线的核心价值是减少需要保留的外观信息。

```text
灰模 / 深度图 ──────── 建筑结构、机位、空间
                              │
真实古建筑照片 ─────── 材料、自然光、照片特征
                              │
文字提示 ──────────── 现场状态与约束
                              ↓
                    实拍感候选画面
```

这套拆分方法有 ControlNet、IP-Adapter 和实际建筑案例作为技术支撑。

但需要强调，普通多图模型内部如何分配各张图的特征，通常没有向用户公开，因此无法保证提示词能够完全隔离图一的 CG 外观。

---

## 4.2 纯白模、灰模、AO、自然光、MatCap 怎么选

| 输入类型 | 优势 | 主要风险 | 我的建议 |
|---|---|---|---|
| 全白、无阴影的模型 | 视觉信息干净 | 空间关系弱，容易像模型或图纸 | 只做对照 |
| 白底灰模 + 强 AO | 几何接缝明显 | 黑边、雕塑感、微缩模型感 | 不作为首选 |
| 中性灰模 + 自然日光 | 体积与投影清楚 | 光照可能被模型直接继承 | **首选** |
| 中性灰模 + 阴天环境光 | 柔和，利于重新赋予材质 | 建筑深处可能缺少层次 | **首选对照** |
| 低饱和材料分区模型 | 减少材料误判 | 原有人工配色可能泄漏 | **重点备选** |
| 高光 MatCap | 轮廓和曲率突出 | 容易产生雕塑、高光树脂外观 | 不推荐 |
| Depth | 基本剥离外观 | 需要专门的控制模型 | 最值得准备 |
| Lineart / Canny | 楼梯、栏杆、檐口清楚 | 过强时生成线描感 | 与 Depth 搭配 |
| Normal | 能保留坡面、朝向与曲率 | 通道和坐标规范容易出错 | 进阶补充 |

### AO 是否应该打开

建议用轻微接触阴影帮助辨识物体关系，避免全画面叠加强烈 AO。

尤其要注意：

- 瓦片之间不能形成密集黑线。
- 台阶边缘不能每一级都出现相同黑色描边。
- 树冠内部不能是一片烧黑的凹陷效果。
- 栏杆与木结构接缝不能像雕刻模型。

建筑渲染教程通常推荐中灰、高粗糙度、均匀可读的光照，避免强反射和高光过曝。

来源：[ArchiVinci，Clay Render 设置与 Blender 教程，2026-03-06，更新于 2026-10-29](https://www.archivinci.com/blogs/what-is-clay-rendering)

**未找到在 Nano Banana、GPT Image 或 Seedream 上，严格比较相同白模不同 AO 强度并统计实拍感的可靠实验。** 因此 AO 从弱到强的数值建议只能作为工程试验。

### 为什么不优先 MatCap

Blender 官方说明，Workbench 不使用实际场景灯光。MatCap 则使用已包含光照、材质甚至反射的捕捉图来表现物体。

来源：

- [Blender 官方 Workbench Lighting](https://docs.blender.org/manual/en/latest/render/workbench/lighting.html)
- [Blender 官方 Workbench Options](https://docs.blender.org/manual/en/5.0/render/workbench/options.html)

你们已经有 Cycles 完整场景，使用自然环境光输出中性灰模更容易控制光向与空间投影。

---

## 4.3 该走普通参考，还是走底图重绘

这是一个非常重要的参数概念区别。

| 输入机制 | 信息继承特点 | 适合场景 |
|---|---|---|
| 普通图片参考 | 模型自行理解内容、构图和风格 | NB3、GPT Image、Seedream |
| Img2img 底图加噪重绘 | 输入图像直接参与初始化 | Stable Diffusion |
| Depth ControlNet | 空间深度独立约束 | 保持复杂建筑关系 |
| Canny / Lineart | 边缘位置独立约束 | 保持檐口、柱子、栏杆 |
| IP-Adapter | 参考图特征引导 | 真实材料、氛围、外观 |
| 局部 Inpainting | 指定局部重绘 | 修复错误，保留已通过区域 |

如果整个 CG 外观都不满意，我更倾向于首先尝试普通双图编辑，随后测试 **txt2img + Depth ControlNet + IP-Adapter**。

后者可以完全不把灰模 RGB 图像作为初始潜空间底图，从输入机制上减少灰模表面外观的继承。

### 关于 denoise / strength

Hugging Face 官方文档明确说明，常见 SD img2img 中：

- strength 较低，结果更接近初始图。
- strength 较高，允许更多重构。
- strength 为 1.0 时，原始初始化图像的影响通常接近被消除。

来源：[Diffusers Image-to-image 官方文档](https://huggingface.co/docs/diffusers/main/using-diffusers/img2img)

我的建议扫描范围如下。

| 任务 | 起始 denoise |
|---|---:|
| 对已有合格照片做轻微统一 | 0.15–0.25 |
| 调整木纹、石材、树叶 | 0.25–0.45 |
| 粗分色模型重新生成材料 | 0.45–0.65 |
| 灰模整体重绘 | 0.60–0.80 |
| 纯 Depth 控制，从噪声生成 | 不需要灰模 img2img strength |

这些是 D 级建议，具体效果受到采样器、模型及节点实现影响。

OpenArt 的 NB3 视觉参考界面没有查到与 SD denoise 完全等价、可核实的公开参数。不要把 `strength=0.7` 直接套在未提供该功能的平台上。

---

# 五、白模 + 实拍参考双图路线

## 5.1 这条路线有证据吗

**有，而且存在三个不同层次的证据。**

| 来源 | 输入组合 | 证据性质 |
|---|---|---|
| [35milimetre，2026-10](https://www.35milimetre.com/blog/ai-architectural-visualization-vs-3d-rendering) | 建筑立面图 + 已建建筑的材料实拍 | 商业项目 |
| [AI4ELAB，2026-02](https://ai4elab.com/6687.html) | 白模截图 + 外立面参考图 | 建筑师测试 |
| [Astria，2026-10](https://www.astria.ai/articles/nano-banana-photoshop-architecture/) | 中性灰模 + 材料参考板 | 操作教程 |
| [MeltFlex，2026-12](https://www.meltflexai.com/blog/nano-banana-3-architecture-prompts) | 原建筑 + 木材、石材或立面照片 | 模型测试 |
| [Hugging Face IP-Adapter](https://huggingface.co/docs/diffusers/using-diffusers/ip_adapter) | Depth + 参考图片 | 官方技术实现 |
| [历史建筑保护论文，2025](https://www.mdpi.com/2079-9292/14/19/3785) | 重建场景 + Depth + IP-Adapter + 遮罩 | 学术研究 |

这些来源能够支持该路线的可行性。

尚未找到证明它对古寺场景具有稳定电影实拍通过率的公开实验。

---

## 5.2 实拍参考图应该选什么

建议优先选择普通、自然、光照合理的真实古建筑摄影。

### 第一优先级：真实古寺院落的环境照片

建议具有：

- 自然阴天或柔和斜侧日光。
- 古建木构、灰瓦、石台阶同时出现。
- 正常的人眼站立视角。
- 真实远近层次。
- 适度的墙面老化与木材变化。
- 不夸张的色彩和对比度。
- 与目标场景接近的气候及季节。

### 第二优先级：真实材料近景

分别收集：

1. 风化灰瓦和瓦当。
2. 年久失去均匀光泽的木柱。
3. 真实踩踏过的石阶。
4. 青铜香炉的氧化表面。
5. 纸灯笼与竹木骨架。
6. 林木树皮、叶片透光和枯叶堆积。

### 第三优先级：符合剧集目标的实拍电影镜头

用于参考：

- 光比。
- 空气透视。
- 曝光。
- 高光过渡。
- 景深。
- 整体色调。

如果使用影视参考，建议选择环境主导、演员不占主要面积的画面。否则可能把角色、服饰、建筑布局等不需要的信息一起带入。

### 不建议选择的照片

- 大幅 HDR 处理的旅游宣传照片。
- 天空、云霞和光束极度夸张的网络壁纸。
- 广角畸变明显的手机超广角照片。
- 已经经过 AI 增强的古建筑图片。
- 游戏截图、虚幻引擎作品、影视 CG 场景。
- 油亮、高饱和、刚刚修缮完毕的景区建筑。
- 与目标年代和建筑样式明显冲突的寺院。

如果目标是中国传统古寺，尤其要防止参考图带入现代景区设施、其他地区的屋顶结构、现代修复彩绘和电气照明。

---

## 5.3 如何分配两张图的权重

### 使用 Nano Banana、GPT Image、Seedream

在没有独立权重滑块的环境中，建议使用明确的职责描述。

```text
Image 1 determines:
camera position, composition, perspective, architecture,
object placement, proportions and occlusion.

Image 2 determines:
real-world material appearance, photographic texture,
natural surface variation and tonal response.
```

再规定发生冲突时的取舍。

```text
If the references conflict, always preserve the spatial
layout and architectural design of Image 1.

Apply only the relevant material and photographic
characteristics from Image 2.
```

这种方式得到 OpenArt、Astria 和 OpenAI 多图提示词指南的支持。

但要注意，**在提示词里写“图一权重 80%，图二权重 20%”并不等于模型执行了可测量的权重运算。** 未找到这些模型对此提供确定数值语义的可靠官方证据。

### 使用 SDXL + IP-Adapter

可以使用真正独立的控制参数。

建议初始组合：

| 条件 | 第一组 | 第二组 |
|---|---:|---:|
| Depth ControlNet | 0.80 | 0.90 |
| Canny 或 Lineart | 0.35 | 0.50 |
| IP-Adapter | 0.35 | 0.55 |
| Depth 结束比例 | 0.90 | 1.00 |
| 边缘控制结束比例 | 0.65 | 0.75 |

以上是我的试验建议。

如果第二张图开始改变构图，优先降低 IP-Adapter 权重，或者使用风格专用的层控制。

Hugging Face 已经公开 InstantStyle 的用法，支持将 IP-Adapter 限定到偏风格的网络层，减少参考图布局对生成结果的影响。

来源：[Diffusers IP-Adapter，Style and layout control](https://huggingface.co/docs/diffusers/using-diffusers/ip_adapter)

---

## 5.4 两张图冲突时怎么处理

| 失败现象 | 可能原因 | 优先修正 |
|---|---|---|
| 输出变成参考照片里的寺院 | 第二张图语义和建筑轮廓过强 | 裁成材料或局部环境参考 |
| 屋顶形式改变 | 图片中的建筑形制冲突 | 明确禁止复制图二建筑设计 |
| 光向不一致 | 两图阴影方向相反 | 换相同光向照片或采用阴天参考 |
| 灰瓦变成木板 | 材料区域没有绑定 | 单独明确屋顶的材质 |
| 石栏变成木栏 | 白模无法区分材料 | 使用低饱和分区图 |
| 灯笼数量变化 | 小物体识别不足 | 增大输出尺寸，局部重绘 |
| 台阶被压平或合并 | 重复结构表达不足 | Depth + 边缘图或局部合成 |
| 墙面像贴了一层照片 | 参考视角不一致，透视适配失败 | 选择更正面的材料样本 |
| 逐轮编辑越来越模糊 | 累计重绘与细节损失 | 回到原始输入重新生成 |
| 风格已经变真实，建筑却很干净 | 缺乏使用和环境作用痕迹 | 增加有因果关系的细节描述 |

---

# 六、提示词怎样写才更有效

## 6.1 摄影词汇不足以改变输入外观

你们已经试过：

```text
live-action cinema still
35mm film
film grain
halation
handmade tiles
worn stone
```

这些词本身没有问题，但它们对画面内容的约束相对宽泛。

“真实旧石阶”可以进一步描述为：

- 主要通行区域的踏步边缘略圆。
- 踏步中央磨损强于两端。
- 石材在阴湿位置颜色稍深。
- 缝隙积尘，少量苔藓出现在避光处。
- 石面只在受光角度合适时出现局部反射。

这种描述提供了真实物理环境影响材料的原因。

### 建议采用的提示词结构

1. 输出媒介。
2. 每张输入图的职责。
3. 相机、透视、位置和结构约束。
4. 建筑各部分的材料。
5. 自然光与环境。
6. 有逻辑的使用、老化与风化。
7. 摄影成像特征。
8. 少量必要的排除条件。

Google 与 OpenAI 的官方提示词指南都支持连贯场景描述和明确可见细节的做法。

来源：[Google，2025-08-28](https://developers.googleblog.com/en/how-to-prompt-gemini-2-5-flash-image-generation-for-the-best-results/)；[OpenAI，2026-12 查阅](https://developers.openai.com/api/docs/guides/image-prompting)

---

## 6.2 哪些词建议使用，哪些建议减少

| 目标 | 建议使用 | 首轮建议减少 |
|---|---|---|
| 介质 | real location photograph, live-action production still | concept art, cinematic artwork |
| 场景 | full-scale historic temple courtyard | miniature, diorama, architectural model |
| 光线 | soft directional daylight, natural sky fill | epic lighting, dramatic god rays |
| 材料 | weathered timber, irregular fired-clay tiles | perfect PBR materials |
| 反差 | natural exposure, restrained contrast | extreme HDR, ultra contrast |
| 摄影 | subtle optical softness, realistic focus falloff | razor sharp everywhere |
| 氛围 | slight atmospheric perspective | heavy cinematic fog |
| 画质 | fine photographic detail | masterpiece, 32K, hyper detailed |
| 风格 | understated location photography | Unreal Engine, Octane, digital rendering |

这些属于建议进行消融测试的词汇选择。

**未找到可靠的跨模型实验，证明 `cinematic`、`8K`、`masterpiece` 等单个词必然引发 CG 感。** 有些模型可以从它们获益，一些平台公开案例甚至使用 `photorealistic architectural render` 获得了不错的结果。

你们的目标已经明确偏向实拍，因此首轮可以有意识地移除容易让模型联想到数字艺术、建筑表现图和游戏画面的表述。

---

## 6.3 要不要写 `ignore the clay render look`

建议写，但只作为输入职责的一部分。

推荐：

```text
The neutral gray appearance in Image 1 is a temporary
placeholder for geometry.

Replace all placeholder surfaces with authentic
real-world materials photographed at full scale.
```

也可以补充：

```text
Preserve the geometry, but discard the uniform gray
surface appearance and synthetic shading conventions.
```

仅写：

```text
Ignore the clay render look.
```

信息量有限。模型仍然需要知道灰模的哪些特征应该保留，以及它应当替换为什么样的表面。

---

# 七、Blender 白模渲染设置清单

以下是我针对你们现有古寺场景设计的首轮设置。

数值属于 **D 级工程建议**，用于形成容易复现的输入，尚未通过本项目实测验证。

## 7.1 建议导出三类输入

| 名称 | 内容 | 用途 |
|---|---|---|
| `Clay_Daylight` | 统一灰模，自然方向光及天空填充 | 首轮 NB3 / GPT 双图 |
| `Clay_Overcast` | 统一灰模，柔和阴天光 | 排查硬光和 CG 阴影继承 |
| `Material_Blockout` | 少量材料底色，无精细贴图 | 排查材料误判 |

另准备 Depth、边缘与材质分区数据，供后续结构控制。

不需要改变原始项目中的最终材质资产，可以通过独立 View Layer 和 Material Override 准备。

Blender 官方文档：[View Layer Material Override](https://docs.blender.org/manual/en/4.5/render/layers/introduction.html)

---

## 7.2 Cycles 主灰模设置

### 材质

| 参数 | 建议初值 |
|---|---|
| Shader | Principled BSDF |
| Base Color | 中性灰，sRGB `#B8B8B8` 左右 |
| Roughness | 0.80–0.95 |
| Metallic | 0 |
| Coat Weight | 0 |
| Transmission | 0 |
| Emission | 0 |
| Specular IOR Level | 0.15–0.30，可按实际高光调整 |
| Bump / Normal | 关闭贴图引起的表面凹凸 |
| 几何细节 | 保留已经建出的瓦片、檐口、斗拱等真实形体 |

`#B8B8B8` 是显示色值建议，并非要求将线性 RGB 数值直接设成 0.72。

优先防止高光大面积过曝。根据场景也可测试 `#A8A8A8` 和 `#C8C8C8`。

### 对特殊物体的处理

统一灰模覆盖有几个例外值得注意。

- 树叶若依赖 Alpha 裁切，需要保留叶片透明形状，否则可能变成大量矩形卡片。
- 树枝和树冠尽量保留真实轮廓及空间孔隙。
- 灯笼关闭强烈自发光，但保留骨架和形状。
- 透明门窗按实际需要保留开口关系。
- 原本由纹理 Alpha 形成的重要镂空结构不要被覆盖。
- 香炉、门环等细小金属构件保留完整几何。

这些细节会直接影响模型对物体的识别。

### 光照

**版本 A：自然日光**

| 参数 | 建议 |
|---|---|
| 主光 | 一盏 Sun |
| 太阳高度 | 25°–40° |
| 相对镜头方向 | 侧前方或侧后方约 35°–60° |
| Sun Angle | 约 0.5°–1.5° 起试 |
| 环境 | 真实天空光或合适 HDRI |
| 补光 | 优先使用自然天空和间接反弹 |
| 室内檐下 | 有暗部层次，避免压成纯黑 |
| 体积雾 | 首轮关闭或极弱 |
| 人工轮廓光 | 关闭 |
| 镜头光斑 | 关闭 |

Blender 对太阳方向与角直径的官方说明见 [Light Objects](https://docs.blender.org/manual/en/latest/render/lights/light_object.html)。

**版本 B：阴天柔光**

- 使用低对比阴天 HDRI，或柔和天空环境照明。
- 关闭强方向性太阳投影。
- 保留真实接触阴影。
- 屋檐下、树冠下有明确的暗部空间。
- 不增加额外戏剧性逆光。

如果使用包含清晰太阳的 HDRI，需要避免再叠加一套方向冲突的太阳光。

### AO

| 项目 | 建议 |
|---|---|
| Cycles 自然遮蔽 | 保留 |
| 额外 AO 合成 | 首轮关闭 |
| 弱 AO 对照 | 可试 5%–15% 的轻度混合 |
| 黑边 | 不允许明显出现 |
| Cavity | 首轮关闭 |
| Freestyle 描边 | 关闭 |

这里的百分比指轻度 AO 混合试验，不对应所有引擎统一的 AO 滑块。

### 采样与色彩

| 参数 | 建议 |
|---|---|
| Render Engine | Cycles |
| Samples | 32–64 起步，噪点明显时增加 |
| Denoise | 可开启，检查细栏杆和树叶是否被抹除 |
| View Transform | AgX |
| Look | 先使用中性或中低反差 |
| Exposure | 先从 0 调整，确保灰阶完整 |
| White Balance | 中性 |
| Bloom | 关闭 |
| 人工锐化 | 关闭 |
| Film Grain | 关闭 |
| Chromatic Aberration | 关闭 |
| Depth of Field | 首轮关闭或极轻 |
| Motion Blur | 关闭 |

色彩管理参考：[Blender 官方 Color Management](https://docs.blender.org/manual/en/4.5/render/color_management.html)

### 分辨率与保存

| 项目 | 推荐 |
|---|---|
| 画幅 | 16:9 |
| 灰模母版 | 2560 × 1440 或 3840 × 2160 |
| 快速测试输入 | 1920 × 1080 起 |
| 格式 | PNG |
| 色彩 | RGB，sRGB 显示输出 |
| 位深 | 普通参考图 8-bit 即可 |
| 背景 | 建议保持完整，不使用透明底 |
| 裁剪 | 与最终镜头统一，无额外边框 |
| 文件大小 | OpenArt 当前界面要求每张不超过 20 MB |

不建议把“输入母版 4K”和“模型输出 4K”视为同一件事。平台可能自动缩放输入，内部处理分辨率也未必公开。

先生成高质量母版，可避免后续重复渲染，并方便其他工作流使用。

---

## 7.3 低饱和材质分区版本

这一版建议不使用程序化写实贴图、不使用高频木纹和明显镜面效果，只提供材料类别。

| 材料区域 | 建议底色 |
|---|---|
| 灰瓦 | `#777976` |
| 木柱、木构 | `#907368` |
| 石阶、石栏 | `#A7A49C` |
| 灰白墙面 | `#CBC6B8` |
| 香炉 | `#696E64` |
| 灯笼 | `#A85F50` |
| 树木 | `#73806B` |
| 土地 | `#928675` |
| 远山 | `#8C9696` |

这些颜色是用于说明实验方法的建议色板，不代表历史建筑材料考证结论。

其目标是让模型知道哪些面属于同类材料，减少它把木柱变成石柱、把灰瓦变成金属板、把香炉变成陶器的机会。

如果分色图暴露了过于平坦的游戏感，可以降低饱和度，继续使用实拍参考图提供真实表面。

---

## 7.4 Depth、Normal、Lineart 输出设置

### Depth

```text
Blender Render Layers
        ↓
      Z Depth
        ↓
     Map Range
        ↓
       Clamp
        ↓
      Invert
        ↓
    16-bit PNG
```

建议：

- 控制图一般先采用近白远黑。
- 将近、远距离按照目标场景重新映射。
- 不要让远山和天空的几千米距离挤占建筑前景深度范围。
- 必要时将远山压缩到较窄的深度区间。
- 天空统一处理为远端值。
- 深度采用 Raw / 数据处理，避免 AgX 或显示曲线改变深度关系。
- 保留原始 EXR 深度母版，便于后续重新映射。

Blender 官方说明，Z Pass 不具备普通颜色图像同样的抗锯齿特性，必要时可以评估 Mist Pass。

来源：[Blender 官方 Render Passes](https://docs.blender.org/manual/en/4.1/render/layers/passes.html)

### Normal

先确认目标 ControlNet 的法线规范。

ControlNet 1.1 官方明确允许使用渲染引擎导出的法线，但要求符合其训练协议，颜色约定包含前向蓝、左向红、上向绿。

来源：[ControlNet 1.1 官方 README](https://github.com/lllyasviel/ControlNet-v1-1-nightly)

原始 Blender Normal Pass 不建议未经检查直接输入，应核实世界空间、相机空间及轴向转换。

### Lineart / Canny

推荐主要保留：

- 建筑物外轮廓。
- 屋脊、檐口。
- 门窗开口。
- 木柱。
- 台阶边缘。
- 栏杆。
- 重要香炉、灯笼等前景物体边缘。

尽量减少：

- 每一片树叶的完整线条。
- 每一块瓦片的强黑轮廓。
- 远山内部高频纹理。
- 材质噪声产生的伪边缘。
- 不需要的建模辅助线。

如果边缘控制过强，模型容易生成线稿感、刻画感或过度清晰的建筑表现图。

---

# 八、可以直接复制的英文提示词

## 8.1 主推荐版本：灰模 + 实拍古寺照片

适合 Nano Banana 3、GPT Image、Seedream 等多图编辑模型。

上传顺序：

- Image 1：自然光中性灰模。
- Image 2：真实古建筑环境照片。

以下默认空镜、日间、自然阴天偏侧光。根据镜头修改天气及材料，保持其他条件一致。

```text
Create a convincing live-action location photograph of
a full-scale historic Chinese Buddhist temple courtyard,
as if photographed on an actual filming location for
a historical feature film.

REFERENCE ROLES

Image 1 is the spatial and architectural blueprint.
Preserve its exact camera position, framing, perspective,
field of view, horizon, building proportions, rooflines,
staircases, railings, courtyard layout, incense burner,
lantern positions, trees and distant mountain silhouettes.

The uniform gray surfaces in Image 1 are temporary
placeholders for geometry. Replace them completely with
authentic real-world materials.

Image 2 is a photographic reference for real material
appearance, natural surface variation, believable outdoor
lighting, atmospheric depth and photographic tonal response.

Do not transfer the architecture, camera angle or spatial
layout of Image 2 into the scene.

When the references conflict, prioritize the geometry
and composition of Image 1.

MATERIALS

The roofs are made of individually fired, weathered
gray clay tiles with subtle variations in tone,
irregular edges and realistic overlapping joints.

The timber columns and beams have aged wooden surfaces,
subtle grain, uneven pigment wear and accumulated dust
in sheltered crevices.

The stone steps and paving are heavy natural stone,
with slightly rounded edges along the main walking paths,
fine mineral variation, restrained staining and small
traces of moss in shaded damp joints.

The bronze incense burner has a naturally aged,
uneven oxidized surface with subdued metallic reflections.

The lanterns are made from real paper and traditional
wooden or bamboo frames, with believable translucency.

The trees have natural branch structures, irregular
clusters of leaves, open gaps in the canopy and
realistic variation in leaf orientation.

LIGHT AND ATMOSPHERE

Natural daylight under a bright, lightly overcast sky.
Soft directional illumination from the same side as
the source image, with realistic skylight fill.

The shaded areas beneath the eaves remain detailed,
with natural indirect illumination and subtle reflected
color from nearby surfaces.

Distant mountains lose contrast gradually through
real atmospheric perspective.

PHOTOGRAPHIC CHARACTER

A grounded, observational live-action film still.
Natural exposure, restrained color saturation,
realistic highlight roll-off, believable optical softness
and subtle depth-dependent detail.

The scene should feel physically inhabited and maintained,
with quiet signs of age, weather and everyday use.

Keep the original composition and all major architectural
elements unchanged.

An empty courtyard.
No new buildings, people, vehicles, signage,
modern equipment or decorative additions.

Landscape composition, 16:9.
```

## 8.2 短版本：适合检查长提示词是否反而造成干扰

```text
Photograph this full-scale historic Chinese temple
courtyard as a real location for a live-action period film.

Use Image 1 exclusively for the camera, geometry,
perspective, architectural design and object placement.

Replace its neutral gray placeholder surfaces with
authentic weathered clay roof tiles, aged timber,
worn natural stone, oxidized bronze and real vegetation.

Use Image 2 exclusively for photographic appearance,
material texture, natural outdoor lighting and tonal response.

Preserve every major roofline, staircase, railing,
column, lantern and the incense burner from Image 1.

Soft natural daylight, realistic shadows beneath the eaves,
subtle surface variation, restrained colors and believable
atmospheric depth.

Keep the courtyard empty and the original framing unchanged.
16:9.
```

## 8.3 单图灰模版本

```text
Transform the supplied neutral gray architectural model
into a photograph of the completed, full-scale historic
Chinese temple courtyard.

Preserve the existing camera position, framing,
perspective, architecture and object placement precisely.

Replace every gray placeholder surface with authentic
physical materials appropriate to an aged temple:
individually fired gray roof tiles, weathered wooden beams,
worn stone paving, aged bronze and natural vegetation.

Use soft directional daylight, natural sky illumination,
realistic contact shadows and atmospheric perspective.

Capture the ordinary physical imperfections of an actual
location, including subtle construction tolerances,
uneven weathering and localized signs of use.

A believable live-action location photograph with
restrained color, natural exposure and realistic optical
detail.

Keep all existing architectural elements and the empty
courtyard. Preserve the original 16:9 composition.
```

---

## 8.4 负向模块

### Nano Banana / GPT Image / Seedream

如果平台没有独立负面提示词输入框，可以在末尾添加简短的排除约束。

```text
Exclude visible gray placeholder surfaces, miniature-model
appearance, plastic-looking materials, artificial edge
outlines, uniformly repeated weathering, exaggerated
gloss, excessive sharpening and theatrical light beams.

Do not redesign the architecture or introduce new objects.
```

建议首轮测试也保留一个完全没有该段的版本。

### Stable Diffusion 独立 Negative Prompt

```text
cgi, 3d render, game screenshot, unreal engine,
architectural visualization, stylized animation,
cartoon, anime, illustration, digital painting,
miniature, diorama, clay model, plastic material,
waxy surfaces, excessive ambient occlusion,
black edge outlines, artificial rim lighting,
uniform texture repetition, tiled procedural texture,
excessive bloom, exaggerated god rays, extreme HDR,
oversaturated colors, excessive sharpening,
warped architecture, distorted perspective,
floating objects, malformed railings, duplicated columns,
modern signage, electric wires, watermark, text
```

这个负面词模块适用于支持独立负向条件的扩散模型。

不能保证将相同长串负面词直接粘贴到所有自然语言编辑模型都会获得改善。

---

## 8.5 摄影模块的两个版本

### A. 朴素实景摄影

```text
An understated on-location photograph, taken at a real
historic site under ordinary natural daylight.

Natural exposure, neutral white balance, realistic
surface detail, gentle optical softness and believable
distance-dependent atmospheric contrast.
```

### B. 实拍电影静帧

```text
A live-action historical feature-film production still,
photographed on location with a cinema camera.

Naturalistic lighting, restrained contrast, smooth
highlight transitions, subtle lens rendering and
realistic depth of field appropriate to the original
camera framing.
```

建议先确定 A 版本能够摆脱 CG 感，再加入 B 版本的电影特性。

如果 Blender 相机已有确定的焦距和传感器尺寸，可以写入真实数据。不要在一个原始广角镜头中强行要求 85mm 等明显不匹配的焦段。

另外，`35mm film` 指胶片介质，`35mm lens` 指镜头焦距，两者应分别表达。

---

# 九、白模之外的可控实拍路线

## 9.1 Blender 只提供 Depth / Normal / Lineart

**证据强度最高的备用路线之一。**

```text
Blender Camera
      │
      ├── Depth ───────── ControlNet Depth
      ├── Edge ────────── ControlNet Canny
      ├── Normal ──────── 可选 Normal ControlNet
      └── Material ID ─── 局部区域遮罩

Real Temple Photo ─────── IP-Adapter
Text Prompt ───────────── Text Conditioning

                        ↓
                   SDXL / FLUX
                        ↓
                局部重绘与合成
```

支撑资料：

- [Autodesk 技术实现，2025-07-07](https://aps.autodesk.com/blog/applying-stable-diffusion-viewer-scenes-through-comfy-ui-desktop)
- [NVIDIA Blender + FLUX 工作流，2025-04-30](https://blogs.nvidia.com/blog/rtx-ai-garage-3d-guided-generative-ai-blueprint/)
- [ControlNet 论文，2023](https://arxiv.org/abs/2302.05543)

优点：

- 可以完全消除 RGB 灰模表面的直接继承。
- 机位能够依靠 3D 场景重复导出。
- 可以独立调整材料和结构条件。
- 适合后续批量镜头及复用。

代价：

- 搭建 ComfyUI 工作流。
- 模型、控制模型与底模必须兼容。
- 需要 GPU 或云端运行资源。
- 仍可能出现重复结构和跨镜头材质漂移。

---

## 9.2 实拍照片底图 → 修改天气、人物或局部建筑

如果可以找到高度匹配剧集美术风格的实景古寺照片，这条路线有可能取得最高的初始实拍可信度。

建议：

1. 选择最接近目标构图的实拍照片。
2. 匹配 Blender 相机透视。
3. 使用 3D 场景确定需要替换或新增的位置。
4. 尽可能保留真实天空、树林、地面和背景。
5. 对建筑、道具、角色等局部做遮罩编辑。
6. 统一照明和接触阴影。

Adobe 的 Harmonize 提供了让合成对象融入背景的实际工具。

来源：[Adobe Photoshop Harmonize 官方说明，2025-10-27](https://helpx.adobe.com/photoshop/web/edit-images/retouch/blend-subjects-with-harmonize.html)

主要代价是寻找合适照片、使用权限、相机匹配以及建筑年代和构图限制。

当照片和原始白模相差很大时，这条路线会牺牲原有空间设计。

---

## 9.3 多张实拍纹理 → 映射回 3D 几何

如果后续整部漫剧反复使用同一座寺院，可以考虑把真实材料重新纳入 3D 资产。

相关论文 DiffTex 在 2025 年提出，利用已配准的建筑照片为简化建筑模型生成高质量纹理，并优化照片之间的颜色与透视一致性。

来源：[DiffTex: Differentiable Texturing for Architectural Proxy Models，2025-09](https://arxiv.org/abs/2509.23336)

这里的前提很重要。该研究需要与几何对应的照片及相机配准，无法直接用一张毫不相关的古寺照片准确贴满虚构的整个场景。

实际项目可采用简化版本：

- 实拍石材、木纹、瓦片素材。
- 建立真实尺度的纹理库。
- 使用不同区域的磨损遮罩。
- 制作统一寺院材料母版。
- 在 Blender 内保持跨机位材料一致。
- 再用 AI 轻度优化最终画面。

前期成本较高，多镜头累计收益可能很大。

---

## 9.4 实景扫描、摄影测量、NeRF 或 3D Gaussian Splatting

适用于能够实际访问建筑地点，或者已经拥有多视角实拍素材的情况。

优点是能够保留真实世界的表面变化、自然光照、地形与植被复杂度，并支持在一定范围内重新选择机位。

2025 年历史建筑保护论文已经展示 NeRF、虚拟摄影机与扩散模型编辑在文化遗产建筑中的组合应用。

来源：[Electronics 论文，2025](https://www.mdpi.com/2079-9292/14/19/3785)

代价包括：

- 需要覆盖充分的照片或视频。
- 重建存在遮挡区域问题。
- 新机位可能暴露未拍摄区域。
- 真实扫描包含原有光照和现代环境信息。
- 影视时代背景需要额外清理。

对你们来说，更适合作为真实世界素材库，而不必立刻推翻已有程序化寺院场景。

---

## 9.5 视频模型生成后抽帧

有论文研究视频生成中的相机轨迹控制和单视频重新运镜。

- [CameraCtrl，2024-04](https://arxiv.org/abs/2404.02101)
- [ReCamMaster，2025-03-14](https://arxiv.org/abs/2503.11647)

这些研究能够支持视频生成或重新运镜的可行性。

**没有找到公开可靠来源证明，在同一古寺灰模、同一机位和相同成本下，先生成视频再抽帧会比直接生成图片获得更强实拍感。**

视频路线还增加了：

- 生成成本。
- 运动模糊。
- 帧间结构漂移。
- 视频压缩。
- 单帧有效细节损失。

如果目标本身是运动镜头，可以研究。当前需要优质静帧时，不建议优先投入。

---

# 十、后期处理应该放在哪里

## 10.1 后期可以解决什么

| 可以改善 | 很难靠后期解决 |
|---|---|
| 数字画面过于干净 | 树冠呈现低模造型 |
| 锐度过高 | 栏杆数量错误 |
| 色彩过饱和 | 台阶几何错误 |
| 高光过渡突兀 | 整体空间像微缩模型 |
| 缺少颗粒和介质质感 | 材质像塑料 |
| 画面部分区域反差不协调 | 所有屋瓦完全相同 |
| 轻微光学缺陷缺失 | 光源及阴影方向错误 |

后期颗粒的作用通常是统一画面介质、改善过度平滑和数字锐利感。

Halation 是胶片在明亮光源、高光和高反差边缘附近出现的局部光晕现象。它不应被处理成整幅画面的红色发光效果。

来源：

- [Dehancer 官方 Halation 技术说明](https://www.dehancer.com/learn/article/halation)
- [Blackmagic Design，DaVinci Resolve 19.1 新功能指南，2024-11](https://documents.blackmagicdesign.com/SupportNotes/DaVinci_Resolve_19_1_New_Features_Guide.pdf#page=35)

## 10.2 推荐后期顺序

```text
生成基础实拍图
    ↓
核对机位和建筑结构
    ↓
局部修复材质、树叶、栏杆、香炉
    ↓
必要的高分辨率重建或放大
    ↓
统一曝光、白平衡、黑位、色彩
    ↓
轻度光学柔化与高光处理
    ↓
局部 Halation / Bloom
    ↓
输出尺寸上的颗粒处理
    ↓
最终审片
```

### 可试的后期参数

以下为个人建议量级，各软件滑块定义不同。

| 效果 | 建议 |
|---|---|
| 整体锐度 | 保持自然，不追加重度锐化 |
| Gaussian Blur | 2K 画面可先试 0.2–0.4 px |
| 颗粒 | 100% 查看能察觉，正常观看不抢眼 |
| Halation | 仅作用于真实高亮区域 |
| 色差 | 画面边缘极弱，中心尽量没有 |
| 暗角 | 轻微，约 0.1–0.3 EV 起试 |
| 饱和度 | 以实拍参考为依据 |
| LUT | 在曝光与色彩正确后再试 |

Dehancer 官方也建议在加工后期阶段再启用 Grain 与 Halation 等非关键处理。

来源：[Dehancer 技术博客，约 2021 年](https://blog.dehancer.com/articles/what-dehancer-perfomance-depends-on/)

对于你们后续可能出现的视频生成环节，建议保留一份无颗粒、高质量净版。颗粒尽量在最终视频交付阶段统一添加，减少生成模型误读噪点和产生闪烁的风险。

---

# 十一、最值得先试的五套配方

以下消耗与时间为规划估算。

你们提供的已知价格是 NB3、16:9、1K、单图参考每张 30 credits。双图、2K、其他模型的实际计价尚未得到可靠核实，因此只有符合相同计价条件时才可以按 30 credits 外推。

---

## 配方一：灰模与实拍双图的最小对照实验

**推荐等级：★★★★★**

**目的：确认上一轮 CG 感主要受输入外观影响，还是缺少实拍参考。**

### 操作步骤

1. 固定一个最容易暴露 CG 感的古寺机位。
2. 保留之前的彩色 Cycles 成图。
3. 导出同机位自然光中性灰模。
4. 准备一张符合要求的真实古建筑照片。
5. 使用相同的 NB3，关闭 Auto Polish。
6. 非必要条件全部固定。
7. 每种组合生成两张。

### 实验矩阵

| 组别 | 主图 | 实拍参考 | 数量 |
|---|---|---|---:|
| A | 原彩色 Cycles | 无 | 2 |
| B | 灰模 | 无 | 2 |
| C | 原彩色 Cycles | 有 | 2 |
| D | 灰模 | 有 | 2 |

合计 **8 张**。

如果之前已有完全相同机位、提示词和其他参数的 A 组结果，可直接复用，新增 **6 张**。

### 预计成本

- 新增 6–8 张。
- 按原单价等价估算为 180–240 credits。
- 前提是多参考图没有改变计价。
- 预计人工准备与评估时间 30–60 分钟，不计平台排队及大型场景渲染时间。

### 如何解释结果

| 实验结果 | 下一步 |
|---|---|
| B 明显优于 A | 原彩色 CG 外观可能是主要限制 |
| C 明显优于 A | 实拍参考的作用可能大于去材质 |
| D 最好 | 固化灰模 + 实拍双图路线 |
| C 与 D 很接近 | 可以考虑保留材料分区 |
| B、D 都像白色雕塑 | 灰模外观继承或材质识别失败 |
| 四组都明显像 CG | 转入其他模型与 Depth 工作流 |

---

## 配方二：三种灰模输入的对照

**推荐等级：★★★★★**

目的：找到最适合你们古寺几何的输入表现方式。

| 组别 | 主图 | 第二张图 | 数量 |
|---|---|---|---:|
| A | 自然日光中性灰模 | 同一实拍照片 | 2 |
| B | 阴天柔光中性灰模 | 同一实拍照片 | 2 |
| C | 低饱和材质分区模型 | 同一实拍照片 | 2 |

共 6 张。

如果复用配方一中表现合格的灰模双图组，只需新增 4 张。

### 验收重点

- 阴天灰模是否明显减弱了游戏照明特征。
- 材料分区是否改善屋瓦、石阶和木柱的识别。
- 是否存在单一材质覆盖全部建筑的问题。
- 自然日光版本是否更有真实空间感。

### 成本估算

- 新增 4–6 张。
- 相同计价条件下约 120–180 credits。
- 人工准备与评估约 30–60 分钟。

---

## 配方三：同一双图输入跨模型盲测

**推荐等级：★★★★★**

使用前两套配方表现最好的输入。

统一：

- 灰模或分区模型。
- 第二张实拍照片。
- 正向提示词主体。
- 画幅。
- 尽可能相同的输出尺寸。
- 每个模型生成两张。

| 模型 | 数量 |
|---|---:|
| Nano Banana 3 | 2 |
| GPT Image 2.6 | 2 |
| Seedream 当前可用版本 | 2 |
| Nano Banana Pro，可选 | 2 |

累计 6–8 张。如果复用前轮 NB3，新增 4–6 张。

### 验收重点

- 盲评实拍感。
- 建筑主要结构是否变化。
- 植被是否有真实叶片层次。
- 材料能否正确附着。
- 是否引入不符合剧集设定的建筑设计。
- 每张通过作品的实际成本。

预计人工操作与评估 30–60 分钟，模型额度按各自平台实际价格计算。

---

## 配方四：Depth + 边缘 + 实拍 IP-Adapter

**推荐等级：★★★★★，搭建成本较高**

适用于普通多图模型出现以下情况：

- 整体仍然像 CG。
- 台阶、屋脊和栏杆不断漂移。
- 多个机位无法保持同一座寺院的设计。

### 输入

1. Blender 精确 Depth。
2. 灰模提取的主要结构边缘。
3. 真实古建筑照片。
4. 材质区域遮罩，可选。
5. 正向与负向提示词。

### SDXL 试验起始参数

| 参数 | 建议值 |
|---|---|
| 尺寸 | 1344 × 768，后续统一裁成 16:9，或使用兼容的严格 16:9 尺寸 |
| Steps | 25–35 |
| CFG | 4.5–6.5 |
| Sampler | DPM++ 2M Karras，模型兼容时 |
| Seed | 任意固定，例如 314159 |
| Depth | 0.80 |
| Depth End | 0.90 |
| Canny / Lineart | 0.40 |
| Edge End | 0.70 |
| IP-Adapter | 0.45 |
| 初始化 | 优先 txt2img 空潜空间 |
| 放大 | 首轮关闭 |

以上是针对标准 SDXL 工作流的建议值。FLUX、蒸馏模型或其他架构需要使用各自推荐采样设置。

### 四组参数扫描

| 组别 | Depth | Edge | IP-Adapter |
|---|---:|---:|---:|
| A | 0.80 | 0.35 | 0.30 |
| B | 0.80 | 0.35 | 0.50 |
| C | 0.90 | 0.50 | 0.30 |
| D | 0.90 | 0.50 | 0.50 |

先统一 Seed 测四张，再用表现最佳的两组更换两颗 Seed 验证。

总计 8 张。

### 调参规则

- 建筑偏离：先提升 Depth 或边缘控制。
- 线稿感明显：减弱 Edge，提早结束边缘控制。
- 参考照片布局侵入：降低 IP-Adapter，采用风格层控制或裁切参考。
- 表面缺乏真实材料：尝试提高 IP-Adapter 或局部遮罩。
- 山体和前景挤在一起：重新处理深度映射。
- 细节不错但色彩失真：降低文字风格干预，检查参考图颜色。

### 时间与成本

- 已有可运行 ComfyUI 环境，预计 1–3 小时完成首次合理设置与扫描。
- 从零配置，预留半天至一天。
- 本地 GPU 推理不消耗 OpenArt 图片额度，仍有设备、电力和时间成本。
- 云端按具体 GPU 与服务价格计算。

---

## 配方五：实拍底图或多结果局部合成

**推荐等级：★★★★☆**

适用于部分区域已经达到实拍感，但整张图难以一次全部通过。

### 操作顺序

1. 选择整体空间、天空和光线最好的一张。
2. 选择石阶最真实的一张。
3. 选择木构与屋瓦最好的一张。
4. 选择树木最自然的一张。
5. 使用 Blender 材质遮罩辅助 Photoshop 合成。
6. 局部修复接缝。
7. 如有必要，以低 denoise 做一次轻度画面统一。
8. 最后调色和添加胶片质感。

Byron Stanford 公开过相近流程。他把 Depth 和 Clay Render 同时用于 Stable Diffusion，生成多个 Seed 的结果，再在 Photoshop 挑选不同区域合成，最后低 denoise 统一纹理与照明。

来源：[Byron Stanford，Texturing 3D scenes with AI，页面标注 6 月 11 日，约 2024 年](https://www.byronstanford.com/projects/texturing-3d-scenes-with-ai)

2026 年实际建筑 ComfyUI 工作坊也采用结构控制、局部重绘、最终增强三个阶段。

来源：[Reddit /r/comfyui，建筑可视化工作坊，约 2026 年中](https://www.reddit.com/r/comfyui/comments/1u13ayk/confyui_in_architectural_visualization/)

### 成本估算

- 已有合格候选图时，新增 0–4 张局部重绘。
- 工作时间约 30–120 分钟/重要镜头。
- 适用于关键场景、主视觉与反复复用的环境母版。

---

# 十二、如何验收，防止再次得到十张漂亮 CG

你们已经有三方评分机制，建议继续保留，并拆分指标。

## 12.1 第一层：结构硬性验收

只要存在明显的以下问题，直接标为结构不合格。

- 相机位置、透视明显改变。
- 主建筑柱网发生变化。
- 楼梯方向错误。
- 栏杆不连续。
- 香炉移动或变形。
- 屋檐、屋脊或关键建筑消失。
- 灯笼数量与位置发生不可接受的变化。
- 出现摄影棚设备、现代建筑、现代标牌等穿帮元素。

在 Photoshop 等软件中将输出图与原始灰模重叠，以 50% 透明度或边缘叠加检查。

建议选取 10–15 个固定建筑定位点，分别检查。

可将主要结构偏移不超过画面宽度 1% 作为暂行目标。例如宽度 1920 的画面，约为 19 像素。对于关键轮廓需要更严格，树叶和不重要自然细节允许更大变化。

这是建议的生产验收阈值，并非行业统一标准。

## 12.2 第二层：三方实拍感盲评

| 评分 | 判断 |
|---|---|
| 1 | 明显卡通、插画或低模 |
| 2 | 明显三维动画或游戏 CG |
| 3 | 高质量写实 CG，仍可快速辨识 |
| 4 | 第一眼可信为实拍，细看存在少量生成问题 |
| 5 | 在正常观看尺寸和局部检查下均高度可信 |

### 建议通过标准

- 三方平均实拍感达到 4.0/5。
- 至少两方评分达到 4 分。
- 无严重结构错误。
- 100% 放大检查没有集中大面积 AI 纹理问题。
- 同方案更换 Seed 或重新生成后仍能重复得到可接受结果。

你们目前的 2.3–3.4/5 应作为历史基线。

### 建议另外记录五个子项

| 子项 | 重点检查 |
|---|---|
| 材料 | 木、瓦、石、青铜是否具有真实尺度与差异 |
| 光照 | 直接光、天空光、接触阴影和反弹是否统一 |
| 植被 | 是否像树资产复制、塑料叶片或重复树冠 |
| 光学 | 是否存在明显数字锐化、无处不清晰、虚假景深 |
| 生活痕迹 | 风化、磨损、积尘、潮湿是否符合实际位置 |

建议评审时隐藏模型名称、价格、提示词、是否使用白模以及是否做过后期。

可以混入少量真实古建筑照片和原始 Cycles 图片作为盲测校准样本，了解评分人员对实拍和 CG 的实际区分界限。

---

# 十三、哪些结论有证据，哪些仍然没有

| 问题 | 调研结论 |
|---|---|
| 白模能否转成写实建筑图片 | 有公开输入输出案例 |
| 白模与材料照片能否组合输入 | 有实际案例及官方多图能力支持 |
| Depth 能否提高结构控制 | 有论文、官方实现与 Autodesk 对照支持 |
| IP-Adapter 能否提供独立参考外观 | 有论文与官方代码示例 |
| 参考照片是否可能影响几何 | 有实际案例支持 |
| 单独 Lineart 是否可能保不住内部结构 | 有公开中文教程与实例 |
| 提高分辨率是否必然消除 CG 感 | 未找到公开可靠来源 |
| 灰模是否必然优于彩色 Cycles | 未找到公开可靠来源 |
| AO 多少最适合 NB3 | 未找到公开可靠来源 |
| `ignore the clay render look` 是否必然有效 | 未找到公开可靠来源 |
| 35mm、颗粒、halation 是否可以独立跨越 CG 感 | 未找到公开可靠来源 |
| NB3、GPT Image、Seedream 哪个最擅长古寺白模转电影实拍 | 未找到严格匹配的对照实验 |
| 先视频再抽帧是否比直接生图更真实 | 未找到公开可靠来源 |
| OpenArt NB3 双图、2K 的准确单张额度 | 未获得可独立核实的公开价格 |
| 该项目最终可以达到多少实拍感评分 | 必须通过项目自身实验确定 |

---

# 十四、我的推荐顺序

## 第一阶段：先用最少额度找到真正有用的变量

保持原来的 OpenArt NB3、16:9、1K。

准备三份输入：

1. 自然光中性灰模。
2. 低饱和材料分区模型。
3. 一张优质真实古建筑照片。

先做以下六张。

| 组别 | 条件 | 张数 |
|---|---|---:|
| A | 灰模单图 | 2 |
| B | 灰模 + 实拍 | 2 |
| C | 材料分区模型 + 实拍 | 2 |

如果所有条件保持原来每张 30 credits 的计价，预计为 **180 credits**。

保留上一轮原始彩色 Cycles 结果作为历史对照；若需要严格辨认影响因素，再补齐同提示词的彩色模型对照组。

## 第二阶段：换模型，固定其他输入

选取第一阶段最好的输入组合。

- GPT Image 2.6，两张。
- Seedream，两张。
- 必要时 Nano Banana Pro，两张。

先比较模型对同一场景的实拍感与结构保留能力。

## 第三阶段：验证 2K

仅选前两名方案，每种生成两张 2K。

重点检查：

- 灰瓦。
- 木柱。
- 石阶。
- 树叶。
- 栏杆。
- 香炉。
- 远山。

判断 1K 是否是导致细节不足的主要因素。

## 第四阶段：进入结构控制工作流

如果上述方案仍然停留在约 3 分，或者实拍感提高后出现严重建筑漂移，就开始使用：

**Blender Depth + 主要结构边缘 + 实拍 IP-Adapter + SDXL / FLUX。**

这是最值得为长期多集、多机位生产建立的技术资产。

## 第五阶段：固定寺院母版

一旦获得通过的主镜头，就将其作为后续镜头的材料与摄影参考，并保留以下可复用资产。

- 原始 3D 相机。
- 灰模。
- Depth。
- 材质分区。
- 实拍参考照片。
- 已通过的环境母版。
- 基础色彩参数。
- 结构验收点位。

对于连续镜头，真实材料与空间一致性的重要程度将超过单幅图片是否惊艳。

---

# 十五、我不推荐的流行做法及理由

| 不推荐的做法 | 理由 |
|---|---|
| 继续对原彩色 Cycles 成图重复抽十张 | 已有实际失败样本，信息增益有限 |
| 把所有材料改成纯白并关闭全部光影 | 体积和材料分区信息损失过多 |
| 给灰模叠很重的 AO | 容易进一步强化模型和雕塑外观 |
| 一开始就上传十几张风格参考 | 参考之间可能发生布局、年代和照明冲突 |
| 同时使用多种极端电影风格词 | 容易造成光照与外观目标相互干扰 |
| 认为提示词中的百分比等于真实参考权重 | 缺乏相应模型的公开技术保证 |
| 直接使用超高 denoise 放手重绘 | 可能牺牲整个古寺的空间设计 |
| 把 Depth 作为普通第二张照片上传并期待 ControlNet 效果 | 普通多图理解与显式深度控制机制不同 |
| 给每一片瓦、每一片叶子都施加强边缘控制 | 容易产生过度描边和图形化外观 |
| 用重度 Magnific 创造细节解决 CG 感 | 可能放大生成痕迹和虚假纹理 |
| 未通过基础实拍验收就添加颗粒、光晕和 LUT | 容易掩盖根本问题，增加判断难度 |
| 直接用整套视频生成代替静帧验证 | 成本更高，暂时缺少更强实拍感的证据 |
| 只挑选一张最好看的结果评价模型 | 无法判断批量生产稳定性 |

---

## 最终结论

你们现有最有价值的资产，是已经完整搭建的古寺空间、几何关系和可重复控制的摄影机。

我建议将这些资产用于确定每个镜头的空间结构，让真实照片承担外观参考，让模型负责具体材料、环境细节和摄影表现。

**下一轮最值得执行的组合是自然光中性灰模、真实古建筑照片、明确的双图职责提示词，保留 NB3 作为第一组，并用 GPT Image 做同输入对照。**

如果普通多图编辑无法同时满足实拍感和几何保真，就将 Blender 的深度、边缘和材质遮罩正式接入生成链路。这条路线具有更明确的技术依据，也最能发挥你们已经完成的大量 3D 建模工作的价值。
