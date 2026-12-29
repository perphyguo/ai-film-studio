# -*- coding: utf-8 -*-
"""外部动作提示词库／3D 动作库 三路独立合研 runner：Codex / Gemini 各自联网独立调研。
Usage: python run_action_prompt_study.py codex|gemini|both
"""
import os, subprocess, sys, time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261229_action_prompt_libraries"
LOGS = BASE / "logs"
LOGS.mkdir(parents=True, exist_ok=True)
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex（gpt-6.3-astra），本次为「外部动作提示词库／3D 动捕库」技术与许可证据研究员。请使用联网搜索独立检索"
        "中英文一手资料（dance/martial arts/opera motion prompt libraries, structured motion chains, mocap dataset licenses "
        "Mixamo/Rokoko/CMU/ActorCore/AMASS, retargeting costs, motion transfer Kling/Wan2.2-Animate/reshot），"
        "侧重 A 真实盘点与水分甄别、B 许可与地域/重定向证据、D 证据边界；C 也需完整回答。"
        "核对项目给出的真实状态，给可核实来源链接、规模数字与工程判断；只读调研，不写工程、不跑渲染、不调 API、不生图、不改项目文件、不下载资产。"
        "把完整中文报告作为最终回复返回（Markdown）。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity），本次为「外部动作提示词库／3D 动作库」落地与创作适配研究员。请使用网页搜索/浏览工具"
        "独立检索中英文资料，侧重 C 对古装写实文戏《西厢记》的实际可用性与按集分档触发条件、B 第三条路（2D 参考视频动作迁移）"
        "对比、A 中文社区专项提示词（舞蹈/古风身韵/武术/戏曲/对话表演）真实质量与越权风险；D 给出最低成本单镜验证设计。"
        "特别关注：现有 X-FES／X-MOS 已被证伪的「细写越权／禁现失守」是否会因引入外部动作库复发，以及 0 credits 纪律。"
        "只读调研：不写工程、不跑渲染、不调 API、不生图、不改项目文件、不下载资产。把完整中文报告作为 stdout 返回（Markdown）。\n\n"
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
