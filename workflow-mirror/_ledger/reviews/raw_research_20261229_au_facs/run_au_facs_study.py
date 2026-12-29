# -*- coding: utf-8 -*-
"""AU/FACS 三路合研 runner：Codex / Gemini 各自独立只读调研，报告落本目录。

Usage:
  python run_au_facs_study.py codex|gemini|both
"""
import os
import subprocess
import sys
import time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261229_au_facs"
LOGS = BASE / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex（gpt-6.3-astra），本次为技术调研员。请使用你的联网搜索独立检索中英文资料，"
        "侧重 A 事实层与 B 工具可得性（数字要准：AU 数量与分组、强度档、许可、价格、按 AU 的准确率、ARKit 52 的对应），"
        "C 融入建议也要完整给，但可以比 A/B 略简。只读调研：不写工程、不跑渲染、不调 API、不生图、不改项目文件。"
        "把完整中文报告作为最终回复返回（Markdown）。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity），本次为落地研究员。请使用你的网页搜索/浏览工具独立检索中英文资料，"
        "侧重 C 融入建议：本剧是古装写实短剧（戏曲底子：闺秀的克制、临去秋波、捂嘴偷笑、不怒自威），"
        "重点回答 FACS 如何与戏曲程式化表演衔接、中文提示词怎么写（图像模型与 MiniMax H3 图生视频各是什么证据）、"
        "盲判验收怎么查、哪些环节别碰；A/B 也要完整回答（AU 表、工具许可与限制、可核实来源）。"
        "只读调研：不写工程、不跑渲染、不调 API、不生图、不改项目文件。"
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
                             encoding="utf-8", errors="replace", timeout=5400, env=env)
    else:
        cmd = [AGY, "--mode=plan", "--effort=high", "--dangerously-skip-permissions",
               "--output-format=text", "--print=" + prompt]
        out = subprocess.run(cmd, cwd=str(W), capture_output=True,
                             encoding="utf-8", errors="replace", timeout=5400)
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
