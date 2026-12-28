# -*- coding: utf-8 -*-
"""Dispatch WM1.5-Prop / 2.5D-Prop derivation to Codex gpt-6.3-astra (0 image quota)."""
import subprocess
import sys
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_setdress_explore"
TASK = (BASE / "CODEX_TASK_WM15_PROP.md").read_text(encoding="utf-8")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"

PROMPT = (
    "# 角色与权限\n你是 Codex（gpt-6.3-astra），程序化 Blender 建模与渲染专家。\n"
    "你有 workspace-write 权限，允许新建下列指定文件，严禁修改任何既有文件、严禁调用生图 API。\n\n"
    + TASK
    + "\n\n请直接完成建模、渲染与报告落盘，最后简要回报实际产出文件路径与自查结果。\n"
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
    print("TAIL", out.stdout[-1200:])


if __name__ == "__main__":
    main()
