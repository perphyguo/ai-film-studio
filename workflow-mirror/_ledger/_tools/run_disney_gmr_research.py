# -*- coding: utf-8 -*-
"""Research runner: Codex (gpt-6.3-astra) studies the Disney GMR Blender plugin (read-only research, writes only its report).

Usage:
  python run_disney_gmr_research.py start
  python run_disney_gmr_research.py resume "<note>"
  python run_disney_gmr_research.py resume_id <sid> "<note>"
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261229_disney_gmr"
LOGS = BASE / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"

ROLE = (
    "# 角色\n"
    "你是 Codex（gpt-6.3-astra），本次为技术调研员。只做网络检索、读文献、写报告；不写代码工程、不跑渲染、不调 API。\n"
    "只可在 `_ledger/reviews/raw_research_20261229_disney_gmr/` 内新建/修改文件；其他路径一律只读，且不要去读。\n\n"
)


def env_clean():
    env = os.environ.copy()
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env.pop(k, None)
    return env


def run_codex(cmd, prompt, tag):
    ts = time.strftime("%Y%m%d_%H%M%S")
    out = LOGS / f"codex_stdout_{tag}_{ts}.txt"
    stream = LOGS / f"codex_stream_{tag}_{ts}.log"
    err = LOGS / f"codex_stderr_{tag}_{ts}.txt"
    t0 = time.time()
    with open(stream, "w", encoding="utf-8") as fs, open(err, "w", encoding="utf-8") as fe:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=fe,
                             cwd=str(W), text=True, encoding="utf-8", errors="replace", bufsize=1, env=env_clean())
        p.stdin.write(prompt)
        p.stdin.close()
        collected = []
        for line in p.stdout:
            fs.write(line)
            fs.flush()
            collected.append(line)
        rc = p.wait()
    text = "".join(collected)
    out.write_text(text, encoding="utf-8")
    m = re.search(r"session id:\s*([0-9a-f-]{36})", text, re.I)
    if m:
        (LOGS / "session_id.txt").write_text(m.group(1), encoding="utf-8")
    secs = round(time.time() - t0, 1)
    (LOGS / f"run_{tag}_{ts}.json").write_text(
        json.dumps({"tag": tag, "ts": ts, "rc": rc, "seconds": secs, "chars": len(text),
                    "session_id": m.group(1) if m else ""}, ensure_ascii=False), encoding="utf-8")
    print("EXIT", rc, "SECONDS", secs, "CHARS", len(text), "SESSION", m.group(1) if m else "")
    print("TAIL>>>")
    print(text[-1500:])


def main():
    mode = sys.argv[1]
    if mode == "start":
        brief = (BASE / "CODEX_TASK.md").read_text(encoding="utf-8")
        cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "high",
               "-s", "workspace-write", "--skip-git-repo-check", "-"]
        run_codex(cmd, ROLE + brief, "start")
    elif mode == "resume":
        sid = (LOGS / "session_id.txt").read_text(encoding="utf-8").strip()
        cmd = [CODEX, "exec", "resume", sid, "-m", "gpt-6.3-astra", "--effort", "high", "--skip-git-repo-check", "-"]
        run_codex(cmd, sys.argv[2], "resume")
    elif mode == "resume_id":
        cmd = [CODEX, "exec", "resume", sys.argv[2], "-m", "gpt-6.3-astra", "--effort", "high", "--skip-git-repo-check", "-"]
        run_codex(cmd, sys.argv[3], "resume")
    else:
        raise SystemExit("unknown mode")


if __name__ == "__main__":
    main()
