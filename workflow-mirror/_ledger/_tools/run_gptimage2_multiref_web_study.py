# -*- coding: utf-8 -*-
"""Targeted web research: does GPT Image 2 ('image2') multi-reference include a style reference?"""
import subprocess
import sys
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_gptimage2_multiref_web"
SHARED = (BASE / "prompt_shared.md").read_text(encoding="utf-8")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"

ROLE = (
    "# 角色与执行约束\n"
    "你是 Codex（gpt-6.3-astra）。请使用内置 web search 独立检索中英文资料，"
    "对象是 OpenAI 的 GPT Image 2 系列（gpt-image-2 / 2.5 / 2.6，含 Sunburst / Flare 变体）。"
    "优先引用 OpenAI 官方文档、官方 cookbook、OpenArt 官方博客；社区来源要注明是单次展示还是批量实测。\n"
    "只读调研，不得写项目文件、不得调用任何生图或 3D 生成。把完整中文报告作为 stdout 返回。\n\n"
)


def main():
    prompt = ROLE + SHARED
    cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "high",
           "--web-search", "live", "-s", "read-only", "--skip-git-repo-check", "-"]
    out = subprocess.run(cmd, input=prompt, cwd=str(W), capture_output=True,
                         encoding="utf-8", errors="replace", timeout=3600)
    report = BASE / "codex_web_research.md"
    report.write_text(out.stdout, encoding="utf-8")
    (BASE / "codex_web_stderr.txt").write_text(out.stderr, encoding="utf-8")
    print("codex EXIT", out.returncode, "CHARS", len(out.stdout))
    print("STDERR", out.stderr[-300:].replace("\n", " | "))
    print("HEAD", out.stdout[:300].replace("\n", " | "))


if __name__ == "__main__":
    main()
