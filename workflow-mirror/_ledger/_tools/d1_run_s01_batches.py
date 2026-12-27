# -*- coding: utf-8 -*-
"""Run one Gemini 生图会话 instruction pack via agy CLI, capture full log.
Usage: python d1_run_s01_batches.py <batch_no> [--bypass]
"""
import subprocess, sys, json, time, os
from pathlib import Path

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
PACK = W / '_ledger' / '生图会话_开场指令_S01_批次'
LOGDIR = W / '_ledger' / 'reviews' / 'raw_gemini_s01'
LOGDIR.mkdir(parents=True, exist_ok=True)
AGY = r'C:\Users\acer\AppData\Local\agy\bin\agy.exe'

no = int(sys.argv[1])
bypass = '--bypass' in sys.argv
prompt = (PACK / f'S01_batch_{no:02d}.md').read_text(encoding='utf-8')
cmd = [AGY, '-p', prompt, '--output-format', 'text', '--print-timeout', '900s', '--effort', 'medium']
if bypass:
    cmd += ['--dangerously-skip-permissions']
else:
    cmd += ['--settings', json.dumps({'permissions': {'allow': ['agent(image-generator)']}})]
logp = LOGDIR / f'batch_{no:02d}.log'
t0 = time.time()
print('RUN', no, 'bypass', bypass, 'prompt_chars', len(prompt), flush=True)
r = subprocess.run(cmd, cwd=str(W), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=960)
out = (r.stdout or '') + '\n--- STDERR ---\n' + (r.stderr or '')
logp.write_text(out, encoding='utf-8')
print('EXIT', r.returncode, 'SEC', round(time.time() - t0, 1), 'LOG', logp, 'CHARS', len(out), flush=True)
print(out[-3000:], flush=True)
