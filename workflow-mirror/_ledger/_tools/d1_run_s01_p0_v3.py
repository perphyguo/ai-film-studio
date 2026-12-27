# -*- coding: utf-8 -*-
"""Run one P0 v3 same-camera-group instruction pack via agy CLI; capture full log.
Usage: python d1_run_s01_p0_v3.py <group 1|2|3> [--bypass]
"""
import subprocess, sys, json, time
from pathlib import Path

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
PACK = W / '_ledger' / '生图会话_开场指令_S01_P0返工_v3'
LOGDIR = W / '_ledger' / 'reviews' / 'raw_gemini_s01'
LOGDIR.mkdir(parents=True, exist_ok=True)
AGY = r'C:\Users\acer\AppData\Local\agy\bin\agy.exe'

g = int(sys.argv[1])
assert g in (1, 2, 3)
bypass = '--bypass' in sys.argv
prompt = (PACK / f'P0_group{g}.md').read_text(encoding='utf-8')
cmd = [AGY, '-p', prompt, '--output-format', 'text', '--print-timeout', '1200s', '--effort', 'medium']
if bypass:
    cmd += ['--dangerously-skip-permissions']
else:
    cmd += ['--settings', json.dumps({'permissions': {'allow': ['agent(image-generator)']}})]
logp = LOGDIR / f'P0_v3_group{g}.log'
t0 = time.time()
print('RUN P0_v3_group', g, 'bypass', bypass, 'prompt_chars', len(prompt), flush=True)
r = subprocess.run(cmd, cwd=str(W), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=1260)
out = (r.stdout or '') + '\n--- STDERR ---\n' + (r.stderr or '')
logp.write_text(out, encoding='utf-8')
print('EXIT', r.returncode, 'SEC', round(time.time() - t0, 1), 'LOG', logp, 'CHARS', len(out), flush=True)
print(out[-6000:], flush=True)
