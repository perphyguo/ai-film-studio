# -*- coding: utf-8 -*-
"""Extract S01 20 P-A first-frame prompts from D3 three batches and build Gemini 生图会话 instruction packs.
Zero generation; only writes draft instruction .md files + manifest JSON under _ledger/.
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
PACK_DIR = W / '_ledger' / '生图会话_开场指令_S01_批次'
PACK_DIR.mkdir(exist_ok=True)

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
            for j in range(i + 1, min(i + 6, len(lines))):
                if lines[j].strip() == '```text' or lines[j].strip() == '~~~~text':
                    fence = lines[j].strip()
                    k = j + 1; buf = []
                    while k < len(lines) and lines[k].strip() != fence:
                        buf.append(lines[k]); k += 1
                    shots[cur]['pa'] = '\n'.join(buf).strip()
                    break

# expected S01 20 clips in D2 order
expected = [
    'S01-C01-P1', 'S01-C02-P1', 'S01-C03-P1', 'S01-C04-P1', 'S01-C04-P2',
    'S01-C05-P1', 'S01-C06-P1', 'S01-C07-P1', 'S01-C07-P2', 'S01-C08-P1',
    'S01-C09-P1', 'S01-C10-P1', 'S01-C11-P1', 'S01-C12-P1', 'S01-C13-P1',
    'S01-C14-P1', 'S01-C15-P1', 'S01-C16-P1', 'S01-C16-P2', 'S01-C17-P1',
]
assert all(s in shots and shots[s]['pa'] for s in expected), [s for s in expected if s not in shots or not shots[s]['pa']]

# reference mapping per shot (from D3 §1/§3.4/§6.2, verified against on-disk files)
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
# adopted drafts from 2026-12-25 (do not regenerate)
ADOPTED = {
    'S01-C01-P1': 'D1_EP01_S01-C01-P1_首帧_02.jpg',
    'S01-C02-P1': 'D1_EP01_S01-C02-P1_首帧_01.jpg',
    'S01-C03-P1': 'D1_EP01_S01-C03-P1_首帧_01.jpg',
}

manifest = []
for sid in expected:
    pa = shots[sid]['pa']
    prompt = pa + '\n\n' + HEAD + '\n\n' + TAIL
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

# write per-shot instruction packs in groups of 3 (17 needed shots)
todo = [m for m in manifest if not m['adopted_existing']]
groups = [todo[i:i + 3] for i in range(0, len(todo), 3)]
for gi, g in enumerate(groups, 1):
    L = []
    L.append(f"# 生图会话 · 开场指令 S01 批次 {gi}/{len(groups)}（D1 EP01 首帧 · {len(g)} 张）\n")
    L.append("你是西厢记 21 集工作流的生成执行方。本批做 **%d 张** EP01《佛殿惊艳》S01 崔寓正厅·晨 D1 写实首帧，每张各调 1 次 `image-generator` 子代理的 `generate_image`（共 %d 次）。产物名见各 Shot 节，**逐字按指定文件名复制/命名落盘**到 `00_全剧/drafts/D1_EP01/`（草稿，`approved_by: null`，不进 `approved/`）。**禁止改动或覆盖任何已有文件**。\n" % (len(g), len(g)))
    L.append("## 输入与纪律（每张相同）\n")
    L.append("1. **Prompt 逐字** = 对应 Shot 节 `~~~~text` 代码块正文 → 空行 → `_ledger/style_lock_bright02.json` 的 `global_style_head`（1392 字符）→ 空行 → 同锁 `global_style_tail`（243 字符）。不改写、不增删、不重排、不缩句、不加其它覆盖行或 Aspect 行。\n")
    L.append("2. **参考图按 `ImagePaths` 顺序逐张传入**：Image 1 = 本镜白模结构态静帧（构图／机位／比例／光第一权威）；Image 2 = 正厅场母版（只取材质与陈设，不取构图）；Image 3（及 4）= 说话／情绪主体头像卡。每张的绝对路径见各 Shot 节。\n")
    L.append("3. `AspectRatio = \"16:9\"`。画幅以 16:9 为准，不升 2K。\n")
    L.append("4. **通道（用户 2026-12-27 12:26 已授权按 L2 规则切 API）**：每张先走内置 `image-generator`；只有内置返回**不可用类原始报错**（HTTP 429／5h 冷却／quota／HTTP 503 等）才读 `_ledger/API_回退包_v1.md`，把**本批剩余张数**按可用性规则走 API（`aspect_ratio=\"16:9\"`、`image_size=\"1K\"`、同序 `ref_images`），并把切换记录（时间／原始报错全文／已完成与剩余张数／授权依据＝用户 12-27 12:26 批准 L2／切换后模型与档位）追加到 `_ledger/生图路由账本.md`。**不得**为审美／提速／升档提前切 API；若内置一次成功，下一张仍走内置；下一批重新从内置试。\n")
    L.append("5. 不要自判合格；每张照实回报客观画面：人数、人物在画面中的位置占比、陈设、光向、有无文字／穿帮、画幅与尺寸。\n")
    for j, m in enumerate(g, 1):
        L.append(f"## Shot {chr(64+j)} · {m['shot']}\n")
        L.append(f"- 提示词来源：`EP01/drafts/{m['src']}` L{m['src_line']}｜拼接后字符数 {m['prompt_chars']}｜sha256 前16 `{m['prompt_sha16']}`\n")
        L.append("- `ImagePaths`（按序）：\n")
        for k, r in enumerate(m['refs'], 1):
            role = '白模结构态静帧' if k == 1 else ('正厅场母版' if k == 2 else '头像卡')
            L.append(f"  - Image {k}（{role}）：`{r}`\n")
        L.append(f"- 落图：`{m['out_path']}`\n\n")
        L.append("~~~~text\n" + m['prompt'] + "\n~~~~\n")
    L.append("## 回报（逐 Shot 一节）\n")
    L.append("通道（内置／是否切 API）→ 实际传参核验（Prompt 拼接后字符数／sha 前16、`ImagePaths` 顺序与张数、`ImageName`）→ 产物路径／尺寸／字节／sha256 → 用量或原始报错全文 → 客观画面说明。完成后即止。\n")
    p = PACK_DIR / f'S01_batch_{gi:02d}.md'
    p.write_text('\n'.join(L), encoding='utf-8')
    print('PACK', p.name, 'shots', [m['shot'] for m in g], 'chars', len('\n'.join(L)))

(W / '_ledger' / '_tools' / 'd1_s01_manifest.json').write_text(
    json.dumps({'adopted': ADOPTED, 'todo': [m['shot'] for m in todo], 'shots': manifest}, ensure_ascii=False, indent=1),
    encoding='utf-8')
print('MANIFEST 20 shots, todo', len(todo), 'adopted', len(ADOPTED))
