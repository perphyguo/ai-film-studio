# -*- coding: utf-8 -*-
"""Blind realism judgment (Codex + Gemini) for the 16 temple clay A/B images."""
import subprocess
import sys
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_temple_clay_ab" / "judge"
SHARED = (BASE / "prompt_shared.md").read_text(encoding="utf-8")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex（gpt-6.3-astra），做过大量写实图像评审，也熟悉这套古寺 3D 场景是怎么程序化建出来的。"
        "请**独立盲评** blind 目录下 16 张图。可以只读查看这些图片，可放大局部/裁片审视材质、瓦面、木构、石阶与树影；"
        "不要读 `blind_key.json`、不要读 `metrics.json`、不要读任何其他评审报告。只读、不写文件、不生成图。"
        "把完整中文报告作为 stdout 返回。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity），专长是多模态图像判读、摄影质感与实拍/CG 的分界。"
        "请**独立盲评** blind 目录下 16 张图。可以只读查看这些图片，可放大局部/裁片审视材质、瓦面、木构、石阶与树影；"
        "不要读 `blind_key.json`、不要读 `metrics.json`、不要读任何其他评审报告。只读、不写文件、不生成图。"
        "把完整中文报告作为 stdout 返回。\n\n"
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
    report = BASE / f"{agent}_blind_report.md"
    report.write_text(out.stdout, encoding="utf-8")
    (BASE / f"{agent}_blind_stderr.txt").write_text(out.stderr, encoding="utf-8")
    print(agent, "EXIT", out.returncode, "CHARS", len(out.stdout))
    print("STDERR", out.stderr[:300].replace("\n", " | "))
    print("HEAD", out.stdout[:200].replace("\n", " | "))


if __name__ == "__main__":
    main(sys.argv[1])
