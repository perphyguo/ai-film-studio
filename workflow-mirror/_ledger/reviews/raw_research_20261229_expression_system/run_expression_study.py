# -*- coding: utf-8 -*-
"""表情提示词系统三路合研 runner：Codex / Gemini 各自独立只读设计，报告落本目录。

Usage:
  python run_expression_study.py codex|gemini|both
"""
import os
import subprocess
import sys
import time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261229_expression_system"
LOGS = BASE / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex（gpt-6.3-astra），本次为表情提示词系统的架构与规范设计员。请先读本目录 TASK_shared.md，"
        "并按需只读查阅项目内列出的现有文件（CARD_FACS v1、REVIEW_AU_FACS、B2、D3、SOP_MiniMax_H3、A2 等），"
        "可联网核查外部证据。重点把 B 描述语法与 A–E 档逐档措辞、C ≥30 条完整表情库的 7 列写满、"
        "D 的英文 D3/H3 句式骨架写得可直接抄用，并严格标注每条外部结论是「已核实/经验/无公开证据」。"
        "只读设计：不写工程代码、不跑渲染、不调 API、不生图、不改项目文件（只输出你自己的完整中文报告作为最终回复）。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity），本次为表情提示词系统的落地与戏味设计员。请先读本目录 TASK_shared.md，"
        "并按需只读查阅项目内列出的现有文件（CARD_FACS v1、REVIEW_AU_FACS、B2、D3、SOP_MiniMax_H3、A2 等），"
        "可联网检索。重点把 C 完整表情库的中文母稿写得贴合《西厢记》古装写实与戏曲克制尺度、"
        "把知乎 60 条逐组给出「采用/改写/禁用」取舍与理由、把 F 盲判评分表与 EP01 零成本纸面试点写可执行，"
        "并给足 H 反对意见。只读设计：不写工程代码、不跑渲染、不调 API、不生图、不改项目文件。"
        "把完整中文报告作为 stdout 返回（Markdown）。\n\n"
    ),
}


def run(agent):
    prompt = ROLE[agent] + (BASE / "TASK_shared.md").read_text(encoding="utf-8")
    ts = time.strftime("%Y%m%d_%H%M%S")
    t0 = time.time()
    if agent == "codex":
        env = os.environ.copy()
        for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
            env.pop(k, None)
        cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "high",
               "--web-search", "live", "-s", "read-only", "--skip-git-repo-check", "-"]
        out = subprocess.run(cmd, input=prompt, cwd=str(W), capture_output=True,
                             encoding="utf-8", errors="replace", timeout=7200, env=env)
    else:
        cmd = [AGY, "--mode=plan", "--effort=high", "--dangerously-skip-permissions",
               "--output-format=text", "--print=" + prompt]
        out = subprocess.run(cmd, cwd=str(W), capture_output=True,
                             encoding="utf-8", errors="replace", timeout=7200)
    secs = round(time.time() - t0, 1)
    stdout = out.stdout or ""
    stderr = out.stderr or ""
    report = BASE / f"{agent}_report.md"
    report.write_text(stdout, encoding="utf-8")
    (LOGS / f"{agent}_{ts}.meta.txt").write_text(
        f"agent={agent} ts={ts} rc={out.returncode} secs={secs} chars={len(stdout)}\n"
        f"prompt_chars={len(prompt)}\n--- STDERR (tail 4000) ---\n{stderr[-4000:]}\n",
        encoding="utf-8",
    )
    print(agent, "EXIT", out.returncode, "SECS", secs, "CHARS", len(stdout))
    print("STDERR_TAIL", stderr[-300:].replace("\n", " | "))
    print("HEAD", stdout[:240].replace("\n", " | "))


if __name__ == "__main__":
    who = sys.argv[1] if len(sys.argv) > 1 else "both"
    for a in (["codex", "gemini"] if who == "both" else [who]):
        run(a)
