# 独立研究意见：白模一致性 vs 纯文本生图内容丰富性（Gemini 视角）

> **研究日期**：2026-12-27｜**立场与专长**：Gemini（Antigravity），侧重多模态图像生成机制、多参考图权重分配与提示词工程
> **只读合规声明**：本轮严格执行**纯只读研究与方案讨论**——**0 生图、0 视频/3D 生成、0 生图 API 调用、0 项目文件写入、未触碰 `approved/` 及任何受保护目录**。
> **结论独立性声明**：**未交换**（本轮未读取 Codex 同期意见，亦未与对方交换任何结论，完全独立完成）。
> **本轮已核验本地文件与素材清单**：
> - 规范与账本：[SOP_场景一致性_单权威锚与硬门禁_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/SOP_场景一致性_单权威锚与硬门禁_v1.md)、[EP01_S01_场景事实表_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_场景事实表_v1.md)、[生图路由账本.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/生图路由账本.md#L1600-L1693)
> - S01 自叙段重构与实测：[EP01_S01_老夫人自叙段落_分镜重构事实包_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_老夫人自叙段落_分镜重构事实包_v1.md)、[EP01_S01_老夫人自叙段落_Codex与Gemini联合裁定建议_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_老夫人自叙段落_Codex与Gemini联合裁定建议_v1.md)、[EP01_S01_老夫人自叙段_GateA纸面修订_初验_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_老夫人自叙段_GateA纸面修订_初验_v1.md)、[D3_提示词包_S01重构_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D3_提示词包_S01重构_v2.md)
> - Nano Banana 3 调研与实测：[Gemini问答_参考图能力_结论_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/Gemini问答_参考图能力_结论_v1.md)、[EP01_景别与人物形象一致性约束_网络调研_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_景别与人物形象一致性约束_网络调研_v1.md)、[EP01_S01_D1首帧20张与静音首帧视频_总控初验_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_D1首帧20张与静音首帧视频_总控初验_v1.md)、[EP01_S04C12P1_肯定句构图锁_2K验证_落裁记录_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S04C12P1_肯定句构图锁_2K验证_落裁记录_v1.md)、[SCNET_LumaCraft_EP01_S01-C14-P1_多参考音频测试_v1_落裁记录_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/SCNET_LumaCraft_EP01_S01-C14-P1_多参考音频测试_v1_落裁记录_v1.md)，以及 Gemini API 官方多图生图文档（MCP `gemini-api-guides/image-generation.md`）
> - 白模资产与 Codex 脚本：[CODEX_GPT63_EP01白模动画_任务包_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/CODEX_GPT63_EP01白模动画_任务包_v1.md)、[CODEX_gpt-6.3-astra_EP01白模动画_回报_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_回报_v1.md)、[render_ep01.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/codex_gpt63/render_ep01.py)、[street.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/codex_gpt63/street.py)、[quat_proxy.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/quat_proxy.py)、[mpfb_proxy.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/mpfb_proxy.py)、[C3_T6_depth_S04-11.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/C3_T6_depth_S04-11.py)
> - 实际目视核验图像：[contact_0_120s.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/gemini_v4_opening/contact_0_120s.jpg)、[keyframes_4_76s.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/gemini_v4_opening/keyframes_4_76s.jpg)、[keyframes_56_98s.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/gemini_v4_opening/keyframes_56_98s.jpg)、[S01_重构加字幕样片_抽帧核验_v1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/S01_重构加字幕样片_抽帧核验_v1.jpg)、[S01_重构分镜对照示意_v1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/S01_重构分镜对照示意_v1.jpg)、[S01_GateB_新增5张核验联系表_v1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/S01_GateB_新增5张核验联系表_v1.jpg)、[D1_EP01_S01-C03b-P1_首帧_v2.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/D1_EP01_S01-C03b-P1_首帧_v2.jpg)、[CROP-S01-Corridor_clean_v2.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/CROP-S01-Corridor_clean_v2.jpg)、[联卡_红娘_欢郎_v1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/联卡_红娘_欢郎_v1.jpg)、[S01_P0_v5_四张核验联系表_v1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/S01_P0_v5_四张核验联系表_v1.jpg)、[_sheet_S01.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/renders_T4_EP01_S01逐镜白模/_sheet_S01.jpg)、[PREVIZ-EP01_GPT63_全87镜首尾联系表_1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_gpt63_astra_白模动画_v1/PREVIZ-EP01_GPT63_全87镜首尾联系表_1.jpg)

---

## Q1｜根因诊断：「呆愣站院子」vs「围坐小厮旁」究竟是谁导致的？

### 先纠偏一个关键工程事实

逐项核验 [D3_提示词包_S01重构_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D3_提示词包_S01重构_v2.md#L64-L98)、[生图路由账本.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/生图路由账本.md#L1640-L1677) 与成图 [D1_EP01_S01-C03b-P1_首帧_v2.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/D1_EP01_S01-C03b-P1_首帧_v2.jpg) 后，必须先指出一个很容易混淆的事实：

- **我方「红娘和小厮呆站在廊院」这镜（`S01-C03b-P1`）根本没有使用任何 3D 白模**（Gate A 明确 `0 新建 3D 白模`），它只传入了 2 张 2D 写实图：`Image 1 =` [CROP-S01-Corridor_clean_v2.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/CROP-S01-Corridor_clean_v2.jpg)（空廊道纯裁切）＋ `Image 2 =` [联卡_红娘_欢郎_v1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/联卡_红娘_欢郎_v1.jpg)（双人正面证件照式定妆拼图）。
- **真正用了白模的反打组 `S01-C13/C14/C15/C17`**（见 [S01_P0_v5_四张核验联系表_v1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/S01_P0_v5_四张核验联系表_v1.jpg)）同样出现了「人物直挺挺立正站在石板带」的僵硬感。用户体感其实是把「工作流强约束版（`C03b-P1` 无白模）＋真白模版（`C13–C17`）」的两类呆板合并归因给了白模。

### 根因权重排序（机制层拆解与可核验证据）

| 排序 | 根因维度 | 预估归因占比 | 机制解释 | 本地可核验证据路径 |
|---|---|---:|---|---|
| **1** | **上游防守型调度与“拆散/冻结”Prompt 指令（主动把人物写呆了）** | **~45%** | `C03b-P1` 为保 B7「莺莺正脸留给 C14」主动把莺莺从本镜删去（从主仆三人互动降级成两仆廊下罚站）；又为防欢郎下装漂移，在 Prompt 里直接下死命令：`hands lowered`、`partly screened by a vermilion veranda pillar`、`Leave a clear airy band... between them`、`never shoulder-to-shoulder in a tight vertical cluster`、`both waiting, still and attentive; neither speaks`。模型只是**忠实执行了“隔柱罚站、互不交流”的指令**。反观 Gemini 旧片（[contact_0_120s.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/gemini_v4_opening/contact_0_120s.jpg) 第 2 行第 4–5 格），无任何防漂移束缚，模型直接命中影视高频先验——「照应/作伴」＝**紧密三角围坐＋红娘伸手轻揽肩头＋三人视线汇焦小厮**。 | [D3_提示词包_S01重构_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D3_提示词包_S01重构_v2.md#L73-L86) vs [contact_0_120s.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/gemini_v4_opening/contact_0_120s.jpg) |
| **2** | **多参考“证件照姿态泄漏”＋单权威硬锁引发的分布坍缩（Mode Collapse）** | **~25%** | 在 Nano Banana 3 中，每张参考图占约 1120 视觉 token。[联卡_红娘_欢郎_v1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/联卡_红娘_欢郎_v1.jpg) 是**正视平光、双肩僵直的棚拍定妆照**，而 `Image 1` 是空旷无人的建筑透视。当 Prompt 顶部把 `copy its layout` 设为最高优先级且无强动作描述时，注意力机制会发生 **Pose Leakage（姿态泄漏）**——直接把定妆照的直立肩颈姿态“粘贴”进空廊，生成分布坍缩向最安全、最低熵的立正均值解。 | [联卡_红娘_欢郎_v1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/联卡_红娘_欢郎_v1.jpg)、[D1_EP01_S01-C03b-P1_首帧_v2.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/D1_EP01_S01-C03b-P1_首帧_v2.jpg) |
| **3** | **既有白模自身低信息密度与僵硬轮廓（仅作用于真用白模镜，如 C13–C17）** | **~15%** | 核验 [_sheet_S01.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/renders_T4_EP01_S01逐镜白模/_sheet_S01.jpg) 与 [PREVIZ-EP01_GPT63_全87镜首尾联系表_1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_gpt63_astra_白模动画_v1/PREVIZ-EP01_GPT63_全87镜首尾联系表_1.jpg)：T4 白模是无肢体/无手指的纯色胶囊木偶，GPT-6.3 版也只用了 6 个通用 `Idle_Loop`（手放膝前、不碰茶盏、无交互）。生成模型把低信息量色块剪影当作**空间边界约束**，因剪影内缺乏倾身、手势、道具接触等线索，只能在呆立木偶轮廓内“填皮肤和衣服”，导致 [S01_P0_v5_四张核验联系表_v1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/S01_P0_v5_四张核验联系表_v1.jpg) 站姿工整但缺乏松弛生活气。 | [_sheet_S01.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/renders_T4_EP01_S01逐镜白模/_sheet_S01.jpg)、[CODEX_gpt-6.3-astra_EP01白模动画_回报_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_回报_v1.md#L56-L60) |
| **4** | **景别/画幅压缩差 ＋ 黑名单吃光提示词注意力预算** | **~10%** | `C03b-P1` 全长 4691 字符，**超过 60% 是冲突规则、两套黑名单（18 个 `NO ...`）和长风格锁**，真正写人物状态和情绪的不足 300 字符；加上 28mm 横屏广角让空墙空砖占掉 >65% 画面，人物天然显得孤立。旧片是 9:16 竖屏近景，三人填满 80% 画面，且 100% 词元预算都投入在人物互动与暖光氛围上。 | [D3_提示词包_S01重构_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D3_提示词包_S01重构_v2.md#L73-L94) |
| **5** | **「白模设计确实比纯文本生图复杂」的制作带宽上限** | **~5%（直接）/ 间接放大第 3 项** | 在 `C03b-P1` 上它不是直接原因（因未用白模），但用户的直觉在**制作经济学**上成立：用文字写一句「两人俯身围坐、一手搭肩、眼神含笑」只需 3 秒，而在 3D 里摆出自然的多人围坐、手指搭肩、衣褶与桌案小道具比纯文难一个数量级——因此工程上偷懒只做了 `Idle_Loop` 呆站白模，**间接制造了第 3 项**。 | [render_ep01.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/codex_gpt63/render_ep01.py#L97-L135) |

> **Q1 小结**：**不是“用了白模就必然呆板”，而是“防守型调度把人拆散＋证件照/木偶无互动轮廓＋黑名单挤占语义预算”共同扼杀了丰富度。**

---

## Q2｜评估用户设想 A（先纯文本出细节 → 搬进白模 → 用白模出终版）

### 机制判定：**原样链路不成立（存在严重信息漏斗损耗与一致性反噬），必须改造。**

把设想 A 拆解成信息流：`Text → 纯文本图 (A1) → 重建为 3D 白模 (A2) → 白模生图 (A3)`，它在多模态生成机制上会撞上 **4 道硬墙**：

1. **信息漏斗瓶颈（低多边形白模承载不了 65% 的“丰富度”来源）**
   - 纯文本图之所以生动，只有约 **35% 归因于宏观几何**（谁坐哪、倾身角度、家具排布），而约 **65% 归因于微尺度高频语义**（瞳孔视线汇焦、眉眼笑意、手指轻按衣肩的受力形变、织物柔软垂感、桌角杂而不乱的生活器物与空气光感）。
   - 一旦把 A1 抽象回 3D 白模 A2，这 65% 的高频信息被彻底丢弃；等 A2 进入 A3 时，生图模型看到的仍是低熵几何体，在强约束与黑名单下，大概率重新坍缩回“干净、拘谨、塑料感”的均值解，**把原本辛辛苦苦抽出来的生动感又洗掉了**。
2. **两次跨模态转译漂移（Telephone Game）**
   - 纯文本图往往带有「非物理但极有张力的电影透视」（例如略微压缩的前后景距、为了情绪而微调的肩宽与视线高度）。人工或代码把 2D 透视硬反推成 3D 物理相机坐标时，极易把原本紧凑亲昵的构图拉平、拉散。
3. **把纯文本图的不一致“合法化并固化”进 3D（最危险的工程反噬）**
   - 无锚纯文本生成 A1 时，模型必然按通用古装先验自由发明门窗、柱距、砖型与道具（就像旧片把蜡烛、西洋火漆印、未知廊院塞进西厢）。如果把 A1 的场景细节搬进白模，就等于**把场景幻觉固化成 3D 几何事实**，直接击穿 [SOP_场景一致性_单权威锚与硬门禁_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/SOP_场景一致性_单权威锚与硬门禁_v1.md) 刚跑通的 Gate 0 权威链。
4. **成本结构倒挂**
   - 逐镜把 2D 概念图反向重建为高精度 3D 场景与角色交互 Pose，是传统 CG 管线里最贵的精修 Layout 工序，投入产出比远低于利用原生多模态模型的 2D 锚点复用。

### 推荐的改进链路（保留用户直觉的精华，绕开信息漏斗）

核心原则：**先锚定空间，再探索互动；让 3D 只搬运它擅长的 35%（机位、互动拓扑、中尺度道具占位、真实光向阴影），把 65% 的高频丰富度留在 2D 写实层完成。**

推荐两条可落地的替代链路（优先链路 I）：

- **改进链路 I（主力推荐）：`Gate 0 写实空景锚定底` ＋ `2.5D 混合底图（实景投影＋精细光影素模）` ＋ `多轮局部精修`**
  1. **只借“互动概念”，不借“房间”**：若需灵感，纯文本快速出 1 张「导演情绪概念图」，**仅人工提取两点**：①人物互动拓扑（如围坐三角、俯身搭肩、视线交点）；②符合场景事实表的软装道具清单（如木凳、笸箩、折枝、果盘）。**绝不把它的建筑房间搬进 3D，也绝不整图入参。**
  2. **细节烘焙 / 2.5D 混合底图（Hybrid Pre-comp Plate）**：在 Blender 中把**已过 Gate 0 冻结的写实空景锚**（如 `Plate-D` 或 `CROP-S01-Corridor_clean_v2`）相机投影为环境底，放入摆好**互动姿态**的 MPFB 真人素模与中尺度道具块，用精确单太阳光（az150°/alt35°）渲染出**一张包含真实投影的「实景环境＋精细素模人物/道具」混合底图**。
  3. **≤2–3 图一次成图**：`Image 1 = 混合底图`（同时锁死房间一致、机位透视、互动姿态、道具占位、真实光影），`Image 2 = 角色定妆联卡`（仅锁人脸/发饰/服色），Prompt 用**高密度肯定句**专注描写神情、视线、衣褶与材质（精简冗余黑名单）。
  4. **多轮局部精修（In-context Refinement）**：若首帧一致性满分但生活气息仍略“素”，不再整帧重抽，而是在同一对话/上下文中发一条短增量编辑指令（例如仅在木凳边添一只素编小篮与一枝白梨花、微调嘴角笑意），守住构图零漂移的同时拉满微细节。
- **改进链路 II（次选，用于无现成空景锚的新机位）：`精细光影白模定框架` ＋ `同源写实锚定材质` ＋ `裁切级细节参考`**
  - 当新机位没有现成写实空景图可供 2.5D 投影时，用精细光影素模作 `Image 1`，同源写实锚作 `Image 2`，角色联卡作 `Image 3`，先出该机位的写实首帧（兼作新锚），再用多轮局部精修补细节。

---

## Q3｜评估用户设想 B（多参考分工：白模定框架 + 纯文本图定细节）

### 机制判断：为什么“按图分工”在 Nano Banana 3 上既可行、又极其脆弱？

结合官方多图指南（`gemini-api-guides/image-generation.md`）与本地实测（[Gemini问答_参考图能力_结论_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/Gemini问答_参考图能力_结论_v1.md)、[EP01_S04C12P1_肯定句构图锁_2K验证_落裁记录_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S04C12P1_肯定句构图锁_2K验证_落裁记录_v1.md)）：

1. **架构真相（软注意力路由，无硬槽位隔离）**：
   - Nano Banana 3 API 确实支持最多 14 张参考图（对象高保真 + 角色一致 + 风格参考），每张约消耗 **1120 视觉 token**（本地 S04 4 图实测 `4480 IMAGE tokens`）；内置 `image-generator` 工具硬上限为 **3 张**（超 3 张报 `maxItems: got 4, want 3`）。
   - 但与 ComfyUI 的 `ControlNet Depth + IP-Adapter` 在特征层物理硬解耦不同，Nano Banana 3 是**原生统一多模态注意力架构**：所有参考图都被编码为同空间视觉 token，**“分工”完全依赖文本指令（`displayName` + `Image N`）与 `thinkingConfig` 的规划推理去执行软路由**。
2. **高熵写实图劫持定律（Photorealistic Hijack Law）**：
   - 素色白模的高频视觉信息量极低，属于“异域抽象图”；纯文本写实细节图的高频信息量极高，且与目标输出（35mm 实拍电影帧）处于**同一像素分布域**。
   - 当两者并列进入注意力层，如果细节图本身带完整构图、房间和人物，模型为了最大化写实似然，**会本能地把高权重倾倒给高清写实图，反过来覆盖/歪曲白模的相机焦段、站位和光向**——这正是 S01 首批测试中「正面全景母版跨 180° 劫持反打白模」的同源机制（见 [EP01_S01_D1首帧20张与静音首帧视频_总控初验_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_D1首帧20张与静音首帧视频_总控初验_v1.md#L33-L41)）。
3. **成立的 3 个必要前提**：
   - **前提 1（细节图必须“去构图化”）**：纯文本细节图**严禁给整场全景**，必须先经本地纯裁切，只留下**局部软装道具块或极近景互动手势裁片**，剥夺其竞争大框架透视的能力；
   - **前提 2（光向与机位大方向零矛盾）**：细节裁片与白模必须同为自然侧晨光、不得出现暖烛光 vs 日光或 180° 光向反转；
   - **前提 3（参考总数严格压在 ≤3–4 张，且启用 API `thinkingConfig.thinkingLevel="HIGH"`）**：实测 4 图已是精细构图约束的拐点，超过 4–5 张后，即使 API 允许至 14 张，跨图特征串扰和指令遵循率也会显著下滑。

### 具体可执行写法（参考图顺序、`displayName`/交错绑定与 Prompt 句式）

> **通道注意**：内置通道上限 3 张，放不下「白模＋场景锚＋身份联卡＋细节图」4 图，因此本配置默认运行于 **API `gemini-nano-banana-3`**，且必须按正确 REST 路径开启 `generationConfig.thinkingConfig.thinkingLevel = "HIGH"`（本地 S04 实测已证明顶层 `generationConfig.thinkingLevel` 会触发 `400 Unknown name`）。

**1. 参考图物理传入顺序与 `inlineData.displayName`（强制按“硬结构→环境材质→身份→局部细节”降序，采用图文交错输入）**：

```json
[
  {"text": "Image 1 [LAYOUT_CAMERA_POSE_LOCK]: 3D shaded gray clay model defining ONLY camera framing, perspective, character blocking/poses, prop placement, and sunlight shadow direction."},
  {"inlineData": {"mimeType": "image/png", "displayName": "Image1_LAYOUT_CAMERA_POSE_LOCK.png", "data": "<b64>"}},

  {"text": "Image 2 [SCENE_MATERIAL_ANCHOR]: Frozen live-action plate defining ONLY architecture materials, brick/wood patina, and daylight colour palette."},
  {"inlineData": {"mimeType": "image/jpeg", "displayName": "Image2_SCENE_MATERIAL_ANCHOR.jpg", "data": "<b64>"}},

  {"text": "Image 3 [CHARACTER_IDENTITY_SHEET]: Split identity sheet (LEFT half = Hongniang; RIGHT half = Huanlang) defining ONLY faces, hair, and garment designs. Ignore its flat studio lighting and stiff standing posture."},
  {"inlineData": {"mimeType": "image/jpeg", "displayName": "Image3_CHARACTER_IDENTITY_SHEET.jpg", "data": "<b64>"}},

  {"text": "Image 4 [LOCAL_DETAIL_PROP_PATCH]: Cropped detail patch defining ONLY micro-surface texture, fabric drape folds, and small lived-in prop richness. NEVER copy its camera angle, background architecture, or faces."},
  {"inlineData": {"mimeType": "image/jpeg", "displayName": "Image4_LOCAL_DETAIL_PROP_PATCH.jpg", "data": "<b64>"}}
]
```

**2. 职责分工与冲突裁决 Prompt 核心句式（肯定句前置＋每张图“只抽/必弃”对称声明）**：

```text
ROLE ASSIGNMENT & CONFLICT RESOLUTION (STRICT HIERARCHY):
- Image 1 (LAYOUT_CAMERA_POSE_LOCK) — HIGHEST PRIORITY for 3D geometry: strictly preserve its 28mm camera position, horizon line, character positions, leaning/interacting body silhouettes, head gaze directions, prop placements, and raking morning sunlight shadow angles. COMPLETELY DISCARD its gray clay material, smooth untextured polygons, and 3D render surface.
- Image 2 (SCENE_MATERIAL_ANCHOR) — HIGH PRIORITY for world continuity: apply its exact weathered vermilion columns, pale square stone paving, whitewashed lime plaster, and airy Kodak Vision3 250D morning daylight palette onto the architecture from Image 1.
- Image 3 (CHARACTER_IDENTITY_SHEET) — IDENTITY ONLY: map the LEFT half face/hair/coral-orange jacket & ivory skirt to the leaning maid on the left of Image 1; map the RIGHT half face/topknot/bamboo-green robe to the boy on the right of Image 1. COMPLETELY DISCARD their stiff frontal studio posture and gray backdrop.
- Image 4 (LOCAL_DETAIL_PROP_PATCH) — LOWEST PRIORITY, MICRO-DETAIL ONLY: borrow only its organic woven fabric creases, natural skin micro-texture, and subtle lived-in prop craftsmanship for the wooden stool and carried bundle. NEVER allow Image 4 to alter Image 1's framing, Image 2's architecture, or Image 3's faces.
- CONFLICT RULE: If any two references disagree, spatial layout and lighting direction obey Image 1; architecture materials obey Image 2; character faces and costumes obey Image 3.

POSITIVE SCENE & INTERACTION DESCRIPTION (camera & action first):
Horizontal 16:9 live-action Tang-era historical cinema still, 28mm lens at eye level matching Image 1...
[用肯定句详细描写互动眼神、手势接触、道具细节与自然光影；避免堆叠画外物体否定句]
```

### 会破坏分工的 5 类典型失效模式

1. **写实先验劫持**：`Image 4` 未裁切而保留完整透视/房间，直接拉歪 `Image 1` 的机位和景别；
2. **光向冲突**：`Image 4` 为室内暖烛光或正面柔光，与 `Image 1/2` 的单东窗晨光（az150°/alt35°）打架，导致人物脸部平光、地面出现矛盾双影；
3. **跨 180° 复用**：把正面机位图塞给反打机位当材质/细节参考，立刻引起光斑左右翻转和门窗串场；
4. **超 3–4 图的注意力稀释与属性串色**：视觉 token 堆积后，模型在 `Image 3` 人物脸和 `Image 4` 人物脸之间发生混合（串脸），或服饰色块错位；
5. **白模平光质感泄漏**：若白模为高饱和纯色塑料块且无阴影，强锁 `Image 1` 会让人物边缘残留 CG 塑料感与生硬直边。

### 明确裁断

> **设想 B 不是能直接全量落地的生产方案，而是“必须先做受控 A/B 验证的工程假设”。**
> 原因：① 本地至今尚未实测「带光影白模 ＋ 局部细节裁片 ＋ 角色联卡」在 `thinkingConfig.thinkingLevel="HIGH"` 下的分工稳定性；② 既有实测已反复证明，未经去构图化处理的写实图对白模存在强劫持效应；③ 它强依赖 4 图 API 通道，若在单镜 A/B 中未能显著赢过「2.5D 混合底图（仅 2 图、内置免费通道可用）」，则不具备投入全剧量产的性价比。

---

## Q4｜GPT-6.3 精细白模可行性评估

### 先澄清：为何上次 `gpt-6.3-astra` 的白模显得“粗糙”？

核验 [CODEX_GPT63_EP01白模动画_任务包_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/CODEX_GPT63_EP01白模动画_任务包_v1.md#L40-L60)、[render_ep01.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/codex_gpt63/render_ep01.py) 与 [street.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/codex_gpt63/street.py) 可见，**上次粗糙主要源于任务包硬限制，而非 GPT-6.3 的建模上限**：
- 任务包强制要求：只读复用粗糙灰盒 `.blend`（T4/T6）、强制使用 Quaternius 低模假人、**明令禁止手调骨骼偏角**（仅循环 6 个库动作）、强制 Workbench `STUDIO` 无真实阴影渲染、640×360 分辨率；连 S02/S03 场景也只是 78 行 `create_cube / create_uvsphere` 块体示意。

### 分层工程可行性评估（基于本机 Blender 5.2 + Python + MPFB / UAL1-2 资产）

放开上次限制后，让 `gpt-6.3-astra` 生成「特别细致的白模」属于**高价值部分可行**，必须严格区分**该由 3D 精细化的层**与**不该让代码硬捏的层**：

| 建模对象 | 可行性 | 技术实现路径（本机零额度环境） | 瓶颈与边界 |
|---|---|---|---|
| **古建构件**（梁柱、柱础、木格窗棂、门槛、大方石砖缝、屋檐椽瓦、门扇） | **极高** | Python `bpy/bmesh` 参数化建筑模块库（`arch_tang_lib.py`），加 `Bevel` 倒角与真实砖缝凹凸，直接对齐 [EP01_S01_场景事实表_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_场景事实表_v1.md) 尺寸 | 无明显瓶颈，这是代码生成 3D 的绝对强项 |
| **家具与陈设**（案几、圈椅、木凳、屏风、茶盏、香炉、瓶罐、笸箩、折信、书卷） | **高** | `bmesh` 旋成体（`spin` 做器皿）＋阵列/布尔＋比例精确摆位，封装为 `prop_tang_lib.py` | 复杂雕刻纹饰不建议纯代码雕，做到轮廓与体量精准即可 |
| **帷幔、地毡、宽松袖摆/披帛** | **中高** | Blender Cloth 物理模拟（20–30 帧自动 `ptcache.bake` 冻结静态褶皱）或参数化垂坠波浪网格 | 全身复杂唐代襦裙多层次织物模拟易穿模，止步于「大轮廓垂感＋门楣帷幔」 |
| **人物姿态与互动关系**（围坐、俯身、手搭肩、递物、视线朝向） | **中高（需改用静态姿态绑定）** | **弃用纯胶囊木偶与机械循环动作**！优先复用本机已有的 **MPFB 2 真人比例基础网格**（[mpfb_proxy.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/mpfb_proxy.py)，19,158 顶点＋亚洲男女青年 `macrodetails` 体型）或给 Quaternius 65 骨骨架加**静态单帧 Pose 字典**（D1 首帧是静态图，不需要切 NLA/Slotted Action，因此不会触发 Blender 5 切动作崩溃！可直接用 FK/IK 精确设脊椎前倾、颈部转角、肩肘腕贴合小厮肩部/道具坐标） | 精细十指微动作、写实五官与微表情属纯代码 3D 硬天花板，**绝不应强求** |
| **精确光向、软硬阴影与逐镜机位/深度图** | **极高** | 放弃无光 `STUDIO` 平光！改用 **Blender EEVEE Next**，设唯一 `SUN` 平行光精确锁定 `azimuth=150° / altitude=35°`，开启真实接触阴影（Contact Shadows）与 AO，输出 `1344×756` 16:9 素模图（并可复用 [C3_T6_depth_S04-11.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/C3_T6_depth_S04-11.py) 同步出 Depth 图）；或做 **Camera Projection 2.5D 混合底图** | 内存偏紧（本机剩余物理内存曾低至 <0.5 GiB），需单帧静态串行渲染、关闭冗余缓存 |

### 工程渲染预设、验收指标与耗时估算

- **材质分层建议（关键机制纠偏）**：用于 D1 首帧引导的精细白模，**强烈建议弃用现有高饱和七色假人**（易致塑料/彩泥质感泄漏），改为**中性暖灰哑光素模（Clay Roughness 0.85）**为主，仅靠轻微明度差（如深灰木构、中灰人物、浅灰石砖）区分层次，必要时另渲一张独立 ID 色块图供人工核对。
- **渲染预设**：EEVEE Next，1344×756（16:9 原生对齐 D1），32–64 采样，真实太阳阴影＋GTAO，36mm 全画幅传感器匹配分镜焦段。
- **验收指标**：① 几何穿插 0（脚掌落地、手部与道具/肩部接触误差 <2 cm）；② 光影方向角误差 <3°（东窗投影落点与事实表一致）；③ 人物头高占比误差 ±3% 内；④ 前中后三层遮挡关系清晰。
- **耗时估算（0 API 额度）**：
  - 一次性由 `gpt-6.3-astra` 搭建模块化建筑/陈设/MPFB 静态 Pose 与 EEVEE 光影脚本库：**约 2–4 小时**；
  - 后续单镜调互动姿态、摆道具并渲染 1344×756 静帧：**约 5–15 分钟/镜（单帧渲染本身 <5 秒）**。

### 关键追问直答：「更细致的白模」能否真正提高成图丰富度，还是会被忽略？

**机制结论：存在显著的「有效增益区间」和「收益递减拐点」——做对核心 4 项能大幅拉升丰富度，死磕微观雕花则会被忽略。**

- **会被生成模型高权重吸收、直接提升成图丰富度的 4 类信息**：
  1. **多人互动剪影与物理接触拓扑**（围坐三角形、倾身角度、手搭肩/执物遮挡）：直接把生成模型从“立正证件照均值解”拉入“强戏剧互动分布”；
  2. **中尺度道具的体量占位**（桌上多出茶壶/果盘/针线笸箩/书卷、凳上多出包袱）：模型看到明确几何占位体，会自动沿轮廓填充丰富的唐代生活细节，画面不再空洞；
  3. **真实太阳光影与接触阴影（最大分水岭）**：无光白模在视觉编码器里像扁平色块，易被忽略或劫持；而**带真实格栅光斑、柱影、接触阴影的 EEVEE 素模**与真实照片的亮度梯度（Luminance Gradient）高度同构，模型对其结构和细节的遵从度会跃升一个量级；
  4. **前景遮挡与纵深层次**（窗棂、廊柱、垂幔前景框景）：天然增强电影空间纵深。
- **会被生成模型忽略（不要白费工时）**：纯灰模上的毫米级雕花纹理、精细五官与睫毛、高密度衣褶微网格——在去白模材质重绘时，这些微表面高频会被模型自身的写实材质先验直接覆盖。

---

## Q5｜面向同一镜的最小 A/B 验证方案（`EP01 S01-C03b-P1`）

### 实验靶标与控变量设计

- **靶标镜次**：`EP01 S01-C03b-P1`（老夫人介绍「又有个小妮子，自幼伏侍孩儿，唤做红娘；一个小厮儿，唤做欢郎」）。
- **核心控变量修正（确保公平对比）**：**4 组全部采用同一升级后的生动剧情目标**，消除“呆站 Prompt 拖后腿”的混淆变量——
  - **统一空间权威**：S01 门外廊下（基准 [CROP-S01-Corridor_clean_v2.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/CROP-S01-Corridor_clean_v2.jpg)，严格遵守离厅黑名单，0 土红墙裙/0 正厅陈设串场）；
  - **统一人物资产**：红娘＋欢郎（复用既有 [联卡_红娘_欢郎_v1.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/联卡_红娘_欢郎_v1.jpg)，不破坏 B7 把莺莺正脸留给 C14 的底线；若用户后续放开莺莺背/侧影同框，可直接无缝替换为 3 人联卡）；
  - **统一生动互动动作**：不再隔柱呆站！改为「廊下木凳旁，欢郎坐在（或微靠在）矮木凳边抬头看向红娘，红娘微微弯腰倾身、一手轻扶欢郎肩头整理衣领、嘴角带笑低语叮嘱；木凳另一端放着一只素麻布小包袱与一枝刚折的白梨花，廊柱作前景纵深遮挡」；
  - **统一光向与风格锁**：唯一东窗/庭院暖晨光（az150°/alt35°，画右上方斜射）＋ `bright02-v2` 风格锁头尾逐字不变。

### 4 组对照变体矩阵

| 组别 | 路线假设 | 参考图输入（顺序固定） | 张数 | Prompt 核心写法要点 | 通道与成本 |
|---|---|---|---:|---|---|
| **组 A（Baseline）** | 仅修正 Q1 呆站 Prompt（验证不加白模的上限与漂移度） | `Image 1`: `CROP-S01-Corridor_clean_v2.jpg`<br>`Image 2`: `联卡_红娘_欢郎_v1.jpg` | 2 | 删去“隔柱/垂手/空带”呆站指令，肯定句前置描写 28mm 廊下互动动作、视线汇焦与木凳道具；精简冗余黑名单，仅留关键离厅禁令 | 同批统一走 API `gemini-nano-banana-3`（1K/16:9/`thinkingLevel="HIGH"`）以严控通道变量；**1 张** |
| **组 B（精细光影素模）** | 验证 Q4：GPT-6.3 精细光影素模能否锁住互动并提升丰富度 | `Image 1`: `WM_FINE_C03b_互动光影素模.png`（GPT-6.3 用 Blender EEVEE 渲染：MPFB 俯身整理衣领互动＋木凳包袱梨花＋精准东窗光影，中性暖灰素模）<br>`Image 2`: `CROP-S01-Corridor_clean_v2.jpg`<br>`Image 3`: `联卡_红娘_欢郎_v1.jpg` | 3 | 完整套用 Q3 的 3 图职责分工＋`displayName` 交错绑定：`Image 1` 锁机位/互动姿态/道具/光影并显式弃灰模质感，`Image 2` 锁廊道材质，`Image 3` 锁身份弃僵直站姿 | 同上 API 1K（且未来量产兼容内置 ≤3 图免费通道）；**1 张** |
| **组 C（设想 B · 分层 4 图）** | 验证 Q3：白模定框架＋纯文本细节裁片定细节，是否净增益还是劫持 | `Image 1`: `WM_FINE_C03b_互动光影素模.png`<br>`Image 2`: `CROP-S01-Corridor_clean_v2.jpg`<br>`Image 3`: `联卡_红娘_欢郎_v1.jpg`<br>`Image 4`: `CONCEPT_CROP_C03b_互动道具局部裁片.jpg`（先纯文本出 1 张古风互动图，人工/本地**纯裁切去背景**，只留衣褶、搭肩手势与木凳杂物局部） | 4 | 套用 Q3 完整 4 图 `ROLE ASSIGNMENT & CONFLICT RESOLUTION` 模板，`Image 4` 标为 `LOWEST PRIORITY, MICRO-DETAIL ONLY` | 仅 API 1K（超内置 3 图上限）；含前置 1 张概念图共 **2 张** |
| **组 D（改进案 · 2.5D 混合底图）** | 验证 Q2 改进链路：实景投影＋精细素模二合一，消除跨图冲突 | `Image 1`: `HYBRID_C03b_实景廊道投影+精细素模人物道具.png`（Blender 中把 `CROP-S01-Corridor_clean_v2` 投影为写实背景底，置入同组 B 的 MPFB 互动素模＋木凳道具＋真实地面投影，合为单张混合底图）<br>`Image 2`: `联卡_红娘_欢郎_v1.jpg` | 2 | Prompt 极度简洁清晰：`Image 1` 的写实廊道建筑与地面像素原样锁定，仅将画面中的素灰人物与道具重绘为真实物理材质与 `Image 2` 对应人物身份，严密贴合地面接触阴影 | 同上 API 1K（**量产天然兼容内置免费通道，仅需 2 图！**）；**1 张** |

- **最小总成本与通道纪律**：
  - 全实验共生成 **5 张 1K 16:9 图片**（前置概念图 1 张 ＋ 4 组对照各 1 张；零视频、零光豆）。
  - 严守 [SOP_场景一致性_单权威锚与硬门禁_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/SOP_场景一致性_单权威锚与硬门禁_v1.md) 第 6 步「同对比组不混内置/API」：由于组 C 为 4 图必须走 API，且内置当前处于 429 锁（预计 12-28 11:10 恢复），**方案一（严谨控制）**为经用户授权整批 5 张统一走 API `gemini-nano-banana-3` 1K + `thinkingConfig.thinkingLevel="HIGH"`；**方案二（零费极简）**为等内置配额恢复后先 0 费用跑组 A / B / D（均为 ≤3 图），仅当组 B/D 丰富度仍不满意时再单批 API 补测组 C。

### 5 维评分与 Go / No-Go 门禁判据

| 维度（各 1–5 分，满分 25） | 5 分标准（标杆） | 否决红线（Fail-Fast，触即 NO-GO） |
|---|---|---|
| **1. 场景与黑名单一致性** | 廊柱、大方石砖、屋檐纵深与 `CROP-S01-Corridor_clean_v2` 高度吻合，无杂增建筑 | 出现土红墙裙、纸灯笼、正厅金黄垂幔/屏风/茶盏或任何文字水印 |
| **2. 姿态生动度与视线互动** | 俯身、搭肩/整领动作自然松弛，两人眼神明确交汇，彻底消除“呆站证件照感” | 两人重新退回僵直并排呆站，或出现明显手部畸形/肢体扭曲 |
| **3. 陈设与生活细节丰富度** | 木凳、麻布包袱、梨花枝及衣褶纹理自然融入画面，有呼吸感与生活气 | 画面空洞光秃，或出现与时代/剧情冲突的现代/西洋道具 |
| **4. 光向与阴影正确率** | 唯一画右上东窗暖晨光，人物受光面、廊柱投影与地面接触阴影物理自洽 | 出现棚拍正面平光、左右反转双阴影，或明显 3D 灰模/塑料质感残留 |
| **5. 人物身份与无串脸稳定度** | 红娘（圆脸双丫髻红带、珊瑚橘袄）与欢郎（单顶髻、深竹青袍）与联卡逐项匹配 | 发生串脸、换衣、或受 `Image 4` 污染冒出陌生人脸 |

- **明确 Go / No-Go 裁决规则**：
  - **单组晋级线**：0 条否决红线 ＋ **总分 ≥ 21/25** ＋ **任一单项 ≥ 4 分**；
  - **路线选型判据**：
    1. 若 **组 D（2.5D 混合底图）≥ 21 分且与组 C 分差在 ±1 分内** → **直接定型组 D 为主力管线**（仅需 2 图，零跨图冲突，100% 适配内置免费通道）；
    2. 若 **组 B（3 图精细素模）胜出且明显优于组 A（丰富度或一致性 +2 分以上）** → 确立 GPT-6.3 精细光影素模在复杂互动镜的常规地位；
    3. 仅当 **组 C（4 图分层参考）总分 ≥ 22 分，且“陈设细节/生动度”比组 B/D 高出 ≥ 1.5 分，同时“一致性”不低于 4 分** 时，才批准在关键主镜启用 4 图分层 API 路线；否则否决设想 B，省去额外出概念图与 4 图 API 成本；
    4. 若 **组 A（无白模仅改 Prompt）在一致性上 ≥ 4 分且生动度已达标** → 证明中近景无复杂走位单镜不必强上白模，把精细 3D 预算集中在多人复杂调度与大景别镜头。

---

## Q6｜结论与推荐路线

### 一句话主结论

**「白模一致但单薄」并非 3D 一致性与内容丰富度天然互斥，而是我们此前把“拆散人物的防守型呆站指令＋无光低信息色块假人＋过载黑名单”叠加在了一起；最优解不是把纯文本图硬抄回白模（设想 A 原版），也不是盲目把未裁切写实图和白模硬塞在一起（设想 B 粗放版），而是用 GPT-6.3 产出“带真实单太阳光影、互动姿态与中尺度道具占位”的精细素模（并优先合成「Gate 0 实景投影＋精细素模」2.5D 混合底图），配合肯定句互动 Prompt 与多轮局部精修，用 ≤2–3 图同时锁住空间一致与电影级生动感。**

### 行动路线排序（先做什么 → 后做什么 → 先不要做什么）

#### 一、先做什么（P0：立刻推进，0 额度前置优先）
1. **立刻修订 Prompt 结构纪律（0 额度）**：从 `D3` 提示词里清理“隔柱罚站、互不交流、过度防守”的冻结式措辞，压缩重复黑名单占用的词元预算，把肯定句互动动作、眼神闭环与已批准道具清单提到前段。
2. **让 `gpt-6.3-astra` 打造最小精细素模原型（0 额度）**：针对 `S01-C03b-P1` 一镜，基于本机 Blender 5.2 + MPFB 真人轮廓 + EEVEE Next 单太阳真实光影，产出 1 张中性暖灰精细素模（供组 B/C）和 1 张「`CROP-S01-Corridor_clean_v2` 投影＋精细素模」2.5D 混合底图（供组 D）。
3. **跑完 Q5 的 4 组最小 A/B 验证（4–5 张 1K 图）**：用客观 25 分打分表一次性验证“仅改 Prompt vs 精细素模 vs 4 图分层参考 vs 2.5D 混合底图”的真实差距，数据出来后再拍板量产路线。

#### 二、后做什么（P1：A/B 过门禁后固化推广）
1. **升级一致性 SOP 至 v2**：按 A/B 胜出方案建立**分级生图路由**——固定单人/常规延续镜继续走现有星型锚（低成本）；多人互动、复杂陈设与空间跨镜统一走胜出的「精细光影素模 / 2.5D 混合底图」路线。
2. **引入“多轮局部精修”补足最后 20% 丰富度**：当某镜主帧空间、光向、人脸已通过门禁，仅嫌画面略素时，改用 Nano Banana 原生多轮增量编辑局部加生活小物与微表情，不再整帧重抽。
3. **模块化沉淀 GPT-6.3 资产库**：把验证有效的古建构件、唐代小道具、MPFB 互动姿态字典固化到 `_ledger/_tools/c3_wm/`，复用至 EP01 S02–S05 及后续剧集。

#### 三、先不要做什么（避坑红线）
1. **先不要铺开“纯文本出整图 → 全量反向建白模 → 再出终版”（设想 A 原版）**：存在严重信息漏斗损耗，还会把纯文本图里的场景幻觉合法化进 3D 资产。
2. **先不要未经 A/B 就把未裁切纯文本全景图与白模并列输入 Nano Banana 3（设想 B 粗放版）**：高熵写实先验会直接劫持白模框架，并锁死在 4 图付费 API 通道。
3. **先不要让 GPT-6.3 在 Blender 里硬磕写实人脸、刺绣纹饰和精细十指微雕**：那是纯代码 3D 的收益黑洞，应坚决交由 2D 角色定妆卡与生成模型完成。
4. **先不要动已冻结锚与受保护产物**：`Plate-D`、`Plate-Coffin`、既有 `approved/` 与 `v5` 草稿均不回改；旧片 9:16 抽帧仍保持 **0 像素**进入参考链。
