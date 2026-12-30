# Codex（gpt-6.3-astra）EP01 白模动态预演重出任务包 v2

> 下发方：WorkBuddy（总控）　｜　日期：2026-12-30 11:0x　｜　性质：**草稿·零额度·按 §11.6 白模执行归属**
> 用户裁定：「白模视频我想让codex做 用他做的资产。以后白模的事情都让codex做 把这条规定写入工作流中」＋「好 开始」
> 规则正文：`C:\Users\acer\WorkBuddy AI\Claw\plans\WORKFLOW_V1.0.md` §11.6（白模执行归属）、§11.7（Gemini 独立检测）、§11.1–11.5（白模使用规则）；本地 `EP01/drafts/C3_EP01白模判档_v1.md` §15／§16。
> 本包只给输入、边界与验收口径；**不得改写本任务包**。

## 1 一句话目标

由 **Codex（`gpt-6.3-astra`）本人**，沿用自己在 v1 产出的白模资产与自写 Blender 脚本，**按最新 `ep01_previs_data.py` 机位重出 EP01 全 87 段白模动态预演 v2**（全片／5 分场／87 单镜／4 联系表／JSON 审计与回报）。WorkBuddy 不参与任何白模渲染、建模或改动。

## 2 唯一事实源（只读，必须逐段严格遵守）

1. `D:\漫剧\03_西厢记\21集_工作流\_ledger\_tools\c3_wm\ep01_previs_data.py`
   - **当前 sha256：`dec05b943fa1979468e587f407c22a5cf1cd68ff4c33efc6cb637b9684885870`**（v1 基线为 `9864baa54fbc8d634db25a4c206e80b8ea5a99244f70a596e900e4edbb22e68e`，本包必须按当前版本重出）。
   - `SEGMENTS`：87 段、总时长 **552.0 s**；字段 `id / scene / dur / scale / cam / tgt / lens / move / cam_end / tgt_end / actors / note / light`；常量 `FPS=8, W=640, H=360`。
   - **必须直接 `import ep01_previs_data as DATA` 读取，不得另抄一份分镜表、不得改该文件任何一行。**
2. **相对 v1 的机位变化（12-29 调机位，已写入 DATA）**，重出后须逐项命中：
   - `T6_M4` (4.23,−2.18,2.66)→(−5.51,−4.41,2.30)
   - `T6_M4B` (−0.16,−2.68,2.42)→(−10.09,−3.71,1.86)
   - `T6_S04_18P3` (−1.07,−2.24,2.50)→(−11.06,−2.18,2.11)（新机位，供 S04-C18-P3）
   - `T6_M2` (0.77,−1.52,2.55)→(−9.17,−2.22,1.83)
   - `T6_S04_04` (2.06,−32.92,1.54)→(0.74,−23.10,0.17)
   - `T6_S05_02` (4.40,−1.15,3.07)→(−4.23,−5.95,1.51)，含 `cam_end` (3.80,−1.49,2.96) dolly 0.70 m
   - `CAM_A` tz 1.36→1.30；`CAM_D/E/F` tz 1.30→1.20
3. 交叉只读：`00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_全片白模动态预演/EP01_摄影运镜调度总表.md`、`00_全剧/drafts/B0_视觉重点与电影感_补充口径_v1.md` §7、`D2_两级分镜转换表_v1.md`、`D3_提示词包*`、`B3_调度_v1.md`、`B4_摄影_v1.md`。

## 3 资产基准（Codex 自产，只读复用）

- **v1 产物目录**：`00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_gpt63_astra_白模动画_v1/`（552s 全片＋5 分场＋87 单镜＋4 联系表＋`_shots_codex.json`＋`audit.json`＋`SHA256.txt`＋回报 `_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_回报_v1.md`）。
- **v1 自写脚本**：`_ledger/_tools/c3_wm/codex_gpt63/`（`render_ep01.py`／`assemble_ep01.py`／`projection.py`／`report.py`／`street.py`）。允许**复制**该目录到 `_ledger/_tools/c3_wm/codex_gpt63_v2/` 后，把输出目录改为 v2、按当前 DATA 复核机位断言与调度；**不得改动 v1 原目录与原脚本**。
- 只读导入：`_ledger/_tools/c3_wm/quat_proxy.py`、`_ledger/_assets/` 下 CC0 `UAL1_Standard.glb`／`UAL2_Standard.glb`／`Mannequin_F.glb`、T4/T6 `.blend`（`C3_T4_*v3*.blend`、`C3_T6_*v2.blend`）。
- 工具：本机 Blender 5.2（`D:/Blender Foundation/Blender 5.2/blender.exe`，Workbench）、ffmpeg、Python 3.12；**不跑任何本地生成模型**。

## 4 写入边界（硬）

**只允许新建／写入以下三处**：
1. `00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_gpt63_astra_白模动画_v2/`
2. `_ledger/_tools/c3_wm/codex_gpt63_v2/`
3. `_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_v2_回报_v1.md`

**严禁修改**：`ep01_previs_data.py`、v1 产物目录与 v1 脚本、T4／T6 `.blend`、WorkBuddy 版 `EP01_全片白模动态预演/`、D1／D2／D3／B0／B3／B4、母版、两锁、`approved/`、`资产/`、`manifest.yaml`、`ASSET_INDEX.yaml`、`_ledger/生图路由账本.md`、`WORKFLOW_V1.0.md`。

**零额度**：不调用任何生图／视频／联网 API、不消耗积分；全部 `approved_by: null`；签批权在用户。

## 5 交付与验收

产物目录 `EP01_gpt63_astra_白模动画_v2/`：
- `PREVIZ-EP01_GPT63_Astra_白模动态预演_552s_v2.mp4`（全片 552.0 s、640×360、8 fps）
- 5 条分场片＋87 条单镜片＋4 张全 87 镜首尾联系表
- `_shots_codex.json`、`audit.json`、`SHA256.txt`、渲染日志
- 回报文档 `_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_v2_回报_v1.md`（写明模型与 CLI 版本、DATA sha256、脚本 sha256、耗时、逐项验收硬数据、尚存问题）

硬验收：
- 87/87 段覆盖、`_shots_codex.json` 与 DATA 全字段断言 87/87（含 §2.2 新机位逐项命中）
- 4416/4416 PNG 逐张完整解码、缺帧 0；ffprobe 全片 4416 帧／552.000 s／8 fps／640×360；全片＋分场＋单镜视频参数逐一核对
- 不为了避遮挡擅改指定运镜；若仍有出框／遮挡／穿模，如实记入回报
- 遵守 §11.1–11.5：白模只作 `spatial_refs`，不进 `approved/`、不直接进视频模型

## 6 明确不做

- **不裁定 S04-C18-P3 站位次序争议**：严格按 DATA 现数据出，争议另案由用户定。
- **不补 S02／S03 新白模机位定义**：既有 11 条非白模告警保持现状留痕。
- **不做 Gemini 盲判**：新片产出后由总控按 §11.7 另行安排。
- **不做任何 D1 写实首帧／OpenArt／Gemini Banana 生图**。

不要中途停下提问；遇到取舍自行决定并写进回报。最后在 stdout 回报实际产出清单、硬数据与尚存问题。
