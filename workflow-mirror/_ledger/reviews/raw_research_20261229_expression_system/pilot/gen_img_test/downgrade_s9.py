# -*- coding: utf-8 -*-
"""按 SOP_X-FES_v1 §9 对 C05/C18 执行零额度降级回写；白名单逐条断言替换，其余字节不动。"""
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
ROOT = HERE.parents[4]   # 21集_工作流
sys.path.insert(0, str(PILOT))
import DATA_五镜甲乙对照数据_v2 as D

D3_V1 = ROOT / "EP01/drafts/D3_提示词包_v1.md"
B2 = ROOT / "EP01/drafts/B2_表演设计_v1.md"
BAK = HERE / "downgrade_backup"
BAK.mkdir(exist_ok=True)
for p in (D3_V1, B2):
    shutil.copy2(p, BAK / p.name)

by_id = {s["id"]: s for s in D.SHOTS}
c05, c18 = by_id["S01-C05-P1"], by_id["S04-C18-P2"]

# C05：P-A 压回一句话动作（正向物理收口，不写否定词/禁现进 D3 围栏）；
#      P-B / P-C 退回实测过档旧句，停掉未经验证的下颌与呼吸细描
C05_FIRST_DOWN = (
    "She sits straight-backed, a celadon cup held in both hands resting on the table edge "
    "at the lower right of frame, eyelids lowered toward the cup, hands still on the cup, "
    "lips resting flat, breath settling once."
)

replacements = [
    (D3_V1, c05["XFES"]["first"], C05_FIRST_DOWN),
    (D3_V1, c05["XFES"]["last"], c05["OLD"]["last"]),
    (D3_V1, c05["XFES"]["video"], c05["OLD"]["video"]),
    # C18：P-A 维持旧相位骨架＋三条正向收口，删除新增视线措辞；P-B / P-C 退回旧句
    (D3_V1, c18["XFES"]["first"], c18["OLD"]["first"].rstrip(".") + ", lips flat, teeth hidden, shoulders level."),
    (D3_V1, c18["XFES"]["last"], c18["OLD"]["last"]),
    (D3_V1, c18["XFES"]["video"], c18["OLD"]["video"]),
]

for path, old, new in replacements:
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, (path.name, old[:60], text.count(old))
    assert old != new
    path.write_text(text.replace(old, new, 1), encoding="utf-8", newline="\n")
print("D3 §9 downgrade replacements:", len(replacements))

# B2 内部层追加 §9 降级执行注记（不改上表历史八槽锚，供复盘）
NOTE = """

### 3.1 §9 降级执行（2026-12-29，图片四项最小实测 FAIL 后）

> 依据 `pilot/gen_img_test/REVIEW_图片四项最小实测_v1.md` §4 与 `SOP_X-FES_v1` §9 第 5 条（A/B 分差 <1；C05 另触禁现红线），`S01-C05-P1`／`S04-C18-P2` 退出 X-FES 细写，退回一句话动作＋禁现底线。上表 EXP-002／EXP-004 保留为 X-FES v2 历史锚与复盘对照，**不再作为 D3 细化依据**；编码／档位／禁现仍只留 B2 内部层，不进 D3 送模围栏。

| 镜 | 一句话降级锚（B2 内部层） | D3 落实 |
|---|---|---|
| `S01-C05-P1` | 老夫人垂眼向盏，双手不离茶盏，气息一沉，唇平不收紧，不皱眉不露苦相 | P-A 压回一句话动作；P-B/P-C 退回实测过档旧句 |
| `S04-C18-P2` | 莺莺转身将尽、临去未回顾，只留颊缘下颌与一线垂睫，唇平不露齿、双肩平 | P-A 维持旧相位骨架＋`lips flat, teeth hidden, shoulders level`，不追加视线新措辞；P-B/P-C 退回旧句 |
"""
b2text = B2.read_text(encoding="utf-8").rstrip("\n")
assert "### 3.1 §9 降级执行" not in b2text
B2.write_text(b2text + NOTE, encoding="utf-8", newline="\n")
print("B2 §9 note appended:", len(NOTE), "chars")
