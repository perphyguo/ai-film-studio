# 任务：调研 Disney「GMR」Blender 插件 —— 事实、可获得性、对我们的可用性

你是 Codex（gpt-6.3-astra）。本次是**调研任务**，不是建模任务。

## 边界
- 只可在 `_ledger/reviews/raw_research_20261229_disney_gmr/` 内写文件（`out/`、`sources/`、`logs/`）。
- 不要读、不要改 `00_全剧/drafts/`、`approved/`、`shots/`、任何既有资产 / .blend / 图 / 锚点 / 台账；不要读其它评审目录。
- 不调任何付费 API、不生图、不跑 Blender 渲染；只做网络检索、读网页/PDF、写报告。
- 联网方式：本机 shell 无代理。用 `curl -sL --noproxy "*" --max-time 60 -A "Mozilla/5.0 ..."` 直连；若某站被墙/超时，换镜像或换源并在报告里标注「未能访问」。可写小段 Python 解析 JSON/HTML（标准库即可）。
- 本地已有：`sources/GMR_paper_siggraph_talks_2026.pdf`（12.2 MB，论文原文 3 页）与 `sources/GMR_paper_text.txt`（已抽文本，可直接读）。先读它，再上网核实与扩展。

## 要研究的东西（用户原话：「迪斯尼gmr插件 你让codex研究一下」）
「GMR」＝ DisneyResearch|Studios（苏黎世）＋ ETH Zürich 的 **Generative Motion Rig**：一篇 SIGGRAPH Talks 2026（2026-07-19–23, Los Angeles）的三页论文《A Generative Motion Rig for Artist-Driven Motion Authoring》（Buhmann, Agrawal, Borer, Vögeli, Sumner, Guay；DOI 10.1145/3799818.3812088），文中描述为一个 **Blender 插件**，架在生成式运动模型上，做「generative keyframing」。
**注意同名碰撞**：另有 GMR = General Motion Retargeting（人→机器人重定向），与本题无关；不得混写。

## 必答问题（按此结构写报告，每节都要来源）

### A. 它到底是什么（先读本地论文，再补网上信息）
1. 一句话定义 + 完整出处（作者、机构、会议、DOI、项目页 URL、论文 PDF URL、有无配套视频/补充材料，给出链接）。
2. 系统架构：client–server、ML-Poser（ProtoRes 系神经 IK）、ML-Betweener（默认 IBMM / Implicit Bézier Motion Model）、NMC（Neural Motion Curves）、generative layer / traditional layer、rig switching 与 synchronize。用你自己的话讲清数据流：用户改了什么 → 发到服务器 → 回写什么。
3. 能力清单：Direct control / Noise manipulation / Temporal control / Motion extension / Motion editing（inpainting mocap）/ 图层混合与 rig switching；各自论文里举的例子。
4. 论文给的实测数字与限制：22 s 追逐镜头、专业艺术家 <2 天（含学工具与分镜）；两份 1.5 小时、45 s parkour 用户测试；Motion editing 与 Synth2Track；限制（训练数据分布、out-of-distribution、加约束的稳定性/「pop」、复杂形态与多角色、风格—物理一致性）。
5. 范式定位：它**不是**新的 backbone，而是把已有运动生成模型接进 DCC 的「绑定层/工作流层」。它与「文本生成动作」模型的关系。

### B. 可获得性（2026-12-29 当天核查）
逐一查并给证据（URL + 抓取结果摘要/日期）：
- Disney Research 项目页（有无代码/插件/权重/申请表的下载或链接）；
- 论文 PDF 里的脚注/致谢/项目页是否提到代码、数据、视频、Blender 版本要求；
- GitHub 搜索（`Generative Motion Rig`、`GenerativeMotionRig`、`GMR Blender`、作者名 Buhmann / Guay / Agrawal / Vögeli / Borer、`SKEL-Betweener`、`Implicit Bezier Motion Model`、`IBMM motion`、`ProtoRes`、`Synth2Track`）；看是否有 Disney/ETH 官方仓、第三方复现、权重、Blender 扩展；
- HuggingFace 模型/数据集；Blender Extensions / Blender Artists / GitHub topics（blender-addon）；
- arXiv / ACM DL / 作者主页 / ETH 页面 / 视频平台（YouTube/Vimeo，论文里的 accompanying video 在哪）；
- **结论要明确**：截至查询日，官方代码/插件/权重是否公开？论文许可（CC BY-NC-ND 4.0）对「照论文复现」意味着什么？若找到任何可运行实现，给链接、许可证、依赖。
- ⚠ 如果没找到，就写「未开源；截至 2026-12-29 未检索到官方或第三方可运行实现」并列出你查过的入口，不要为了交差编造。

### C. 支撑它的那一串工作各自开源吗
ProtoRes（Oreshkin 2022）、SKEL-Betweener / NMC（Agrawal 2024, SIGGRAPH Asia/TOG）、IBMM（Vögeli 2025, MIG）、Flexible Motion In-betweening（Cohan 2024, arXiv 2405.11126）、Synth2Track（Buhmann 2025）。各查一次是否有公开代码/权重（GitHub/HF/项目页），许可证；哪一部分是可拼出「贫民版 GMR」的。

### D. 今天就能用的替代方案（重点，决定我们是否要等 Disney）
分两栏，每项给：是什么、输入→输出、是否进 Blender（原生插件/导出 FBX/BVH/glTF）、费用（精确到官网公开档位；查不到写「未查到」）、硬件要求、许可证/商用条款、独立判断「与我们相关度」：
1. **开源/免费**：文本或稀疏关键帧→人体动作的生成模型（如 MDM、MotionDiffuse、T2M-GPT、MoMask、MotionLCM 以及 2026 年新出的同类；有 Blender 插件的更好）；视频→动作/无标记动捕开源（如 GVHMR、WHAM、TRAM 等，若存在）；Blender 自带/社区动作工具（Mixamo 虽免费但属 Adobe 云；Rokoko/Plask/DeepMotion/Move.ai/Cascadeur 归商用栏）。
2. **商用**：Cascadeur、Rokoko Vision/Studio、Plask、DeepMotion Animate 3D、Move.ai、Wonder Dynamics/Wonder Studio、Adobe Mixamo、以及 2026 年新出且相关的；价格、免费额度、是否适合单人小作坊。
对每一项的检索都必须实际抓官网页面，不要凭记忆写价格；记下抓取日期。若 2026 年的最新格局你搜不到可靠信息，就如实写「未能核实」。

### E. 对我们的适配判断（结合下面项目实情，给可执行结论）
**项目实情**：21 集古装短剧《西厢记》AI 漫剧/短剧；美术管线是：Blender 5.2.2 本地 Cycles（GTX 1650 Ti 4 GB）做 3D 场景资产与白模底图 → 图像模型（gpt-image-2.6 等）出成片参考图 → 视频模型做镜头。**目前没有 3D 角色、没有绑定、没有动捕**；人物是 2D 形象（莺莺、红娘、张生、老夫人等）。分镜以 2D 母版与场景锚点为准。本地无 Linux 服务器/大显存。
1. 假如有一天拿到 GMR（或等价物）：它能替我们做什么（例如：3D 角色预演/走位 blocking、双人动作参考、给 i2v 当动作底片）；不能做什么（角色是 2D 形象；需要 3D 角色与骨架；需要服务器 GPU）。
2. 真要试，最小路径是什么：输入资产要准备什么（角色 rig / SMPL 类骨架？BVH？）、硬件门槛（论文的 GPU server 规格、能否跑在 4 GB 消费卡上）、以及如果只有开源 betweener 没有官方插件，能拼到什么程度。
3. 结合我们「先出多张参考静帧、再图生视频」的路线：动作生成/3D 角色动画对成片质量影响有多大？是「锦上添花」还是「当下不必要」？给出直白结论：**跟进 / 观察 / 忽略** 三选一，并写理由（≤6 行）。
4. 若「观察」，写一个观察触发条件（例如：官方开源 / 出现可用的开源替代 / 我们开始做 3D 角色集时）。

### F. 不可核实的诚实条款
每条事实后面尽量追 URL；只用记忆拿不准的写「未核实」；价格/许可/日期属于易变事实，必须带来源与抓取日期。不要写成营销稿。

## 交付
1. `out/REPORT_DisneyGMR_Codex调研.md`：按 A–F 结构，≤450 行；开头给「10 行结论摘要」；末尾给「来源总表」。
2. `out/sources_checked.md`：每行一条 `URL | 抓取时间 | HTTP 状态/结果 | 用途`（你实际抓过的全部入口，含搜了没找到的）。
3. 完成后 stdout 给 ≤12 行摘要（结论三选一 + 可获得性结论 + 最值得用的 2–3 个替代 + 报告路径）。
4. 预算：≤30 分钟、≤45 次工具调用；不要反复抓同一页超过 2 次；信息够了就收。若确有必要可超出，但要在 PROGRESS 里写明。
