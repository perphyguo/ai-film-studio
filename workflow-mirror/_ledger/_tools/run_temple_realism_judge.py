# -*- coding: utf-8 -*-
"""Independent read-only Codex / Gemini judgment: is the temple Banana set animation-like or photoreal?"""
import subprocess
import sys
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_temple_realism_judge"
SHARED = (BASE / "prompt_shared.md").read_text(encoding="utf-8")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex（gpt-6.3-astra）。上一轮你独立完成了这套古寺 3D 场景的程序化建模与 Cycles 渲染，"
        "因此你对源 3D 的材质/光照/几何是怎么写出来的有第一手记忆。现在请你**独立评判**它经 Banana 重绘后的 10 张图"
        "到底在「实拍 vs 动画」光谱的什么位置；请特别利用你的源 3D 知识判断：动画感有多少是源 3D 自带的、"
        "有多少是 Banana 编辑机制带来的，以及 3D 端能做哪些低成本改动（如材质做旧/几何不规则化/光照改为硬日光/换采样与色彩管理）"
        "来把画面推离 CG 感。你可以只读查看 judge 目录 `view/` 下 10 张成图与 4 张 100% 裁片，以及 "
        "`_ledger/reviews/raw_research_20261228_gpt63_temple_3d/` 下四张源渲染与 `REPORT_temple_direct_render.md`。"
        "只读、不写文件、不运行 Blender/生图。把完整中文报告作为 stdout 返回。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity），专长是多模态图像生成机制、实拍摄影语言与提示词工程。"
        "请从「图像模型如何理解/保留参考图的风格先验、image2image 编辑强度与重绘幅度的关系、实拍质感由哪些可写进提示词的"
        "摄影与介质要素构成（光源硬度/光比/色比/镜头/景深/颗粒/瑕疵）、以及 nano-banana 系列能不能靠提示词从 CG 源图"
        "跨到实拍质感」切入，**独立评判**这 10 张图在「实拍 vs 动画」光谱的位置，并给出可执行的提示词模块修改建议。"
        "你可以只读查看 judge 目录 `view/` 下 10 张成图与 4 张 100% 裁片，以及 "
        "`_ledger/reviews/raw_research_20261228_gpt63_temple_3d/` 下四张源渲染。"
        "只读、不写文件、不生图。把完整中文报告作为 stdout 返回。\n\n"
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
    report = BASE / f"{agent}_judge_report.md"
    report.write_text(out.stdout, encoding="utf-8")
    (BASE / f"{agent}_judge_stderr.txt").write_text(out.stderr, encoding="utf-8")
    print(agent, "EXIT", out.returncode, "CHARS", len(out.stdout))
    print("STDERR", out.stderr[:400].replace("\n", " | "))
    print("HEAD", out.stdout[:200].replace("\n", " | "))


if __name__ == "__main__":
    main(sys.argv[1])
