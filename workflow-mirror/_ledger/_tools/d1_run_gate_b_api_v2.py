# -*- coding: utf-8 -*-
"""Re-run C02-P1b and C03b-P1 via API with dado-free clean crop references (user approved)."""
import sys, json, hashlib, time
from pathlib import Path

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
sys.path.insert(0, r'D:\漫剧\03_西厢记\西厢记_红果漫剧\02_制作脚本')
import nb3_api_gen

M = json.load(open(W / '_ledger' / '_tools' / 'd1_s01_restructure_v2_manifest.json', encoding='utf-8'))
B = json.load(open(W / '_ledger' / '_tools' / 'gate_b_remaining_v1_manifest.json', encoding='utf-8'))
LOCK = json.load(open(W / '_ledger' / 'style_lock_bright02.json', encoding='utf-8'))
by = {s['shot']: s for s in M['shots']}
bmap = {s['shot']: s for s in B['shots']}
D1 = W / '00_全剧' / 'drafts' / 'D1_EP01'
CLEAN = {
    'S01-C02-P1b': str(D1 / 'CROP-S01-Boudoir_clean_v2.png'),
    'S01-C03b-P1': str(D1 / 'CROP-S01-Corridor_clean_v2.jpg'),
}
jobs = []
for sid, clean in CLEAN.items():
    src, b = by[sid], bmap[sid]
    prompt = src['P_A_body'] + '\n\n' + LOCK['global_style_head'] + '\n\n' + LOCK['global_style_tail']
    assert len(prompt) == b['prompt_chars'] and hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16] == b['prompt_sha16'], sid
    refs = [clean] + [str(W / r) if not Path(r).is_absolute() else r for r in src['refs'][1:]]
    assert all(Path(r).is_file() for r in refs), (sid, refs)
    out = str(D1 / f'D1_EP01_{sid}_首帧_v2.jpg')
    assert not Path(out).exists(), out
    jobs.append({'prompt': prompt, 'out': out, 'aspect': '16:9', 'size': '1K',
                 'model': 'gemini-nano-banana-3', 'refs': refs, 'shot': sid,
                 'prompt_sha16': b['prompt_sha16'], 'ref_count': len(refs), 'refs': refs})
print('API GATE B v2 jobs', len(jobs), flush=True)
t0 = time.time()
res = nb3_api_gen.run_batch(jobs, max_workers=2)
out = {'elapsed_s': round(time.time() - t0, 1), 'channel': 'api', 'model': 'gemini-nano-banana-3',
       'aspect': '16:9', 'image_size': '1K', 'reason': 'P1 earth-red dado deviation fixed via dado-free clean crop refs',
       'results': [{'shot': j['shot'], 'out': j['out'], 'prompt_sha16': j['prompt_sha16'],
                    'refs': j['refs'], **r} for j, r in zip(jobs, res)]}
logp = W / '_ledger' / 'reviews' / 'raw_gemini_s01' / 'GateB_API_v2.json'
logp.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('DONE', logp, 'elapsed', out['elapsed_s'], flush=True)
for e in out['results']:
    print(e['shot'], 'OK' if e['ok'] else 'FAIL', e.get('size'), e.get('error', ''), e.get('usage', {}), flush=True)
