# -*- coding: utf-8 -*-
"""TEST-01《西厢夜琴》film-still runner (new compact Codex session, local Blender).

Usage:
  python run_test01.py start <brief.md>       # new codex session, prompt = ROLE + brief
  python run_test01.py resume "<note>"        # resume the TEST-01 session with a short note
  python run_test01.py contact <out.jpg> <cols> <w> <h> <img...>   # stitch via Blender numpy
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_film_still_test01"
LOGS = BASE / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
BLENDER = r"D:\Blender Foundation\Blender 5.2\blender.exe"
CONTACT = W / "_ledger" / "_tools" / "contact_sheet_blender.py"

ROLE = (
    "# 角色\n"
    "你是 Codex（gpt-6.3-astra），程序化 Blender 材质、布光与电影级静帧专家。\n"
    "只可在 `_ledger/reviews/raw_research_20261228_film_still_test01/codex/` 内新建/修改文件；其他路径一律只读。\n"
    "严禁读 `00_全剧/drafts/`、`00_全剧/source/`；不联网；不调生图/视频 API；只用本地 Blender＋Python。\n\n"
)


def env_clean():
    env = os.environ.copy()
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env.pop(k, None)
    return env


def run_codex(cmd, prompt, tag):
    ts = time.strftime("%Y%m%d_%H%M%S")
    raw = LOGS / f"codex_stdout_{tag}_{ts}.txt"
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
    raw.write_text(text, encoding="utf-8")
    m = re.search(r"session id:\s*([0-9a-f-]{36})", text, re.I)
    if m:
        (LOGS / "session_id.txt").write_text(m.group(1), encoding="utf-8")
    secs = round(time.time() - t0, 1)
    (LOGS / f"run_{tag}_{ts}.json").write_text(
        json.dumps({"tag": tag, "ts": ts, "rc": rc, "seconds": secs, "chars": len(text),
                    "session_id": m.group(1) if m else ""}, ensure_ascii=False), encoding="utf-8")
    print("EXIT", rc, "SECONDS", secs, "CHARS", len(text), "SESSION", m.group(1) if m else "")
    print("TAIL>>>")
    print(text[-1800:])


def main():
    mode = sys.argv[1]
    if mode == "start":
        brief = Path(sys.argv[2]).read_text(encoding="utf-8")
        cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "high",
               "-s", "workspace-write", "--skip-git-repo-check", "-"]
        run_codex(cmd, ROLE + brief, "r1")
    elif mode == "resume":
        note = sys.argv[2]
        sid = (LOGS / "session_id.txt").read_text(encoding="utf-8").strip()
        cmd = [CODEX, "exec", "resume", sid, "-m", "gpt-6.3-astra", "--effort", "high",
               "--skip-git-repo-check", "-"]
        run_codex(cmd, note, "res")
    elif mode == "contact":
        out, cols, cw, ch = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
        files = sys.argv[6:]
        cmd = [BLENDER, "-b", "-P", str(CONTACT), "--", out, cols, cw, ch] + files
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(W))
        rc = r.returncode
        tail = "\n".join([l for l in (r.stdout or "").splitlines() if "SHEET" in l or "Error" in l or "Traceback" in l][-8:])
        print("CONTACT rc=", rc, tail)
        if rc != 0:
            print((r.stderr or "")[-800:])
    else:
        raise SystemExit("unknown mode")


if __name__ == "__main__":
    main()
