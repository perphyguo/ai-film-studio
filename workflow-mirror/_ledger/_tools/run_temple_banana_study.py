# -*- coding: utf-8 -*-
"""Independent read-only Codex / Gemini study: feeding gpt-6.3 temple renders into Banana."""
import subprocess
import sys
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_temple_banana"
SHARED = (BASE / "prompt_shared.md").read_text(encoding="utf-8")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex，模型 gpt-6.3-astra，刚独立完成了这套古寺 3D 场景的程序化建模与渲染。"
        "请从「3D 几何在图像模型重绘下的保真度、哪类细节最容易被抹平、源图先做哪些前置整理（分辨率/裁切/"
        "是否先渲无灯笼/灭灯版或替换天空）能提高 Banana 的成片率、以及完整 3D 搭景→Banana 重打光加氛围加人的"
        "工程路线」切入，严谨回答 Q1/Q2/Q3，特别给出每张源图在喂给 Banana 前的前置处理建议。\n"
        "你可以只读查看 `_ledger/reviews/raw_research_20261228_temple_banana/` 下的 `src_*.jpg` 与 "
        "`_ledger/reviews/raw_research_20261228_gpt63_temple_3d/REPORT_temple_direct_render.md`，"
        "但不得写任何文件。本轮只读讨论，禁止调用任何生图/3D 生成（不要运行 Blender），"
        "只需把完整报告作为 stdout 返回。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity），专长是多模态图像生成机制、多参考图权重、提示词工程与影视色彩/质感语言。"
        "请从「nano-banana-3 / Gemini 图像系列在 image2image 编辑中保留原图几何的机理、提示词模块顺序与句式、"
        "重打光/换季/加人物的可控写法、以及单参考 vs 多参考的风险」切入，严谨回答 Q1/Q2/Q3，"
        "并给出可直接抄用的提示词模块与每张图的完整变量配方。\n"
        "你可以只读查看 `_ledger/reviews/raw_research_20261228_temple_banana/` 下的 `src_*.jpg`，"
        "但不得写任何文件。本轮只读讨论，禁止调用任何生图/3D 生成，只需把完整报告作为 stdout 返回。\n\n"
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
