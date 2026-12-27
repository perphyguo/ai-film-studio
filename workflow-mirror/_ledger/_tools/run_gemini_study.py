# -*- coding: utf-8 -*-
"""Run Gemini/Antigravity headless read-only study with clean UTF-8 capture."""
import subprocess
from pathlib import Path

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
BASE = W / '_ledger' / 'reviews' / 'raw_research_20261227_s01_background'
AGY = r'C:\Users\acer\AppData\Local\agy\bin\agy.exe'
prompt = (BASE / 'prompt_gemini.md').read_text(encoding='utf-8')
out = subprocess.run(
    [AGY, '--mode=plan', '--effort=high', '--dangerously-skip-permissions',
     '--output-format=text', '--print=' + prompt],
    cwd=str(W), capture_output=True, encoding='utf-8', errors='replace',
)
report = BASE / 'gemini_report.md'
report.write_text(out.stdout, encoding='utf-8')
print('EXIT', out.returncode, 'CHARS', len(out.stdout))
print('STDERR', out.stderr[:500])
print('HEAD', out.stdout[:200].replace('\n', ' | '))
