# REVIEW · 渲染后自动构图闸门（零额度）

- 日期：2026-12-30 08:10–08:40
- 触发：用户「构图检测请在渲染后自动跑」
- 范围：只改工具链与文档；`approved/`、`资产/`、母版、bright02 风格锁、正本锁、干声、`.blend` 均未动；零积分、零生成、零付费调用
- 备份：`_ledger/reviews/composition_autorun_20261230/backup_text/`

## 1 改了什么

| 文件 | 改动 |
|---|---|
| `_ledger/_tools/c3_wm/b3_composition_check.py` | 抽出 `write_report()` / `evaluate(out_dir)` 供复用；新增 `--quiet`；口径不变（仍只按 `ep01_previs_data.py` 的机位／焦段／站位／朝向针孔投影，不读 PNG） |
| `_ledger/_tools/c3_wm/composition_gate_autorun.py`（新） | 渲染收尾调用：算全量 EP01 → 写 JSON＋`summary.txt` → 控制台打 `COMPOSITION_GATE_BEGIN … END <PASS\|REVIEW_REQUIRED>`；白模场景（S01／S04／S05）0 告警才算 PASS，S02／S03 只计数；任何异常只打 `COMPOSITION_GATE_SKIP`，不挡渲染 |
| `_ledger/_tools/c3_wm/C3_T6_render_EP01_M.py` | 末尾（`T6_WM_DONE` 之后）加调用，输出 `renders_T6_EP01_山门至廊下/_composition_gate/` |
| `_ledger/_tools/c3_wm/C3_T4_render_EP01_S01逐镜白模.py` | 末尾加调用，输出 `renders_T4_EP01_S01逐镜白模/_composition_gate/` |
| `_ledger/_tools/c3_wm/C3_PREVIZ_EP01_全片_分场渲染.py` | 末尾（`PREVIZ_EP01_<场>_DONE` 之后）加调用，输出 `previz_EP01/EP01_全片白模动态预演/_composition_gate/` |

## 2 现在的行为

- 跑任何一份渲染脚本（T6 静帧／T4 静帧／动态预演分场），渲染结束后自动多跑一段几秒钟的构图测算，**不需要再记着手动执行**。
- 每次落盘两个文件：`composition_gate_EP01_v1.json`（全量 87 段明细＋汇总＋告警）、`summary.txt`（一屏摘要，含 `STATUS`）。
- `STATUS: PASS` ＝ 本剧三个白模场（S01 正厅、S04／S05 山门至廊下）0 条告警；S02 浮桥／S03 街面为非白模场景（以 2D 母版为准）只显示条数，不参与判定。
- 仍然只对"数据里的机位／站位／朝向"负责：若有人在 `.blend` 里手改人偶而不改 `ep01_previs_data.py`，或新增场次没进数据表，闸门看不到（与之前一致）。

## 3 联测证据（全部本机、零额度）

| 渲染器 | 命令 | 结果 | 日志 |
|---|---|---|---|
| T6 | `blender -b T6.blend --python C3_T6_render_EP01_M.py -- WM-S05-01` | 渲完自动打印 `COMPOSITION_GATE_END PASS`；落 `renders_T6_…/_composition_gate/` | `test_T6.log` |
| T4 | `blender -b T4.blend --python C3_T4_render_EP01_S01逐镜白模.py -- WM-S01-A` | 同上，`PASS` | `test_T4.log` |
| 动态预演 | `blender -b T6.blend --python C3_PREVIZ_EP01_全片_分场渲染.py -- S05` | 21 镜 1156 帧渲完 → `COMPOSITION_GATE_END PASS` | `test_previz_S05.log` |

三次摘要一致：G1 PASS 84／REVIEW 2；G2 PASS 26／N/A 64；G3 PASS 14／FAIL 6；G4 PASS 22／REVIEW 3；白模 0 告警，非白模 11 只计。

联测后处置：T4 的 `WM-S01-A` 与 S05 的 1156 帧、`_shots_S05.json` 均已用测前备份还原（逐像素比对一致，`_shots` 逐字节一致）；S05 的 `_composition_gate/` 保留作样例。

## 4 顺带查清：PNG 文件 sha 与像素的差别

- Blender 输出的 PNG 里嵌了 `Date`、`Time`、`RenderTime`、`File` 等文本块，所以**同一机位重渲，像素逐字节相同，文件 sha 也会变**。
- 实测：T4 `WM-S01-A` 重渲前后 `pixel_equal True, maxdiff 0`，但文件 sha 由 `b1e18cbecec4` 变 `ce90dc24cf7d`；S05 抽 4 帧比对同样像素一致、文件 sha 不同。
- 影响：本次联测先渲后备份，`WM-S05-01` 的旧文件（`1a64970571e2`）被覆盖，新文件 sha 为 `167525a73c57`。旧文件未留字节副本，不能逐字节比对；按"同脚本同机位＋T4 像素级确定"推定像素一致。已把 D3 两批 14 处引用、判档 §12、T6 登记 §5.3 全部改到 `167525a73c57`，并在各档加注；T4 那张已还原原字节，`b1e18cbecec4` 继续有效。
- 今后规则：**重渲任何已登记静帧后，必须用新文件 sha 更新全部引用**；旧版记录里的旧 sha 保留作历史留痕。是否另立"像素 sha"（对解码后的像素做指纹）作为稳定标识，待用户裁。

## 5 文档同步

- `00_全剧/drafts/B0_视觉重点与电影感_补充口径_v1.md` §8.2 第 1 条：加「2026-12-30 起自动执行」说明。
- `EP01/drafts/B4_摄影_v1.md`：构图条后加自动执行一句。
- `EP01/drafts/C3_EP01白模判档_v1.md`：新增 §13（改动、输出、联测、sha 语义与影响）。
- `EP01/drafts/D3_提示词包_v1.md`／`_第二批_v1.md`：`WM-S05-01` 引用 sha 改新＋注记。
- `C3_T6_山门至廊下灰盒_EP01逐镜白模_登记_v1.md`：§5.3 行改新 sha，新增 §14 追记。
- `manifest.yaml`／`ASSET_INDEX.yaml`：`SR-T6-v2`、`SR-T4-WM-EP01` 的渲染脚本 sha 与 note 更新。
- 台账：`B-20261230-CompositionAutorun-01`。

## 6 没做的事（待裁）

1. 没有把构图闸门变成"告警即失败退出"——目前只打印＋落盘，`STATUS: REVIEW_REQUIRED` 时仍需人看（若 Render 后要硬拦截，可加 `--strict`，但会让 Blender 返回非零码）。
2. 没有让脚本读 PNG 像素（当前测的是机位参数；像素级复核仍按 B4 §4 由人看 25% 缩略图）。
3. S02／S03 的 11 条非白模告警未处理。
4. 未引入"像素 sha"。
