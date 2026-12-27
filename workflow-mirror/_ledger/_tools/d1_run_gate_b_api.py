# -*- coding: utf-8 -*-
"""Run Gate B remaining 5 shots via explicit API fallback (user 2026-12-27 18:4x authorization).
Exact manifest prompts + refs; no key printed or logged.
"""
import sys, json, hashlib, time
from pathlib import Path

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
sys.path.insert(0, r'D:\漫剧\03_西厢记\西厢记_红果漫剧\02_制作脚本')
import nb3_api_gen

M = json.load(open(W / '_ledger' / '_tools' / 'd1_s01_restructure_v2_manifest.json', encoding='utf-8'))
B = json.load(open(W / '_ledger' / '_tools' / 'gate_b_remaining_v1_manifest.json', encoding='utf-8'))
LOCK = json.load(open(W / '_ledger' / 'style_lock_bright02.json', encoding='utf-8'))
by = {s['shot']: s for s in M['shots']}
jobs = []
for s in B['shots']:
    src = by[s['shot']]
    prompt = src['P_A_body'] + '\n\n' + LOCK['global_style_head'] + '\n\n' + LOCK['global_style_tail']
    assert len(prompt) == s['prompt_chars'] and hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16] == s['prompt_sha16'], s['shot']
    assert all(Path(r).is_file() for r in s['refs']), s['shot']
    assert not Path(s['out_path']).exists(), s['out_path']
    jobs.append({'prompt': prompt, 'out': s['out_path'], 'aspect': '16:9', 'size': '1K',
                 'model': 'gemini-nano-banana-3', 'refs': s['refs'], 'shot': s['shot'],
                 'prompt_sha16': s['prompt_sha16'], 'ref_count': len(s['refs'])})
print('API GATE B jobs', len(jobs), flush=True)
t0 = time.time()
res = nb3_api_gen.run_batch(jobs, max_workers=2)
out = {'elapsed_s': round(time.time() - t0, 1), 'channel': 'api', 'model': 'gemini-nano-banana-3',
       'aspect': '16:9', 'image_size': '1K',
       'results': [{'shot': j['shot'], 'out': j['out'], 'prompt_sha16': j['prompt_sha16'],
                    'ref_count': j['ref_count'], **r} for j, r in zip(jobs, res)]}
logp = W / '_ledger' / 'reviews' / 'raw_gemini_s01' / 'GateB_API_v1.json'
logp.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('DONE', logp, 'elapsed', out['elapsed_s'], flush=True)
for e in out['results']:
    print(e['shot'], 'OK' if e['ok'] else 'FAIL', e.get('size'), e.get('error', ''), e.get('usage', {}), flush=True)
