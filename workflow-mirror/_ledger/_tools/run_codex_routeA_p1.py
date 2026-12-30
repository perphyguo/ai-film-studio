# -*- coding: utf-8 -*-
"""Dispatch route A P1 (hard-defect rework + anchor remap tables) to Codex (gpt-6.3-astra).

Usage: python run_codex_routeA_p1.py [start|resume "<note>"]
"""
import os
import re
import subprocess
import sys
import time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "codex_routeA_p1_20261230"
BRIEF = BASE / "CODEX_TASK_路线A_P1_硬伤返修与锚点回写.md"
LOGS = BASE / "out" / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"

RESUME_NOTE = (
    "\n\n---\n# 续跑指令\n"
    "上一轮会话因超时/输出上限中断。请先查看 out/ 与 scripts/ 现状，从断点继续"
    "（不要重做已经落盘且完好的文件），补齐剩余返修、两张表、验证图与回报；"
    "最后用 stdout 回报实际产出清单、硬数据、未做项与自查冲突点。\n"
)


def parse_session_id(text: str):
    m = re.search(r"session id:\s*([0-9a-f-]{36})", text, re.I)
    return m.group(1) if m else None


def run(cmd, prompt, tag):
    ts = time.strftime("%Y%m%d_%H%M%S")
    raw = LOGS / f"codex_stdout_{tag}_{ts}.txt"
    stream = LOGS / f"codex_stream_{tag}_{ts}.log"
    err = LOGS / f"codex_stderr_{tag}_{ts}.txt"
    t0 = time.time()
    env = os.environ.copy()
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env.pop(k, None)
    with open(stream, "w", encoding="utf-8") as fs, open(err, "w", encoding="utf-8") as fe:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=fe,
                             cwd=str(W), text=True, encoding="utf-8", errors="replace",
                             bufsize=1, env=env)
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
    sid = parse_session_id(text)
    if sid:
        (LOGS / "session_id.txt").write_text(sid, encoding="utf-8")
    (LOGS / f"run_{tag}_{ts}.json").write_text(
        '{"tag":"%s","ts":"%s","returncode":%s,"seconds":%.1f,"chars":%d,"session_id":"%s"}\n'
        % (tag, ts, rc, time.time() - t0, len(text), sid or ""), encoding="utf-8")
    print("EXIT", rc, "SECONDS", round(time.time() - t0, 1), "CHARS", len(text), "SESSION", sid)
    print("TAIL", text[-2000:])


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "start"
    if mode == "start":
        prompt = BRIEF.read_text(encoding="utf-8")
        cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "high",
               "-s", "danger-full-access", "--config", 'approval_policy="never"',
               "--skip-git-repo-check", "-"]
        run(cmd, prompt, "start")
    elif mode == "resume":
        sid = (LOGS / "session_id.txt").read_text(encoding="utf-8").strip()
        note = sys.argv[2] if len(sys.argv) > 2 else ""
        prompt = RESUME_NOTE + (("\n补充：" + note) if note else "")
        cmd = [CODEX, "exec", "resume", sid, "-m", "gpt-6.3-astra", "--effort", "high",
               "-s", "danger-full-access", "--config", 'approval_policy="never"',
               "--skip-git-repo-check", "-"]
        run(cmd, prompt, "resume")
    else:
        raise SystemExit("unknown mode")


if __name__ == "__main__":
    main()
