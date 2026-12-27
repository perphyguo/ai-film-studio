---
approved_by: null
version: v2.1
date: 2026-12-28
---

# SOP · 场景一致性 + 表演丰富性：表面附着细节词与 WM1.5 轻量路线（v2.1 增补版）

> 本版**建立在 v1、v2 之上，不覆写 v1/v2**。v1 七步执行法与双硬锁、v2 表演与叙事门禁 / WM2 / 2.5D 混合底图 / R1–R4 路由全部继续有效。v2.1 只新增「表面附着型肯定句细节模块」「极简白模 WM1.5 与三问判据」「R4-D / R5-E2 路由升级」，来源为 2026-12-28 Codex / Gemini / 总控三方独立研究与 E1/E2 最小验证（`B-20261228-S01-E1E2-Detail-01`）。

## 0. 一句话结论（v2.1 升级）

**简单白模之所以能出丰富细节，是「白模锁低频结构与接触 + 模型先验补高频表面 + 肯定句提示词把先验精准路由到正确材质/工艺/年代/受力」的三元协同；提示词是主杠杆，但要写「限定对象的表面补全」，不是堆「细节丰富」泛词，也不是加第 4 张细节裁片。**

E1（R4 底图 2 图 + 细节词）与 E2（WM1.5 + 写实锚 + 联卡 3 图 + 细节词）双双 **25/25、0 红线**；破平局副表 E1 8 / E2 7 / D 6。

## 1. 新增提示词模块：`SURFACE-BOUND DETAILS`（R4 默认挂载）

在 v2 的 `FRAMING LOCK` 附近插入以下约 700 字符的细节层，按「人物织物 → 动作受力 → 既有道具与建筑表面 → 光学微影 → 受控自由度」排列，**每类 ≤2 句、只修饰已有实体**：

1. **显式材质转译（写在 `REFERENCE ROLES`）**：`Translate every matte-grey blocking volume into live-action materials: figures → sunlit skin, hair and woven silk/linen; stool → aged cedar; bundle → coarse ramie; twig → living pear blossom. Never retain clay surfaces.`
2. **表面附着不造体块**：背景句一律以 `The existing ...` 开头，只接微表面与光学词；绝不写窗棂/屏风/垂幔/灯笼等建筑部件名词。
3. **受力反馈优先**：`Her fingertips draw subtle radial creases at his crossed collar; his palm presses a slight dent into the coarse unbleached ramie bundle knotted with visible cross-weave.`
4. **既有建筑微理（旧而不破）**：`The existing columns keep intact matte vermilion lacquer over faint wood grain, aged gently without peeling; the existing flagstones show subtle tone variation and clean hairline joints.` 禁用 `dusty / peeling / decay` 作正向触发词。
5. **受控自由度（放微锁宏）**：`Freely enrich micro-scale organic textures—fabric weave, collar creases, loose hair wisps, blossom density, stone grain—while strictly preserving the locked architecture, column position, empty doorway and light direction.`
6. **尾部 KEEP CLAUSE + 精简黑名单**：点名锁定柱位、门洞、方砖、机位、互动与光向；否定句压到 **≤15%**（约 400–500 字符），总文本控制在 850–1150 `TEXT` token / ≤5400 字符；删除与 `style_lock_bright02.json` 重复的声明。

**判断「交给文字还是交给几何」的三问判据**：改变它会不会改①外轮廓、②遮挡关系、③人物动作或承重？任一「会」→ 交给白模/冻结锚；三个都不会 → 交给提示词。独立例外：身份、建筑连续性、剧情关键物证仍须参考图或事实表约束。

## 2. 新增资产等级 WM1.5（轻量极简白模，0 生图额度）

从 WM2 工程派生、删尽 Gate 0 锚上不存在的建筑构件（本镜为右侧三组格窗及额外线脚），人物与道具简化为低多边形灰盒占位，但**保留相机、轮廓剪影、遮挡、接触与单主光投影**。实测参数（`_ledger/reviews/raw_research_20261228_e1e2_pilot/WM15_codex_report.md`）：
- 109 网格（WM2 355），P1 人物道具多边形 57,051 → 17,964；前景剪影 IoU 99.627%；
- 线性暖灰 RGB (0.73, 0.715, 0.69)、粗糙度 0.96、金属/镜面 0；太阳 285°/35°；近柱 40.46%、门洞 58.47%，理襟/扶肩接触 0.029 / 0.015 mm；
- EEVEE 单帧 6.15 s，0 生图额度，脚本 `_ledger/_tools/c3_wm/wm2/wm15_simple.py`。

**白模必须给 / 可留白 / 绝不能自造**：
| 必须给 | 可留白（文本 + 先验） | 绝不能自造 |
|---|---|---|
| 机位/透视、近柱与门洞坐标、遮挡、人物身高年龄头身比与手-肩/领、臀-凳接触、道具接地占位、单主光方向与投影 | 木纹、织纹、刺绣针法、衣褶、花瓣、砖缝磨损、微阴影、发丝 | 锚上没有的格窗/栏杆/匾额/挂落/额外开间、第二主光、塑料高光、语义假人色码 |

## 3. 路由升级（v2 R1–R4 → v2.1）

| 级别 | 路线 | 参考图 | 实测 | 裁定 |
|---|---|---|---|---|
| **R4-D** | **2.5D 底图 + §1 细节词（默认生产）** | `25D_matchanchor` + 联卡（2） | **25/25，副表 8** | **默认首选**：细节/工艺/光学微影较 v2 D 有肉眼可辨增益，不增图数、不增成本 |
| **R5-E2** | **WM1.5 + 写实锚 + 联卡 + §1 细节词** | 3 图 | **25/25，副表 7** | **批准的轻量替代**：彻底杜绝自造建筑构件，兼容内置 ≤3 图通道；近柱下段浅痕需在 T2 复核 |
| R3 | 4 图分层（+服装细节裁片） | 4 图 | 24/25，细节增益 0 | 继续**不批准启用** |

**破平局副表（主表满 25 时启用，各 0–2 分）**：T1 材质工艺真实度 / T2 旧而不破合规度 / T3 光学微影与焦平面 / T4 320×180 静音缩略洁净度。晋级需主表 ≥25、0 红线且副表 ≥ 基线+1；轻量替代需与首选副表差 ≤1。

## 4. 门禁顺序增补
在 v2 §5 第 4 步后增「§1 细节层与防守型措辞审查」：所有细节句须绑定已有对象、每类 ≤2 句、0 禁用光泽词（`banned_ai_gloss_words`）、0 `dusty`、黑名单 ≤15%；第 7 步如走 R5-E2，须先跑 WM1.5 删构件与接触/IoU 验收再入图。

## 5. 证据索引
- 三方独立研究：`EP01_简单白模与丰富细节_三方独立研究汇总_v1.md`；原始报告 `_ledger/reviews/raw_research_20261228_simple_wm_richness/`
- E1/E2 评分裁定：`EP01_S01_E1E2_细节提示词验证_总控评分与裁定_v1.md`；WM1.5 报告 `_ledger/reviews/raw_research_20261228_e1e2_pilot/WM15_codex_report.md`
- 产物：`00_全剧/drafts/D1_EP01/E1E2_SimpleWM_Detail/{E1_Dbase_detail.jpg,E2_WM15_detail.jpg}`、同目录缩放缩略图；脚本 `_ledger/_tools/d1_run_e1e2_pilot.py`、`_ledger/_tools/run_wm15_codex.py`
- 账本：`_ledger/生图路由账本.md` 批次 `B-20261228-S01-E1E2-Detail-01`；原始用量 `_ledger/reviews/raw_gemini_s01/E1E2_detail_API.json`

**零越权声明**：本 v2.1 为方法增补草稿，`approved_by: null`；v1/v2、冻结锚、approved/shots、既有 D1/D2/D3、既有 WM2 工程与 manifest 均未改动。
