# EP01 S02 十三镜 Quaternius 动态白模 v3 ＋ UAL2 扩库 ＋ B0 §7 标准 落裁记录 v1

- 时间：2026-12-25 16:3x–16:4x
- 用户裁定：「1 2 4」＝① 用 `quat_proxy` 重渲 S02 全 13 镜（零额度）② 扩 UAL1 43 段或补 UAL2 42 段动作 ④ 写入 B0 §7 标准。
- 性质：本地零额度预演＋草稿标准追加；**0 生图／0 视频生成／0 API 积分**；仅下载官方 CC0 UAL2 包（18.7 MB）。
- 旧版留痕：S02 v1／v2、MPFB A/B、QUAT A/B、`wm_lib.py`、`mpfb_proxy.py`、B0 v6、`style_lock_bright02.json`、`approved/` 均未动。

## 1 UAL2 扩库与许可核实

| 项 | 实测 / 原文 |
|---|---|
| 来源页 | `https://quaternius.itch.io/universal-animation-library-2`；页面写「42 completely free animations. Can be used in personal, educational and commercial projects, CC0.」 |
| 下载包 | `Universal Animation Library 2[Standard].zip`（upload 17958478，18,735,003 B，`4008ea20…`） |
| 许可 | 包内 `License.txt` 原文：`CC0 1.0 Universal (CC0 1.0) Public Domain Dedication`，`Models by @Quaternius` |
| 本地路径 | `_ledger/_assets/Quaternius_UAL2_Standard/Universal Animation Library 2[Standard]/` |
| 使用文件 | `Unreal-Godot/UAL2_Standard.glb`（43 段＝42 动作＋`A_TPose`，`8cee20ab…`）、`Female Mannequin/Unreal-Godot/Mannequin_F.glb`（女性假人，1.806 m，25,636 顶点，`2ee6cc3f…`）；`UAL2_Standard_RM.glb` 与 `Unity/*.fbx`、`Mannequin_F.blend` 未动 |
| 骨骼兼容 | UAL1 男假人、UAL2 男假人、UAL2 女假人三者 **65 骨骨骼名完全一致**（`RIGCHECK True/True/True`），可交叉套用 UAL1＋UAL2 共 **86 段动作** |
| 适合 EP01 的新动作 | `Idle_FoldArms_Loop`（抱臂）、`Idle_No_Loop`（摇头）、`Yes`（点头）、`Walk_Carry_Loop`（携物缓行）、`Idle_Lantern_Loop`（持灯待机）、`Consume`、`Chest_Open`、`ClimbUp_1m`、`LayToIdle` |
| 样张 | `QUAT_动态白模_AB/UAL2_常用动作样张_6段.jpg`（`c53e6ae9…`，含女假人·崔莺莺抱臂示例） |

## 2 `quat_proxy.py` 扩展（覆盖 §77 版本，旧哈希 `e97e52db…` 留痕）

- 现版本 `a7361725…`：新增 `library='UAL1'|'UAL2'`、`gender='M'|'F'`（按角色名自动判女性：崔莺莺／红娘／老夫人）、`action_names()`，动作库合并 UAL1＋UAL2 共 86 段；女性假人基高 1.806 m，男性 1.829 m；仍按 A2 身高与 `wm_lib.COLORS` 七色上色、显式补 Armature 修改器、绑定 slotted action。
- 实测：`张生/Walk_Formal_Loop` z 0.002–1.747 m、`崔莺莺/Idle_FoldArms_Loop`（UAL2＋女假人）z 0.001–1.591 m 均正常播放。

## 3 S02 十三镜 v3 动态白模重渲

- 脚本 `C3_PREVIZ_EP01_S02_十三镜横移_v3_QUAT动态白模.py`（`46a29763…`）：完全承 v2 13 条时长、差异化机位、人马 X 单调 15.0→1.5、统一 0.15 m/s 横移（868 帧／108.5 s／640×360 @8fps）；只替换人物层为 `QuatActor` 与 §77 缩马（体长 1.35 m／鞍顶 1.52 m／头 1.94 m／四蹄贴板＋对角腿摆 ±12°），视线目标 z 按新身高下移 0.30 m。
- 逐镜动作：C01/C02×2/C03×2 行进镜＝张生 `Driving_Loop`＋琴童 `Walk_Formal_Loop`；C05 桥头驻足＝`Sitting_Idle_Loop`＋`Idle_Loop`、马腿摆幅归零；C07 桥前勒马＝张生 `Driving_Loop`，琴童前 3 s `Idle_Loop`、后 3 s `Walk_Formal_Loop`（双实例切换）；C04/C06 六条 OS 空镜无人马。
- **每段独立人物实例**＋`hide_render` 切镜，避免 Blender 5.2 反复 `set_action` 崩溃；共 7 条人马镜、14+1 个假人实例。
- **产物**：`00_全剧/drafts/C3_场景与道具/previz_EP01/S02_十三镜横移_v3_QUAT动态白模/` 下总片 `PREVIZ-EP01_S02_十三镜横移_v3_QUAT动态白模_总片_108.5s.mp4`（`ad43ca14…`，1,964,927 B）、13 条单镜、`_shots.json`（`d8d6451f…`）、两张首尾联系表（`f14e40fc…`／`02af0c5b…`）、868 张 PNG；全部 `approved_by: null`。
- **验收**：13 镜首帧两两 MAE 最近 6 对 1.96–3.02 全部落在 D3 明许的 C02/C03「同机位续」组；非同机位续镜最小差异 **8.87**（与 v2 持平），中位 19.44（v2 为 18.14）。目视复核两表：C02/C03 人马步行交替步态与骑坐握缰清楚，C07 勒马→起步与缩马比例正确，C06-P1 铁牛深色前景与 v2 一致非新增穿镜。逐镜横移 `bg_shift` 与 v2 同向同量级。

## 4 B0 §7 标准落地

- `00_全剧/drafts/B0_视觉重点与电影感_补充口径_v1.md`（`95ada460…`）追加 **§7 白模预演（3D Previs）与人物代理标准**，含 7.1 定位与硬边界（只结构层、不得投 `first_frame`/`last_frame`、`reference_videos` 须写明忽略灰盒材质）、7.2 资产与授权（L0/L1/L2 梯度＋Mixamo/QAL 避坑）、7.3 尺度色码朝向与马匹定版尺寸、7.4 86 段动作映射与执行纪律、7.5 管线/量化验收/记账、7.6 与既有口径关系；草稿追加块，删去 §7 即回 v1 原稿。
- 联系表工具 `pviz_s02_v3_contact.py`（`c485edc9…`）、UAL2 样张工具 `pviz_qal2_catalog.py`（`8976e909…`）。

## 5 反悔路径与后续待判

- 回退：删 `S02_十三镜横移_v3_QUAT动态白模/`、`UAL2_常用动作样张_6段.jpg`、UAL2 资产目录、v3 脚本与对照工具、B0 §7 整段，即回 §77 状态；v1／v2／MPFB／QUAT A/B 全部留痕不删。
- 后续待判：① 以此 v3 作运动参考重试 S02 视频（另计视频额度）② 用女假人＋UAL2 动作重渲 S04 回眸/惊艳镜（零额度）③ 回 D1 铺 S01 余 17 张首帧。
