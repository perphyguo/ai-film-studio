# 路线 A · P3a 试点中断与优化建议（零额度）

2026-12-30　｜　草稿　`approved_by: null`　｜　签批权在用户

## 1 发生了什么

Codex 接受 P3a 试点任务书后 5 分 51 秒（350.3 s）正常渲染中触发账号用量上限，退出码 1：
`ERROR: You've hit your usage limit. Upgrade to Pro … or try again at 3:41 PM.`（tokens used 58,336）。
这是 Codex 账号额度窗口限制，**不是工程失败、不是 Blender 崩溃**；15:41 后可续跑。

## 2 中断前已落盘的实测硬数据（有效）

| 镜号 | 状态 | 硬数据 |
|---|---|---|
| `S01-C01-P1` | **完整完成** | 48 帧（6.0 s × 8 fps），Blender 墙钟 32.85 s，加载 0.61 s、准备 10.51 s；单帧 min/avg/max **0.311／0.418／3.547 s**（首帧含编译）；进程峰值工作集 **1,172 MiB**，GPU 353 MiB；仅加载 `INT_04_西厢正厅` 1 单元；已出 `S01-C01-P1_first.png`／`_last.png`／`.mp4`／`.json`／`.memory.json` |
| `S04-C18-P3` | 第 1 帧完成，中断 | 加载 `pujuesi_master_P3.blend` 5.11 s、16 单元全在（6.85M 展开面）；首帧 **25.209 s**（含 5.1 s 加载与 glTF 动作导入），已出 `out/tmp/S04-C18-P3/0001.png`；进程峰值工作集 **2,056 MiB**、私有内存 4,086 MiB，GPU 353 MiB |
| `S05-C07-P1` | 未开始 | — |

**目检**：`S01-C01-P1_first.png` 室内正厅构图/桌案/烛台/书册与紫衣坐姿人偶可见（坐姿腿部在案下可见，属白模人偶坐姿代理，待正式镜复核）；`S04-C18-P3/0001.png` 廊道槅扇花纹、朱柱与双人前后站位清晰可读，**新总纲精细资产确实进了白模预演**。

**构图闸门**（试点 3 镜包中已跑 `out/composition_gate_EP01_v1.json`）：c1 PASS 4／REVIEW 2；c2 N/A 5／REVIEW 1；c3 N/A 5／PASS 1；c4 REVIEW 2／PASS 2／N/A 2。

## 3 关键工程结论：外景必须优化后才可全片渲染

- 室内 48 帧 steady-state 约 0.32 s/帧，若全片皆如此 4416 帧约 24 分钟，可行。
- 外景 16 单元全开、Workbench `show_cavity=True`＋`show_specular_highlight=True`＋`FXAA`，首帧 25.2 s；即使扣除加载与动作导入，按 20 s/帧外推，**4416 帧将达二十余小时，不可接受**。
- Codex 已核实：新 DATA 的 119 个人物条目全部显式给 `z`，`DEFAULT_Z` 不参与闸门计算，因此调整 `DEFAULT_Z` 不会改变 47 条告警；真正要处理的是机位／人物坐标本身。

**给续跑的具体优化建议（交 Codex，仍属 §11.6 白模范畴）**：
1. 外景按镜做**视锥单元裁剪**：只保留相机视锥内可见的 `EXT_xx` 单元（如 `S04-C18-P3` 只需 `EXT_03`／`EXT_02` 相关廊段），其余 `hide_render=True`，不加载无关 6.8M 面；
2. Workbench 关闭 `show_cavity` 与 `show_specular_highlight`，`render_aa='NONE'` 或低档，白模预演只需空间/遮挡/站位可读；
3. 复测 `S04-C18-P3` 与 `S05-C07-P1` 稳态单帧耗时，目标 ≤1 s/帧；若仍超限，再讨论按镜简化显示代理（不改锚点与机位坐标）；
4. 续跑时沿用 `scripts/pilot.py`、`scripts/run.py`，不重做已完好的 `S01-C01-P1` 产出；补齐 3 镜测速、闸门复核、`SHA256.txt` 与回报 `CODEX_路线A_P3_白模v3试点_回报_v1.md`。

## 4 边界与留痕

- 0 credits；未调用任何生图／视频／联网 API；未改 `ep01_previs_data.py`（仍 `00b64faef7d6`）、C3 锚点、P1 交付、12-28 原资产、母版、两锁、`approved/`、账本。
- 过程件：`_ledger/reviews/codex_routeA_p3_pilot_20261230/`（含 `out/S01-C01-P1.*`、`out/tmp/S04-C18-P3/0001.png`、`scripts/`、`out/logs/`）。
- 续跑建议：15:41 后按上述优化要点调用 `_ledger/_tools/run_codex_routeA_p3_pilot.py resume "<优化要点>"`；是否续跑及何时续跑由用户决定。
