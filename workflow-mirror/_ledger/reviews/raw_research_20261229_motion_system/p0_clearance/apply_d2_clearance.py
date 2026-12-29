# -*- coding: utf-8 -*-
"""Apply D2 clearance adjudication writebacks with count==1 assertions."""
from pathlib import Path

ROOT = Path(r"D:\漫剧\03_西厢记\21集_工作流")
D = ROOT / "EP01" / "drafts"

def patch(fname, pairs, block_repl=None):
    p = D / fname
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        n = s.count(old)
        assert n == 1, f"{fname}: expected 1 occurrence, got {n} for {old[:80]!r}"
        s = s.replace(old, new, 1)
        print("OK", fname, old[:60].replace("\n", " "))
    if block_repl:
        start_key, end_key, old, new, expected = block_repl
        i = s.index(start_key); j = s.index(end_key, i)
        blk = s[i:j]
        n = blk.count(old)
        assert n == expected, f"{fname} block: expected {expected}, got {n}"
        s = s[:i] + blk.replace(old, new) + s[j:]
        print("OK", fname, "block replace", expected, "x", old)
    p.write_text(s, encoding="utf-8")

D2_BOUNDARY = "> **边界**：只拆片段＋标档。不生成任何画面／音频、不改任何上游、不改 B7 一级镜号、不写提示词（归 D3）、不裁供应商与积分（归 D4）、**EP01 D1 首帧仍挂起**、零付费。"

patch("D2_两级分镜转换表_v1.md", [
    ("# D2 两级分镜转换表 · EP01 佛殿惊艳 v1", "# D2 两级分镜转换表 · EP01 佛殿惊艳 v1（历史留档，已被 v2 取代）"),
    (D2_BOUNDARY, D2_BOUNDARY +
     "\n> **清障登记（2026-12-29，用户「先做清障」）**：本 v1 只作历史留档；S01 背景段现行唯一权威＝`D2_两级分镜转换表_v2.md`，片段映射与 C-1～C-6／C10 裁定见 `D2_冲突裁定与映射统一_清障_v1.md`。"),
])

patch("D2_两级分镜转换表_v2.md", [
    (D2_BOUNDARY, D2_BOUNDARY +
     "\n> **清障登记（2026-12-29，用户「先做清障」）**：本 v2 为 EP01 D2 现行唯一权威；C-1～C-6／C10 裁定、白模授权核对与 v1↔v2 片段映射见 `D2_冲突裁定与映射统一_清障_v1.md`。"),
    ("| S01-C05-P1 | 4.0 | F1 | 眼睑更低、唇线收（手仍不离茶盏，其余不动） | A0 |",
     "| S01-C05-P1 | 4.0 | F1 | 眼睑更低、唇线微收【C-1 明批第二变化，同一垂眼沉气情绪态；手仍不离茶盏，其余不动】 | A0 |"),
    ("| S04-C18-P2 | 4.5 | F1 | **临去回顾**：莺莺头部转回、目光落到张生一侧（其余不动） | A0 | 入 转身相位末｜出 目光收回、转头向廊角切 P3（**视线相位**） |",
     "| S04-C18-P2 | 4.5 | F1 | **临去回顾**：莺莺头部转回、目光落到张生一侧（其余不动）【C-3／C-5：P2 止于落点，收回交 P3；机位侧画外＝张生位，不直视镜头】 | A0 | 入 转身相位末｜出 目光收回、转头向廊角切 P3（**视线相位**） |"),
    ("| S05-C10-P1 | 5.0 | F1 | 书卷中段起一道折痕（其余不动） | A0 |",
     "| S05-C10-P1 | 5.0 | F1 | 书卷中段起一道折痕（其余不动；法聪侧身抬手已在 P-A 首帧完成，P-C 不复述）【C10】 | A0 |"),
    ("| S04-C11-P1 | 3.0 | F2 | A1 → 自动 F2 | A1 | 入 承 C10｜出 「业冤」收音切 C12（OS 先入 0.3″） |",
     "| S04-C11-P1 | 3.0 | F2 | A1 → 自动 F2 | A1 | 入 承 C10（同朝画外右，180° 轴线已核；3.0″ 通道适配见清障裁定 C-6）｜出 「业冤」收音切 C12（OS 先入 0.3″） |"),
])

patch("D3_提示词包_v1.md", [
    ("- **参考位**：`1` `WM-S04-07_红娘中近景.png`（`dcb8cb31efa7`，T6 前廊·红娘在前·莺莺后景 36mm）｜`2` 普救寺母版（`b9c57391…`）｜`3` 头像_崔莺莺（`7674e8dd…`）｜`4` 头像_红娘（`4dc919b4…`）",
     "- **参考位**：`1` `WM-S04-07_红娘中近景.png`（`dcb8cb31efa7`，T6 前廊·红娘在前·莺莺后景 36mm）｜`2` 普救寺母版（`b9c57391…`）｜`3` 头像_崔莺莺（`7674e8dd…`）（≤3 图硬限，红娘以文字映射承接）"),
    ("her maidservant of seventeen (face: image 4):",
     "her maidservant of seventeen (text-only mapping, no fourth image):"),
    ("Static medium shot, locked camera, no move, no cut. 5.0 s. The young monk turns sideways and lifts an open hand toward the mountain gate in invitation; the scholar does not move; the rolled scroll creases in his grip. Silent. No text, no subtitles.",
     "Static medium shot, locked camera, no move, no cut. 5.0 s. The young monk holds his half-turned posture and open hand toward the mountain gate without moving; the scholar does not move either; only the rolled scroll creases in his grip. Silent. No text, no subtitles."),
])

patch("D3_提示词包_第三批_v1.md", [], block_repl=(
    "**S04-C11-P1｜张生｜近景｜3.0″｜A1（自动 F2）**",
    "**S04-C13-P1｜莺莺｜中近景｜4.5″｜A1（自动 F2）**",
    "off-frame left", "off-frame right", 3))
print("ALL_D2_CLEARANCE_WRITEBACKS_DONE")
