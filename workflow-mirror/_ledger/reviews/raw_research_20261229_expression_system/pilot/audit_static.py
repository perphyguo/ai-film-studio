# -*- coding: utf-8 -*-
"""纸面试点静态核查：与盲审独立的确定性词表/预算扫描。"""
import json
import re
from pathlib import Path
import sys
D = __import__(sys.argv[1] if len(sys.argv)>1 else "DATA_五镜甲乙对照数据")

P = Path(__file__).resolve().parent

BAN = {
    "夸张副词": ["extremely", "intensely", "incredibly", "overwhelmingly", "wildly", "desperately",
               "dramatically", "slightly noticeably"],
    "情绪形容词": ["sad", "sorrowful", "sweet smile", "radiant smile", "charming", "fierce",
                 "furious", "shy", "terrified", "restrained emotion", "heartbreaking", "glaring"],
    "生理幻觉": ["pupils shrinking", "pale as a sheet", "veins bulging", "cold sweat",
               "sparkling eyes", "wickedly"],
    "跨界氛围": ["gloomy", "desaturated", "hollow eyes", "moody shadow", "despair"],
    "整脸命令": ["a huge smile", "a furious glare", "eyes wide with terror"],
}
AU_LEAK = re.compile(r"\bAU[- ]?\d+\b|\b(?:A|B|C|D|E)\s*档\b|\bEXP-\d+\b")
LENS_RISK = re.compile(r"\bto the lens\b|\binto the lens\b|\blens side\b", re.I)
A1_LIP = re.compile(r"lip[- ]sync|parting|parted|mouth open|about to speak|last words", re.I)


def scan(text):
    hits = []
    for cat, words in BAN.items():
        for w in words:
            if re.search(r"\b" + re.escape(w) + r"\b", text, re.I):
                hits.append(f"{cat}:{w}")
    if AU_LEAK.search(text):
        hits.append("AU/档位/EXP 编号泄漏:" + AU_LEAK.search(text).group())
    return hits


def main():
    rows = []
    for s in D.SHOTS:
        o, x = s["OLD"], s["XFES"]
        for name, v in (("OLD", o), ("XFES", x)):
            joined = " ".join(v.values())
            hits = scan(joined)
            lens = bool(LENS_RISK.search(joined))
            a1lip = bool(A1_LIP.search(v["video"])) if s["line"].startswith("A1") else None
            rows.append({"id": s["id"], "variant": name, "hits": hits,
                         "lens_risk": lens, "a1_lip_detail": a1lip})
            print(f"{s['id']:12s} {name:5s} banned/leak={hits or '—'} "
                  f"lens_risk={lens} a1_lip={a1lip}")
    (P / (f"audit_static_{sys.argv[1][-3:]}.json" if len(sys.argv)>1 else "audit_static.json")).write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
