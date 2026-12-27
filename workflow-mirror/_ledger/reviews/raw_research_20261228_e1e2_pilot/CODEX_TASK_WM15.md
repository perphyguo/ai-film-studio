# 任务：产出 E2 所需极简白模底图 WM1.5_C03b_P1_simple_bg_matchanchor.png（0 生图额度）

工作目录：`D:/漫剧/03_西厢记/21集_工作流`
Blender：`D:/Blender Foundation/Blender 5.2/blender.exe`（5.2.2 LTS）
已知可复现工程与脚本：
- `00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1/WM2_C03b_P1_matchanchor.blend`
- `_ledger/_tools/c3_wm/wm2/matchanchor.py`（光向 285°/35°、相机 x=-0.912、近柱屏幕 40.46%、投影向右下、背景未镜像已验收）
- 同目录 `build.py` / `stage.py` / `props.py` / `cast.py` / `hybrid.py` / `shoot.py` / `deliver.py`

## 目标
从上列 `WM2_C03b_P1_matchanchor.blend` 派生**极简版 WM1.5**，验证「简单白模 + 强化细节提示词」能否追平 D 路线。要求：

1. **删除自造建筑构件**：识别并彻底移除 WM2 三维自造、但写实锚 `00_全剧/drafts/D1_EP01/CROP-S01-Corridor_clean_v2.jpg` 中不存在的构件，尤其是**右侧大格窗**及任何多出的格窗、栏杆、匾额、挂落；不得翻转或镜像背景。保留 Gate 0 锚已有的近柱位置（屏幕约 40–48%）、廊道纵深、方石砖地面与门洞开口。
2. **简化人物与道具为灰盒占位**：保留红娘 1.56 m 前倾约 20°、欢郎 1.50 m（13 岁少年头身比）坐于矮木凳、双手↔肩/衣领接触、臀腿↔凳面接触、麻布包袱与白梨花枝占位和各自接地位置；**可把高面数人体/衣褶/雕花简化为低多边形分段体块或胶囊+盒体，但接触点、轮廓剪影与遮挡关系必须保持原样**（沿用既有 `contacts` 与 `checks()` 验证接触与投影）。
3. **中性哑光暖灰**：统一 R≈G≈B≈0.68–0.75 的哑光素模材质，Roughness ≥ 0.85，无高饱和分色、无塑料高光、无镜面反射；保留 EEVEE 真实单太阳（az285°/alt35°）投影、AO 与接触影，光向必须与写实锚一致（柱影/人影/凳脚影向右下）。
4. **输出**（全部新文件，不覆盖任何既有 WM2 PNG / `.blend` / 脚本）：
   - `00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1/WM1_5_C03b_P1_simple_bg_matchanchor.png`（1344×756，简单白模背景 + 人物道具灰盒，纯素模渲染，不合成写实背景）
   - `00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1/WM1_5_C03b_P1_simple_bg_matchanchor.blend`
   - 可复现参数化脚本 `_ledger/_tools/c3_wm/wm2/wm15_simple.py`
   - 简短验收报告 `_ledger/reviews/raw_research_20261228_e1e2_pilot/WM15_codex_report.md`：列网格数、删掉的构件名、接触校验结果、近柱与门洞屏幕坐标、主要投影角度、渲染耗时。

## 硬约束
- 0 生图 / 0 API 调用；只操作上述新输出路径，**禁止改动** `approved/`、`shots/`、任何既有 `.blend`/PNG/脚本、`style_lock`、冻结锚与账本。
- 若某步失败，保留诊断信息并如实回报，不要伪造产物。
- 完成后简要回报产物路径与关键验收数字。
