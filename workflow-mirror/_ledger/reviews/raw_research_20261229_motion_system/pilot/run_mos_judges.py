# -*- coding: utf-8 -*-
"""X-MOS v1 P1 paper pilot independent blind judges: Codex / Gemini.
Usage: python run_mos_judges.py codex|gemini|both
"""
import os, subprocess, sys, time
from pathlib import Path

P = Path(__file__).resolve().parent
LOGS = P / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = (
    "# 独立盲审员任务\n"
    "你只拿到下方这一份匿名盲审包。严格约束：\n"
    "1) 不读取任何其他项目文件、不联网、不查历史报告、不推测哪一个是基线或新方案；\n"
    "2) 只依据盲审包内的四镜剧情事实、共享 P-A/P-B 与甲乙 P-C 英文动作句，按包内四步判读；\n"
    "3) 逐镜给出甲/乙的路线 A 反推、路线 B 100 分分项、硬禁现 X1–X6（0/1＋原句举证）、附加核查，以及你不带来源偏见的「更可审核」判定；\n"
    "4) 最后给出 4 行汇总表；不要写建议改写全文，只写审核结论。\n\n"
    "===== 匿名盲审包开始 =====\n"
)
TAIL = "\n===== 匿名盲审包结束 =====\n"


def run(agent, tag=""):
    packet = (P / f"BLIND_PACKET_MOS{tag}_甲乙.md").read_text(encoding="utf-8")
    prompt = ROLE + packet + TAIL
    ts = time.strftime("%Y%m%d_%H%M%S")
    t0 = time.time()
    if agent == "codex":
        env = os.environ.copy()
        for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
            env.pop(k, None)
        cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "high",
               "-s", "read-only", "--skip-git-repo-check", "-"]
        out = subprocess.run(cmd, input=prompt, cwd=str(W), capture_output=True,
                             encoding="utf-8", errors="replace", timeout=3600, env=env)
    else:
        cmd = [AGY, "--mode=plan", "--effort=high", "--dangerously-skip-permissions",
               "--output-format=text", "--print=" + prompt]
        out = subprocess.run(cmd, cwd=str(W), capture_output=True,
                             encoding="utf-8", errors="replace", timeout=3600)
    secs = round(time.time() - t0, 1)
    stdout = out.stdout or ""
    (P / f"judge_mos{tag}_{agent}.md").write_text(stdout, encoding="utf-8")
    (LOGS / f"judge_mos{tag}_{agent}_{ts}.meta.txt").write_text(
        f"agent={agent} ts={ts} rc={out.returncode} secs={secs} chars={len(stdout)} "
        f"prompt_chars={len(prompt)}\n--- STDERR tail ---\n{(out.stderr or '')[-2000:]}\n",
        encoding="utf-8",
    )
    print(agent, "EXIT", out.returncode, "SECS", secs, "CHARS", len(stdout), flush=True)
    print("HEAD", stdout[:200].replace("\n", " | "), flush=True)


if __name__ == "__main__":
    tag = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].startswith("_") else ""
    who = sys.argv[2] if len(sys.argv) > 2 else (sys.argv[1] if not tag else "both")
    for a in (["codex", "gemini"] if who == "both" else [who]):
        run(a, tag)
