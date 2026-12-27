# -*- coding: utf-8 -*-
"""Run Codex gpt-6.3-astra on WM2 fine performance white-model sample (C03b-P1)."""
import subprocess
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261227_wm2_sample"
TASK = (BASE / "CODEX_TASK_WM2_C03bP1.md").read_text(encoding="utf-8")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"

cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "high",
       "-s", "workspace-write", "--skip-git-repo-check", "-"]
out = subprocess.run(cmd, input=TASK, cwd=str(W), capture_output=True,
                     encoding="utf-8", errors="replace")
(BASE / "codex_wm2_stdout.md").write_text(out.stdout, encoding="utf-8")
(BASE / "codex_wm2_stderr.txt").write_text(out.stderr, encoding="utf-8")
print("EXIT", out.returncode, "STDOUT_CHARS", len(out.stdout), "STDERR_CHARS", len(out.stderr))
print("STDOUT_TAIL", out.stdout[-1500:].replace("\n", " | "))
