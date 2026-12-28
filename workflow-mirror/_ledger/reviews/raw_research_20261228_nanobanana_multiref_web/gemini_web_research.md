# 独立联网调研报告：Nano Banana（及同类图像模型）多参考图分工（「资产 + 人物 + 风格」）可行性与架构启示

> **调研性质**：纯只读联网检索 + Google Gemini 官方文档库检索 + OpenArt 平台实时只读模型 Schema 核查（未写入任何项目文件、未消耗任何生图额度）。  
> **核心结论先行**：
> 1. **可行，但不是靠原生「角色槽位参数」，而是靠多模态上下文 + 自然语言提示词硬声明**。Google 的 Nano Banana 系列（Pro / 2 / 2.1 / 3）官方明确支持最多 **14 张**参考图，但与 Google 自家的 Vertex AI Imagen 3（有 `StyleReferenceImage` / `SubjectReferenceImage` / `ControlReferenceImage` 强类型字段）和 Midjourney（`--oref` + `--sref` 独立权重）不同，**Nano Banana 底层 API 和 OpenArt 原始上传图接口均没有「参考图角色」枚举字段**；模型把所有图塞进同一个多模态输入序列里统一理解，分工全靠提示词编号（`Image 1 / 2 / 3`）和正负向隔离约束。
> 2. **三张图异构分工存在真实拐点：超过 2–3 张后结构畸变与串味显著上升**。学术基准 **MultiBanana（CVPR, arXiv:2511.22989）** 量化证实：随着参考图增至 3 张以上，Nano Banana 的典型病灶不是「漏掉元素」，而是**过度拟合各参考图细节导致构图扭曲与风格渗漏（Style Bleed）**。
> 3. **对你们当前古装电影管线的直接判断**：在已有「白模（几何）+ 真实古寺实拍（材质/日光/影调）」双图结构上，**再硬塞第 3 张「电影调色/颗粒风格图」属于高风险伪需求**（与图 2 职责冲突且稀释图 1 几何保真）；但若第 3 张图是**职责完全正交的人物干净定妆/三视图（张生/崔莺莺/红娘）**，则三图分工在条件受控下可行——不过工业上更稳的是**两步法**（先双图出空镜锁定建筑光影，再单/双图植入人物）。

---

## 一、能力边界（官方口径优先）

### 1.1 「Nano Banana / 香蕉」全家族型号与官方参考图上限

根据 **Google Gemini API 官方文档**（[ai.google.dev/gemini-api/docs/image-generation](https://ai.google.dev/gemini-api/docs/image-generation)，官方文档，持续更新至 2026 年 Q4）以及 **Google Cloud Vertex AI / DeepMind 发布资料**（[Google Cloud / Vertex AI Nano Banana 3 资料](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHC3nHI_gZI47al6atv80mDcx4_1P5QDXzZzDmZth5VEoKRPeSmmMsOIFFTc0-eXNGXulD5htxvyxTECgP3Mb2DE-oYvksNB6zNuLIUW6-XY4nSOo8GNf1mpfxcJKILUL2DBXE08MO_x-GOwz7kGkNP3g34rWJx7ws-WihYX2TV)、[Google 官方博客](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFQK9jZ7tpBmIfyqah4wdAFH5ClXosS6393xFSCHCWDvBCLYncrh5EYBpu28rLEASi1TbYpLwfLrPRIWzEDW4iqgXLGViEwEsDKMAXjZE73pBHWToghaX-RuYGCPVtHvYOV_1Q83YpY3c0ChvRCKsLNt4nknDSnsURrEa5i2eMoku1tY3-W5rkxGE52)，官方文档/博客，2026 年 10–12 月），「Nano Banana」是 Google Gemini 原生图像生成/编辑模型家族的官方代号，各代上限差异极大：

| 商用名 / 俗称 | 官方 Model ID | 定位与发布节点 | 参考图总上限 | 官方标注的细粒度高保真上限 | 备注与硬限制 |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **Nano Banana**（初代） | `gemini-2.5-flash-image` | 早期版本（官方现建议迁移） | 推荐 **≤ 3 张** | 未拆分角色配额 | 官方 Limitations 明确写 *"works best with up to 3 images"* |
| **Nano Banana Pro** | `gemini-3-pro-image` | 高质量推理版（带 Thinking） | **14 张** | **最多 6 物体 + 5 人物 + 3 风格**（Limitations 又注：5 张高保真） | 唯一在 Gemini API 官方表里单列「最多 3 张风格参考」的型号 |
| **Nano Banana 2** | `gemini-3.1-flash-image` | 上代主力提速版（含 0.5K–4K） | **14 张** | **最多 10 物体 + 4 人物**；风格参考栏官方标注 **`N/A`** | 支持视频输入与图像搜索 Grounding |
| **Nano Banana 2 Lite** | `gemini-3.1-flash-lite-image` | 极速低价版 | 低（不推荐多图） | 不适用 | 官方明确声明 *"Not optimized for multiple reference inputs or multi-turn sequential editing"* |
| **Nano Banana 2.1** | `gemini-nano-banana-2.1` | 2026-10-06 GA 主力版（1K–4K） | **14 张** | **最多 10 物体 + 4 人物**；风格参考栏官方标注 **`N/A`** | 多轮一致性与文字渲染升级 |
| **Nano Banana 3** | `gemini-nano-banana-3` | **2026-12-08 正式发布**旗舰版（1K–8K、图层拆分/透明通道） | **14 张** | 官方宣称可同时维持角色、产品与风格/品牌系统一致性（未见更细的官方拆分数字） | Vertex AI 传 HTTP/HTTPS URL 上限可能被限为 **10 张**，用满 14 张需 `gs://` 或 Base64；锁定 `seed`/`temperature` 会报 400 错误 |

> **关键细节**：消费端 **Gemini App** 界面单次 Prompt 通用上传上限是 **10 个文件**（单文件 ≤ 100MB），低于 API/OpenArt 的 14 张上限（[Gemini App 上传限制汇总](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGePLcfLntf991O9NTSjsr0FXseC_ReQ3dsDDOoChr3QpeP2bvqHzIW_vbhn2Y-bY4ltdxCcEgKdSiW7UEoo_lU1yOLXBgKpiyAJXYo8VaV2pOLFa98hoZxoILhyWOOL_5J)，平台帮助/评测，2026）。

### 1.2 官方 API 与 OpenArt 平台：到底有没有「参考图角色字段」？

把 Google 体系和 OpenArt 拆开看，很多网上混淆的说法瞬间清晰：

1. **Google Gemini API（Nano Banana 系列）：无原生角色字段，全靠自然语言声明**
   - 在官方 [image-generation 指南](https://ai.google.dev/gemini-api/docs/image-generation)（官方文档）中，无论是 `interactions.create` 还是 `generateContent`，多张参考图都是作为扁平的 `input` 列表里的同类 `{"type": "image", ...}` 块传入，**没有任何 `role` / `style_reference` / `character_reference` 参数**。
   - 官方多图融合模板（第 4 节 *Combining multiple images*）原文明确采用自然语言序数指代：
     > *"Take the blue floral dress from the first image and let the woman from the second image wear it."*
2. **为什么很多人以为 Google 有「Subject + Scene + Style」三槽位？——源自 Google Whisk 与 Vertex AI Imagen 3**
   - **Vertex AI Imagen 3（`edit_image`）** 确实拥有强类型参考图类：`SubjectReferenceImage`、`StyleReferenceImage`、`ControlReferenceImage`（支持 Canny/Scribble/FaceMesh），并通过整数 `reference_id` 在 prompt 中以 `[1]`、`[2]` 绑定（[Vertex AI Imagen 3 参考图文档](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHAlrmijFUvLF9XXVaZ7rMPeJLN2cvFcBjPkqFEqYqUYNwFugombXdbDfQ8Q5hlqp9CrrSsKLpAkuRIPlGaDsNfF0FoT5b7XDvVsAYCvLWL3ydW60lHPZE-PEkMQpRHuFZ_QbkVjkhXlMTKzGHmfBb8kPF2b16v95RtuYPp-WAEe89Lgq7lLMiON-Kfqh1dKFJRoohCBIOy_mipAQOxqDX4d6VX3Q5ZSA==)，Google Cloud 官方文档）。但这套 API 属于 **Imagen 扩散模型分支**，不是 Nano Banana 原生多模态分支。
   - **Google Whisk（Google Labs）** 前端确实给了「Subject（主体）+ Scene（场景）+ Style（风格）」三个直观槽位，但其底层是 **先用 Gemini 对三张图分别生成详细语义描述/特征解耦，再喂给 Imagen / Nano Banana 重绘**（[Engadget / Google Whisk 机制报道](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEC56oDtig6lNXnxAqnqfW6-ZMMl6F0JYywjry_BPP4hzO_9o7gXEredMap_foenNpGXBJ-8sI6VXJUKfKr-mspCeklDy5w686Ww3E1tFIuhZbOLNqjmZKpp2HUGn9Ahmc9XsAPLkViW7DqnV14_GZydRABuGWHDmZhW17IMSBbgaDe4IupPxBntzo2GVrACWY_)，科技媒体报道）。它本质上是「图转语义再重绘」，**保真度远不如直接多图输入，容易丢几何细节**。
3. **OpenArt 平台实查（只读核查 `nano-banana-3` 与 `gpt-image-2-6-sunburst` 的 `image2image` Schema）**
   - `nano-banana-3` 的 `visualReferences` 上限为 **14**；`gpt-image-2-6-sunburst` 上限为 **16**。
   - 两种传入形态：
     - **原始上传图**（`type: "image"`）：仅包含 `id`、`url`、`label`、`name` 等基础字段，**没有角色类型枚举，也没有独立权重滑杆**。
     - **已保存参考句柄**（`type: "character"`，`id` 匹配 `^(character|object|background|style):...`）：这是 OpenArt **平台层资产库封装**——服务端会自动把该句柄展开为对应的多张资产图、名称与当前版本，仍计为 1 项参考，并要求在 prompt 中用 **`@保存名称`（或 `@句柄`）** 显式点名。
   - OpenArt 官方教程（[OpenArt Nano Banana 指南](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEhD31GQoqNH8T6COzt6Mrxv-g4_c4BoOfnD6XElvURdNOHTw8llt0x3wAn-pL7GFiPUZEQveXjBTv2lTGaDB6hPQ1YlzMjZPkoa9CaT2rVYMbraZo15K1EaOtmGTe5LEK2oSHnr-sINdotfQ==)，平台文档）同样明确：**必须由用户在提示词里给每张图「分派工作（Assigning Jobs）」**，例如 `"Image 1 is the woman, Image 2 is the jacket, Image 3 is the room background."`

### 1.3 各家模型与平台横向对比：真「原生分角色」还是「统一上下文融合」？

| 模型 / 平台 | 机制分类 | 多图上限与参数形态 | 能否原生分离「人物 / 物体 / 风格」及独立权重？ | 实话拆解（真能力 vs 营销包装） | 主要出处 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Nano Banana 系列**（Pro / 2.1 / 3） | 统一多模态上下文融合 | 最多 14 图，扁平 `input` 数组 | **否（无角色字段、无权重滑杆）**，全靠 prompt 编号声明 | 真多图理解能力极强，但「三槽分工」是提示词工程而非接口隔离 | [Google 官方文档](https://ai.google.dev/gemini-api/docs/image-generation) |
| **Vertex AI Imagen 3**（`edit_image`） | **原生协议层分角色** | `Subject` / `Style` / `ControlReferenceImage` + `reference_id` `[1]` | **是**（结构、主体、风格在 API 类型层面显式分离） | 真分角色，但生态与编辑灵活度不如 Nano Banana 3 | [Vertex AI 文档](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHAlrmijFUvLF9XXVaZ7rMPeJLN2cvFcBjPkqFEqYqUYNwFugombXdbDfQ8Q5hlqp9CrrSsKLpAkuRIPlGaDsNfF0FoT5b7XDvVsAYCvLWL3ydW60lHPZE-PEkMQpRHuFZ_QbkVjkhXlMTKzGHmfBb8kPF2b16v95RtuYPp-WAEe89Lgq7lLMiON-Kfqh1dKFJRoohCBIOy_mipAQOxqDX4d6VX3Q5ZSA==) |
| **Midjourney**（V6 / V7 / V8–V9） | V6–V7 **原生参数分角色**；V8+ 转向统一编辑模型 | V6：`--cref/--cw` + `--sref/--sw`；V7：`--oref/--ow` + `--sref/--sw`；V8.x/V9：Edit Model（最多 4 图） | V6/V7 **是**（主体与风格物理分离且可调权重）；V8+ 回归多图上下文编辑 | V7 的 `--oref`+`--sref` 是最典型的真解耦；但无法精准锁死 Blender 白模像素级几何 | [MJ Style Ref 官方文档](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGAyR2QSs-tUPCMyG5QYYdtJbQ0rLSprtKe5VLEC_cTIlB78snEjI5XKASMQpb45z0MHPyR5LIH2sYSoKPGNaknLb2UNjZhwG2ffcEuWBgftcHVfOP-fmHOYjOmJ7ArQv62PikFs0ksQq9HutmamoTY57Aj8oGGzNVOvzvd-DP93tE3)、[MJ Omni Ref 官方文档](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEokQWgySEdB9YoGjyL4uwuLRYilQhWcdkZgflmGQtmUwKECHSNT2iP7T3hi5rj4jg8OrdWIoOylboDlHHvmFPaejP50Fbvo1zqnNjhzw0R322QQfFsyaMgFEfit-8KY5GezSGvUTfgsd018BcCqvZc-mSFe844UHkIM6PEcYcZ8RU=) |
| **OpenAI GPT-Image**（1 / 1.5 / 2 / 2.6 Sunburst） | 统一多模态上下文融合 | `images.edit` 最多 **16 图**（`image[]` 数组）；1/1.5 支持 `input_fidelity=high/low`，GPT-Image-2+ 废弃该参数默认高保真 | **否**，仅 `image[0]` 具备主编辑/遮罩锚点语义，其余靠 prompt 声明 | 综合遵循度极强（MDMR-Bench 第一），但 1.5 版本容易乱改非目标区（Minimality 偏低） | [OpenAI 官方文档](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGTIzUcA9Aqffl8_2hLW-Yzi3-3BfPh5rTM_iIoNEIqrPPcv9cXpWUrhEOCI45pe3eStWira-mDc4hnj7vOZCLhzdjW1mw7UYzdiQyZiT2mEQfaTwYwmZdqo23BDwh61V-CQ2W1GzJc-mYCSppT4Zo-XalYRydpLa_DT8uUn2Kdam2P0xB4) |
| **ByteDance Seedream**（4.0 / 4.5 / 5.0） | 统一多模态上下文融合 | `image_urls` 数组（10–14 图，视接口版本），5.x 新增图层拆解 | **否**（底层同为数组 + 提示词分工，部分编辑接口支持坐标框） | 商业成片观感与小字排版强，但多图分工本质与 Nano Banana 相同 | [BytePlus 文档](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG08O3CRcakeLc7KDKgeCuo8fJiL-R4bDQES8JIbDWiCxpE3wt6GXwoYXqayf0u8NMyT2L8fhA9oFdVpmw92D-4Ff2YmTz7kN_L89FYgFmkuTd21_YkhH0PlSTLiyrYoqndbp8s5GM-BbRI8k7bYlIfmn-w-48=) |
| **FLUX.1 Kontext / FLUX.2** | 统一上下文融合（ComfyUI 可外挂节点） | 最多 **10 图**（`input_images`/`image_urls`），社区常用 `@image1` 语法 | 原生 API **否**；本地 ComfyUI 可叠加 ControlNet/IP-Adapter 实现硬分离 | 写实胶片质感强，但开源权重在多图复杂指令遵循上大幅落后闭源旗舰（见第三节数据） | [BFL 官方/评测汇总](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEGVWNhyDDd8EW1QrIhVnSZvuTUw4HbDkxNdEcIh-HrHP9qcHEU-FOWHkKRkMlGT88TqFKmwWedMaWOmABN2W-rNeDqE0k8kYAq0VdZjSXolw==) |
| **Leonardo AI**（Image Guidance） | **原生控制槽位分离**（偏 ControlNet/IP-Adapter 架构） | 独立面板槽：Character Ref / Style Ref / Content Ref + 强度档位 | **是**（结构、风格、人脸独立通道） | 真隔离，但单槽多图扩展性受限，且底模语义推理能力弱于前沿闭源 VLM-DiT | [Leonardo 官方页面](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGi0X_FqU--RAQAjpyXdU89vzAyFUe_PBp_Lj_WGYyy-D8xqwq6p-0CISG4rE70y6aSvdcMySjrPlRtALttrg0gh4-niZDntKCkKIqbzPEBkk4J21TJmtMDaI55VNPX4kIIdn-J5H416l3-vZrmUTXwHxPSwtbRigkAWU3YWJnH7M8=) |
| **Krea**（Krea 2 / 3） | **混合原生分权**（Qwen-VL 视觉 token + 独立风格滑杆） | 最多 4 张独立权重 S-Ref + 最多 8 张混合参考；人物支持 Same Person / New Design 双模式 | **部分是**（风格参考具备独立百分比权重滑杆） | 风格强度可微调（如 20% 仅微染色彩），比纯 prompt 盲赌更可控 | [Krea 官方说明](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGrocOcmN9k047pKq3bTCA3OHRrN6b671EswiHLSiMSPwsWD1QBm54OB39aQvzHevC1dyhU7_Mt8yuLLCR1lHr_JmOTAE2aXPye4tz_T-4vy_3apJbtWgZl3cnrGxGK-DZjUpc4W_c=) |
| **Freepik**（AI Suite / Spaces） | **聚合器 + LoRA 封装** | Custom Character 需 **12–24 图训 LoRA**；Spaces 节点串接 Flux/Nano Banana 等 | 节点工作流伪分离（底层看所选模型） | 所谓「角色一致」高保真档本质是后台训 LoRA，不是零样本多图 | [Reddit 实测讨论](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFrI-vchtBBVDqOi0etIG-eSvWRSxHCtZdfVfBYaWRrtpmBIofUS7ayiKElMYGeEkpWg2vk4XRnihOtic5zNbqPkeiXzfuyxjcTZbZzANEHOnACcuEqu7-JO3WNSBIw8g_2Y87seDSapZiELbCIsZ1DngL_EEfAzfGqs4_r6uvhDzVjlRSrwg==) |
| **Higgsfield**（Soul / Cinema Studio） | **LoRA/ID 训练 + 项目资产库封装** | Soul ID（**20–80 图**训永久 ID）+ `@character` + 场景/服装 Elements + Moodboard；视频管线宣称最高 50 参考 | 平台层资产管理分槽（宣传「50 参考」多为项目级资产池/视频管线调用，并非单帧生图同吃 50 图） | 非常适合剧集资产管理，但要分清「项目元素库」和「单次模型推理上限」 | [Higgsfield 官方](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFFvowHwm2TszHK172SNkjKG4eS9AQ2-G9HEWX0wMoKxGdJKv2T_bIz65kU0hiFXXksm21AkC1e4tzjcJXkARf2h61Nx1ohGdZ5en3Ecy5MjcLaQi-id8tSrZOBYmyPiodhAVhPV5kJoMn36ottSM86cnFk-rST2IDD4XwqpCs=) |

---

## 二、公开案例：有没有人真的用「资产 + 人物 + 风格」三张图？

检索中英文资料后，**必须严格区分两类案例**——网上一大半宣称「多图分工」的帖子其实属于 (b) 类伪三图：

### (a) 真正「三图异构各司其职」的公开案例与提示词原话

1. **开源提示词库 `flaqai/awesome-nano-banana-prompts`（GitHub 社区合集，教程/配方库）**
   - 链接：[GitHub `awesome-nano-banana-prompts`](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHty5RZH33p0unZJci4_07gCo2OFdGBOKGUTefcIl15Swi2jZvI6ux08yTWrqaYnEr4a0qQHdoISWEBXXUnC8s5t9cQcH058-VOdvczfzYkJtLiy0NnZtCYKxZ4zR1hSJOUJfJgkwRsZqgh9Q==)
   - 结构：明确把 3 张图分派为 `Image 1 人物锚` + `Image 2 风格参考` + `Image 3 环境/构图参考`。
   - 原话摘录：
     > `Image 1: Approved character anchor (identity, face shape, proportions, and baseline palette).`  
     > `Image 2: Approved style reference (e.g., watercolor brush behavior, material texture, or digital render aesthetic).`  
     > `Image 3: Optional environment or composition reference.`  
     > `Style: Match the exact artistic style, stroke texture, and lighting model defined in Image 2. Preserve facial structure, hairstyle, body proportions, outfit construction, and signature colors from Image 1. Restrictions: Do not redesign the character, change facial geometry, or introduce unauthorized clothing modifications.`
2. **英文商业广告/生活方式实测配方（Nano Banana 3，Fliki / Medium / Dev.to 教程，2026）**
   - 链接：[Fliki 教程](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGVHdEegYlibTbWc10XDLB7O2TlfhcSJAPpzggBwLeXSqWq-Bdv6XnHTZiQaWa99g_vzSANiu4_DZTCmbTMRKeAQVw8DMYcKkqtPfjUXariYEwcDGxQTeNAnOXmHg-ytkWA)、[Dev.to 实战文](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHGxpI0R_BtW4t4qdz6Nioy_nEhxqDXKniqmPg1KRQKrB7vuE5X4lDEchMEPjkvsEZTlV9hfjDdPSN07LU4n9vBx47CLCmqU9GRltmTnfPBlEr_yKjpDlTwpdqpAkhwN30P1TzRs1ekxvbKb7DDAmLPcx4vLvxPm1mLL0D-3GeluXwwkCJLYgjfUvjgfcXxH__xxwatv60417Tax92yV6cehum-bpAy0_wsXxLcn5Eo7Ddzou34uSY290Mx8gmlAg==)
   - 结构：`Reference 1 [Character]` + `Reference 2 [Product/资产]` + `Reference 3 [Background/Style]`。
   - 提示词片段：
     > *"A professional commercial lifestyle photograph featuring the character from Reference 1 naturally holding and interacting with the product from Reference 2. The setting is a minimalist architectural interior inspired by the lighting, tones, and textures of Reference 3... Strictly maintain the facial structure and features from Reference 1 and the exact label/silhouette of the product from Reference 2."*
   - **注意出处性质**：这类文章多为平台推广教程或博主整理模板，通常展示精挑细选的成功样例，**不公布抽卡成功率或失败样本**。
3. **中文社区（掘金、B站、CSDN）高频出现的真实多图分工案例（2025–2026）**
   - 链接：[掘金实测帖](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFDRxybK-ByY3MMKlG5LFO5mVQ7q2OfZpn44ezkAdBJ9EtjmVXke0MWPCPFw0zVur-qbS-rzC4WrMQIlJs5AJjjwFu3e8UMJ5aTjBbgnNy2SJvyS16p9-aOiyRHXUrVl5g=)、[掘金电商/上色实测](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGkd8O8Vln_NO5A4vjROHDyZnjW2qVuFMbV1GR2dWokT9mzPm4Bh4iRroN86sekzQDiIHcMZs3LyK4z0kxBUx8ujutqAEoCPYg1q3473pI0VFLcpQB_0DqpN7OLBRPW8AM=)
   - 常见可复现形态多为 **「人物 A + 人物 B + 姿势草图（图 3）」** 或 **「图 1 线稿/模特 + 图 2 色卡/服装」**：
     > *“让图1和图2的角色使用图3的姿势进行街头对决。添加适当的赛博朋克霓虹背景和场景互动，保持各自的面部特征不变，生成 16:9 电影级构图。”*
   - **实话评估**：中文社区（小红书、公众号、知乎、B站）里，标榜「资产 + 人物 + 风格三张图」的内容，**绝大多数实际是“先出图 1 产品 -> 再在对话里带入图 2 人物 -> 再出图 3 生活场景”的分步连载，或者仅用 1 张人物图 + 纯文字写风格（如 90 年代港风直闪）**（[搜狐/公众号汇总](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEn6pYTS2VZnJoY3FjJ1OWjZFL5_Az_OOYyNkhy2agVog4-EObu6Zl6UzIWs08PSOY_sSMtc7T3A5_FrK4VwT1I0MkUPfnwLr7cawpvhwAl4x4fkS08CrbOfF-g7yuN6w==)）。**针对「单次 API 调用同时喂资产+人物+风格三张异构图并公布失败率」的硬核中文实测，目前未找到公开可靠来源。**

### (b) 容易混淆、不应混算为「三图异构分工」的案例

- **同主体多角度集（Character Sheet / Turnaround）**：例如 Google 官方文档示例中的 5 张同事合影（全都是人物参考，不是不同角色分工），或阿里云开发者社区案例里传 3 张同一女性的不同角度设定图（[阿里云社区](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGrSq_RP9L2Gwjduzik8EgP9NfFaR2bgKxQjfWiP-Mslb-9qP4FUoBAvjpemGJA6G4KsBU26oLt81vmHsJ-4uo1YZ00mztwGI5M7LOJaLgFnNbk6jpWitPCIxb1dmDIFhTcsA==)）。
- **多轮串行编辑**：第一轮换衣，第二轮换景，第三轮调色——每轮其实只吃 1–2 张图，靠上下文记忆维持连续性，成功率远高于单轮硬塞 3 张异构图。

---

## 三、实操配方与坑

### 3.1 多图提示词通用写法与平台参数真相

1. **必须显式「分工 + 边界隔离（拿什么 + 别拿什么）」**
   - 综合 Google 官方提示词指南（[ai.google.dev/gemini-api/docs/image-generation](https://ai.google.dev/gemini-api/docs/image-generation)）、OpenArt Handbook（[OpenArt 指南](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEhD31GQoqNH8T6COzt6Mrxv-g4_c4BoOfnD6XElvURdNOHTw8llt0x3wAn-pL7GFiPUZEQveXjBTv2lTGaDB6hPQ1YlzMjZPkoa9CaT2rVYMbraZo15K1EaOtmGTe5LEK2oSHnr-sINdotfQ==)）及社区踩坑总结：
     - **显式职责声明**：`Image 1 = ...; Image 2 = ...; Image 3 = ...`（不能只丢图让模型猜，否则极易胡乱混血）。
     - **正向锁定 + 排除渗漏**：对风格/材质图必须声明 *"Strictly extract ONLY the lighting, color palette, and surface material from Image 2; ignore all buildings, objects, and composition from Image 2."*
     - **Google 官方「语义负向提示」原则**：官方 Best Practices 指出，与其只写 `"no cars"`，不如正向描述目标状态（`"an empty, deserted street with no signs of traffic"`）；同理，对白模转化应正向写全真实材质细节，而不仅是 `"no clay"`。
2. **参考图顺序是否敏感？——敏感！**
   - **Image 1 往往承担最高结构权重与默认画幅锚点**：在 Nano Banana 社区实测与 OpenAI 官方文档（`image[0]` 为主编辑/遮罩目标）中均建议**把决定构图/几何的主底图放在 Image 1**，次级资产或人物放 Image 2，氛围/风格放最后（[社区顺序与稀释分析](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFcDZWCOZYmrX_guHr6zUJs9ZLfRB5NvRr1yuO1YrVPEGHfk1OtymcHbCPh6Odhch4jkC_y_mS1aRnbml1GFQ6-yPUM1-fOkKddJovo2XHUSOlE7OiefQ02lBOxmBihs0FyzHnO0fw=)、[OpenAI 官方文档](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGTIzUcA9Aqffl8_2hLW-Yzi3-3BfPh5rTM_iIoNEIqrPPcv9cXpWUrhEOCI45pe3eStWira-mDc4hnj7vOZCLhzdjW1mw7UYzdiQyZiT2mEQfaTwYwmZdqo23BDwh61V-CQ2W1GzJc-mYCSppT4Zo-XalYRydpLa_DT8uUn2Kdam2P0xB4)）。
3. **OpenArt `visualReferences[].label` 有没有底层语义？**
   - 对已保存资产句柄（`character:<id>` / `object:<id>` / `style:<id>`），OpenArt Schema 明确说明服务端会把其 `name` 映射给 prompt 中的 `@名称`。
   - 但对原始上传图片（`type: "image"`）的 `label` 字段，OpenArt 后端是否会将其作为文本标签拼进发往 Google/OpenAI 的上游请求中，**未找到公开可靠来源**。因此工程上**绝不能指望 `label` 生效**，仍须在 `prompt` 正文里用 `"Image 1 ... Image 2 ..."` 完整声明。
4. **`autoEnhancePrompt`（提示词自动增强）是大坑——必须关！**
   - 平台评测与教程明确指出，OpenArt 的 Auto Enhance 会自动把用户提示词改写、扩充通用画质/光影/风格形容词，容易**覆写精确分工措辞、洗掉结构锁死条款或注入无关画风**（[OpenArt Auto Enhance 实测说明](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHsDCq-LcDHeW_-5TAmBvvGC1JQAhvyy51_Lhux149mmQN2ndpdrsGxeCugzJAs_eFjN9pv9XXgmLZPNBooy_tere3QTJn2H4A-LNRCDEEbeDCJxdFhwbDKvhdmVuVmQiYIcrWB5-EXOC7hi7M=)，工具评测）。OpenArt MCP Schema 中该参数默认 `false`，**在精确多图管线中应显式锁死 `autoEnhancePrompt: false`**。

### 3.2 已知失败模式（社区 + 学术界高度一致）

| 失败模式 | 具体表现 | 触发原因 | 资料出处 |
| :--- | :--- | :--- | :--- |
| **风格图内容渗漏（Style Bleed / Copy Composition）** | 风格参考图里的房子、人物、景别或构图直接「长」进成图，破坏主体构图 | 模型未把像素里的语义物体与全局影调完全解耦 | [Reddit r/nanobanana 讨论](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGAaB1SyGjTeIhYHU-F42k5PTY4zOuCtmF6acj9T83MizDb7PlBd-g6fEg_NpjyDvwsihMmDZLxy4ej2qUQ4-O0P4h29Uk7eyUMB_SbW1jlHlIuZLpz5KKZ940Wip6kSwGAWEXJFmRLElLTsPkq-JSv5AfnwuTC4IzKHTo5SpUNAP2WaEEi)、[Flick.art 排错指南](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHCXkXYdXYr3p2V8WMqZ4IWdeysC3fnkTEsCxGsu0ONLc-_NdnknKATWCjivVpV7MXHOfrz3LnsAFyU3sb9J1MpIOq9GON6UsePSHkBx2PN7OIc92J0apI8ejC2-ixKjWAJMg==) |
| **人物图背景/棚光污染场景** | 人物参考带强色偏、影棚平光或复杂背景，导致植入古建后整张图泛棚拍味或带进现代背景元素 | 视觉 token 同时携带了人脸与光照/背景统计特征 | [Prompting.systems 失效模式分析](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGy_ah5vlBWKOALyza9P0oQsgPI0Rg2Cj9emymPSBVwFqgD5dQ8Iq5AMg5ePU6M5d-tgJF0E2GXDIILMOhSKv14B6AloMu29pHMqXuEhnjyP9LE6Sr257WZkFAA52HVeFxhDQcDtL7QOPlyOkUakVk4UUvf-OuXzS9qDdXqnTsNkA==) |
| **参考稀释与特征平均（Reference Dilution）** | 多张图（尤其含冲突角度/光照，或 >3–5 张）同喂后，脸变成「像表亲的通用脸」，或第一张底图约束被稀释 | 注意力预算被多张图分摊，潜空间取折中平均 | [NanoBananaTool 一致性指南](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEYTU89H2cWGhz8CRXGlI1LnExJ1K3GkMD-SwvAIHyFmSC62l9sq0h9MMsiNGv9lnyxZoibY0Ud_KaAbsbg0hDF1K4cjSFLiFQpUtvNFsievF6ISKXKOekodH2W3JVGJMgXUrTK3cXKYLCYDjSrhTRob0rPpAnaMMU4)、[MultiBanana 论文](https://arxiv.org/abs/2511.22989) |
| **过度拟合引发结构畸变（Nano Banana 特有倾向）** | 相比开源模型爱「丢物体」，Nano Banana 会硬把所有参考塞进画面并过拟合细枝末节（如强贴资产细节/Logo），导致透视与构图畸变 | 闭源多模态模型高顺从度带来的负效应 | [MultiBanana（CVPR, arXiv:2511.22989）](https://arxiv.org/abs/2511.22989) |
| **人物参考 vs 风格参考打架** | 强风格参考（如厚涂/重调色/极端明暗）会**吃掉人物五官导致「脸被覆盖」**；反之若提示词过度锁脸，模型又会无视风格图变成平淡写实 | 身份高频细节与风格纹理在像素空间直接冲突 | [Dev.to / 社区排错](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGVvPSMbQVaUUiHPU2BzzUmdoLGOj9_2arg9yUFevCWmUaw_dPjurMKywxSGrr6WLUSFVHn5Vux5ihTji-rdZACqrRgB4Bi4BHmytWvwGMo8p3VXTVg4nu-FVt3V1WOAnWfRuFrheef627LLtnA8bD8ggsytS1Alpb-jObA3g==) |
| **白模/灰模质感残留（Clay Render Artifacts）** | 输入 Blender 白模后，成图边缘或次要区域残留单色石膏/3D 视口塑料感 | 白模低频纯灰像素本身被模型误当成部分「风格意图」 | [Flick.art 排错指南](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHCXkXYdXYr3p2V8WMqZ4IWdeysC3fnkTEsCxGsu0ONLc-_NdnknKATWCjivVpV7MXHOfrz3LnsAFyU3sb9J1MpIOq9GON6UsePSHkBx2PN7OIc92J0apI8ejC2-ixKjWAJMg==) |

### 3.3 量化评测与学术基准证据

> **先声明缺口**：针对「**同一 prompt 下仅改变参考图数量（1 图 vs 2 图 vs 3 图）在 Nano Banana 3 上的社区盲测分或通过率对照表**」，目前**未找到公开可靠来源**。现有最硬的量化证据来自 2025–2026 年的三篇多参考生图基准论文：

1. **MultiBanana（CVPR 录用，[arXiv:2511.22989](https://arxiv.org/abs/2511.22989)，论文）**
   - 规模：**3,769 组**参考与指令集、36 类任务、测试 **1–8 张**参考图（含跨域、尺度/视角错配、罕见概念）。
   - 核心发现：
     - **2–3 张之后显著退化**：VLM 裁判评分随参考图数量跨过 2–3 张后明显下滑。
     - **Nano Banana 的独特模式**：闭源模型（含 Nano Banana）能把绝大多数参考主体都塞进画面，但伴随明显的**构图畸变与细节过拟合**；而开源模型（如 Qwen-Image-Edit）画面更干净但会直接丢掉部分参考主体。
     - **反复自动改写 Prompt 反而伤 Nano Banana**：用 Agent 迭代改写提示词时，GPT-Image-1 各维度得分提升，而 **Nano Banana 持平甚至退化**（论文归因于初始精确指令的信息流失——这也侧面印证了关掉 `autoEnhancePrompt` 的必要性）。
     - **退化例外**：在「物体 + 全局统一风格迁移」类任务上，Visual Quality 与 Physical Realism 退化较轻（因为全局目标收敛到同一风格，而非多风格互殴）。
2. **MDMR-Bench（NeurIPS / 2026 年 10 月，[arXiv:2610.32459](https://arxiv.org/abs/2610.32459)，官方仓库 [github.com/LHRYANG/MDMR-Bench](https://github.com/LHRYANG/MDMR-Bench)，论文）**
   - 评测维度（百分制，默认 Gemini-3-Pro 裁判）：Following（指令遵循）、Consistency（一致性）、Composition（构图）、**Minimality（最小改动/不乱改非目标区）**、Quality（画质）。
   - 核心榜单数据：
     - **GPT-Image-2**：综合 **88.79**（总榜第 1）
     - **Nano Banana Pro**：综合 **85.1**
     - **Nano Banana 2**：综合 **81.2**（Following 88.0｜**Consistency 82.0**｜Composition 81.2｜**Minimality 72.1**｜Quality 84.1）
     - **Seedream 5.0 Lite**：综合 **78.8**（Following 86.2｜Consistency 74.0｜Composition 81.1｜Minimality 71.5｜Quality 84.3）
     - **Seedream 4.0**：综合 **77.8**（Following 85.3｜Consistency 73.4｜Composition 80.7｜Minimality 69.7｜Quality 82.8）
     - **GPT-Image-1.5**：综合 **77.5**（Following 90.3｜Consistency 72.1｜Composition 85.9｜**Minimality 56.8**｜Quality 85.6）
     - **FLUX.2（开源）**：综合约 **51.3**
   - **对你们最有价值的读数**：Nano Banana 在 **Consistency（82.0）** 和 **Minimality（72.1）** 上表现非常扎实（明显好于 GPT-Image-1.5 的 56.8），说明它更尊重你不想被乱改的底图区域；但 GPT-Image-2 代（你们在用的 `gpt-image-2-6-sunburst` 同家族后续迭代）已在综合分上反超 Nano Banana Pro，两者适合做核心镜头 A/B 互备。
3. **OmniContext / OmniGen2（2025 年 6 月，[arXiv:2506.18871](https://arxiv.org/abs/2506.18871)，论文）**
   - 常规多参考评测集中在 2–3 图；研究亦指出参考图若分辨率过低（如缩至 256px），指令遵循与主体结构会急剧模糊。

---

## 四、人物一致性专项

### 4.1 社区跨镜头保持同一人物的 5 种主流方案对比

| 方案 | 实操形态 | 社区实测评价 | 适用阶段 |
| :--- | :--- | :--- | :--- |
| **1. 单张高清定妆照** | 1 张正面、平光、中性纯底半身/特写 | 最省槽位，但**一转侧面/背面/俯仰角，模型靠猜，极易崩脸**（[Reddit r/nanobanana](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHZy3B4tNZF8psFATusweBDn2IwPmUIp4oWp-TOF08SnJvFsUW6D4RaX3CVP2nfwExbAdc_GafPF0gEjtfXTeuY_Ers2sI2LQo2yUqEB7uppPhGl4Qx3CumhhJoLrDK5id3o_byZv-kSJYlrBVEUv9bXcqhp8vtW3H4rTF5Q59iEcNZx3IRBeDdkmXbor0PoKM=)） | 仅正脸近景/微调镜头 |
| **2. 单张多角度三视图 / Character Sheet（最推荐零样本方案）** | 先用 Nano Banana 生成 **1 张拼图式设定表**（上排：正/左/右/背全身 A-pose；下排：正/左/右脸部特写，纯灰/纯白平光），后续所有镜头仅占 **1 个参考槽** | **Reddit `r/nanobanana` 和 OpenArt 官方最推崇的免训练解法**——既给足多角度三维信息，又只占 1 个槽位避免多图稀释（[Reddit 实测](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHZy3B4tNZF8psFATusweBDn2IwPmUIp4oWp-TOF08SnJvFsUW6D4RaX3CVP2nfwExbAdc_GafPF0gEjtfXTeuY_Ers2sI2LQo2yUqEB7uppPhGl4Qx3CumhhJoLrDK5id3o_byZv-kSJYlrBVEUv9bXcqhp8vtW3H4rTF5Q59iEcNZx3IRBeDdkmXbor0PoKM=)、[OpenArt Multi-View 文档](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQECw2y4CZCoqMffnKdi0EppMWnhMKLgLTO_3TcFVNr4bmIpJsL7zWMauMZuJUFlvz9v96u7Jatrmmqge9QE4ynCuBC6i1PvD0ckUNTWBGAGLjlHCTOR6kzffaXKSQ7afVwFugIeI1Kv2URXYDp2T6Xx)） | **最适合你们当前的古装静帧 API 管线** |
| **3. 3–5 张独立多角度/多表情图** | 分别上传正/侧/3/4 侧 + 全身比例图 | 脸更稳，但迅速吃光高质量参考配额；超过 5 张或光照不统一立刻触发稀释 | 单人戏且无复杂背景参考时 |
| **4. 平台保存句柄 + `@名称`** | OpenArt `character:<id>` / Higgsfield Soul ID | OpenArt 底层仍是将保存的多张图打包展开传给模型，优点是跨镜头版本统一管理不传错图（OpenArt MCP Schema 实查） | 系列剧资产管理 |
| **5. 训练 LoRA / IP-Adapter / PuLID** | 用 12–30 张图训 Flux/SDXL LoRA（如 Freepik Custom Character、ComfyUI） | 长篇跨百镜头的面部稳定性天花板，但失去 Nano Banana 原生语义推理与免训练敏捷度，且无法直接挂载到闭源 `nano-banana-3` | 自建本地 ComfyUI/Flux 管线时 |

### 4.2 Nano Banana 系列在人物一致性上的公开评价

- **口碑来源**：最早以匿名代号 `nano-banana` 在 LMArena 盲测断层登顶图像编辑榜，核心卖点就是免 LoRA 的身份锁定能力（[LMArena 评测追踪](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEhBXZQxSfbibXRPzmOAgyYBGLcNM85mgDZk6Wni3OVo3BxJlXO0uIiJxwn2waem--1NFlholdPiV_qnhw0YIsG9RFNdUh130ZH6xmX6ikpQ5ksxsZnbY4=)）。
- **强项**：
  - **「换服装不换脸」精准度极高**：在保持原姿态/原机位下换衣服、加道具时，五官与表情保真度名列前茅（[YouTube/评测汇总](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGvBISNY6drW673A0eNHdqG2J-e1HlB8PYRLiFs24Xf0sRuTkOAW0oqPmkS8jO1klJ3cw5H-laOX-Pzs9jEFvtxvFJw7MefndWIOchG7lfK6F96Zlt6r5hJw2F-FYAYfQ-g)）。
  - **「单变量换场景不换脸」**：只换背景且人物景别变化不大时，能自动重新匹配环境反射与受光。
- **弱项与明确边界**：
  - **同步大改「景别 + 姿态 + 极端光影」必漂移**：一次跨度过大时，五官会向通用脸漂移，且**身高、头身比、体型比例跨镜头极易漂移**（[YouTube 长序列评测](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGAXdqod6c2BippGb7Z3q1SzofZHRRUIgk_E1yJUK7BHwVgo9hou9wgim9XHoeQAcLubL6RoWdGQ5QqdLVdsLwhYpbNOg57B4vGWqQxMDAtr3IR250Y64R1fk3uKJ4QH1u4)）。
  - **纯文字管不住身材比例**：Reddit 实测明确指出，提示词里写身材约束对模型只是「建议」，要锁体态必须靠全身参考图或构图占位体（[Reddit 实测](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEr1mpfIiMXX7E0zPlHiEagJyX7B7-SrCUE9l_Iw2K7AE-3ly0rrt2R7Zp1R4ZOepC-q9MRmxAdvjlLgA9Hso3uUhkc97yRBBNnu9mnaXCFloFqgB8_iBH2I_AtnRAlCy9VdlLlgc3uZ1f4Kq0-WsZgNwG09Lu6INDvH9lHIQyMjx3FNj_jUlQMbbnMcw==)）。

---

## 五、对你们古装电影静帧管线的直接启示

### 5.1 现有「白模 + 古寺实拍」双图结构，要不要再塞第 3 张「电影调色/颗粒风格图」？

**结论：不要塞。这是典型的「职责重叠型伪需求」，弊大于利。**

1. **职责直接撞车**：你们现有的 **Image 2（真实古寺实拍）** 已经同时提供了材质微结构、日光方向、色温与胶片影调；再塞一张 **Image 3（某部电影的调色剧照或颗粒图）**，等于给同一个没有独立权重滑杆的模型喂了**两套互相打架的光影与色偏标准**。
2. **稀释白模几何保真 + 诱发 Style Bleed**：结合 MultiBanana 论文与社区案例，第 3 张带构图/景别的电影剧照极易发生两件事——(a) 把剧照里的前景遮挡物、人物轮廓或镜头构图渗漏进你的古寺；(b) 分摊注意力，削弱 **Image 1（Blender 白模）** 的建筑透视与柱网几何约束。
3. **证据核查**：目前**未找到公开可靠来源**证明「3D 白模 + 真实建筑实拍 + 第三方电影调色图」三图同喂比双图更写实。电影级颗粒、暗部染色、高光滚降属于全局后期特征，应通过**精炼的摄影语言描述（如具体胶片特性/光比）**或**成图后的统一 LUT / 达芬奇调色**解决，不要浪费一个高干扰的视觉参考槽。

### 5.2 如何把「张生、崔莺莺、红娘」放进白模/实拍古寺场景？

针对古装人物入场，社区与多参考基准指向两种可行架构（按稳定性排序）：

#### 方案 A（强烈推荐，工业最稳）：拆成「两步双图法」，永远把单次调用控制在 2–3 图内
- **Step 1（空镜定格）**：保持你们现行极稳的双图流——`Image 1 = Blender 白模（空镜，或含极简灰模人偶定站位尺度）` + `Image 2 = 古寺实拍锚`，用 `2K/4K` 生成最终写实古寺底图（锁定建筑材质、日光方向、地面阴影、空气透视）。
- **Step 2（人物植入）**：
  - `Image 1` = **Step 1 成品古寺空镜**（锁死 100% 建筑、机位、光线方向、影调）。
  - `Image 2` = **人物单张多角度定妆三视图（Character Sheet）**（正面+3/4 侧+侧面+全身古装形制，**必须纯灰/纯白背景、均匀平光、无任何强色偏**）。
  - 若同场有两人（如张生 + 崔莺莺），`Image 3` 放第二人的干净三视图；**三人同框（张生 + 崔莺莺 + 红娘）不建议单步硬塞 4 张图**，建议先植入主角两人，下一轮对话/二次编辑再植入第三人，避免人脸特征串味。
  - **为什么 Step 2 比单步三图稳得多**：把「白模转写实建筑」和「人物五官/服饰保真」两个高难度任务解耦，每一步只有一个高风险变量，完全符合社区「单步隔离变量」黄金法则。

#### 方案 B（单步三图直出，仅适合快速分镜/预演，且须满足严格前提）
- **槽位顺序**：
  - `Image 1` = **含人物占位灰模（Proxy/Mannequin）的 Blender 白模**（极其重要！没有灰模占位体，模型无法控制张生/莺莺的身高透视和相对位置）。
  - `Image 2` = **真实古寺实拍照片**（仅提供建筑材质、自然光方向、胶片影调）。
  - `Image 3` = **单一人物的中性平光纯底定妆三视图**（仅提供脸部身份与该套古装款式纹样）。
- **提示词必须显式写透 4 条边界**：
  1. Image 1 锁死相机机位、建筑透视与人物站位/体态比例，但所有灰模表面必须替换为真实物理材质（消除白模塑料感）；
  2. Image 2 只提取古建砖瓦木作材质、日光方向与自然电影影调，严格忽略 Image 2 里的原有建筑布局和任何路人/杂物；
  3. Image 3 只提取人物面部五官、发髻与古装形制，严格舍弃 Image 3 的纯色棚拍背景与平光，强制按 Image 2 的自然日光方向重新给人物打光并投射匹配方向的地面阴影；
  4. 显式 `autoEnhancePrompt: false`，分辨率优先 `2K` 或 `4K`（OpenArt 教程明确指出高分辨率能给细小五官与纹样留出足够像素空间）。

#### 「人物 + 强风格/实拍锚」同场最容易崩的 4 个位置
1. **光照与肤色打架**：如果古寺实拍锚是强逆光、昏暗室内或高对比夕阳，而人物定妆照是亮白棚光，模型要么把人物「P 成发亮的纸片贴图」（光影穿帮），要么强行把整张图拉成平光（实拍氛围全毁），要么强行压暗重绘人脸导致**脸崩/换人**。
2. **中远景小脸必然糊或失真**：人物在画面中占比小于 10% 时，哪怕给了高清三视图，1K 分辨率下五官依然会退化；必须上 2K/4K 或先中景定格再局部修复。
3. **三人同场身份串味**：张生、崔莺莺、红娘（尤其莺莺与红娘同为年轻古装女性）同时作为多张图传入，发饰、脸型和衣色极易互相污染。
4. **白模缺人物比例参照**：白模里只有空院子、文字写「张生站在廊下」，人物极易出现巨人/矮人透视错误或双脚悬空。

### 5.3 什么时候「三张图分工」成立？什么时候是伪需求？

- **成立的充要条件（必须同时满足）**：
  1. **三张图职责 100% 正交、互不覆盖**（典型如：`结构/机位白模` + `环境材质/光照实拍` + `纯底平光人物设定`；或 `人物` + `特定道具/资产` + `新场景`）；
  2. **风格/材质图与人物图之间没有极端画风鸿沟**（同属写实摄影体系，而不是「真人照片 + 强水彩/重油画」硬撞）；
  3. **每张参考图自身高度干净**（人物图纯底平光无干扰物，资产图主体清晰无多余文字水印）。
- **属于伪需求的场景**：
  1. **职责重叠**：例如已有真实古寺实拍锚，还要再塞一张电影剧照管调色/颗粒；
  2. **可用低成本确定性后期替代**：例如胶片颗粒、色温偏移、暗部抬升、暗角等，用文字或 LUT 远比塞第三张图稳定；
  3. **把「多图输入」当成「精确分层合成」**：需要像素级锁定 3 个以上复杂对象互不干扰时，单步多图一定会触发 MultiBanana 指出的结构过拟合畸变，必须拆成多步迭代或局部重绘。

---

## 六、收尾总结

### 一句话结论
**Nano Banana 的「三图分工」不是原生接口槽位能力，而是靠多模态理解 + 提示词硬声明实现的「软分工」——当三张图职责完全正交（如白模结构 + 实拍材质光照 + 干净纯底人物三视图）时勉强成立，但一旦职责重叠（再塞电影调色图）或超过 3 张，就会显著稀释结构保真并诱发串味，工业管线最优解仍是「单步 2 图、分步解耦」。**

### 最值得抄的 3 个配方（适配 OpenArt `nano-banana-3` / `gpt-image-2-6-sunburst`）

1. **配方 1：先出人物资产底卡——「单张 7 格中性平光三视图（Character Sheet）」（只占 1 个槽位）**
   - *来源改写*：Reddit `r/nanobanana` 高赞实测配方 + OpenArt Multi-View 实践。
   - *参数*：`autoEnhancePrompt: false`，`resolution: "2K"` 或 `"4K"`，`Image 1 = 选定人物定妆照`。
   - *提示词骨架*：
     > `Professional live-action film character reference sheet based on Image 1. Clean neutral mid-gray studio background, flat even diffused lighting, no harsh shadows, realistic 35mm photography. Two horizontal rows: top row shows four full-body standing views in relaxed A-pose (front, left profile, right profile, back) wearing the exact historical Tang/Song dynasty costume from Image 1; bottom row shows three close-up portraits (front, three-quarter, side profile). Strictly preserve facial bone structure, eye shape, hairstyle, hair ornaments, and costume fabric patterns across all panels.`
2. **配方 2：两步法 Step 2——「成品古寺空镜（Image 1）+ 人物三视图（Image 2）」精准植入**
   - *适用*：先用你们现有的白模+实拍双图出完空镜，再把人物放进镜头，彻底避免三图互殴。
   - *参数*：`autoEnhancePrompt: false`，`resolution: "2K"`/`"4K"`，`Image 1 = Step 1 古寺成图`，`Image 2 = 配方 1 生成的张生/崔莺莺三视图`。
   - *提示词骨架*：
     > `Keep Image 1 completely unchanged in architecture, camera angle, framing, materials, sunlight direction, and film color grade. Place the single character from Image 2 standing naturally [具体位置与动作，如 beside the weathered wooden corridor pillar on the left, looking toward the courtyard]. Strictly preserve the character's exact facial features, hairstyle, and historical costume details from Image 2, while completely discarding Image 2's gray studio background and flat studio lighting. Relight the character and costume to match the exact directional sunlight, ambient bounce light, atmospheric haze, and cast ground shadow of Image 1 so they integrate seamlessly as a real on-set film still.`
3. **配方 3：单步三图预演（仅限含人偶占位白模）——「正交三图 + 正负向边界锁」**
   - *适用*：必须一步到位测试构图与人物关系时（单主角优先）。
   - *参数*：`autoEnhancePrompt: false`，`resolution: "2K"`，`Image 1 = 含人物占位灰模的 Blender 白模`，`Image 2 = 古寺实拍锚`，`Image 3 = 人物中性平光三视图`。
   - *提示词骨架*：
     > `Photorealistic live-action historical Chinese film still. Role assignments: Image 1 strictly defines the exact 3D camera perspective, architectural geometry, framing, and the standing position, scale, and pose of the human figure—replace all untextured gray/white clay surfaces with authentic aged physical materials. Image 2 strictly provides ONLY the weathered brick/wood surface textures, natural sunlight direction, shadow contrast, and subtle film color tone—completely ignore Image 2's layout, buildings, and objects. Image 3 strictly provides ONLY the character's facial identity, hairdo, and costume design to replace the placeholder figure in Image 1—completely ignore Image 3's neutral background and flat lighting, and relight the character naturally to match Image 2's sunlight direction and shadows. Shot on 35mm cinema lens, authentic on-location photography, no clay render artifacts.`

### 不推荐的做法及理由

1. **在「白模 + 古寺实拍」之外再硬塞第 3 张「电影调色/颗粒风格参考图」**：与古寺实拍锚职责严重重叠，触发多风格打架、构图渗漏（Style Bleed）并稀释白模几何保真；调色与颗粒应交由文字微调或后期统一 LUT 处理。
2. **单次调用同时塞入多名主角（张生 + 崔莺莺 + 红娘）+ 白模 + 实拍（5 图硬出）**：跨越 MultiBanana 证实的 2–3 图稳定区，极易导致女性角色（莺莺/红娘）脸部与发饰串味、建筑透视过拟合畸变；多人戏应分步植入。
3. **用带复杂背景、强暖光或电影滤镜的剧照直接当「人物参考图」**：会引发强烈的环境/光影污染（Style Bleed），导致人物进入新光影场景时要么像贴图穿帮、要么脸型崩坏；人物参考必须先洗成**纯底平光三视图**。
4. **开启 OpenArt 的 `autoEnhancePrompt` 或只靠 `visualReferences[].label` 而不写正文分工**：自动增强会洗掉精确边界隔离词并引入幻觉画风；原始上传图的 `label` 在底模侧无公开语义保证，必须关闭自动增强并在正文中显式编号分工。
5. **用纯文字要求模型「保持身高比例」而不在白模里放人偶占位体**：实测表明模型对文本体型/比例约束仅视为软建议，缺乏几何锚点时跨镜头人物比例必然漂移。
