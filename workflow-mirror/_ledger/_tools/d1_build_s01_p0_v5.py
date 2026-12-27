# -*- coding: utf-8 -*-
"""Compile v5 group-3 rework pack (4 reverse shots): 55-60% full-body + stone-band feet lock.
Zero generation; local crops only; reads v4 manifest, writes v5 pack + v5 manifest.
"""
import json, hashlib
from pathlib import Path
from PIL import Image, ImageDraw

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
D1 = W / '00_全剧' / 'drafts' / 'D1_EP01'
WM = W / '00_全剧' / 'drafts' / 'C3_场景与道具' / 'renders_T4_EP01_S01逐镜白模'
V4 = json.load(open(W / '_ledger' / '_tools' / 'd1_s01_p0_v4_manifest.json', encoding='utf-8'))
by = {s['shot']: s for s in V4['shots']}
LOCK = json.load(open(W / '_ledger' / 'style_lock_bright02.json', encoding='utf-8'))
PACK_DIR = W / '_ledger' / '生图会话_开场指令_S01_P0返工_v5'
PACK_DIR.mkdir(exist_ok=True)

# 1) local 0-generation crops -------------------------------------------------
PLATE_D = D1 / 'Plate-D_EP01_正厅内门反打空景_v1.jpg'
CROP_V5 = D1 / 'Plate-D_石板站位裁切_v1.jpg'
im = Image.open(PLATE_D).convert('RGB')
assert im.size == (1344, 756), im.size
# 756x425 = exact 16:9; shows lintel+valance sliver, threshold y~472, stone band, rug end y~540 + 80px rug foreground
im.crop((294, 195, 1050, 620)).save(CROP_V5, quality=95)

POSE_CROPS = {
    'S01-C13-P1': (WM / 'WM-S01-D2_中景_红娘转身行礼.png', D1 / 'POSE-S01-D2_上半身姿态裁切_v1.png', (410, 120, 660, 470)),
    'S01-C14-P1': (WM / 'WM-S01-E_中景_门内莺莺红娘.png', D1 / 'POSE-S01-E_上半身姿态裁切_v1.png', (390, 115, 730, 480)),
    'S01-C15-P1': (WM / 'WM-S01-F_中景_让门迈步.png', D1 / 'POSE-S01-F_上半身姿态裁切_v1.png', (380, 110, 740, 480)),
    'S01-C17-P1': (WM / 'WM-S01-F_中景_让门迈步.png', D1 / 'POSE-S01-F_上半身姿态裁切_v1.png', (380, 110, 740, 480)),
}
for sid, (src, dst, box) in POSE_CROPS.items():
    src_im = Image.open(src)
    assert src_im.size[0] >= box[2] and src_im.size[1] >= box[3], (src, src_im.size, box)
    if not dst.is_file():
        src_im.convert('RGB').crop(box).save(dst)
    assert dst.is_file()

# 2) prompt transforms --------------------------------------------------------
SHOTS = ['S01-C13-P1', 'S01-C14-P1', 'S01-C15-P1', 'S01-C17-P1']
V4_HEAD_PREFIX = ("Image 1 = SCENE, CAMERA, DOORWAY & LIGHT LOCK (HIGHEST PRIORITY, Gate-0 frozen Plate-D medium-shot crop). "
                  "FRAMING LOCK: match Image 1's tight 28mm medium crop centred on the doorway — the doorway fills about "
                  "half the frame width, the dark timber lintel sits near the top edge with only a sliver of golden valance, "
                  "and the worn stone threshold plus the stone standing band sit near the bottom edge. Do NOT pull back to "
                  "the full-room wide view of the uncropped Plate-D; the figures must fill about 55–65% of frame height. ")
V5_HEAD_PREFIX = ("Image 1 = SCENE, CAMERA, DOORWAY & LIGHT LOCK (HIGHEST PRIORITY, Gate-0 frozen Plate-D standing-band crop). "
                  "FRAMING LOCK V5 (HARD): 28mm standing eye-level view centred on the doorway; dark timber lintel with a "
                  "sliver of golden valance near the top edge, worn stone threshold at about two-thirds frame height, bare "
                  "stone standing band just inside it, and the striped woven rug ending in the lower foreground closer to "
                  "the camera than the women's feet. Show every standing figure FULL-LENGTH head-to-toe at about 55–60% of "
                  "frame height (NEVER 70–80% oversized, NEVER 30–40% tiny wide shot); both pairs of feet must be clearly "
                  "visible on the bare stone band between the threshold and the rug end, with a strip of the rug visible "
                  "BELOW their feet. ")

V4_FRAME_LINE = ("FRAMING LOCK (chest-height medium shot): both women together fill about 55–65% of frame height, "
                 "waist-up to knee-up; no full-room wide view.")
V5_FRAME_LINE = ("FRAMING LOCK V5 (HARD): full head-to-toe figures at about 55–60% of frame height, both pairs of feet "
                 "clearly visible; no 70–80% oversized full-frame render, no 30–40% wide shot, no cropped legs.")

V4_STAND_LINE = ("STANDING LOCK (Gate 0): both women stand on the stone band between the threshold and the rug end, "
                 "one step inside the door; Cui Yingying at left of centre, Hongniang half a pace behind her at screen right; "
                 "never swap their left/right positions, never put them on the rug, never add a floor cup.")
V5_STAND_LINE = V4_STAND_LINE + (" BOTH pairs of feet must land on the bare stone band, NEVER on the striped rug; "
                                 "the rug lies closer to the camera than their shoes.")

V4_IMG3_A = ("Image 3 = POSE SILHOUETTE ONLY (LOWEST PRIORITY): take only the half-turn toward screen left with hands "
             "folded at the waist in a small bow; ignore the two large brown foreground blocks, the flat unlit grey fill "
             "and the mannequin colour.")
V5_IMG3_A = ("Image 3 = POSE SILHOUETTE ONLY (LOWEST PRIORITY, upper-body crop with floor and legs removed): take ONLY "
             "the half-turn toward screen left with hands folded at the waist in a small bow; IGNORE its scale, camera "
             "distance, framing, lighting, mannequin colour and any implied floor or foot position.")
V4_IMG3_B = ("Image 3 = POSE SILHOUETTE ONLY (LOWEST PRIORITY): take only the two-figure blocking and the maid's stance; "
             "ignore the two large brown foreground blocks, the flat unlit grey fill and the mannequin colours.")
V5_IMG3_B = ("Image 3 = POSE SILHOUETTE ONLY (LOWEST PRIORITY, upper-body crop with floor and legs removed): take ONLY "
             "the two-figure shoulder blocking and the maid's stance; IGNORE its scale, camera distance, framing, "
             "lighting, mannequin colours and any implied floor or foot position.")

out = []
for sid in SHOTS:
    body = by[sid]['prompt'].split('\n\nHorizontal 16:9')[0]
    assert V4_HEAD_PREFIX in body, sid
    body = body.replace(V4_HEAD_PREFIX, V5_HEAD_PREFIX)
    if sid == 'S01-C13-P1':
        old = ("three-quarter length filling about 55–65% of frame height, turned roughly 30 degrees "
               "toward the inner room at screen left")
        assert old in body, sid
        body = body.replace(old, ("full-length head-to-toe figure filling about 55–60% of frame height, both feet on "
                                  "the bare stone band between the threshold and the rug end and never on the rug, turned "
                                  "roughly 30 degrees toward the inner room at screen left"))
        assert V4_IMG3_A in body, sid
        body = body.replace(V4_IMG3_A, V5_IMG3_A)
    else:
        assert V4_FRAME_LINE in body and V4_STAND_LINE in body and V4_IMG3_B in body, sid
        body = body.replace(V4_FRAME_LINE, V5_FRAME_LINE).replace(V4_STAND_LINE, V5_STAND_LINE).replace(V4_IMG3_B, V5_IMG3_B)
    for tok in ('```', '~~~~', 'P-B', 'P-C', 'element2video', '干声', '.wav'):
        assert tok not in body, (sid, tok)
    prompt = body + '\n\n' + LOCK['global_style_head'] + '\n\n' + LOCK['global_style_tail']
    refs = [str(CROP_V5), by[sid]['refs'][1], str(POSE_CROPS[sid][1])]
    assert len(refs) == 3 and all(Path(r).is_file() for r in refs)
    out.append({'shot': sid, 'group': 3, 'prompt': prompt, 'prompt_chars': len(prompt),
                'prompt_sha16': hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16],
                'refs': refs, 'out_path': str(D1 / f'D1_EP01_{sid}_首帧_v5.jpg'),
                'aspect': '16:9', 'approved_by': None})

L = ["# 生图会话 · 开场指令 · EP01 S01 P0 返工 v5 · 反打组 4 张（55–60% 全身＋石板站位）\n",
     "用户 2026-12-27 18:15 明确批准「v5 重出四张」，修正 v4 景别 72–79% 过满与莺莺双脚落地毡违反 Gate 0 石板空带锁定。全部本地裁切 0 生成。\n",
     "## 通道与纪律\n",
     "1. Prompt 逐字使用各 Shot 节 `~~~~text` 代码块正文 → 空行 → `_ledger/style_lock_bright02.json` 的 `global_style_head` → 空行 → `global_style_tail`；不改写、不增删、不重排、不加其它覆盖行或 Aspect 行。代码块即最终输入。\n",
     "2. 参考图严格按 `ImagePaths` 顺序传入（每张 3 张）；`AspectRatio=\"16:9\"`，不升 2K。Image 1 = Gate-0 Plate-D 石板站位裁切（最高权威）；Image 2 = 单人头像／双人 2 合 1 联卡（仅身份与服装）；Image 3 = 白模上半身姿态裁切（仅肩转与手势，不含地面与腿部尺度）。\n",
     "3. 通道按内置 `image-generator`；遇 503 退避 2–5 分钟最多 3 次，遇 429 配额锁直接暂停并贴回原始报错全文，**禁止半路切 API**。\n",
     "4. 不覆盖任何已有文件；产物落指定 `v5` 文件名、草稿 `approved_by: null`、不进 `approved/`。\n",
     "5. 不要自判合格；逐 Shot 照实回报通道、原始报错或用量、传参核验（Prompt 字符数／sha 前16、`ImagePaths` 顺序与张数）、产物路径／尺寸／字节／sha256、客观画面（人物占画高比例、是否全身可见双脚、左右站位、双脚是否落石板带而非地毡、门窗／地毡／垂幔、光斑方位、地面砖型、有无文字）。完成后即止。\n"]
for j, m in enumerate(out, 1):
    L.append(f"## Shot {chr(64+j)} · {m['shot']}\n")
    L.append(f"- 拼接后字符数 {m['prompt_chars']}｜sha256 前16 `{m['prompt_sha16']}`\n")
    L.append("- `ImagePaths`（按序）：\n")
    for k, r in enumerate(m['refs'], 1):
        L.append(f"  - Image {k}：`{r}`\n")
    L.append(f"- 落图：`{m['out_path']}`\n\n")
    L.append("~~~~text\n" + m['prompt'] + "\n~~~~\n")
L.append("## 回报（逐 Shot 一节）\n通道 → 传参核验 → 产物信息 → 客观画面描述 → 原始报错或用量。\n")
p = PACK_DIR / 'P0_group3_v5.md'
p.write_text('\n'.join(L), encoding='utf-8')
(W / '_ledger' / '_tools' / 'd1_s01_p0_v5_manifest.json').write_text(
    json.dumps({'version': 'v5', 'scope': 'reverse group 4 shots (C13/C14/C15/C17)',
                'approval_base': 'user 2026-12-27 18:15 v5 rework of 4 v4 frames; Gate-0 stone-band standing lock',
                'shots': out}, ensure_ascii=False, indent=1), encoding='utf-8')
pack = p.read_text(encoding='utf-8')
assert pack.count('~~~~text\n') == 4
assert sum(1 for ln in pack.splitlines() if ln.strip() == '~~~~') == 4
print('V5', p.name, [m['shot'] for m in out])
for m in out:
    print(' ', m['shot'], m['prompt_chars'], m['prompt_sha16'])
