# -*- coding: utf-8 -*-
"""Compile v4 group-3 rework pack (4 reverse shots) with tight medium Plate-D crop anchors.
Zero generation; reads v3 manifest, writes only v4 pack + v4 manifest under _ledger/.
"""
import json, hashlib
from pathlib import Path

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
D1 = W / '00_全剧' / 'drafts' / 'D1_EP01'
V3 = json.load(open(W / '_ledger' / '_tools' / 'd1_s01_p0_v3_manifest.json', encoding='utf-8'))
by = {s['shot']: s for s in V3['shots']}
LOCK = json.load(open(W / '_ledger' / 'style_lock_bright02.json', encoding='utf-8'))
PACK_DIR = W / '_ledger' / '生图会话_开场指令_S01_P0返工_v4'
PACK_DIR.mkdir(exist_ok=True)

CROP_STAND = D1 / 'Plate-D_中景站姿裁切_v1.jpg'
CROP_CHEST = D1 / 'Plate-D_中景胸高裁切_v1.jpg'
SHOTS = ['S01-C13-P1', 'S01-C14-P1', 'S01-C15-P1', 'S01-C17-P1']
for p in [CROP_STAND, CROP_CHEST]:
    assert p.is_file(), p

OLD_HEAD = "Image 1 = SCENE, CAMERA, DOORWAY & LIGHT LOCK (HIGHEST PRIORITY, Gate-0 frozen Plate-D)."
NEW_HEAD = ("Image 1 = SCENE, CAMERA, DOORWAY & LIGHT LOCK (HIGHEST PRIORITY, Gate-0 frozen Plate-D medium-shot crop). "
            "FRAMING LOCK: match Image 1's tight 28mm medium crop centred on the doorway — the doorway fills about "
            "half the frame width, the dark timber lintel sits near the top edge with only a sliver of golden valance, "
            "and the worn stone threshold plus the stone standing band sit near the bottom edge. Do NOT pull back to "
            "the full-room wide view of the uncropped Plate-D; the figures must fill about 55–65% of frame height.")
OLD_BLACK = "ONLY one lidless celadon teacup on the matriarch's black-lacquer table; NO covered jar, "
NEW_BLACK = ("On the matriarch's black-lacquer table in the A-camera group only: ONE lidless celadon teacup and NO "
             "covered jar there; the celadon vessels on the reverse-side black-lacquer table at screen left are "
             "Gate-0 approved and must be preserved exactly as in Gate-0 Plate-D; ")

out = []
for sid in SHOTS:
    body = by[sid]['prompt'].split('\n\nHorizontal 16:9')[0]
    assert OLD_HEAD in body and OLD_BLACK in body, sid
    crop = CROP_STAND if sid == 'S01-C13-P1' else CROP_CHEST
    body = body.replace(OLD_HEAD, NEW_HEAD).replace(OLD_BLACK, NEW_BLACK)
    if sid == 'S01-C13-P1':
        body = body.replace("three-quarter length, caught in a half-turn toward the inner room at screen left",
                            "three-quarter length filling about 55–65% of frame height, turned roughly 30 degrees "
                            "toward the inner room at screen left")
    else:
        body = body.replace("STANDING LOCK (Gate 0):", "FRAMING LOCK (chest-height medium shot): both women together "
                            "fill about 55–65% of frame height, waist-up to knee-up; no full-room wide view.\nSTANDING LOCK (Gate 0):")
    for tok in ('```', '~~~~', 'P-B', 'P-C', 'element2video', '干声', '.wav'):
        assert tok not in body, (sid, tok)
    prompt = body + '\n\n' + LOCK['global_style_head'] + '\n\n' + LOCK['global_style_tail']
    refs = [str(crop)] + by[sid]['refs'][1:]
    assert len(refs) <= 3
    out.append({'shot': sid, 'group': 3, 'prompt': prompt, 'prompt_chars': len(prompt),
                'prompt_sha16': hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16],
                'refs': refs, 'out_path': str(D1 / f'D1_EP01_{sid}_首帧_v4.jpg'),
                'aspect': '16:9', 'approved_by': None})

L = ["# 生图会话 · 开场指令 · EP01 S01 P0 返工 v4 · 反打组 4 张（中景裁切锚）\n",
     "用户 2026-12-27 15:12 已批准 P0 7 张返工。本组修正 v3 的景别过宽问题：Image 1 改用 Gate-0 冻结 Plate-D 的本地中景裁切（0 生成），强制 28mm 中景构图；保留全部场景／光向／站位／联卡纪律。\n",
     "## 通道与纪律\n",
     "1. Prompt 逐字使用各 Shot 节 `~~~~text` 代码块正文 → 空行 → `_ledger/style_lock_bright02.json` 的 `global_style_head` → 空行 → `global_style_tail`；不改写、不增删、不重排、不加其它覆盖行或 Aspect 行。代码块即最终输入。\n",
     "2. 参考图严格按 `ImagePaths` 顺序传入（每张 3 张）；`AspectRatio=\"16:9\"`，不升 2K。\n",
     "3. 通道按总控最新裁定执行；若走内置 `image-generator` 且遇 503 退避 2–5 分钟最多 3 次，遇 429 配额锁直接暂停并贴回原始报错全文，**禁止半路切 API**。\n",
     "4. 不覆盖任何已有文件；产物落指定 `v4` 文件名、草稿 `approved_by: null`、不进 `approved/`。\n",
     "5. 不要自判合格；逐 Shot 照实回报通道、原始报错或用量、传参核验（Prompt 字符数／sha 前16、`ImagePaths` 顺序与张数）、产物路径／尺寸／字节／sha256、客观画面（人物占画高比例、景别、左右站位、门窗／地毡／垂幔、光斑方位、地面砖型、有无文字）。完成后即止。\n"]
for j, m in enumerate(out, 1):
    L.append(f"## Shot {chr(64+j)} · {m['shot']}\n")
    L.append(f"- 拼接后字符数 {m['prompt_chars']}｜sha256 前16 `{m['prompt_sha16']}`\n")
    L.append("- `ImagePaths`（按序）：\n")
    for k, r in enumerate(m['refs'], 1):
        L.append(f"  - Image {k}：`{r}`\n")
    L.append(f"- 落图：`{m['out_path']}`\n\n")
    L.append("~~~~text\n" + m['prompt'] + "\n~~~~\n")
L.append("## 回报（逐 Shot 一节）\n通道 → 传参核验 → 产物信息 → 客观画面描述 → 原始报错或用量。\n")
p = PACK_DIR / 'P0_group3_v4.md'
p.write_text('\n'.join(L), encoding='utf-8')
(W / '_ledger' / '_tools' / 'd1_s01_p0_v4_manifest.json').write_text(
    json.dumps({'version': 'v4', 'scope': 'reverse group 4 shots (C13/C14/C15/C17)',
                'approval_base': 'user 2026-12-27 15:12 P0 7 rework; 15:30 Gate-0 crop anchors',
                'shots': out}, ensure_ascii=False, indent=1), encoding='utf-8')
print('V4', p.name, [m['shot'] for m in out])
for m in out:
    print(' ', m['shot'], m['prompt_chars'], m['prompt_sha16'])
