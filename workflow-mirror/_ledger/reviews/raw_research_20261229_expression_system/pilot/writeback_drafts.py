# -*- coding: utf-8 -*-
"""把 EP01 五镜纸面试点 v2 通过稿回写 EP01/drafts 三份草稿；严格白名单替换，其余字节不动。"""
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[4]   # 21集_工作流
PILOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PILOT))
import DATA_五镜甲乙对照数据_v2 as D

D3_V1 = ROOT / "EP01/drafts/D3_提示词包_v1.md"
D3_V3 = ROOT / "EP01/drafts/D3_提示词包_第三批_v1.md"
B2 = ROOT / "EP01/drafts/B2_表演设计_v1.md"
BAK = PILOT / "writeback_backup"

BAK.mkdir(exist_ok=True)
for p in (D3_V1, D3_V3, B2):
    shutil.copy2(p, BAK / p.name)

# 1) D3 五镜表情句：19 条逐字白名单替换
tot = 0
for s in D.SHOTS:
    p = D3_V3 if s["id"] == "S01-C03-P1" else D3_V1
    text = p.read_text(encoding="utf-8")
    for k in ("first", "moment", "last", "video"):
        old, new = s["OLD"][k], s["XFES"][k]
        if old == new or old.startswith("（"):
            continue
        assert text.count(old) == 1, (s["id"], k, text.count(old))
        text = text.replace(old, new, 1)
        tot += 1
    p.write_text(text, encoding="utf-8", newline="\n")
print("D3 replaced lines:", tot)

# 2) B2 文末追加五条八槽表情锚（L0 内部层，绝不进 D3 送模围栏）
anchor = """

## 3 X-FES v1 表情锚（五镜试点回写，2026-12-29）

> 来源：`pilot/REVIEW_EP01五镜纸面试点_v1.md`（两轮匿名盲审 CONDITIONAL PASS）；依据 **A3 v6**（非重构 v7）＋`A2_人物卡_v2.md`＋D2 尾帧；只供 B2／盲判／复盘，**表内编码、强度档、禁现一律不进 D3 送模围栏**。五镜 D3 表情句已按 `pilot/DATA_五镜甲乙对照数据_v2.py` 的 XFES 版逐字回写；C-1～C-6 上游冲突见 `pilot/CONFLICTS_待D2裁定清单_v1.md`，本回写不裁定、不改上游。

| EXP 编号 | 条目·剧情状态 | 主动作（五官＋头眼） | 身体承载 | 视线目标 | 时序（24fps 起→峰→落 / T1–T7） | 强度上限 | 禁现 | 遮挡与附加轨 |
|---|---|---|---|---|---|---|---|---|
| EXP-001 | `S01-C01-P1`·说话前放盏抬眼 | `63` 抬眼＋`53` 微抬颌（眼先于颌） | 手稳（盏落案心后不离盏）、肩落 | 机位侧画外一点，不直视镜头 | T2 落定：0–23 预／24–47 起／48–71 落定／72–95 保持 | ≤B | 禁 `12`、禁 `15≥C`、禁眼神游移、禁慈祥笑 | 无遮挡；下脸可见，`24A` 唇平、齿不露 |
| EXP-002 | `S01-C05-P1`·垂眼沉气 | `64` 垂目＋`24B` 唇线微收 | 手稳（双手不离盏）、`BREATH-S` 气息一沉、肩落 | 茶盏（视线自然下垂） | T5 静持→单次气息沉，无起落峰 | ≤B | 禁 `15≥C`、禁 `27` 噘嘴、禁哭腔、禁泪 | 无遮挡；**C-1** 双尾差与 F1 单变化冲突，保留上游授权待 D2 |
| EXP-003 | `S04-C10-P1`·停步目光落定 | `45×1` 一次慢眨＋定视（`61/62` 落定不飘） | 手稳（书卷稳于身侧）、重心落定、肩落 | 画外右方一点（莺莺方向） | T7 眨眼：末段 60–62 合／63–65 闭／66–70 睁，此后定住 | ≤B | 禁 `5≥D`、禁瞪眼失态、禁二次眨眼、禁片尾张唇 | 无遮挡；唇闭平、齿不露；**C-2** P-B/P-C 唇态冲突待 D2 |
| EXP-004 | `S04-C18-P2`·临去秋波 | `61/62` 眼先移＋`51` 头微回（眼先于头 6–10f）＋`24A` 唇平 | 肩落、步不停、珮环摆落 | 机位侧画外一点（张生位），不直视镜头 | T1 轻起：眼先→头回→落定一拍；4.5 s 内不收回 | ≤B | 禁 `12≥C`、禁 `6≥C`、禁露齿甜笑、禁驻留回望、禁 P2 内收回目光 | 无遮挡；**C-3／C-5** 尾帧落点与收回交接待 D2 |
| EXP-005 | `S01-C03-P1`·A1 说话镜上脸静持 | `7A` 自然略垂睑＋定视（上脸归锚） | 手稳（手置盏）、肩落、呼吸停一瞬 | 机位侧画外一点，不直视镜头 | T5 静持：全段上脸定，下脸让渡干声 | ≤B | 禁写口型／台词节奏细节、禁眼神游移、禁 `12/15` | 无遮挡；**C-4** 旧稿对口型/节奏与 A1 冲突待 D2 |
"""
b2text = B2.read_text(encoding="utf-8").rstrip("\n")
assert "## 3 X-FES v1 表情锚" not in b2text
B2.write_text(b2text + anchor, encoding="utf-8", newline="\n")
print("B2 appended:", len(anchor), "chars")
