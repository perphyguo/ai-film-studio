# EP01 S02-C02-P1 人物白模：Quaternius UAL1 CC0 动态假人＋缩马 A/B 落裁记录 v1

- 时间：2026-12-25 16:1x–16:3x
- 用户裁定：「这个模型的确对了 不过人没动作 而且这个马有点太大了 请用2 quaternius 试试」
- 性质：本地零额度预演修订；**0 生图／0 视频生成／0 API 积分**；仅下载官方 CC0 资产包（15.9 MB）。
- 旧版留痕：v1／v2 十三镜、`MPFB_人物白模_AB` 全套、`wm_lib.py`、`mpfb_proxy.py` 均未改动。

## 1 事实核验与资产来源

| 项 | 实测 / 原文 |
|---|---|
| 来源页 | `https://quaternius.com/packs/universalanimationlibrary.html`、itch.io `quaternius.itch.io/universal-animation-library` |
| 下载包 | `Universal Animation Library[Standard].zip`（upload 17958403，15,904,933 B，`cc73fc4e…`） |
| 许可 | 包内 `License.txt` 原文：`CC0 1.0 Universal (CC0 1.0) Public Domain Dedication`，`Models by @Quaternius`；包页写「Free to use in personal, educational and commercial projects. (CC0 License)」。2026-08-28 起的 QAL v1.0 仅适用新包，UAL1 仍 CC0 |
| 本地路径 | `_ledger/_assets/Quaternius_UAL1_Standard/Universal Animation Library[Standard]/` |
| 使用文件 | `Unreal-Godot/UAL1_Standard.glb`（7.3 MB，`69591853…`，无 Root Motion 版）；`Unity/*.fbx` 与 `UAL1_Standard_RM.glb` 未动 |
| 内容 | 1 个 `Mannequin` 蒙皮网格（8,546 顶点，2 材质 `M_Main`/`M_Joints`）、65 骨通用人形骨架、43 段动画（含 `Idle_Loop`、`Walk_Formal_Loop`、`Walk_Loop`、`Idle_Talking_Loop`、`Sitting_Idle_Loop`、`Sitting_Talking_Loop`、`Driving_Loop` 等）；T-pose 高 1.829 m，面向 -Y |
| 辅助体 | GLB 附带 `Icosphere` 辅助体，导入后删除 |

## 2 旧马尺寸问题（用户反馈核实）

`C3_PREVIZ_EP01_S02_MPFB_AB.py` 中 `horse.location=(12.0, 0.0, 0.69)` 且马部件局部坐标偏高，实测：

| 指标 | 旧马（MPFB 版） | 新马（QUAT 版） |
|---|---|---|
| 体长 | 2.20 m | 1.35 m（0.61×） |
| 鞍顶（世界 z） | 2.13 m | 1.52 m（0.71×） |
| 马头顶（世界 z） | 2.60 m | 1.94 m（0.75×） |
| 四蹄接地 | 底部 z=0.78，高于桥板 0.69 达 **0.09 m（悬空）** | 底部 z=0.69，贴桥板 |

新马四个腿枢轴挂在 `local z=0.52`，按对角步态 ±12° 摆动，与琴童步频同步。

## 3 执行与返工留痕

- 新工具 `_ledger/_tools/c3_wm/quat_proxy.py`（`e97e52db…`）：`QuatActor` 按 A2 身高（`张生 1.78`／`琴童 1.60`／`崔莺莺 1.64` 等）缩放、按 `wm_lib.COLORS`／D3 七色上 `M_Main` 与暗色 `M_Joints`、Blender 5 slotted action 绑定 `action_slot`；面向 -Y 故 `yaw=-90°` 朝 -X（画右→画左）。
- 新脚本 `C3_PREVIZ_EP01_S02_QUAT_AB.py`（`8d8cd2f1…`）：承 MPFB A/B 同机位（`cam=(14.6,-5.2,2.55)`、35 mm、Track To 跟人、0.15 m/s 横移、7.5 s/60 帧 @8fps/640×360），只换人物层与马尺寸。张生 `Driving_Loop`（坐姿握缰，骨盆 0.539×scale 对齐鞍顶 0.83），琴童 `Walk_Formal_Loop`（随行步行）。
- **返工 1**：模板对象在读取 `arm.data` 前被删致 `ReferenceError` → 先缓存 datablock 再删对象。
- **返工 2**：Blender 5 glTF 导入只保留 65 个顶点组、不自动生成 Armature 修改器，导致两具假人停在 T-pose → `quat_proxy` 显式 `modifiers.new("Skin",'ARMATURE')` 并绑定本实例骨架，动作生效。
- **返工 3**：手调骨骼偏角（`thigh_l/r` Z±12°、`upperarm_r/lowerarm_r` X−22°/−25°）致手肘僵硬、膝盖外翻 → 删除全部手调偏角，仅用 UAL1 原生动作，重渲 60 帧并刷新对照板。
- **返工 4**：动作样张脚本反复对同一骨架 `set_action` 触发 Blender 5.2 崩溃 → 改为每段动作独立 `QuatActor` 并用 `hide_render` 切换，6 段渲染成功。
- **边界**：UAL1 的坐姿是「坐椅子/驾驶」而非真正跨马，双腿会与马体局部相交；仅作结构层动作参考，作 `reference_videos` 时须写明忽略灰盒与材质，且不可与 `first_frame`／`last_frame` 同传。

## 4 产物与验收

| 文件 | sha256 前 16 | 说明 |
|---|---|---|
| `…/QUAT_动态白模_AB/PREVIZ-EP01_S02-C02-P1_QUAT动态白模_缩马_7.5s.mp4` | `70a60b36b5ca5fb7` | 200,684 B，7.5 s／60 帧／640×360 |
| `…/QUAT_动态白模_AB/AB_S02-C02-P1_MPFB静态大马_vs_QUAT动态缩马.jpg` | `ab6f28fb32f537ae` | START/MID/END 三行并排对照 |
| `…/QUAT_动态白模_AB/QUAT_动态步态_7帧联系表.jpg` | `d694619176b77c7b` | 1/10/20/30/40/50/60 帧连续步态 |
| `…/QUAT_动态白模_AB/UAL1_常用动作样张_6段.jpg` | `355c1390cb9e08c7` | 6 段常用动作样张 |
| `_tools/c3_wm/pviz_quat_ab.py` / `pviz_qal_catalog.py` | `d6a90c8d…` / `1bb7cf54…` | 对照板与样张工具 |

目视验收：START/MID/END 三行中琴童双腿交替迈步、手臂自然摆动，张生坐姿上身与双手随 `Driving_Loop` 微动，马腿对角摆动；马体明显缩小且四蹄贴板；人马 X 位置与横移视差与 MPFB 版一致，仅换人物层与马尺寸，未扰动运镜。全部 `approved_by: null`。

## 5 反悔路径与后续待判

- 回退：删 `QUAT_动态白模_AB/`、`quat_proxy.py`、`C3_PREVIZ_EP01_S02_QUAT_AB.py`、`pviz_quat_ab.py`、`pviz_qal_catalog.py` 与 `_ledger/_assets/Quaternius_UAL1_Standard/` 即可回到 MPFB A/B 版。
- 待用户判：① 用 `quat_proxy` 重渲 S02 全 13 镜或 S04 回眸镜（零额度）② 补侧身回眸/勒马等更贴合剧情的动作（可在 UAL1 43 段中选，或下 UAL2 Standard 42 段）③ 以此作运动参考重试 S02 视频（另计视频额度）④ 写入 B0 §7 标准。
