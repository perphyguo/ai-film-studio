# -*- coding: utf-8 -*-
"""Dispatch isolated gpt-6.3-astra direct-render ancient temple capability study."""
import subprocess
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_gpt63_temple_3d"
TASK = (BASE / "CODEX_TASK_TEMPLE_DIRECT_RENDER.md").read_text(encoding="utf-8")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"

PROMPT = (
    "# 角色与权限\n你是 Codex（gpt-6.3-astra），程序化 Blender 建模、材质、布光与电影级渲染专家。\n"
    "你有 workspace-write 权限，只可在下列指定目录新建文件，严禁修改任何既有文件、严禁调用生图/视频 API。\n\n"
    + TASK
    + "\n\n请直接完成建模、材质、布光、渲染与报告落盘，最后简要回报实际产出文件路径、关键数据与自查结论。\n"
)


def main():
    cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "high",
           "-s", "workspace-write", "--skip-git-repo-check", "-"]
    out = subprocess.run(cmd, input=PROMPT, cwd=str(W), capture_output=True,
                         encoding="utf-8", errors="replace")
    (BASE / "codex_stdout.txt").write_text(out.stdout, encoding="utf-8")
    (BASE / "codex_stderr.txt").write_text(out.stderr, encoding="utf-8")
    print("EXIT", out.returncode, "CHARS", len(out.stdout))
    print("STDERR", out.stderr[:400].replace("\n", " | "))
    print("TAIL", out.stdout[-1500:])


if __name__ == "__main__":
    main()
