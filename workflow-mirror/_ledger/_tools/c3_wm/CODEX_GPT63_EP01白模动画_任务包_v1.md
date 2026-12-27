# Codex（GPT-6.3 / gpt-6.3-astra）EP01 白模动画制作任务包 v1

> 下发方：WorkBuddy（总控）　｜　日期：2026-12-25 18:1x　｜　性质：**草稿·零额度·独立复现与对照**
> 用户原话：「我刚刚想起来 gpt6.3特别擅长做3d动画 请你让codex 明确是 gpt6.3 根据你做的分镜 做出白模动画」
> 明确执行模型：**`gpt-6.3-astra`（GPT-6.3-Astra，Codex 模型目录中 6.3 系列唯一可用 slug；裸名 `gpt-6.3` 在 ChatGPT 账号下被拒）**。
> 运行命令形态：`codex.exe exec -m gpt-6.3-astra --sandbox danger-full-access --config 'approval_policy="never"' --skip-git-repo-check -C "D:\漫剧\03_西厢记\21集_工作流"`。
> 注：`--sandbox workspace-write` 在本机触发 `unified_exec orchestrator_helper_launch_failed: ShellExecuteExW … 5`，Codex 无法执行任何命令（见 `CODEX_gpt-6.3-astra_EP01白模动画_执行日志_v1.log` 留痕）；实测 `danger-full-access` 可执行，故采用之，但**仍须严守第 4 节只读/写入边界**，总控事后逐项核验文件哈希与目录改动。
> 本包只给输入、边界与验收口径；**不得改写本任务包**。

---

## 1 任务目标（一句话）

由 **GPT-6.3（gpt-6.3-astra）本人**编写 Blender 动画脚本，依据 WorkBuddy 已完成的 EP01 全 87 片段分镜数据，**独立做出一版完整白模动态动画**（不复制、不调用 WorkBuddy 已有的全片渲染器与已有成片），作为与 WorkBuddy 版并列的对照草稿。

## 2 唯一事实源（只读，必须逐段严格遵守）

1. **`D:\漫剧\03_西厢记\21集_工作流\_ledger\_tools\c3_wm\ep01_previs_data.py`**
   - `SEGMENTS`：87 段，**总时长 552.0 s**；每段字段 `id / scene / dur / scale / cam / tgt / lens / move / cam_end / tgt_end / actors / note / light`。
   - `A(...)` 人物调度字段：`char / p0 / p1 / yaw0 / yaw1 / action / z / phase / alt_action / note`；`qyaw()` 已把 wm_yaw 换算为 QuatActor yaw。
   - 常量：`FPS=8`、`W=640`、`H=360`、`S01_FLOOR`、`S01_SEAT`、`S01_SEAT_Z`、`S01_CUP`、`F0=0.0`、`P1=1.5` 及各场机位锚点。
   - **必须直接 `import ep01_previs_data as DATA` 读取，不得另抄一份分镜表、不得改该文件的任何一行。**
2. 交叉核对（只读）：`00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_全片白模动态预演/EP01_摄影运镜调度总表.md`、`_shots.json`；`00_全剧/drafts/B0_视觉重点与电影感_补充口径_v1.md` §7（白模标准全文）；`D2_两级分镜转换表_v1.md` §3.1–3.5；`D3_提示词包*` 景别/焦段/相位；`B3_调度_v1`、`B4_摄影_v1`。

## 3 只读资产与已有文件

- Blender：`D:/Blender Foundation/Blender 5.2/blender.exe`（5.2.x，Workbench 引擎）；ffmpeg 在 PATH（可用 `ffmpeg -version` 核实）。
- CC0 人物代理与动作库（**只读导入**）：`_ledger/_tools/c3_wm/quat_proxy.py`（`QuatActor`、`HEIGHTS`、`COLORS`、`FEMALE_CHARS`、`load_template`、`action_names`）；`_ledger/_assets/Quaternius_UAL1_Standard/.../UAL1_Standard.glb`、`Quaternius_UAL2_Standard/.../UAL2_Standard.glb`、`Female Mannequin/.../Mannequin_F.glb`（随包 `License.txt` 为 CC0 1.0）。
- 灰盒 `.blend`（**只读加载，绝不保存覆盖**）：
  - S01：`00_全剧/drafts/C3_场景与道具/C3_T4_崔寓灰盒_v3_人物白模光影.blend`
  - S04/S05：`00_全剧/drafts/C3_场景与道具/C3_T6_普救寺山门至廊下_EP01灰盒_v2.blend`
  - S02：蒲津渡桥面＋缩马（体长 1.35 m、鞍顶 1.52 m、马头顶 1.94 m、四蹄底 z=0.69），坐标/布景参考 `C3_PREVIZ_EP01_S02_十三镜横移_v3_QUAT动态白模.py`（只读参考，不调用）
  - S03：状元店门前轻量灰盒＋缩马，参考 `_ledger/_tools/c3_wm/C3_PREVIZ_EP01_全片_分场渲染.py` 中 `add_s03_*` 的坐标段（只读参考，不调用）
- 中文字体：`C:/Windows/Fonts/msyh.ttc`（联系表标签用）。

## 4 硬边界（违反即判废）

1. **只允许新建/写入**，不得修改、删除、移动任何既有文件：
   - 脚本目录：`_ledger/_tools/c3_wm/codex_gpt63/`（新建）
   - 产物目录：`00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_gpt63_astra_白模动画_v1/`（新建）
   - 回报报告：`_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_回报_v1.md`（新建）
2. **严禁触碰** `approved/`、`manifest.yaml`、`资产索引.yaml`、两把风格锁、`ep01_previs_data.py`、`quat_proxy.py`、任何既有 `.blend`、任何既有 `_frames/`、`EP01_全片白模动态预演/`、D2/D3/B0 草稿。
3. **零额度**：不得调用任何图像/视频生成 API、OpenArt、Gemini 生图；纯本地 Blender Workbench + ffmpeg + PIL。`0 生图／0 视频生成／0 API 积分`。
4. **必须自己写渲染器**：不得直接运行、复制或改名调用 `C3_PREVIZ_EP01_全片_分场渲染.py`、`C3_PREVIZ_EP01_全片_合成与验收.py` 或 `C3_PREVIZ_EP01_S02_十三镜横移_v3_QUAT动态白模.py`；不得复用 `EP01_全片白模动态预演/_frames/` 中任何已有帧。允许 `import ep01_previs_data` 与 `import quat_proxy`（它们是数据与 CC0 资产代理）。
5. 结构层边界（B0 §7.1）：白模只验证运镜方向与速度、景别梯度、机位高度、人马站位/朝向、骑乘与遮挡、身高比例、动作节奏；`approved_by: null`，不进首帧/尾帧。

## 5 实现要求（GPT-6.3 自主设计，须满足全部硬指标）

1. 在 `codex_gpt63/` 下写自有脚本（建议 `render_ep01.py` + `assemble_ep01.py`，或单文件多模式），从 `DATA.SEGMENTS` 逐段驱动：
   - 全局帧号按 D2 87 段顺序累加（即 `START_MAP[id]` 等价逻辑），确保每段落在正确全局帧 `[start, start + round(dur*FPS))`，全片 **4416 帧 @8fps**。
   - 机位 `cam`→`cam_end`、视线 `tgt`→`tgt_end`、`lens` 焦段按 `move` 类型插值（fixed 固定；S02 横移 0.15 m/s；S04-C18-P2 与 S05-C06 缓推）。
   - 人物：每段按 `actors` 建独立 `QuatActor` 实例，按 A2 身高/D3 七色，`p0→p1` 位移、`yaw0→yaw1` 转身、`action` 原生动作（UAL1/UAL2，86 段），**不得手调骨骼偏角**（Blender 5 slotted action 反复切换会崩溃，段末删实例或用 `hide_render` 切镜）。
   - 人物面向与马匹尺寸按 B0 §7.3；S02 人马 X 全片单调递减 15.0→1.5；S04-C18-P2「临去回顾」用四关键帧 yaw（背向→回眸正面→收回背 3/4）。
2. 渲染：Blender Workbench（`STUDIO` + `MATERIAL` 色码），640×360，8 fps，逐帧 PNG 到产物目录 `_frames/g_0001.png … g_4416.png`。可按场分进程并行以提速，但须自行控制并发数避免内存耗尽。
3. 合成：ffmpeg `libx264 -pix_fmt yuv420p -crf 20`，输出：
   - `PREVIZ-EP01_GPT63_Astra_白模动态预演_552s.mp4`（全 87 段 / 552.0 s / 4416 帧）
   - `PREVIZ-EP01_GPT63_S01…S05_分场白模预演.mp4`（5 条）
   - `clips/Sxx-Cxx-Px.mp4`（87 条单镜）
   - `PREVIZ-EP01_GPT63_全87镜首尾联系表_1…4.jpg`（PIL，每镜首/尾帧并排，标 id/景别/焦段/运镜/时长）
   - `_shots_codex.json`（逐段 id/起止帧/时长/机位/焦段/运镜/人物数）
4. 自检（必须实际跑出数字，不许凭印象）：
   - 87 段全覆盖、4416 帧无缺帧、总时长 552.0 s（ffprobe 核验）；
   - 每段机位/焦段/动作与 `DATA.SEGMENTS` 逐条一致（脚本化断言）；
   - 联系表目视抽查无穿镜、无悬空、无人头裁切；相邻镜首帧 MAE 最小 10 对列出并说明是否属于 D3 明示「同机位续／OS 同构图」组；
   - 报告实际渲染耗时与并发策略。

## 6 回报格式（落盘 `_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_回报_v1.md`）

开头 10 行必须包含 contract header：
```
model: gpt-6.3-astra (GPT-6.3-Astra)
codex_cli: 0.179.0
workdir: D:\漫剧\03_西厢记\21集_工作流
source_of_truth_sha256: <ep01_previs_data.py 的 sha256>
script_sha256: <你写的渲染器 sha256>
output_dir: 00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_gpt63_astra_白模动画_v1/
approved_by: null
generation_credits: 0
```
正文写：实现思路（与 WorkBuddy 版的结构差异）、实际执行命令、产物清单与 sha256/体积、量化验收数字、与分镜清单的偏差（如有，逐段列明原因）、遇到的问题及解法、未覆盖项（如有，如实写，不得报假完成）。

## 7 完成后

不要改 WorkBuddy 的任何文件、不要写台账、不要自行裁定通过；把回报报告落盘后，在最终回复里给出：模型名、产物路径、覆盖段数/帧数/时长、关键验收数字、任何未完成项。
