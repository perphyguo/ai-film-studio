# -*- coding: utf-8 -*-
"""路线 A · P2 总控回写：C3 五份锚点追加新总纲实测值 + ep01_previs_data.py 切到 P1 87 段新机位。

只回写，不删历史；回写前全量备份到 _ledger/reviews/codex_routeA_p1_20261230/backups_pre_routeA/。
零额度、不调用任何生成 API。
"""
import hashlib
import json
import pathlib
import shutil
import sys

W = pathlib.Path(__file__).resolve().parents[2]
O = W / "_ledger/reviews/codex_routeA_p1_20261230/out"
B = W / "_ledger/reviews/codex_routeA_p1_20261230/backups_pre_routeA"
C3 = W / "00_全剧/drafts/C3_场景与道具"
DATA = W / "_ledger/_tools/c3_wm/ep01_previs_data.py"

ANCHOR_DOCS = {
    "C3_佛殿_v3": C3 / "C3_场景锚点_佛殿_v3.md",
    "C3_西厢连通院_v1": C3 / "C3_场景锚点_西厢连通院_v1.md",
    "C3_崔寓_v2": C3 / "C3_场景锚点_崔寓_v2.md",
    "C3_法堂_v1": C3 / "C3_场景锚点_法堂_v1.md",
    "T0 全寺": C3 / "C3_全寺空间与调度需求总表_v2.md",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    B.mkdir(parents=True, exist_ok=True)
    anchor = json.loads((O / "锚点回写表.json").read_text(encoding="utf-8"))
    cams = json.loads((O / "EP01_87段机位重对表.json").read_text(encoding="utf-8"))
    manifest = json.loads((O / "manifest.json").read_text(encoding="utf-8"))

    # ---- 1 备份 ----
    targets = list(ANCHOR_DOCS.values()) + [DATA]
    for p in targets:
        dst = B / p.name
        if not dst.exists():
            shutil.copy2(p, dst)
    print("BACKUP", len(targets), "files ->", B)

    # ---- 2 锚点追加 ----
    tag = "## 路线 A 新总纲回写（2026-12-30，P1 实测；原正文标为历史版）"
    for g in anchor["groups"]:
        doc = ANCHOR_DOCS[g["id"]]
        text = doc.read_text(encoding="utf-8")
        if tag in text:
            print("ANCHOR SKIP (already written)", doc.name)
            continue
        lines = [
            "", "---", "", tag, "",
            "> 用户 2026-12-30 13:24 裁定路线 A（认 Codex 12-28 普救寺精细设计为全剧唯一总纲）。",
            "> 数据来源：`_ledger/reviews/codex_routeA_p1_20261230/out/锚点回写表.json`（`approved_by: null`），",
            "> 几何证据：同目录 `几何复测.json`；验证图见 `INT_联系表.jpg`／`EXT_联系表.jpg`。",
            "> 上文旧口径保留作历史对照，不再作为后续白模与写实首帧的坐标依据。", "",
            "| 条目 | 单元 | 项目 | 旧值（历史版） | 新口径与实测值 | 调度或变更依据 |",
            "|---|---|---|---|---|---|",
        ]
        for r in g["rows"]:
            clean = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
            lines.append("| %s | %s | %s | %s | %s | %s |" % (
                r.get("key", ""), clean(r.get("unit", "")), clean(r.get("item", "")),
                clean(r.get("old", "")), clean(r.get("new", "")), clean(r.get("decision", "")),
            ))
        lines += ["", "回写状态：总控已复核 P1 实测与 SHA-256 清单，本组 %d 项生效；签批权在用户。" % len(g["rows"]), ""]
        doc.write_text(text.rstrip("\n") + "\n" + "\n".join(lines), encoding="utf-8")
        print("ANCHOR WRITTEN", doc.name, len(g["rows"]), "rows")

    # ---- 3 ep01_previs_data.py 重写 ----
    old = (B / DATA.name).read_text(encoding="utf-8")
    # 保留旧常量块（行 38-87 区间：从 "# ---------- S01 T4" 到 "S05_LIGHT = ..."）作历史留痕
    s0 = old.index("# ---------- S01 T4 已验机位锚点 ----------")
    s1 = old.index("SEGMENTS = []")
    legacy = old[s0:s1].rstrip("\n")

    def pyval(v, digits=6):
        """把 JSON 值转成 Python 字面量字符串（坐标保持 tuple，不转字符串）。"""
        if v is None:
            return "None"
        if isinstance(v, (list, tuple)):
            return "(" + ", ".join(pyval(x, digits) for x in v) + ("," if len(v) == 1 else "") + ")"
        if isinstance(v, float):
            return ("%.*f" % (digits, v)).rstrip("0").rstrip(".") if abs(v) < 1e6 else repr(v)
        if isinstance(v, str):
            return repr(v)
        return repr(v)

    def lit(v, digits=6):
        return pyval(v, digits)

    out = []
    out.append("# -*- coding: utf-8 -*-")
    out.append('"""EP01 全 87 片段白模动态预演统一数据清单（路线 A 新总纲·2026-12-30 P2 回写）')
    out.append("")
    out.append("依据：")
    out.append("  - 用户 2026-12-30 13:24 裁定路线 A：Codex 12-28 普救寺精细资产为全剧唯一空间／美术总纲")
    out.append("  - Codex P1 返修与 EP01 87 段机位重对表：`_ledger/reviews/codex_routeA_p1_20261230/out/`")
    out.append("    （EP01_87段机位重对表.json，source_sha256=%s）" % cams.get("source_sha256", ""))
    out.append("  - 总控验收：`_ledger/reviews/REVIEW_路线A_P1总控验收与P2回写_零额度_v1.md`")
    out.append("")
    out.append("坐标：")
    out.append("  S01 / INT-04 用独立室心坐标（地面 Z0），对外标识点正厅中心 (-56,67.7,0.60)，不可整屋套合；")
    out.append("  S04 / S05 用 master_P3 世界坐标（东+X、北+Y、上+Z）；S02 / S03 按 P1 重对表独立布景系。")
    out.append("  actors 的 yaw0/yaw1 已是 QuatActor 度数（0 朝南、90 朝东、180 朝北、270 朝西），不再经 qyaw() 换算。")
    out.append("")
    out.append("历史版：P1 之前旧锚点／机位常量与旧 SEGMENTS 备份在")
    out.append("  `_ledger/reviews/codex_routeA_p1_20261230/backups_pre_routeA/ep01_previs_data.py`。")
    out.append('"""')
    out.append("import math")
    out.append("")
    out.append("FPS = %d" % cams.get("fps", 8))
    out.append("W, H = 640, 360")
    out.append("ROUTE_A_P1_SOURCE_SHA256 = %r" % cams.get("source_sha256", ""))
    out.append("ROUTE_A_P1_MANIFEST_SHA256 = %r" % hashlib.sha256(
        (O / "manifest.json").read_bytes()).hexdigest())
    out.append("")
    out.append("def qyaw(wm_yaw):")
    out.append('    """历史版 wm_lib yaw → QuatActor yaw；路线 A 新数据已直接给 QuatActor 度数。"""')
    out.append("    return (wm_yaw + 180.0) % 360.0")
    out.append("")
    out.append("")
    out.append("def A(char, p0, yaw0, action, p1=None, yaw1=None, z=None, phase=None, alt_action=None, note=\"\"):")
    out.append('    """历史版辅助函数（供对照，路线 A 新 SEGMENTS 直接由 P1 表生成）。"""')
    out.append("    return dict(char=char, p0=tuple(p0), p1=tuple(p1 or p0), yaw0=qyaw(yaw0),")
    out.append("                yaw1=qyaw(yaw1 if yaw1 is not None else yaw0), action=action,")
    out.append("                z=z, phase=phase, alt_action=alt_action, note=note)")
    out.append("")
    out.append("")
    out.append("def S(id_, dur, scale, cam, tgt, lens, actors=(), move=\"fixed\", cam_end=None,")
    out.append("      tgt_end=None, note=\"\", light=\"\"):")
    out.append("    return dict(id=id_, scene=id_[:3], dur=dur, scale=scale,")
    out.append("                cam=tuple(cam), tgt=tuple(tgt), lens=lens,")
    out.append("                move=move, cam_end=cam_end, tgt_end=tgt_end,")
    out.append("                actors=list(actors), note=note, light=light)")
    out.append("")
    out.append("# ---------- 历史版机位常量（路线 A 前，仅留痕，后续禁止使用） ----------")
    out.append(legacy)
    out.append("")
    out.append("")
    out.append("SEGMENTS = [")
    for s in cams["segments"]:
        actors = []
        for a in s.get("actors", []):
            actors.append(dict(
                char=a.get("char"), p0=tuple(a.get("p0") or ()), p1=tuple(a.get("p1") or ()),
                yaw0=a.get("yaw0"), yaw1=a.get("yaw1"), action=a.get("action"),
                z=a.get("z"), phase=a.get("phase"), alt_action=a.get("alt_action"),
                note=a.get("note", ""),
            ))
        d = dict(
            id=s["id"], scene=s["scene"], dur=s["dur"], scale=s.get("scale", ""),
            cam=lit(s["cam"]), tgt=lit(s["tgt"]), lens=s.get("lens"),
            move=s.get("move", "fixed"), cam_end=lit(s.get("cam_end")),
            tgt_end=lit(s.get("tgt_end")), actors=actors,
            note=s.get("note", ""), light=s.get("light", ""),
            space=s.get("space", ""), reason=s.get("reason", ""),
            risk=s.get("risk", ""),
        )
        out.append("    S(%r, %r, %r, %s, %s, %r," % (
            d["id"], d["dur"], d["scale"], d["cam"], d["tgt"], d["lens"]))
        out.append("      actors=%r," % (actors,))
        out.append("      move=%r, cam_end=%s, tgt_end=%s, note=%r, light=%r)," % (
            d["move"], d["cam_end"], d["tgt_end"], d["note"], d["light"]))
    out.append("]")
    out.append("")
    out.append("assert len(SEGMENTS) == 87, \"EP01 应为 87 片段，实得 %d\" % len(SEGMENTS)")
    out.append("assert abs(sum(s['dur'] for s in SEGMENTS) - 552.0) < 1e-6, \"总时长应为 552.0 s\"")
    out.append("")
    out.append("if __name__ == '__main__':")
    out.append("    from collections import Counter")
    out.append("    print('SEGMENTS', len(SEGMENTS), 'DURATION', sum(s['dur'] for s in SEGMENTS))")
    out.append("    print('BY_SCENE', dict(Counter(s['scene'] for s in SEGMENTS)))")
    out.append("    print('MOVES', dict(Counter(s['move'] for s in SEGMENTS)))")
    out.append("")

    DATA.write_text("\n".join(out), encoding="utf-8")
    print("DATA WRITTEN", DATA, "sha", sha(DATA)[:12])
    print("MANIFEST", manifest.get("status"), "credits", manifest.get("credits"),
          "approved_by", manifest.get("approved_by"))


if __name__ == "__main__":
    main()
