# 项目状态

更新日期：2026-12-30

- 仓库初始化：基础结构已建立。
- 研究资料（2026-12-26）：MiniMax H3 原生音频官方口径调研、提示词 SOP、SCNet LumaCraft 三段式实测落裁已迁入 `research/audio/minimax-h3-native-audio/`（文本记录，不含媒体与密钥）。
- 历史成果：尚未迁入本仓库，需核对文件版本、来源和授权。
- 《西厢记》MVP：历史报告与数据待迁移并独立复跑。
- 阶段09：导演节点画布技术方案与任务书待迁移；本仓库尚无可运行画布实现。
- 多 Agent：协作约定已起草，Codex/Gemini 集成尚未验证。

## 白模执行归属（2026-12-30 用户裁定，已入 `plans/WORKFLOW_V1.0.md` §11.6）

- 今后白模／灰盒、白模静帧、白模动态预演视频及其机位数据**一律由 Codex（`gpt-6.3-astra`）执行**，并使用 Codex 自产白模资产；EP01 基线为 `00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_gpt63_astra_白模动画_v1/`（12-25 版，新片由 Codex 按最新机位重出）。WorkBuddy 保留历史留痕，不自行重做白模，只交任务书并负责台账、写实首帧（OpenArt／Gemini Banana）与桥接。§11.1–11.5 白模使用规则与零额度／锁定件约束不变。
- **Gemini 独立检测（§11.7）**：仅对今后新产物做独立盲判复核（只报问题、不改资产、不替代硬闸门）；**现有白模不做 Gemini 评判**，不补跑基线盲判。
- **路线 A 新总纲（2026-12-30 13:24 用户裁定「a」，§11.8）**：以 Codex 12-28 普救寺精细资产 `raw_research_20261228_temple_assets_gpt63/out/` 为全剧唯一空间与美术总纲；回写 C3 佛殿／西厢连通院／崔寓／法堂／T0 锚点，旧灰盒与旧 2D 母版标「历史版」不作后续源头；先修 16 项原著硬伤并产出锚点回写表与 EP01 87 段机位重对表，再重出白模 v3 与重对既有资产。裁定全文 `路线A裁定_Codex普救寺新总设计为唯一总纲_20261230_v1.md`。

## 场景一致性方法（work/scene-consistency-sop-v01，已并入本分支）

- `docs/scene-consistency/`：EP01 S01 首帧场景一致性实测固化 SOP（单权威锚 + Gate 0 + 星型锚 + ≤3 图 + 纯裁切参考 + 双硬锁 + 通道纪律与账本）、S01 场景事实表、围栏污染审计 JSON。
- 验证依据：本地工作流 `_ledger/生图路由账本.md` 批次 `B-20261227-S01-PlateD-01`、`P0-01/02/03/04/05`、`PlateCoffin-01`、`GateB-05/06/07`。
- 边界：仅文本方法与审计数据，无图像/视频/凭据；所有返工产物仍为草稿态 `approved_by: null`，未进入 `approved/`；量化阈值尚未校准。

## 本地工作流全量文本镜像（work/workflow-full-text-mirror-v01）

- `workflow-mirror/`：按本地 `D:/漫剧/03_西厢记/21集_工作流/` 原相对路径 1:1 镜像 **937 个文本文件 / 13.42 MB**，含全 21 集纸面文稿、A1–E3a 阶段资料、生图路由账本、开场指令、盲判与初验、调研汇总、原始回包日志及工具脚本；逐文件 SHA-256 见 `workflow-mirror/MANIFEST.sha256`，总览见 `workflow-mirror/README.md` 与 `docs/WORKFLOW_MIRROR_INDEX.md`。
- 排除：图像、视频、音频、模型权重、Python 虚拟环境/第三方 vendored 源码、`.workbuddy/` 内部数据及任何凭据；本地 `approved/`、`shots/` 与既有 manifest 均未改动。
- 本分支已合并 `work/scene-consistency-sop-v01` 与 `research/minimax-h3-native-audio` 两个既有分支的全部内容，`main` 未改动。

下一步：整理已有成果与版本清单，迁移导演系统及西厢记 MVP，复跑验收后再开展画布实现；按需确认是否将本分支合并至 `main`。
- **本地渲染权限放宽（2026-12-30 16:04 用户「1」，§11.6）**：WorkBuddy 可用 Codex P1 精细资产＋定稿脚本在本机 Blender 跑全片白模动画渲染（24 fps 连续子帧采样＋视锥裁剪＋提速代理，0 token／0 credit）；建模／设计／返修／锚点／机位数据／裁定权仍归 Codex，产物 `approved_by: null`，新产物按 §11.7 送 Gemini 盲判。
- **本地渲染权限放宽（2026-12-30 16:04 用户「1」，§11.6）**：WorkBuddy 可用 Codex P1 精细资产＋定稿脚本在本机 Blender 跑全片白模动画渲染（24 fps 连续子帧采样＋视锥裁剪＋提速代理，0 token／0 credit）；建模／设计／返修／锚点／机位数据／裁定权仍归 Codex，产物 `approved_by: null`，新产物按 §11.7 送 Gemini 盲判。
