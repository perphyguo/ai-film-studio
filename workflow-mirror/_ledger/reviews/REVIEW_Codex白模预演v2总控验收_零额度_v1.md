# EP01 白模动态预演 v2（Codex 自产资产重出）｜总控独立验收

- 日期：2026-12-30 11:06–11:43
- 依据：用户「白模视频我想让codex做 用他做的资产。以后白模的事情都让codex做 把这条规定写入工作流中」＋「好 开始」；`WORKFLOW_V1.0.md` §11.6（白模执行归属）、§11.7（Gemini 独立检测）、§11.1–11.5
- 任务包：`_ledger/reviews/codex_whitebox_v2_20261230/CODEX_TASK_EP01白模重出_v2.md`
- 执行方：Codex CLI 0.180.0-alpha.5.1，模型 `gpt-6.3-astra`，session `01a2c4ea-cce8-7a72-bce2-09d774b6823b`
- 总控角色：**只下发任务书、独立核验产物与边界；未做任何白模渲染／建模／改动**
- `approved_by: null`；`generation_credits: 0`；零生图／零视频生成 API／零本地生成模型

## 1 产物

目录：`00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_gpt63_astra_白模动画_v2/`

| 项 | 实测 |
|---|---|
| 全片 | `PREVIZ-EP01_GPT63_Astra_白模动态预演_552s_v2.mp4`（12,513,747 B；ffprobe 独立复测：H.264 / yuv420p / 640×360 / 8 fps / **4416 帧 / 552.000000 s**） |
| 分场 / 单镜 / 联系表 | 5 条分场片＋87 条单镜（clips/）＋4 张首尾联系表（22/22/22/21） |
| 审计与清单 | `_shots_codex.json`（87 段）、`audit.json`、`SHA256.txt`（4576 项）、`S0N.{log,jsonl,pixels.json,probe.json,time}`、6 份 `_composition_gate/` 结果 |
| 脚本 | `_ledger/_tools/c3_wm/codex_gpt63_v2/`（11 个自写脚本，主脚本 `render_ep01.py` sha `343be0beda7b`） |
| Codex 回报 | `_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_v2_回报_v1.md` |
| 过程留痕 | `_ledger/reviews/codex_whitebox_v2_20261230/`（任务包、runner、stream/stderr、抽帧） |

## 2 总控独立核验（不依赖 Codex 自报）

- **SHA-256 清单**：4576 项逐项重算，**0 不匹配、0 缺失**。
- **事实源对齐**：`ep01_previs_data.py` sha `dec05b943fa1979468e587f407c22a5cf1cd68ff4c33efc6cb637b9684885870`（与任务包一致）；`_shots_codex.json` 87/87 段 ID 与 DATA 顺序一致；`audit.json` 记 `segments_checked=87`、`total_duration_s=552.0`、`changed_segments=24`、`changed_frames=1208`、`generation_credits=0`、`approved_by: null`、`role: spatial_refs`。
- **新机位**：Codex 回报 10 组／24 段／1208 帧逐帧命中（含 `T6_M4`、`T6_M4B`、`T6_S04_18P3`、`T6_M2`、`T6_S04_04`、`T6_S05_02`、`CAM_A`、`CAM_D/E/F`）；总控抽帧目检 `S04-C18-P3`、`S05-C07-P1` 画面正常且新机位生效。
- **构图闸门**：Codex 按 §14 确定性闸门在每场渲后与最终各跑一次（6 份结果一致），白模 S01/S04/S05 **0 告警、STATUS=PASS**；非白模 S02/S03 原有 11 条告警照旧保留，未补机位、未消警。
- **边界核验（前后哈希一致）**：`ep01_previs_data.py` `dec05b943fa1`、`_ledger/生图路由账本.md` `2d334ec90872`、`manifest.yaml` `a504e7915aa2`、`ASSET_INDEX.yaml` `6051f2edae35` 均未变；**v1 产物目录 `SHA256.txt` 4525 项复验 0 不匹配、0 缺失**，v1 脚本目录未改；T4/T6 `.blend`、WorkBuddy 版预演、母版、两锁、`approved/`、`资产/` 未动。

## 3 尚存问题（Codex 回报，总控照录，未擅改机位）

- S02：琴童及张生部分出框，骑手腿部与马身局部相交。
- S03：马头与琴童躯干重叠。
- S04：法聪根位低于山门台基顶 0.60 m，甬道有脚部穿插风险；C18-P3 两人明显重叠，**站位次序争议保留**（按 DATA 现数据出，未裁定）。
- S05：C06 缓推实测 0.698355 m，点苔动作未精确触地。
- S02／S03 原有 11 条非白模构图告警保留。

## 4 边界与下一步

- 本片为 `spatial_refs` 草稿，不进 `approved/`、不进 D1 首尾帧、不直接进视频模型；签批权在用户。
- **未执行 Gemini 盲判**：按 §11.7，本片属新产物，可由总控另送 Gemini 独立盲判（盲判只报问题不改资产，走同一把 Google key，产生少量识图 token）；现有白模追溯评判的禁令不变，如需对本 v2 新片跑盲判须用户点头。
- 仍挂起：D1 首帧全部重出范围（91 段全重出 vs 补 65 条缺口）、C18-P3 站位以预演还是 D3 为准、S02／S03 白模机位补齐（归 Codex）。

留痕：`_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_v2_回报_v1.md`、`_ledger/reviews/codex_whitebox_v2_20261230/`、`_ledger/生图路由账本.md` `B-20261230-CodexWhiteboxV2-01`。
