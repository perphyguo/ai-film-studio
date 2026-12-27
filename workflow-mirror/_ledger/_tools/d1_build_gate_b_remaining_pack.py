# -*- coding: utf-8 -*-
"""Build combined 5-shot Gate B remaining instruction pack (zero generation).
Uses exact P_A_body + style lock from frozen Gate A manifest; writes only _ledger/.
"""
import json, hashlib
from pathlib import Path

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
D1 = W / '00_全剧' / 'drafts' / 'D1_EP01'
M = json.load(open(W / '_ledger' / '_tools' / 'd1_s01_restructure_v2_manifest.json', encoding='utf-8'))
LOCK = json.load(open(W / '_ledger' / 'style_lock_bright02.json', encoding='utf-8'))
SHOTS = ['S01-C02-P1b', 'S01-C03b-P1', 'S01-C04-P1b', 'S01-C04-P2b', 'S01-C07-P2']
by = {s['shot']: s for s in M['shots']}

L = ["# 生图会话 · 开场指令 · Gate B 余下 5 张新首帧（内置免费通道）\n",
     "用户 2026-12-27 18:15 明确授权「内置出 5 张」。Plate-Coffin（S01-C04-P1a）已冻结，本包仅含余下 5 张；全部 Prompt 逐字取自 Gate A 已复核 manifest，仅走内置 image-generator，0 光豆。\n",
     "## 通道与纪律\n",
     "1. Prompt 逐字使用各 Shot 节 `~~~~text` 代码块正文（已含 `global_style_head` 与 `global_style_tail`），不改写、不增删、不重排、不加其它覆盖行或 Aspect 行。代码块即最终输入。\n",
     "2. 参考图按 `ImagePaths` 顺序传入（每张 ≤2 张）；`AspectRatio=\"16:9\"`，不升 2K。\n",
     "3. 仅内置 `image-generator`；遇 503 退避 2–5 分钟最多重试 3 次，遇 429 配额锁直接暂停并贴回原始报错全文，**禁止半路切 API**。\n",
     "4. 不覆盖任何已有文件；产物落指定文件名、草稿 `approved_by: null`、不进 `approved/`；0 张旧片 9:16 抽帧进参考链。\n",
     "5. 不要自判合格；逐 Shot 照实回报通道、原始报错或用量、传参核验（Prompt 字符数／sha 前16、`ImagePaths` 顺序与张数）、产物路径／尺寸／字节／sha256、客观画面（角色身份与服装、是否露正脸、场景与光向、有无正厅串场物／明火／文字）。完成后即止。\n"]
out = []
for j, sid in enumerate(SHOTS, 1):
    s = by[sid]
    prompt = s['P_A_body'] + '\n\n' + LOCK['global_style_head'] + '\n\n' + LOCK['global_style_tail']
    assert len(prompt) == s['prompt_chars'], sid
    sha = hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16]
    assert sha == s['prompt_sha16'], sid
    refs = [str(W / r) if not Path(r).is_absolute() else r for r in s['refs']]
    assert len(refs) <= 2 and all(Path(r).is_file() for r in refs), (sid, refs)
    out_path = str(D1 / f'D1_EP01_{sid}_首帧_v1.jpg')
    assert not Path(out_path).exists(), out_path
    L.append(f"## Shot {chr(64+j)} · {sid}\n")
    L.append(f"- 拼接后字符数 {len(prompt)}｜sha256 前16 `{sha}`\n")
    L.append("- `ImagePaths`（按序）：\n")
    for k, r in enumerate(refs, 1):
        L.append(f"  - Image {k}：`{r}`\n")
    L.append(f"- 落图：`{out_path}`\n\n")
    L.append("~~~~text\n" + prompt + "\n~~~~\n")
    out.append({'shot': sid, 'prompt_chars': len(prompt), 'prompt_sha16': sha,
                'refs': refs, 'out_path': out_path, 'aspect': '16:9', 'approved_by': None})
L.append("## 回报（逐 Shot 一节）\n通道 → 传参核验 → 产物信息 → 客观画面描述 → 原始报错或用量。\n")
pack = W / '_ledger' / '生图会话_开场指令_GateB_余下5张_v1.md'
pack.write_text('\n'.join(L), encoding='utf-8')
(W / '_ledger' / '_tools' / 'gate_b_remaining_v1_manifest.json').write_text(
    json.dumps({'version': 'GateB_remaining_v1', 'approval': 'user 2026-12-27 18:15 builtin 5 new first frames',
                'base': 'd1_s01_restructure_v2_manifest.json (Gate A)', 'shots': out}, ensure_ascii=False, indent=1),
    encoding='utf-8')
txt = pack.read_text(encoding='utf-8')
assert txt.count('~~~~text\n') == 5
assert sum(1 for ln in txt.splitlines() if ln.strip() == '~~~~') == 5
print('GATE_B_PACK', pack.name, [m['shot'] for m in out])
for m in out:
    print(' ', m['shot'], m['prompt_chars'], m['prompt_sha16'], 'refs', len(m['refs']))
