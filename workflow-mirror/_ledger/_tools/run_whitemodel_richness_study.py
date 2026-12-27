# -*- coding: utf-8 -*-
"""Run independent read-only Codex / Gemini studies on white-model vs richness."""
import subprocess
import sys
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261227_whitemodel_richness"
SHARED = (BASE / "prompt_shared.md").read_text(encoding="utf-8")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex，模型 gpt-6.3-astra，专长是 3D 程序化建模、Blender/Python 渲染与工程链路设计。"
        "请特别严谨地回答 Q4（精细白模可行性与技术路线），并对 Q1/Q2/Q5 给出工程可落地的判断。"
        "本轮只读讨论，禁止调用任何生图/3D 生成、禁止写入项目文件（只需把完整报告作为 stdout 返回）。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity），专长是多模态图像生成机制、多参考图权重与提示词设计。"
        "请特别严谨地回答 Q2/Q3（分层参考与 Nano Banana 3 多参考职责分工），并对 Q1/Q5 给出机制层面的判断。"
        "本轮只读讨论，禁止调用任何生图/3D 生成、禁止写入项目文件（只需把完整报告作为 stdout 返回）。\n\n"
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
