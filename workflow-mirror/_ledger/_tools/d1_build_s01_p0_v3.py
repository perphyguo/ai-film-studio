# -*- coding: utf-8 -*-
"""Compile 7 P0 rework instruction packs (v3) using Gate-0 frozen Plate-D + star anchors + 2-in-1 card.
Zero generation; writes only _ledger/ packs and manifest.
"""
import json, re, hashlib, os
from pathlib import Path

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
D1 = W / '00_全剧' / 'drafts' / 'D1_EP01'
FD = W / '00_全剧' / 'drafts' / 'C3_场景与道具' / 'face_refs'
WM = W / '00_全剧' / 'drafts' / 'C3_场景与道具' / 'renders_T4_EP01_S01逐镜白模'
LOCK = json.load(open(W / '_ledger' / 'style_lock_bright02.json', encoding='utf-8'))
HEAD, TAIL = LOCK['global_style_head'], LOCK['global_style_tail']
CLEAN = {s['shot']: s for s in json.load(open(W / '_ledger' / '_tools' / 'd1_s01_manifest_clean_v2.json', encoding='utf-8'))['shots']}
PACK_DIR = W / '_ledger' / '生图会话_开场指令_S01_P0返工_v3'
PACK_DIR.mkdir(exist_ok=True)

PLATE_D = D1 / 'Plate-D_EP01_正厅内门反打空景_v1.jpg'
ANCHOR_A = D1 / 'D1_EP01_S01-C01-P1_首帧_02.jpg'
ANCHOR_C = D1 / 'D1_EP01_S01-C07-P1_首帧_01.jpg'
CARD_2IN1 = D1 / '联卡_崔莺莺_红娘_v1.jpg'
FACE_OLD = FD / '头像_老夫人.jpg'
FACE_HN = FD / '头像_红娘.jpg'
WM_C = WM / 'WM-S01-C_特写_指尖与盏边.png'
WM_D2 = WM / 'WM-S01-D2_中景_红娘转身行礼.png'
WM_E = WM / 'WM-S01-E_中景_门内莺莺红娘.png'
WM_F = WM / 'WM-S01-F_中景_让门迈步.png'

for p in [PLATE_D, ANCHOR_A, ANCHOR_C, CARD_2IN1, FACE_OLD, FACE_HN, WM_C, WM_D2, WM_E, WM_F]:
    assert p.is_file(), p

BLACK = ("ONLY one lidless celadon teacup on the matriarch's black-lacquer table; "
         "NO covered jar, NO cup on the floor, NO extra tables, NO low tea tables, "
         "NO floor cushions, NO brass lamp stands, NO small blue-grey brick floor, "
         "NO wall lanterns, NO people other than those specified, NO text, NO subtitles, NO watermark, NO borders.")

PLATE_D_LOCK = ("Image 1 = SCENE, CAMERA, DOORWAY & LIGHT LOCK (HIGHEST PRIORITY, Gate-0 frozen Plate-D). "
                "Inherit exactly: the centred rectangular dark timber doorway with two leaves swung fully open "
                "flat against the wall, the pale inner door panel beyond the right jamb, the worn stone threshold "
                "and bright sunlit courtyard with pale plaster wall and grey tile eaves; ivory lime-washed plaster "
                "with earth-red dado, exposed dark timber beams with continuous golden draped valances, large "
                "square weathered stone flagstones, the single long striped woven rug in ochre/rust/indigo bands "
                "ending about 9% of frame height before the threshold, the edge of one dark black-lacquer table "
                "with celadon vessels at screen left; the single low morning sun from the east latticed window "
                "now off-frame at screen left casting one soft lattice patch toward the left, and cool courtyard "
                "daylight rimming the doorway; clean transparent warm-grey shadows, no artificial fill or lamp.")


def mapping_of(sid, identity_map):
    pa = CLEAN[sid]['prompt'].split('\n\nHorizontal 16:9')[0]
    m = re.search(r'Mapping: (.*?)(?=\n\nScene and light|\nScene and light)', pa, re.S)
    assert m, sid
    txt = m.group(1).strip()
    for a, b in identity_map.items():
        txt = txt.replace(a, b)
    for a, b in [
        ('the deep-purple figure seated upright', 'the widowed matriarch of sixty seated upright'),
        ('the coral-red figure, three-quarter length, at centre', 'the maidservant of seventeen, three-quarter length, at centre'),
        ('the ivory figure at left of centre', 'the young noblewoman of nineteen at left of centre'),
        ('the coral figure half a pace behind her shoulder at screen right', 'the maidservant of seventeen half a pace behind her shoulder at screen right'),
        ('The coral figure at screen right', 'The maidservant of seventeen at screen right'),
    ]:
        txt = txt.replace(a, b)
    assert 'mannequin' not in txt.lower() and 'deep-purple figure' not in txt and 'ivory figure' not in txt and 'coral figure' not in txt, (sid, txt[:200])
    return txt


def moment_of(sid):
    pa = CLEAN[sid]['prompt'].split('\n\nHorizontal 16:9')[0]
    m = re.search(r'Moment: (.*)$', pa, re.S)
    assert m, sid
    return m.group(1).strip()


SPECS = {}

SPECS['S01-C08-P1'] = {
    'group': 1, 'out': f'D1_EP01_S01-C08-P1_首帧_v3.jpg',
    'refs': [ANCHOR_C, WM_C],
    'priority': (
        "Image 1 = SCENE, CAMERA, LIGHT & HAND-CUP LOCK (HIGHEST PRIORITY, verified C07-P1 anchor). "
        "Inherit exactly: the 55mm table-height extreme close-up, the polished black-lacquer table edge, "
        "the single lidless celadon cup at its locked position, the RIGHT hand of the matriarch entering from "
        "screen left with one deep-purple crane-brocade cuff at the left edge, the striped woven rug and large "
        "square stone flagstones far out of focus behind, and warm low morning sun from screen right laying a "
        "soft bright edge along the knuckles and the celadon rim with the rest of the lacquer in warm-grey shade.\n"
        "Image 2 = FINGERTIP POSE SILHOUETTE ONLY (LOWEST PRIORITY): take only the fingertip contact at the "
        "cup rim; ignore the flat unlit mannequin colours and absence of real shadows.\n"
        "CONFLICT RULE: Image 1 is the absolute authority for scene, camera, light, left/right hand and cup; "
        "Image 2 contributes fingertip placement only."),
    'camera': (
        "KEEP UNCHANGED from Image 1: camera position and 55mm crop, table edge, the single lidless celadon "
        "cup, the RIGHT hand only (never the left hand), the deep-purple crane-brocade cuff at screen left, "
        "warm low morning sun from screen right, one sun only, no fill.\n"
        "CHANGE ONLY: the index and middle fingertips have just come to rest lightly on the rim of the celadon "
        "cup; a faint thread of steam rises from the tea."),
    'mapping': "The hand is the RIGHT hand of the widowed matriarch of sixty, a woman's hand of sixty with fine dry skin and neatly kept nails; only the wrist and one cuff of deep purple crane-brocade appear, nothing else of her is in frame.",
    'moment': moment_of('S01-C08-P1').split('. No text')[0] + '.',
}

A_LOCK = (
    "Image 1 = SCENE, CAMERA, LIGHT & CHARACTER LOCK (HIGHEST PRIORITY, verified A camera anchor). "
    "Inherit exactly: the 35mm medium shot slightly low on the matriarch's own side, the four-panel floral "
    "screen filling the central background, the round-backed folding chair and black-lacquer table, ivory "
    "lime-washed plaster with earth-red dado, large square stone flagstones and the striped woven rug, the "
    "matriarch's seat, upright scale, facing, silver-streaked high bun with dark jade pin and gold hairpin, "
    "deep purple and dark bronze crane-brocade robe under a dark sleeveless overcoat, and warm low morning "
    "sun from screen right across her cheek and the tabletop with clean transparent warm-grey shade on the "
    "screen side and left of frame. IGNORE the covered jar and extra lidded bowl on Image 1's table: only "
    "ONE lidless celadon teacup is permitted.\n"
    "Image 2 = FACE IDENTITY LOCK ONLY (LOWEST PRIORITY): take only the face identity of the sixty-year-old "
    "widowed matriarch; ignore its background, lighting, pose and costume.\n"
    "CONFLICT RULE: Image 1 is the absolute authority for scene, camera, light, costume and composition; "
    "Image 2 supplies face identity only."
)
A_INVARIANT = (
    "KEEP UNCHANGED from Image 1: camera angle and medium-shot crop, four-panel screen, chair, table, "
    "the matriarch's upright seated position and scale, costume and hairstyle, warm low morning sun from "
    "screen right, one sun only, no fill, no frontal flash.\n"
    "CHANGE ONLY: the tabletop shows exactly one lidless celadon teacup (remove Image 1's covered jar and "
    "lidded bowl), and the head/gaze/mouth phase stated below. Do not widen the frame or add roof beams, "
    "window lattice or doorway in frame."
)

SPECS['S01-C09-P1'] = {
    'group': 2, 'out': f'D1_EP01_S01-C09-P1_首帧_v3.jpg',
    'refs': [ANCHOR_A, FACE_OLD],
    'priority': A_LOCK, 'camera': A_INVARIANT,
    'mapping': mapping_of('S01-C09-P1', {'face: image 3': 'face: Image 2'}),
    'moment': moment_of('S01-C09-P1'),
}
SPECS['S01-C11-P1'] = {
    'group': 2, 'out': f'D1_EP01_S01-C11-P1_首帧_v3.jpg',
    'refs': [ANCHOR_A, FACE_OLD],
    'priority': A_LOCK, 'camera': A_INVARIANT,
    'mapping': mapping_of('S01-C11-P1', {'face: image 3': 'face: Image 2'}),
    'moment': moment_of('S01-C11-P1'),
}

D_BASE = PLATE_D_LOCK + "\n"

SPECS['S01-C13-P1'] = {
    'group': 3, 'out': f'D1_EP01_S01-C13-P1_首帧_v3.jpg',
    'refs': [PLATE_D, FACE_HN, WM_D2],
    'priority': D_BASE + (
        "Image 2 = CHARACTER IDENTITY & COSTUME LOCK ONLY (middle priority): the maidservant of seventeen, "
        "round face with dimples, a small dark mole on her right earlobe (screen left), twin top-buns tied with "
        "red silk ribbons and a thin fringe, coral-orange-red brocade short jacket over a cream pleated skirt "
        "with an embroidered sachet at the waist; ignore its background, pose and lighting.\n"
        "Image 3 = POSE SILHOUETTE ONLY (LOWEST PRIORITY): take only the half-turn toward screen left with "
        "hands folded at the waist in a small bow; ignore the two large brown foreground blocks, the flat "
        "unlit grey fill and the mannequin colour.\n"
        "CONFLICT RULE: Image 1 is the absolute authority for scene, camera, doorway, furnishing and light; "
        "Image 2 for face and costume only; Image 3 for pose silhouette only."),
    'camera': (
        "KEEP UNCHANGED from Image 1: 28mm standing eye-level medium shot looking toward the inner doorway, "
        "the exact doorway/valances/plaster/wall/flagstone/rug/table of Plate-D, the rug ending before the "
        "threshold, the light from screen left and cool courtyard rim.\n"
        "CHANGE ONLY: place the maidservant alone at centre in the doorway, standing on the stone band "
        "between the threshold and the rug end, three-quarter length, caught in a half-turn toward the inner "
        "room at screen left, hands folded at her waist in a small bow, eyes lowered, lips closed. Exactly "
        "one person in frame; no additional furniture, no rug extension, no floor cup."),
    'mapping': "She is the maidservant of seventeen (face and costume: Image 2), with a small dark mole on her right earlobe (screen left).",
    'moment': moment_of('S01-C13-P1'),
}

CARD_LOCK = (
    "Image 2 = 2-IN-1 CHARACTER IDENTITY LOCK (middle priority): LEFT half of Image 2 = the young noblewoman "
    "of nineteen (Cui Yingying, oval face, long narrow single-lidded eyes with slightly drooping outer corners, "
    "a small light-brown mole under her left eye (screen right), high cloud chignon with white jade hairpin and "
    "pearl-tassel buyao, ivory-white and champagne-gold chest-high ruqun with sheer silk shawl); RIGHT half of "
    "Image 2 = her maidservant of seventeen (Hongniang, round face with dimples, a small dark mole on her "
    "right earlobe (screen left), twin top-buns tied with red silk ribbons, coral-orange-red brocade short "
    "jacket over cream pleated skirt with embroidered sachet). LEFT half is ALWAYS Cui Yingying and RIGHT half "
    "is ALWAYS Hongniang; ignore the grey studio background and flat frontal lighting of Image 2.\n"
)

DOUBLE_INVARIANT = (
    "KEEP UNCHANGED from Image 1: the exact doorway, valances, ivory plaster with earth-red dado, large square "
    "stone flagstones, striped woven rug ending about 9% of frame height before the threshold, the edge of the "
    "left black-lacquer table with celadon vessels, and the light—cool morning daylight from the open door "
    "behind them rimming their shoulders, room side in clean warm-grey shade, one soft window patch on the "
    "floor toward screen left, no lamp, no fill.\n"
    "CAMERA: 28mm equivalent at chest height inside the room looking back at the doorway; use Image 1's "
    "doorway position, structure and light only, cropping vertically to chest-height framing—never invent "
    "a different doorway.\n"
    "STANDING LOCK (Gate 0): both women stand on the stone band between the threshold and the rug end, one "
    "step inside the door; Cui Yingying at left of centre, Hongniang half a pace behind her at screen right; "
    "never swap their left/right positions, never put them on the rug, never add a floor cup."
)

for sid, wm in [('S01-C14-P1', WM_E), ('S01-C15-P1', WM_F), ('S01-C17-P1', WM_F)]:
    SPECS[sid] = {
        'group': 3, 'out': f'D1_EP01_{sid}_首帧_v3.jpg',
        'refs': [PLATE_D, CARD_2IN1, wm],
        'priority': D_BASE + CARD_LOCK + (
            "Image 3 = POSE SILHOUETTE ONLY (LOWEST PRIORITY): take only the two-figure blocking and the "
            "maid's stance; ignore the two large brown foreground blocks, the flat unlit grey fill and the "
            "mannequin colours.\n"
            "CONFLICT RULE: Image 1 is absolute for scene, camera, doorway, furnishing and light; Image 2 "
            "only for the two women's face, hair and costume; Image 3 only for blocking."),
        'camera': DOUBLE_INVARIANT,
        'mapping': mapping_of(sid, {'face: image 3': 'face: LEFT half of Image 2', 'face: image 4': 'face: RIGHT half of Image 2'}),
        'moment': moment_of(sid),
    }

ORDER = ['S01-C08-P1', 'S01-C09-P1', 'S01-C11-P1', 'S01-C13-P1', 'S01-C14-P1', 'S01-C15-P1', 'S01-C17-P1']
FORBIDDEN = ('```', '~~~~', 'P-B', 'P-C', 'element2video', '干声', '.wav')
manifest = []
for sid in ORDER:
    s = SPECS[sid]
    assert len(s['refs']) <= 3, (sid, len(s['refs']))
    body = ("IMAGE PRIORITY DECLARATION (HIGHEST TO LOWEST):\n" + s['priority'] + "\n\n"
            + s['camera'] + "\n\n"
            + "Character mapping: " + s['mapping'] + "\n\n"
            + "Moment: " + s['moment'] + "\n\n"
            + "PROP BLACKLIST: " + BLACK)
    for tok in FORBIDDEN:
        assert tok not in body, (sid, tok)
    prompt = body + '\n\n' + HEAD + '\n\n' + TAIL
    assert prompt.count(HEAD) == 1 and prompt.count(TAIL) == 1
    manifest.append({'shot': sid, 'group': s['group'], 'prompt': prompt,
                     'prompt_chars': len(prompt), 'prompt_sha16': hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16],
                     'refs': [str(p) for p in s['refs']], 'out_path': str(D1 / s['out']),
                     'adopted_existing': False, 'aspect': '16:9', 'approved_by': None})

for g in sorted(set(m['group'] for m in manifest)):
    gm = [m for m in manifest if m['group'] == g]
    L = [f"# 生图会话 · 开场指令 · EP01 S01 P0 返工 v3 · 同机位组 {g}（{len(gm)} 张）\n",
         "用户 2026-12-27 15:12 已明确批准 P0 7 张返工。本组为**同机位组调度单元**，全部走内置 `image-generator`（参考图均 ≤3 张，100% 适配内置）。\n",
         "## 通道与纪律\n",
         "1. Prompt 逐字使用各 Shot 节 `~~~~text` 代码块正文 → 空行 → `_ledger/style_lock_bright02.json` 的 `global_style_head` → 空行 → `global_style_tail`；不改写、不增删、不重排、不加其它覆盖行或 Aspect 行。代码块即最终输入，执行方不得再拼接。\n",
         "2. 参考图严格按 `ImagePaths` 顺序传入；`AspectRatio=\"16:9\"`，不升 2K。\n",
         "3. **同机位组连续执行、禁止半路切 API**：遇内置 HTTP 503/429 等不可用类原始报错，退避 2–5 分钟后重试，最多 3 次；仍失败则**暂停本组并回报原始报错全文**，不得因单张报错把本组剩余张数半路切往 API。仅内置持续不可用时才由总控另行裁定整组切换并重新过组内验收。\n",
         "4. 不覆盖任何已有文件；产物落指定 `v3` 文件名、草稿 `approved_by: null`、不进 `approved/`。\n",
         "5. 不要自判合格；逐 Shot 照实回报通道、原始报错或用量、传参核验（Prompt 字符数／sha 前16、`ImagePaths` 顺序与张数）、产物路径／尺寸／字节／sha256、客观画面（人物位置、门窗／地毡／垂幔、光斑方位、地面砖型、道具黑名单检出、有无文字）。完成后即止。\n"]
    for j, m in enumerate(gm, 1):
        L.append(f"## Shot {chr(64+j)} · {m['shot']}\n")
        L.append(f"- 拼接后字符数 {m['prompt_chars']}｜sha256 前16 `{m['prompt_sha16']}`\n")
        L.append("- `ImagePaths`（按序）：\n")
        for k, r in enumerate(m['refs'], 1):
            L.append(f"  - Image {k}：`{r}`\n")
        L.append(f"- 落图：`{m['out_path']}`\n\n")
        L.append("~~~~text\n" + m['prompt'] + "\n~~~~\n")
    L.append("## 回报（逐 Shot 一节）\n通道 → 传参核验 → 产物信息 → 客观画面描述 → 原始报错或用量。\n")
    p = PACK_DIR / f'P0_group{g}.md'
    p.write_text('\n'.join(L), encoding='utf-8')
    print('PACK', p.name, [m['shot'] for m in gm])

(W / '_ledger' / '_tools' / 'd1_s01_p0_v3_manifest.json').write_text(
    json.dumps({'version': 'v3', 'approval': 'user 2026-12-27 15:12 批准 P0 7 张返工',
                'anchors': {'Plate-D': str(PLATE_D), 'A': str(ANCHOR_A), 'C': str(ANCHOR_C), 'card2in1': str(CARD_2IN1)},
                'shots': manifest}, ensure_ascii=False, indent=1), encoding='utf-8')
print('MANIFEST', len(manifest), 'shots; refs max', max(len(m['refs']) for m in manifest))
