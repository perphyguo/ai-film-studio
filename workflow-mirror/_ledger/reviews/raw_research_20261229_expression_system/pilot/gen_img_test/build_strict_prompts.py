# -*- coding: utf-8 -*-
"""构建严格单变量 4 图复测提示词：只替换一句表情句，其余逐字相同。"""
from pathlib import Path
import hashlib, json, sys

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
sys.path.insert(0, str(PILOT))
import DATA_五镜甲乙对照数据_v2 as D

by_id = {s["id"]: s for s in D.SHOTS}
out = {"rule": "同 2688x1536、同 3 图同序、同风格头尾、同通道；每组仅表情句一字之差；ImageGen 无 seed 参数", "jobs": {}}
for shot, tag in (("S01-C05-P1", "C05"), ("S04-C18-P2", "C18")):
    xfes_prompt = (HERE / f"PROMPT_XFES_{tag}.txt").read_text(encoding="utf-8")
    s = by_id[shot]
    old_clause, xfes_clause = s["OLD"]["first"], s["XFES"]["first"]
    assert xfes_prompt.count(xfes_clause) == 1, (tag, xfes_prompt.count(xfes_clause))
    old_prompt = xfes_prompt.replace(xfes_clause, old_clause, 1)
    for kind, txt in (("XFES", xfes_prompt), ("OLD", old_prompt)):
        f = HERE / f"STRICT_{tag}_{kind}.txt"
        f.write_text(txt, encoding="utf-8", newline="\n")
        out["jobs"][f"STRICT_{tag}_{kind}"] = {
            "shot": shot, "variant": kind, "chars": len(txt),
            "sha256": hashlib.sha256(txt.encode("utf-8")).hexdigest(),
            "expr_clause": xfes_clause if kind == "XFES" else old_clause,
            "prompt_file": str(f),
        }
    assert old_prompt != xfes_prompt
    print(tag, "delta chars:", len(xfes_prompt) - len(old_prompt))
(HERE / "STRICT_MANIFEST.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("STRICT_MANIFEST written")
