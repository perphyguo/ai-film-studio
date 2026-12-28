# -*- coding: utf-8 -*-
"""Resume the gpt-6.3-astra Codex session for a DISCUSSION-ONLY round:
"from the existing temple asset set, can local Blender/Cycles deliver one film-quality still?"
Writes raw stdout to codex_reply.md, streams to logs/.
Usage: python discuss_temple_film_still.py [session_id]
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_film_still_gpt63"
LOGS = BASE / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
SID = sys.argv[1] if len(sys.argv) > 1 else "01a2bc85-8901-7050-8dd6-0e566abbb63f"

prompt = (BASE / "DISCUSS_PROMPT.md").read_text(encoding="utf-8")
ts = time.strftime("%Y%m%d_%H%M%S")
raw = BASE / "codex_reply.md"
stream = LOGS / f"discuss_stream_{ts}.log"
err = LOGS / f"discuss_stderr_{ts}.txt"
t0 = time.time()
env = os.environ.copy()
for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
    env.pop(k, None)
cmd = [CODEX, "exec", "resume", SID, "-m", "gpt-6.3-astra", "--effort", "high", "--skip-git-repo-check", "-"]
with open(stream, "w", encoding="utf-8") as fs, open(err, "w", encoding="utf-8") as fe:
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=fe,
                         cwd=str(W), text=True, encoding="utf-8", errors="replace", bufsize=1, env=env)
    p.stdin.write(prompt)
    p.stdin.close()
    collected = []
    for line in p.stdout:
        fs.write(line)
        fs.flush()
        collected.append(line)
    rc = p.wait()
text = "".join(collected)
raw.write_text(text, encoding="utf-8")
secs = round(time.time() - t0, 1)
meta = {'ts': ts, 'returncode': rc, 'seconds': secs, 'chars': len(text)}
(LOGS / f"discuss_run_{ts}.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
print("EXIT", rc, "SECONDS", secs, "CHARS", len(text))
print("TAIL", text[-800:])
