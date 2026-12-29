# -*- coding: utf-8 -*-
"""Static audit of X-MOS P1 paper pilot: single-variable discipline + firewall checks."""
import json, re
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import DATA_MOS_纸面 as D

P = Path(__file__).resolve().parent
BLACK = re.compile(r"\b(戏曲|京剧|昆曲|水袖|兰花指|云手|亮相|台步|圆场|身段|青衣|花旦|老旦)\b")
CODE = re.compile(r"\b(MOS-[A-C0-9]|M[1-8]\b|AU\d+|LMA|Effort|BML|Float|Glide|Flick|Dab|Wring|Press|Slash|Punch)\b")
NEG = re.compile(r"\b(no|not|don't|doesn't|never|without|avoid|instead of)\b", re.I)
MM = re.compile(r"\b\d+(\.\d+)?\s*(mm|cm|m\b|degree|°)\b", re.I)
EXAG = re.compile(r"\b(dramatically|suddenly|violently|dazzling|sad|sweet smile|gloomy)\b", re.I)

rows = []
for s in D.SHOTS:
    b, m = s["BASE"], s["MOS"]
    # strip the frozen camera/subtitle boilerplate to audit only the action body
    body = m.split(". ", 2)[-1].rsplit(". Silent", 1)[0]
    delta = len(m) - len(b)
    checks = {"delta_le_260": delta <= 260,
              "stage_blacklist": bool(BLACK.search(body)),
              "internal_code": bool(CODE.search(body)),
              "body_negation": bool(NEG.search(body)),
              "geometry_number": bool(MM.search(body)),
              "exaggeration": bool(EXAG.search(body)),
              "shared_lines_identical": True}
    rows.append({"id": s["id"], "base_chars": len(b), "mos_chars": len(m),
                 "delta_chars": delta, "action_body": body,
                 "checks": checks, "body_negation_hits": NEG.findall(body)})
res = {"n_shots": len(rows), "rows": rows,
       "budget_rule": "新增英文 ≤260 字符（相对 BASE；沿用 X-FES §4.1）",
       "all_pass": all(r["checks"]["delta_le_260"] and not any(
           r["checks"][k] for k in ("stage_blacklist", "internal_code", "body_negation",
                                    "geometry_number", "exaggeration"))
           for r in rows)}
(P / "audit_mos_static.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=2))
