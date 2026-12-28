# -*- coding: utf-8 -*-
"""Independent online research: Nano Banana multi-reference roles (asset / character / style)."""
import subprocess
import sys
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_nanobanana_multiref_web"
SHARED = (BASE / "prompt_shared.md").read_text(encoding="utf-8")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex（gpt-6.3-astra）。请使用你内置的联网搜索（web search）独立检索中英文资料，"
        "主题是：Nano Banana / Gemini 图像模型以及同类图像模型（Midjourney、GPT-Image、Seedream、Flux Kontext、Krea、Leonardo 等）"
        "能不能同时接收多张参考图并各自分工（资产参考 / 人物参考 / 风格参考），官方文档怎么说、社区怎么用、坑在哪。"
        "请优先引用官方文档、官方 cookbook、可核实的社区实测帖，给 URL 与日期；查不到就明确说未找到，不要编造。\n"
        "只读调研，不得写项目文件、不得调用任何生图或 3D 生成。把完整中文报告作为 stdout 返回。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity）。请使用你的网页搜索/浏览工具独立检索中英文资料（官方文档、教程、论坛、视频摘要均可），"
        "主题同下：多参考图分工（一张资产参考、一张人物参考、一张风格参考）在 Nano Banana / Gemini 图像模型上的可行性——"
        "官方能力与上限、提示词编号/分工写法、人物一致性做法、多图冲突与失败模式、社区实测案例。"
        "每条关键结论给 URL 与出处性质；查不到就说未找到，不要编造。\n"
        "只读调研，不得写项目文件、不得生图。把完整中文报告作为 stdout 返回。\n\n"
    ),
}


def main(agent):
    prompt = ROLE[agent] + SHARED
    if agent == "codex":
        cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "high",
               "--web-search", "live", "-s", "read-only", "--skip-git-repo-check", "-"]
        out = subprocess.run(cmd, input=prompt, cwd=str(W), capture_output=True,
                             encoding="utf-8", errors="replace", timeout=3600)
    else:
        cmd = [AGY, "--mode=plan", "--effort=high", "--dangerously-skip-permissions",
               "--output-format=text", "--print=" + prompt]
        out = subprocess.run(cmd, cwd=str(W), capture_output=True,
                             encoding="utf-8", errors="replace", timeout=3600)
    report = BASE / f"{agent}_web_research.md"
    report.write_text(out.stdout, encoding="utf-8")
    (BASE / f"{agent}_web_stderr.txt").write_text(out.stderr, encoding="utf-8")
    print(agent, "EXIT", out.returncode, "CHARS", len(out.stdout))
    print("STDERR", out.stderr[-300:].replace("\n", " | "))
    print("HEAD", out.stdout[:220].replace("\n", " | "))


if __name__ == "__main__":
    main(sys.argv[1])
