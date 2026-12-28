# -*- coding: utf-8 -*-
"""Check the OpenArt model form for gpt-image-2-6-sunburst ref limits, and account credits."""
import json
import sys
sys.path.insert(0, r"D:\漫剧\03_西厢记\21集_工作流\_ledger\_tools")
from d1_openart_mcp import OpenArtMCP

c = OpenArtMCP()
for name, args in [
    ("openart_model_form_get", {"model": "gpt-image-2-6-sunburst", "mode": "image2image"}),
    ("openart_model_cost", {"model": "gpt-image-2-6-sunburst", "mode": "image2image"}),
    ("openart_account_get", {}),
]:
    try:
        r = c.call(name, args)
        txt = json.dumps(r["payload"], ensure_ascii=False) if r["payload"] is not None else "\n".join(r["texts"])
        print("==", name, "len", len(txt))
        print(txt[:3500])
    except Exception as e:
        print("==", name, "ERR", str(e)[:300])
