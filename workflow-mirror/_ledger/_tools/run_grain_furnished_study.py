# -*- coding: utf-8 -*-
"""Independent read-only Codex / Gemini studies on film grain + furnished set pilot."""
import subprocess
import sys
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_grain_and_furnished"
SHARED = (BASE / "prompt_shared.md").read_text(encoding="utf-8")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex，模型 gpt-6.3-astra，专长是程序化 3D 搭景、Blender/EEVEE 渲染、"
        "工程化一致性与生成链路设计。请从「陈设型布景的几何/资产/锚点管理、2.5D 与完整搭景的成本边界、"
        "以及颗粒在后期与逐帧视频中的可复现实现」切入，严谨回答 Q1/Q2，"
        "特别给出可落地的平行分支与最小验证设计。\n"
        "本轮只读讨论，禁止调用任何生图/3D 生成、禁止写入项目文件"
        "（只需把完整报告作为 stdout 返回）。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity），专长是多模态图像生成机制、多参考图权重、"
        "提示词工程与影视色彩/质感语言。请从「生成端颗粒为何被高调与扩散模型抹平、"
        "多参考图如何承载陈设密度与风格分工、Nano Banana 3 在丰富陈设与场景一致性上的表现特征」切入，"
        "严谨回答 Q1/Q2，特别给出具体可用的提示词模块与参考图分工方案。\n"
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
