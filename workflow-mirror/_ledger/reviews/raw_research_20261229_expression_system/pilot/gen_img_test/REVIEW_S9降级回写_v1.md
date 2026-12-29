# X-FES v1 §9 降级回写｜零额度执行记录 v1

> 2026-12-29 12:38–12:41；`approved_by: user「好」（批准执行选项 1／§9 降级）`；**0 生图、0 视频、0 credits、未改 `approved/`、未改风格锁与正本锁**。

## 1. 依据与范围

- 触发：`REVIEW_图片四项最小实测_v1.md` 裁定 FAIL（C05 触 A2 禁现红线；C18 无净收益、两路分差 <1）；`SOP_X-FES_v1` §9 第 5 条（生成 A/B 分差 <1 → 退出 X-FES 细写，退回一句话动作）。
- 只改 2 份草稿：`EP01/drafts/D3_提示词包_v1.md`（6 行）、`EP01/drafts/B2_表演设计_v1.md`（追加 §3.1 注记 9 行）。`D3_提示词包_第三批_v1.md` 与其余镜头、场景/机位/光向/风格头尾/双围栏/`Moment:` 一字未动。

## 2. 逐镜落实

| 镜 | 回写前（X-FES v2） | 回写后（§9 降级） |
|---|---|---|
| `S01-C05-P1` P-A | `...eyelids in their natural slight droop toward the cup, lips loosely closed, chin level, hands still.` | `...eyelids lowered toward the cup, hands still on the cup, lips resting flat, breath settling once.`（一句话动作，正向物理收口；禁现只留 B2 内部层） |
| `S01-C05-P1` P-B / P-C | 含 `with her jaw relaxed`／`toward the cup … jaw relaxed and her breath settling once, low and quiet` | 退回实测过档旧句（P-B 仅眼睑更低＋唇线微收，P-C 仅眼睑沉＋唇收紧，手不离盏） |
| `S04-C18-P2` P-A | `...one lowered eyelash visible, eyes on the corridor corner, lips flat, teeth hidden, shoulders level.` | `...one lowered eyelash visible, lips flat, teeth hidden, shoulders level.`（维持旧相位骨架＋三条正向收口，删新增视线措辞） |
| `S04-C18-P2` P-B / P-C | 含 `turned slightly back`／`eyes already on the camera side`／`eyes shift toward screen left first`／`lips closed flat, teeth hidden` | 退回旧句（头转回→目光落机位侧→停一拍；不引入眼先于头新时序） |
| B2 §3.1 | 无 | 追加降级执行注记＋两镜一句话锚；上表 EXP-002／EXP-004 保留为 X-FES v2 历史锚，注明不再作为 D3 细化依据 |

## 3. 核验与留痕

- 脚本 `downgrade_s9.py` 白名单 6 处逐条 `count == 1` 断言替换；原文备份 `downgrade_backup/`（2 份，可逐行回退）。
- 静态核验：D3 6 条新增行 AU 编号／强度档／禁现／否定式表情词泄漏 **0**；场景、光向、参考位与双围栏未动。首轮 C18 拼接产生 `visible.,` 双标点，已修脚本并从备份重跑，终稿无此问题。
- 结论：C05 消除实测触发的过档苦相写法风险，C18 去掉无收益的视线新措辞，保留两条正向收口；**这是止损降级，不是 X-FES 系统证伪**。若后续要严格判定系统有效性，另批选项 2（4 张同尺寸同 seed 单变量复测）。
