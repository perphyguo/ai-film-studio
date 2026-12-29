# -*- coding: utf-8 -*-
"""Two independent anonymous visual blind judges for the generated X-MOS A/B contact sheets."""
import os, subprocess, sys, time
from pathlib import Path

P = Path(__file__).resolve().parent
LOGS = P / "logs"
LOGS.mkdir(exist_ok=True)
W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = (
    "# 独立视觉盲审员\n"
    "只接收下方匿名盲审包。严格约束：不读取任何其他项目文件、不联网、不查历史报告、不猜测哪版是新方案；"
    "必须用图像查看工具逐一打开包内两张抽样联系表并逐帧比对；只写审核结论与举证，不写改写建议。\n\n"
    "===== 匿名盲审包开始 =====\n"
)
TAIL = "\n===== 匿名盲审包结束 =====\n"


def run(agent):
    prompt = ROLE + (P / "BLIND_PACKET_MOS_GEN.md").read_text(encoding="utf-8") + TAIL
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
    stdout, stderr = out.stdout or "", out.stderr or ""
    (P / f"judge_gen_{agent}.md").write_text(stdout, encoding="utf-8")
    (LOGS / f"judge_gen_{agent}_{ts}.meta.txt").write_text(
        f"agent={agent} ts={ts} rc={out.returncode} secs={secs} chars={len(stdout)} "
        f"prompt_chars={len(prompt)}\n--- STDERR tail ---\n{stderr[-1500:]}\n",
        encoding="utf-8")
    print(agent, "EXIT", out.returncode, "SECS", secs, "CHARS", len(stdout), flush=True)


if __name__ == "__main__":
    who = sys.argv[1] if len(sys.argv) > 1 else "both"
    for a in (["codex", "gemini"] if who == "both" else [who]):
        run(a)
