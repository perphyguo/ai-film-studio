# Codex（gpt-6.3-astra）路线 A · P3a 精细资产白模 v3 试点测速与构图复核任务书

> 下发方：WorkBuddy（总控）　｜　日期：2026-12-30　｜　性质：**草稿·零额度·路线 A 第三阶段试点**
> 上游裁定：用户「a」（路线 A）、`WORKFLOW_V1.0.md` §11.6／§11.8
> 验收与回写：`_ledger/reviews/REVIEW_路线A_P1总控验收与P2回写_零额度_v1.md`
> 本包只给输入、边界与验收口径；**不得改写本任务包**。

## 1 一句话目标

以 **Codex P1 返修后的新总纲精细资产**＋**总控已回写的 `ep01_previs_data.py`**，先做 **3 个代表镜的试点渲染与测速**（不跑全片 4416 帧），确认 640×360／8 fps 动态预演在现有 4 GB 显存／8 GB 内存机器上的单帧耗时、内存峰值与画面可用性，并把 3 镜的新构图闸门读数回报总控，供决定是否启动全片 v3 批量。

## 2 唯一事实源（只读）

1. **新总纲精细资产**：`_ledger/reviews/codex_routeA_p1_20261230/out/`
   - `pujuesi_master_P3.blend`（外景，默认 `STATE_EP01`）、`pujuesi_interiors_P3.blend`（内景，默认 `STATE_EP01`）、`pujuesi_ritual.blend`、`pujuesi_window.blend`；同名无 `_P3` 为 `STATE_EP04` 法会态。
   - 证据：`manifest.json`、`几何复测.json`、`机位静态抽检.json`、`锚点回写表.json`、`INT_联系表.jpg`／`EXT_联系表.jpg`；脚本在同目录 `../scripts/`。
2. **新机位唯一事实源**：`_ledger/_tools/c3_wm/ep01_previs_data.py`（总控 P2 已回写，sha 前12 `00b64faef7d6`，87 段／552.0 s）。**注意：actors 的 yaw0/yaw1 已是 QuatActor 度数，不得再经 `qyaw()` 换算；S01 用 INT-04 独立室心坐标，S04/S05 用 master_P3 世界坐标，S02/S03 用各自布景系。**
3. **工具**：本机 Blender 5.2（`D:/Blender Foundation/Blender 5.2/blender.exe`）、Python 3.12、ffmpeg；**不调用任何生图／视频／联网 API、不跑本地生成模型**。

## 3 试点镜头（3 镜）

| 镜号 | 场景 | 资产工程 | 试点目的 |
|---|---|---|---|
| `S01-C01-P1` | INT-04 正厅（6.0 s） | `pujuesi_interiors_P3.blend` | 室内近景、五尊/正厅陈设、人物坐姿与案盏关系 |
| `S04-C18-P3` | S04 廊角（3.0 s） | `pujuesi_master_P3.blend` | 外景廊道、双人前后站位争议镜、静态射线已报出幅风险 |
| `S05-C07-P1` | S05 廊下（按 DATA 时长） | `pujuesi_master_P3.blend` | 外景廊下双人、朱柱/光向/白模参考图对接 |

每镜输出：
- **首尾静帧 PNG 各 1 张**（640×360，与预演分辨率一致），便于直接与 P1 验证图、旧版白模对照；
- **完整短片 MP4 1 段**（640×360／8 fps，时长按 DATA），ffmpeg 编码；
- **单帧耗时与内存峰值实测**（每镜至少 3 帧计时，记录 Blender 峰值 RSS／显存占用，若可测）；
- **8 fps 全片 4416 帧的外推时间**（分室内／室外给出，含加载场景开销）。

## 4 渲染口径

- 优先 **Workbench／Solid 彩色视图渲染**（白模预演只需空间、站位、机位、遮挡与体量可读，不追求 Cycles 光影）；若 Workbench 对 6.8M 展开面仍过慢，可建低模显示代理或只保留关键结构集合，但**不得改变新总纲实测锚点与机位坐标**，并如实记录简化内容。
- 若必须 Cycles，采样 ≤4、分辨率 640×360、关闭 OIDN 高内存选项，并说明耗时。
- 人物：沿用 Codex 自产 CC0 人偶与动作库（v1/v2 已用），按新 `actors` 根位与 QuatActor 朝向放置；若动作库与 P1 新坐标不匹配，先如实报告，不擅改 DATA。
- **不修改** `ep01_previs_data.py`、C3 五份锚点、P1 交付目录、12-28 原资产、旧 T4/T6 `.blend`、旧白模预演、母版、两锁、`approved/`、`资产/`、`manifest.yaml`、`ASSET_INDEX.yaml`、`_ledger/生图路由账本.md`、`WORKFLOW_V1.0.md`。

## 5 构图闸门复核（只报不改）

对 3 个试点镜跑 `_ledger/_tools/c3_wm/b3_composition_check.py`（只读，不改脚本），把 c1–c4 告警原样写进回报；总控 P2 摸底 47 条告警（8 FAIL／39 REVIEW），本试点重点核对 `S04-C18-P3` 的出幅与站位、以及新坐标系下闸门 `DEFAULT_Z` 是否需要随路线 A 调整。

## 6 写入边界与交付

**只允许新建／写入**：
1. `_ledger/reviews/codex_routeA_p3_pilot_20261230/out/`（3 镜 PNG／MP4、测速 JSON、闸门结果、`SHA256.txt`、回报附件）
2. `_ledger/reviews/codex_routeA_p3_pilot_20261230/scripts/`（试点脚本）
3. `_ledger/reviews/CODEX_路线A_P3_白模v3试点_回报_v1.md`

回报须写明：模型与 CLI 版本、源资产与 DATA 哈希、3 镜产出与单帧耗时／内存峰值、4416 帧外推、构图闸门读数、显存/渲染策略建议、尚存问题。全部产物 `approved_by: null`；零额度；签批权在用户。

不要中途停下提问；遇到取舍自行决定并写进回报。最后在 stdout 回报实际产出清单、硬数据与建议。
