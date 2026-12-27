# -*- coding: utf-8 -*-
"""S01 D1 prompt compiler v2 — fixed Markdown fence extraction + hard assertions.
Zero generation; writes ONLY new-version files under _ledger/ (never overwrites v1 manifest/packs).
"""
import json, os, re, hashlib
from pathlib import Path

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
D3 = W / 'EP01' / 'drafts'
LOCK = json.load(open(W / '_ledger' / 'style_lock_bright02.json', encoding='utf-8'))
HEAD, TAIL = LOCK['global_style_head'], LOCK['global_style_tail']
WM_DIR = W / '00_全剧' / 'drafts' / 'C3_场景与道具' / 'renders_T4_EP01_S01逐镜白模'
FACE_DIR = W / '00_全剧' / 'drafts' / 'C3_场景与道具' / 'face_refs'
MASTER = Path(r'D:\漫剧\03_西厢记\资产\02_场景\崔寓母版_正厅陈设版_EP01_v1_ref1920.jpg')
OUT_D1 = W / '00_全剧' / 'drafts' / 'D1_EP01'
PACK_DIR = W / '_ledger' / '生图会话_开场指令_S01_批次_v2'
PACK_DIR.mkdir(exist_ok=True)

OPEN_RE = re.compile(r'^\s*(`{3,}|~{3,})\s*([A-Za-z0-9_+-]*)\s*$')
FORBIDDEN = ('```', '~~~~', 'P-B', 'P-C', 'element2video', '干声', '_v1.wav', '.wav')


def extract_fenced(lines, start, fence_lang='text'):
    """Markdown-compliant: closing fence is bare, same char, length >= opening length."""
    for j in range(start, min(start + 6, len(lines))):
        m = OPEN_RE.match(lines[j])
        if m and m.group(2).lower() == fence_lang:
            ch, n = m.group(1)[0], len(m.group(1))
            close_re = re.compile(r'^\s*' + re.escape(ch) + '{' + str(n) + r',}\s*$')
            k = j + 1
            buf = []
            while k < len(lines) and not close_re.match(lines[k]):
                buf.append(lines[k])
                k += 1
            if k >= len(lines):
                raise ValueError(f'UNCLOSED FENCE at line {j+1}')
            return '\n'.join(buf).strip(), j + 1, k + 1
    raise ValueError(f'NO {fence_lang} FENCE near line {start+1}')


files = ['D3_提示词包_v1.md', 'D3_提示词包_第二批_v1.md', 'D3_提示词包_第三批_v1.md']
shots = {}
for f in files:
    lines = (D3 / f).read_text(encoding='utf-8').splitlines()
    cur = None
    for i, l in enumerate(lines):
        m = re.search(r'(S01-C\d+-P\d+)', l)
        if m and (l.startswith('###') or l.startswith('**')):
            cur = m.group(1)
            shots.setdefault(cur, {'src': f, 'line': i + 1, 'header': l.strip(), 'pa': None, 'refs_line': ''})
        if cur and ('参考位' in l) and (l.startswith('-') or l.startswith('|')) and not shots[cur]['refs_line']:
            shots[cur]['refs_line'] = l.strip()
        if cur and 'P-A 首帧' in l and shots[cur]['pa'] is None:
            pa, _s, _e = extract_fenced(lines, i + 1, 'text')
            shots[cur]['pa'] = pa

expected = [
    'S01-C01-P1', 'S01-C02-P1', 'S01-C03-P1', 'S01-C04-P1', 'S01-C04-P2',
    'S01-C05-P1', 'S01-C06-P1', 'S01-C07-P1', 'S01-C07-P2', 'S01-C08-P1',
    'S01-C09-P1', 'S01-C10-P1', 'S01-C11-P1', 'S01-C12-P1', 'S01-C13-P1',
    'S01-C14-P1', 'S01-C15-P1', 'S01-C16-P1', 'S01-C16-P2', 'S01-C17-P1',
]
assert all(s in shots and shots[s]['pa'] for s in expected), [s for s in expected if s not in shots or not shots[s]['pa']]

WM = {
    'S01-C01-P1': 'WM-S01-A_中景_老夫人案与盏.png',
    'S01-C02-P1': 'WM-S01-B_近景_老夫人胸口至上.png',
    'S01-C03-P1': 'WM-S01-B_近景_老夫人胸口至上.png',
    'S01-C04-P1': 'WM-S01-B_近景_老夫人胸口至上.png',
    'S01-C04-P2': 'WM-S01-B_近景_老夫人胸口至上.png',
    'S01-C05-P1': 'WM-S01-B_近景_老夫人胸口至上.png',
    'S01-C06-P1': 'WM-S01-B_近景_老夫人胸口至上.png',
    'S01-C07-P1': 'WM-S01-C_特写_指尖与盏边.png',
    'S01-C07-P2': 'WM-S01-C_特写_指尖与盏边.png',
    'S01-C08-P1': 'WM-S01-C_特写_指尖与盏边.png',
    'S01-C09-P1': 'WM-S01-A_中景_老夫人案与盏.png',
    'S01-C10-P1': 'WM-S01-D_中景_门内红娘.png',
    'S01-C11-P1': 'WM-S01-A_中景_老夫人案与盏.png',
    'S01-C12-P1': 'WM-S01-D_中景_门内红娘.png',
    'S01-C13-P1': 'WM-S01-D2_中景_红娘转身行礼.png',
    'S01-C14-P1': 'WM-S01-E_中景_门内莺莺红娘.png',
    'S01-C15-P1': 'WM-S01-F_中景_让门迈步.png',
    'S01-C16-P1': 'WM-S01-G_近景_莺莺执花枝立门边.png',
    'S01-C16-P2': 'WM-S01-G_近景_莺莺执花枝立门边.png',
    'S01-C17-P1': 'WM-S01-F_中景_让门迈步.png',
}
FACES = {
    'S01-C01-P1': ['头像_老夫人.jpg'], 'S01-C02-P1': ['头像_老夫人.jpg'],
    'S01-C03-P1': ['头像_老夫人.jpg'], 'S01-C04-P1': ['头像_老夫人.jpg'],
    'S01-C04-P2': ['头像_老夫人.jpg'], 'S01-C05-P1': ['头像_老夫人.jpg'],
    'S01-C06-P1': ['头像_老夫人.jpg'], 'S01-C07-P1': [], 'S01-C07-P2': [],
    'S01-C08-P1': [], 'S01-C09-P1': ['头像_老夫人.jpg'],
    'S01-C10-P1': ['头像_红娘.jpg'], 'S01-C11-P1': ['头像_老夫人.jpg'],
    'S01-C12-P1': ['头像_红娘.jpg'], 'S01-C13-P1': ['头像_红娘.jpg'],
    'S01-C14-P1': ['头像_崔莺莺.jpg', '头像_红娘.jpg'],
    'S01-C15-P1': ['头像_崔莺莺.jpg', '头像_红娘.jpg'],
    'S01-C16-P1': ['头像_崔莺莺.jpg'], 'S01-C16-P2': ['头像_崔莺莺.jpg'],
    'S01-C17-P1': ['头像_崔莺莺.jpg', '头像_红娘.jpg'],
}
ADOPTED = {
    'S01-C01-P1': 'D1_EP01_S01-C01-P1_首帧_02.jpg',
    'S01-C02-P1': 'D1_EP01_S01-C02-P1_首帧_01.jpg',
    'S01-C03-P1': 'D1_EP01_S01-C03-P1_首帧_01.jpg',
}

manifest = []
for sid in expected:
    pa = shots[sid]['pa']
    for tok in FORBIDDEN:
        assert tok not in pa, (sid, 'FORBIDDEN IN P-A', tok)
    prompt = pa + '\n\n' + HEAD + '\n\n' + TAIL
    assert prompt.count(HEAD) == 1 and prompt.count(TAIL) == 1, (sid, 'style lock not exactly once')
    refs = [str(WM_DIR / WM[sid]), str(MASTER)] + [str(FACE_DIR / f) for f in FACES[sid]]
    for p in refs:
        assert os.path.isfile(p), (sid, p)
    out = ADOPTED.get(sid, f'D1_EP01_{sid}_首帧_01.jpg')
    manifest.append({
        'shot': sid, 'src': shots[sid]['src'], 'src_line': shots[sid]['line'],
        'prompt': prompt, 'prompt_chars': len(prompt),
        'prompt_sha16': hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16],
        'refs': refs, 'out_path': str(OUT_D1 / out),
        'adopted_existing': sid in ADOPTED,
        'aspect': '16:9',
    })

todo = [m for m in manifest if not m['adopted_existing']]
groups = [todo[i:i + 3] for i in range(0, len(todo), 3)]
for gi, g in enumerate(groups, 1):
    L = []
    L.append(f"# 生图会话 · 开场指令 S01 批次 {gi}/{len(groups)} v2（干净围栏版，D1 EP01 首帧 · {len(g)} 张）\n")
    L.append("**本版仅修编译围栏污染，尚未批准执行任何生图。**\n")
    L.append("1. **Prompt 逐字** = 对应 Shot 节 `~~~~text` 代码块正文 → 空行 → `_ledger/style_lock_bright02.json` 的 `global_style_head`（1392 字符）→ 空行 → 同锁 `global_style_tail`（243 字符）。不改写、不增删、不重排、不缩句、不加其它覆盖行或 Aspect 行。\n")
    L.append("2. **参考图按 `ImagePaths` 顺序逐张传入**；`AspectRatio = \"16:9\"`。\n")
    for j, m in enumerate(g, 1):
        L.append(f"## Shot {chr(64+j)} · {m['shot']}\n")
        L.append(f"- 提示词来源：`EP01/drafts/{m['src']}` L{m['src_line']}｜拼接后字符数 {m['prompt_chars']}｜sha256 前16 `{m['prompt_sha16']}`\n")
        L.append("- `ImagePaths`（按序）：\n")
        for k, r in enumerate(m['refs'], 1):
            role = '白模结构态静帧' if k == 1 else ('正厅场母版' if k == 2 else '头像卡')
            L.append(f"  - Image {k}（{role}）：`{r}`\n")
        L.append(f"- 落图：`{m['out_path']}`\n\n")
        L.append("~~~~text\n" + m['prompt'] + "\n~~~~\n")
    p = PACK_DIR / f'S01_batch_{gi:02d}_v2.md'
    p.write_text('\n'.join(L), encoding='utf-8')

# compare with v1 manifest (read-only)
old = json.load(open(W / '_ledger' / '_tools' / 'd1_s01_manifest.json', encoding='utf-8'))
old_by = {s['shot']: s for s in old['shots']}
diff = []
for m in manifest:
    op = old_by[m['shot']]['prompt']
    suffix = '\n\n' + HEAD + '\n\n' + TAIL
    pa = shots[m['shot']]['pa']
    assert op.startswith(pa) and op.endswith(suffix), (m['shot'], 'unexpected contamination shape')
    junk = op[len(pa):-len(suffix)]
    assert m['prompt'] == pa + suffix, (m['shot'], 'clean prompt shape')
    diff.append({'shot': m['shot'], 'contam_chars': len(junk.strip()),
                 'fragment': repr(junk[:200]),
                 'old_sha16': old_by[m['shot']]['prompt_sha16'], 'new_sha16': m['prompt_sha16']})
report = {
    'version': 'v2', 'purpose': 'fixed Markdown closing fence; hard assertions; no generation',
    'total': len(manifest), 'contaminated_in_v1': sum(1 for d in diff if d['contam_chars'] > 0),
    'contam_chars_max': max(d['contam_chars'] for d in diff),
    'all_clean_v2': True,
    'diff': diff,
}
(W / '_ledger' / '_tools' / 'd1_s01_manifest_clean_v2.json').write_text(
    json.dumps({'adopted': ADOPTED, 'todo': [m['shot'] for m in todo], 'shots': manifest}, ensure_ascii=False, indent=1),
    encoding='utf-8')
(W / '_ledger' / '_tools' / 'd1_s01_fence_audit_v2.json').write_text(
    json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
print('CLEAN MANIFEST 20 shots, todo', len(todo), 'adopted', len(ADOPTED))
print('v1 contaminated', report['contaminated_in_v1'], '/20; max extra chars', report['contam_chars_max'])
for d in diff:
    if d['contam_chars']:
        print(' ', d['shot'], d['contam_chars'], d['fragment'][:100])
