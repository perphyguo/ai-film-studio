# EP01 S02 人物白模 A/B：本机 MPFB CC0 真人轮廓 vs 色码方块人偶 · 零额度落裁记录 v1

日期：2026-12-25 15:4x｜触发：用户看 S02 十三镜联系表后问「这个人物是你自己画的是吗，看起来比较粗糙，网上有 3D 白模的人物模型吗」，并裁「本机 MPFB 真人白模 A/B（推荐）」。**全程本地 Blender 5.2.2＋ffmpeg＋PIL，0 下载／0 生图／0 视频／0 API 额度**；v1／v2 十三镜预演与 `wm_lib.py` 原样留痕不删，未改任何上游文件。

## 1. 先核事实

- 现有人偶由 `_tools/c3_wm/wm_lib.py::make_doll` 程序化生成：bmesh 圆锥（躯干/四肢/颈）＋椭球（头/肩）拼成色码棋子，按 A2 身高表与 D3 色码上纯色；马为 7 个方块替身。只锁结构层，刻意不做五官衣纹。
- **本机已装 MPFB 2（MakeHuman 的 Blender 插件，v2.0.18，Blender 5.2.2 内）**：`%APPDATA%/Blender Foundation/Blender/5.2/extensions/blender_org/mpfb/data/3dobjs/base.obj` 为 CC0 人体基础网格（19,158 顶点／18,486 面，Y-up 分米、A-pose）；自带 `data/targets/macrodetails/asian-male-young.target.gz` 与 `asian-female-young.target.gz` 等 CC0 形态目标。插件 GPL v3、生成物与核心资产 CC0，无需下载、无需署名。
- 网络调研对照（2026-12-25）：Quaternius Universal Animation Library（CC0，球形关节 Mannequin＋120+ 动作，FBX/GLB）、Blender Studio Human Base Meshes v1.4.1（CC0，49 MB `.blend`，Blender 4.2+）、MakeHuman／MB-Lab（CC0 产出）；Mixamo 不对中国区账号开放且禁止单独分发动作文件，不作默认来源；Quaternius 2026-08-28 起新包改 QAL v1.0（禁再分发资产本身），但上述老包仍标 CC0。

## 2. 执行与技术要点

- 新工具 `_tools/c3_wm/mpfb_proxy.py`（`19b477f9…`）：只读解析 `base.obj` 并**仅取 `g body` 组**（13,378 面，剔除 `helper-tights` 2,650 面与关节辅助体 750 面——首版误导入 helper 导致「长裙＋兜帽」假变形，已修正留痕）；叠加 `asian-male-young`／`asian-female-young` macro target；转 Z-up 米制、脚底 z=0、面向 +Y，按 A2 身高缩放与 D3 色码上纯色；顶点加权刚体旋转做轻量摆姿（A-pose 内收 10°、单手牵缰前抬 25°、骑坐大腿前下 42°＋小腿回折 −50°、颈部回头预留）。
- A/B 脚本 `_tools/c3_wm/C3_PREVIZ_EP01_S02_MPFB_AB.py`（`08647d29…`）：沿用 v2 `S02-C02-P1` 同机位（`cam=(14.6,−5.2,2.55)`、35 mm、Track To 跟人、0.15 m/s 横移、7.5 s / 60 帧 @8fps / 640×360），仅把两名方块人偶换为 MPFB 真人轮廓白模；并把人马朝向统一为 −X（马头方向）、琴童置于马头左肩（v2 中 `yaw=−90°` 与马头 −X 相反，属 v2 既有朝向问题，本 A/B 一并校正）。
- 返工留痕：首版关节坐标误乘 `1/H`、双臂二次下旋 68°（A-pose 本已下垂）导致上举折臂，第二版权重乘以反向 `|x|` 因子导致骑坐大腿拉成片；均已修正并重渲。

## 3. 产物与验收

| 项 | 文件 | 规格 / 字节 | sha256 前 16 |
|---|---|---|---|
| 代理模块 | `_tools/c3_wm/mpfb_proxy.py` | MPFB CC0 基模＋形态目标＋摆姿 | `19b477f9e55b4873` |
| A/B 脚本 | `_tools/c3_wm/C3_PREVIZ_EP01_S02_MPFB_AB.py` | 同机位 60 帧渲染 | `08647d29ad18063c` |
| 对照板工具 | `_tools/c3_wm/pviz_mpfb_ab.py` | START/MID/END 三行并排 | `c1959062a5865c29` |
| A/B 试片 | `00_全剧/drafts/C3_场景与道具/previz_EP01/MPFB_人物白模_AB/PREVIZ-EP01_S02-C02-P1_MPFB白模_7.5s.mp4` | h264 640×360，8 fps，60 帧，7.500 s，184,033 B | `fcbf27ef86bc3117` |
| 并排对照板 | `…/MPFB_人物白模_AB/AB_S02-C02-P1_方块人偶_vs_MPFB白模.jpg` | 3 行 × 2 列，START/MID/END | `8a9d7cffc9baae06` |

全部草稿 `approved_by: null`；PNG 序列 60 张留痕于 `_frames/`。

- **目视验收**：对照板 START/MID/END 三行均显示 MPFB 版头部、肩背、腰腿、骑坐与牵缰臂轮廓清晰可辨，性别/年龄形态为亚洲青年男性；v2 版仍是「棋子＋方块马」。跨帧人马位置与背景视差与 v2 一致，说明仅替换人物层、未扰动运镜与调度。
- **边界**：本版仍是**结构层白模**，无服装、发髻、五官、身份；MPFB 基模为裸体解剖人形，作 `reference_videos` 时须写明「Video 1 只参考人体比例/骑坐姿态/牵缰位置，忽略裸体与灰盒材质」，且不可与 `first_frame`／`last_frame` 同传；不可直接当角色成图。

## 4. 反悔路径与待判

- **反悔路径**：删去 `previz_EP01/MPFB_人物白模_AB/` 与三份新脚本即回 v1／v2 原状；`wm_lib.py`、v1／v2 十三镜预演、T0–T6 灰盒、D2／D3／两锁／`approved/`／资产索引均未动。
- **待用户判**：① 以 `mpfb_proxy.py` 重渲 S02 全 13 镜或 S04 回眸镜（零额度草稿）② 再下 Quaternius CC0 Mannequin＋动作库补走步/勒马自然动作 ③ 以 v2 或 MPFB 版作运动参考重试 S02 视频（另计视频额度）④ 把「白模预演＋人物代理」写入 B0 补充口径 §7 标准（零额度文本）。
