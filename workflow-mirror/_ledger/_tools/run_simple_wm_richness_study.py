# -*- coding: utf-8 -*-
"""Independent read-only Codex / Gemini studies on simple white-model + rich detail."""
import subprocess
import sys
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_simple_wm_richness"
SHARED = (BASE / "prompt_shared.md").read_text(encoding="utf-8")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex，模型 gpt-6.3-astra，专长是 3D 程序化建模、Blender/Python 渲染与工程链路设计。"
        "请从「白模承载什么几何/遮挡/光影信息、文本承载什么外观与细节信息」的工程边界切入，"
        "特别严谨地回答 Q2 的提示词模块与 Q3 的白模三栏清单，并给出可复现的落地判据。"
        "本轮只读讨论，禁止调用任何生图/3D 生成、禁止写入项目文件"
        "（只需把完整报告作为 stdout 返回）。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity），专长是多模态图像生成机制、多参考图权重与提示词设计。"
        "请从扩散/统一多模态模型的条件注入、文本词元预算与注意力竞争机制切入，"
        "特别严谨地回答 Q1 的机制判断与 Q2 的肯定句细节提示词工程，并说明 Nano Banana 3 的具体表现特征。"
        "本轮只读讨论，禁止调用任何生图/3D 生成、禁止写入项目文件"
        "（只需把完整报告作为 stdout 返回）。\n\n"
    ),
}


def main(agent):
    prompt = ROLE[agent] + SHARED
    if agent == "codex":
        cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "high",
               "-s", "read-only", "--skip-git-repo-check", "-"]
        out = subprocess.run(cmd, input=prompt, cwd=str(W), capture_output=True,
                             encoding="utf-8", errors="replace")
    else:
        cmd = [AGY, "--mode=plan", "--effort=high", "--dangerously-skip-permissions",
               "--output-format=text", "--print=" + prompt]
        out = subprocess.run(cmd, cwd=str(W), capture_output=True,
                             encoding="utf-8", errors="replace")
    report = BASE / f"{agent}_report.md"
    report.write_text(out.stdout, encoding="utf-8")
    (BASE / f"{agent}_stderr.txt").write_text(out.stderr, encoding="utf-8")
    print(agent, "EXIT", out.returncode, "CHARS", len(out.stdout))
    print("STDERR", out.stderr[:400].replace("\n", " | "))
    print("HEAD", out.stdout[:200].replace("\n", " | "))


if __name__ == "__main__":
    main(sys.argv[1])
