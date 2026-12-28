# -*- coding: utf-8 -*-
"""Print the OpenArt MCP tool schemas for generate/wait (no secrets, no generation)."""
import json
import sys
sys.path.insert(0, r"D:\漫剧\03_西厢记\21集_工作流\_ledger\_tools")
from d1_openart_mcp import OpenArtMCP

c = OpenArtMCP()
r = c._post({"jsonrpc": "2.0", "id": 999, "method": "tools/list"})
d = c._parse(r)
tools = d.get("result", {}).get("tools", [])
print("TOOLS", len(tools), [t.get("name") for t in tools])
for t in tools:
    nm = t.get("name")
    if nm in ("openart_generate_image",):
        s = json.dumps(t.get("inputSchema", {}), ensure_ascii=False)
        print("==", nm, len(s))
        print(s[:6000])
