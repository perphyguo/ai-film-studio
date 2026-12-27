# -*- coding: utf-8 -*-
"""Run Gate B remaining 5 new first frames via agy builtin image-generator; capture full log."""
import subprocess, sys, json, time
from pathlib import Path

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
PACK = W / '_ledger' / '生图会话_开场指令_GateB_余下5张_v1.md'
LOGDIR = W / '_ledger' / 'reviews' / 'raw_gemini_s01'
LOGDIR.mkdir(parents=True, exist_ok=True)
AGY = r'C:\Users\acer\AppData\Local\agy\bin\agy.exe'

bypass = '--bypass' in sys.argv
prompt = PACK.read_text(encoding='utf-8')
cmd = [AGY, '-p', prompt, '--output-format', 'text', '--print-timeout', '1800s', '--effort', 'medium']
cmd += ['--dangerously-skip-permissions'] if bypass else ['--settings', json.dumps({'permissions': {'allow': ['agent(image-generator)']}})]
logp = LOGDIR / 'GateB_remaining_v1.log'
t0 = time.time()
print('RUN GateB_remaining_v1 bypass', bypass, 'prompt_chars', len(prompt), flush=True)
r = subprocess.run(cmd, cwd=str(W), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=1860)
out = (r.stdout or '') + '\n--- STDERR ---\n' + (r.stderr or '')
logp.write_text(out, encoding='utf-8')
print('EXIT', r.returncode, 'SEC', round(time.time() - t0, 1), 'LOG', logp, 'CHARS', len(out), flush=True)
print(out[-9000:], flush=True)
