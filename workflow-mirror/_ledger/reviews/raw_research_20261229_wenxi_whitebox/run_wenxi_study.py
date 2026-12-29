# -*- coding: utf-8 -*-
"""文戏动作设计／白模便利性 三路独立合研 runner：Codex / Gemini 各自联网独立调研。
Usage: python run_wenxi_study.py codex|gemini|both
"""
import os, subprocess, sys, time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261229_wenxi_whitebox"
LOGS = BASE / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex（gpt-6.3-astra），本次为「文戏动作设计／白模便利性」技术与证据研究员。请使用联网搜索独立检索"
        "中英文一手资料（previs / blocking / graybox / charactersim / pose or motion reference in image-to-video / "
        "animation workflow for dialogue-driven drama），侧重 A 现状分层裁定、C 白模两层成本收益与替代方案对比，"
        "核对项目给出的真实数字，给可核实来源与命令行/工程层面的可操作判断；B/D 也需完整回答。"
        "只读调研：不写工程、不跑渲染、不调 API、不生图、不改项目文件。把完整中文报告作为最终回复返回（Markdown）。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity），本次为「文戏动作设计／白模便利性」落地与创作流程研究员。请使用网页搜索/浏览工具"
        "独立检索中英文资料，侧重 B 现有链路的过度工程诊断、C 白模在文戏（对白、gtk 情绪、微动作、视线）中的实际"
        "方便程度与分层触发条件、D 一套够用不折腾的轻量化文戏工作流；A 也要给明确分层裁定并附可核实来源。"
        "特别关注：古装写实文戏与戏曲身段在白模／真人／AI 生成之间的转译边界，以及「白模够用就别堆词」的成本意识。"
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
        cmd = [AGY, "--mode=plan", "--effort", "high", "--dangerously-skip-permissions",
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
