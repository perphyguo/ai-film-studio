# -*- coding: utf-8 -*-
"""Launch / resume the gpt-6.3-astra Codex task that designs and builds the Pujuesi temple asset library.

Usage:
  python run_temple_assets_gpt63.py start            # first run
  python run_temple_assets_gpt63.py resume "..."     # resume last session with a continuation prompt
  python run_temple_assets_gpt63.py resume_id <id> "..."
Streams codex output line-by-line to out/logs/codex_stream_<ts>.log and raw to out/logs/codex_stdout_<ts>.txt
"""
import os
import re
import subprocess
import sys
import time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_temple_assets_gpt63"
BRIEF = BASE / "00_BRIEF"
OUT = BASE / "out"
LOGS = OUT / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"

ROLE = (
    "# 角色与执行约束\n"
    "你是 Codex（gpt-6.3-astra），程序化 Blender 建模、材质、布光与电影级渲染专家。\n"
    "你有 workspace-write 权限，但只可在 `_ledger/reviews/raw_research_20261228_temple_assets_gpt63/out/` 内新建/写入文件；"
    "严禁修改任何既有文件；严禁读取 `00_全剧/drafts/` 下的项目锚点/灰盒/母版/剧本；严禁调用任何生图/视频/联网 API（零外部积分）；"
    "只用本地 Blender＋Python。\n"
    "请按任务书完成设计、建模、室内、渲染、manifest 与报告，分阶段落盘并更新 PROGRESS.md。"
    "不要中途停下提问；遇到取舍自己决定并写进 REPORT。\n\n"
)

RESUME_NOTE = (
    "\n\n---\n# 续跑指令\n"
    "上一轮会话因超时/输出上限中断。请先 `ls` 查看 `out/` 现状与 `out/PROGRESS.md`，从断点继续"
    "（不要重做已经落盘且完好的文件），把剩余资产、渲染、manifest、REPORT 补齐；"
    "最后用 stdout 回报实际产出文件清单、硬数据、未做项与自查冲突点。\n"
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
    # 不走 WorkBuddy 注入的本地 HTTP 代理（长连接 WebSocket 会被掐）；直连可通（已用 curl 验证 200）
    env = os.environ.copy()
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env.pop(k, None)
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
    sid = parse_session_id(text)
    if sid:
        (LOGS / "session_id.txt").write_text(sid, encoding="utf-8")
    (LOGS / f"run_{tag}_{ts}.json").write_text(
        '{"tag":"%s","ts":"%s","returncode":%s,"seconds":%.1f,"chars":%d,"session_id":"%s"}\n'
        % (tag, ts, rc, time.time() - t0, len(text), sid or ""), encoding="utf-8")
    print("EXIT", rc, "SECONDS", round(time.time() - t0, 1), "CHARS", len(text), "SESSION", sid)
    print("TAIL", text[-1500:].replace("\n", "\n"))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "start"
    if mode == "start":
        prompt = ROLE + (BRIEF / "CODEX_TASK.md").read_text(encoding="utf-8")
        cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "high",
               "-s", "workspace-write", "--skip-git-repo-check", "-"]
        run(cmd, prompt, "start")
    elif mode == "resume":
        note = sys.argv[2] if len(sys.argv) > 2 else ""
        prompt = RESUME_NOTE + (("\n补充：" + note) if note else "")
        cmd = [CODEX, "exec", "resume", "--last", "-m", "gpt-6.3-astra", "--effort", "high",
               "--skip-git-repo-check", "-"]
        run(cmd, prompt, "resume")
    elif mode == "resume_id":
        sid = sys.argv[2]
        note = sys.argv[3] if len(sys.argv) > 3 else ""
        prompt = RESUME_NOTE + (("\n补充：" + note) if note else "")
        cmd = [CODEX, "exec", "resume", sid, "-m", "gpt-6.3-astra", "--effort", "high",
               "--skip-git-repo-check", "-"]
        run(cmd, prompt, "resume")
    else:
        raise SystemExit("unknown mode")


if __name__ == "__main__":
    main()
