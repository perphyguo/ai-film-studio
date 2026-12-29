# -*- coding: utf-8 -*-
"""动作系统三路合研 runner：Codex / Gemini 各自联网独立调研，报告落本目录。
Usage: python run_motion_study.py codex|gemini|both
"""
import os, subprocess, sys, time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261229_motion_system"
LOGS = BASE / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex（gpt-6.3-astra），本次为动作／运动系统技术调研员。请使用联网搜索独立检索中英文资料，"
        "侧重 A 事实层与 B 工具可得性（数字要准：Laban 维度、骨骼点数、动作类别、模型许可与商用边界、"
        "text-to-motion 与姿态控制的输入输出格式及可控性），C 融入建议也要完整给。只读调研："
        "不写工程、不跑渲染、不调 API、不生图、不改项目文件。把完整中文报告作为最终回复返回（Markdown）。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity），本次为落地研究员。请使用网页搜索/浏览工具独立检索中英文资料，"
        "侧重 C 融入建议：本剧是古装写实短剧（戏曲底子：闺秀克制、临去秋波、捂嘴偷笑、不怒自威、老夫人端严），"
        "重点回答戏曲身段／程式如何转译为写实的动作提示词、中文动作句在图像与图生视频里的可控证据、"
        "与白模走位／胶囊体／通用双足骨架的分工、盲判验收与降级止损；A/B 也要完整回答并给可核实来源。"
        "只读调研：不写工程、不跑渲染、不调 API、不生图、不改项目文件。把完整中文报告作为 stdout 返回（Markdown）。\n\n"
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
    stdout, stderr = out.stdout or "", out.stderr or ""
    (BASE / f"{agent}_report.md").write_text(stdout, encoding="utf-8")
    (LOGS / f"{agent}_{ts}.meta.txt").write_text(
        f"agent={agent} ts={ts} rc={out.returncode} secs={secs} chars={len(stdout)}\n"
        f"prompt_chars={len(prompt)}\n--- STDERR (tail 4000) ---\n{stderr[-4000:]}\n",
        encoding="utf-8",
    )
    print(agent, "EXIT", out.returncode, "SECS", secs, "CHARS", len(stdout), flush=True)


if __name__ == "__main__":
    who = sys.argv[1] if len(sys.argv) > 1 else "both"
    for a in (["codex", "gemini"] if who == "both" else [who]):
        run(a)
