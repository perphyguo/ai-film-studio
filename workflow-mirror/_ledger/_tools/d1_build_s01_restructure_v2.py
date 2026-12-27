# -*- coding: utf-8 -*-
"""Gate A：编译 S01 背景段重构的 6 条新增/替换镜 P-A/P-C（纯文本，0 生图 / 0 额度）。
固定闭围栏（bare ```）＋硬断言；最终送图串＝P-A body + 全局风格锁头 + 全局风格锁尾，逐字不改。
"""
import os, json, hashlib

ROOT = r'D:/漫剧/03_西厢记/21集_工作流'
LOCK = json.load(open(os.path.join(ROOT, '_ledger/style_lock_bright02.json'), encoding='utf-8'))
HEAD, TAIL = LOCK['global_style_head'], LOCK['global_style_tail']

PRIORITY = (
    'AUTHORITY PRIORITY (conflict resolution, highest first): '
    '(1) Image 1 = camera / composition / framing / light-direction authority — copy its layout, never widen or re-aim; '
    '(2) the frozen S01 scene fact table + Plate-D + bright02 style lock = physical fact authority; '
    '(3) Image 2 = identity / material / colour reference ONLY, never composition; '
    '(4) words below = moment and constraints. '
    'If references disagree, obey Image 1 and the scene fact table and ignore the conflicting detail.'
)
VISIBLE = (
    'VISIBLE HARD RULES: Horizontal 16:9 live-action Tang-era Chinese historical film still; '
    'one warm morning sun (azimuth 150°, altitude 35°) with clean transparent warm-gray shadows; '
    'no frontal fill, no second key light, no candles or lamps; '
    'no mannequin, no colour-coded puppet, no 3D white-model wall; '
    'no text, no calligraphy, no subtitles, no captions, no watermark, no borders.'
)
HALL_BLACK = (
    'MAIN-HALL BLACKLIST (only for shots inside the matriarch\'s main hall): '
    'exactly one lidless celadon teacup on the black-lacquer table; '
    'NO covered celadon jar, NO second cup, NO letter, NO writing brush, NO inkstone, NO candles.'
)
EXT_BLACK = (
    'EXTERIOR / OFF-HALL BLACKLIST (for boudoir, corridor, side coffin hall, temple courtyard and garden): '
    'NO golden swags, NO four-panel floral screen, NO striped woven rug, NO earth-red dado, '
    'NO tea table, NO celadon teacup, NO wax seal, NO kraft envelope, NO burning candles, NO open flames.'
)

SHOTS = [
  {
    'shot': 'S01-C02-P1b', 'sec': 3.5, 'F': 'F2', 'A': 'A0',
    'kind': 'NEW · 闺房窗侧莺莺素白背影（不露正脸）',
    'refs': ['00_全剧/drafts/D1_EP01/CROP-S01-Boudoir.png',
             '00_全剧/drafts/C3_场景与道具/face_refs/头像_崔莺莺.jpg'],
    'ref_duty': 'Image 1 = 闺房格窗与榻的晨光方向、光质与景深权威（本地裁切自 闺房门内_v1，0 费）；Image 2 = 仅锁云髻白玉簪与素白衣色，严禁正脸入镜',
    'audio': '【画外 VO】「只生得一个女儿，小字莺莺，年一十九岁。」（13 字）',
    'body': '''One camera setup in a quiet Tang-era boudoir off the main hall, morning. Image 1 fixes the lattice window, the low daybed, the light direction and the shallow depth of field; use its warm ivory plaster, pale celadon bedding and warm timber lattice only, and do not show the tiled floor. A young noblewoman of nineteen sits facing the bright lattice window on the daybed, seen strictly from behind in a three-quarter back view, never turning her head toward the lens and never showing her face. She wears a plain pale-ivory high-waisted ruqun with a sheer gauze shawl, her black hair in a soft cloud bun pinned with a single white jade hairpin (identity from image 2, back of head and costume colour only). One slender hand rests lightly near a spray of white pear blossom on the small side table. Morning sun from the high window grazes her shoulder and the gauze; the room stays bright and airy with clean transparent warm-gray shadows.

FRAMING LOCK — Horizontal 16:9 medium close shot on a 50mm lens. Keep Image 1's window grid as the luminous geometric anchor; place the woman's back and shoulder slightly left of centre so the window's bright panes and soft negative space stay visible at right. Head and shoulders fill about half the frame height; crop below the daybed. Shallow depth of field blurs the wall behind her. No frontal lighting, no face visible in any reflection.

''' + PRIORITY + '\n' + VISIBLE + '\n' + EXT_BLACK + '''

Moment: still, quiet, her hand barely touching the pear branch; no turn of the head. Exactly one person in frame, back view only. No text, no subtitles, no watermark.''',
    'pc': '''Static 50mm shot, locked camera, no move, no cut. 3.5 s. A faint breeze stirs the gauze shawl and one pear blossom twig; she remains facing the window and never turns her face to camera. No text, no subtitles.'''
  },
  {
    'shot': 'S01-C03b-P1', 'sec': 6.0, 'F': 'F2', 'A': 'A0',
    'kind': 'NEW · 正厅门外廊下红娘＋欢郎候命（原著 28 字句）',
    'refs': ['D:/漫剧/03_西厢记/资产/02_场景/崔寓母版_廊道望门_v1_ref1920.jpg',
             '00_全剧/drafts/D1_EP01/联卡_红娘_欢郎_v1.jpg'],
    'ref_duty': 'Image 1 = 廊柱纵深、方砖与晨光光向权威；Image 2 = 横向 2 合 1 联卡，左半红娘、右半欢郎身份与服色（9.54% 白中缝，无文字）',
    'audio': '【画外 VO·A3 v7 恢复原著句】「又有个小妮子，自幼伏侍孩儿，唤做红娘；一个小厮儿，唤做欢郎。」（25 汉字 / 30 字符，≈6.0 s）',
    'body': '''One camera setup in the covered veranda immediately outside the matriarch's main hall, morning. Image 1 fixes the veranda's vermilion timber columns, the pale square stone paving, the deep corridor perspective and the single warm morning sun raking along the columns; reproduce its architecture and light, not its empty state. Two servants wait quietly outside the hall, never inside it.

At the left foreground third stands the young maid Hongniang (LEFT half of image 2: coral-orange short jacket with ivory collar trim, ivory skirt, twin hair buns tied with red ribbons, lively composed face), hands lowered, shoulders turned gently toward the hall doorway as if listening for her summons. Half a pace behind her at the right, partly screened by a vermilion veranda pillar, stands the boy servant Huanlang (RIGHT half of image 2: deep bamboo-green fine robe with dark teal collar edging, a single small topknot, about fourteen, quiet expression). Frame Huanlang from the waist up with the pillar masking his lower body so his lower garment is not invented. Leave a clear airy band of corridor and doorway between them.

FRAMING LOCK — Horizontal 16:9 medium shot on a 28mm lens, aligned with Image 1's corridor axis; keep the two figures diagonally staggered, never shoulder-to-shoulder in a tight vertical cluster, never a centered frontal portrait. The hall doorway stays empty. One warm morning sun from upper right, clean transparent warm-gray shadows, bright airy high-key exposure.

''' + PRIORITY + '\n' + VISIBLE + '\n' + EXT_BLACK + '\n' + HALL_BLACK + '''

Moment: both waiting, still and attentive; neither speaks and neither looks into the lens. Exactly two people in frame, both outside the hall. No text, no subtitles, no watermark.''',
    'pc': '''Static 28mm shot, locked camera, no move, no cut. 6.0 s. Subtle breathing and a slight sway of Hongniang's sleeve in the morning air; both keep their gaze toward the hall doorway, no lip movement, no turn to camera. No text, no subtitles.'''
  },
  {
    'shot': 'S01-C04-P1a', 'sec': 5.0, 'F': 'F2', 'A': 'A0',
    'kind': 'NEW · Gate 0 锚 Plate-Coffin（独立寄柩偏殿空景，兼本镜首帧）',
    'refs': [],
    'ref_duty': '0 图文生图（纯提示词＋亮02 风格锁）；严禁投入 `崔寓母版_正厅陈设版_EP01_v1` 作参考，防串场',
    'audio': '【画外 VO】「扶柩往博陵安葬，路途有阻，暂把这灵柩寄在普救寺内。」（24 字）',
    'body': '''One camera setup in a separate side hall of Pujiu Temple where the late prime minister's coffin is temporarily lodged, morning. No reference image is supplied; build the space strictly from this description and the bright airy Tang-era film style lock. Pale blue-grey stone tile floor, plain white lime-washed plaster walls, dark unadorned timber columns and exposed roof beams, and unbleached raw ramie linen drapes hanging in long plain folds from the beams.

At the left third to centre of the frame rests one Tang-era black-lacquer plain wooden coffin on low timber trestles, its surface matte and restrained, unadorned. Before it a low plain wooden stand holds a single bronze censer with one thin wisp of pale incense smoke and a small offering of white chrysanthemums. A high latticed window at the right admits the only light: one warm golden morning sun (azimuth 150°, altitude 35°) cutting diagonally across the white ramie drape, the stone floor and the right edge of the black lacquer coffin, leaving clean transparent warm-gray shadows on the unlit side. The right third of the frame is open sunlit stone floor, giving horizontal spaciousness and solitude.

FRAMING LOCK — Horizontal 16:9 medium-wide empty shot on a 28mm lens, eye level; the coffin sits horizontally across the left two-thirds, never centered vertically, never shot as a tall narrow pillar. High-key luminous exposure matched to the residence's main hall; no dark gloomy mood, no rain, no cold blue grading.

''' + PRIORITY + '\n' + VISIBLE + '\n' + EXT_BLACK + '''

Moment: completely empty of people, only incense smoke rising. NO candles, NO flames, NO lamps, NO people, NO golden swags, NO floral screen, NO striped rug, NO earth-red dado, NO tea table, NO celadon cups. No text, no subtitles, no watermark.''',
    'pc': '''Static 28mm shot, locked camera, no move, no cut. 5.0 s. Only the thin wisp of incense smoke curls slowly upward and fine dust drifts in the sunbeam; everything else stays still. No people, no text, no subtitles.'''
  },
  {
    'shot': 'S01-C04-P1b', 'sec': 4.0, 'F': 'F2', 'A': 'A0',
    'kind': 'NEW · 普救寺殿塔横向群落外景（空镜，去香炉烟）',
    'refs': ['00_全剧/drafts/D1_EP01/CROP-S01-Temple.png',
             'D:/漫剧/03_西厢记/资产/02_场景/普救寺母版_山门至佛殿回廊_EP01_v1_ref1920.jpg'],
    'ref_duty': 'Image 1 = 本地 16:9 裁切（已用邻域石阶覆盖底部香炉与烟），锁左塔／中殿／右钟楼横向品字群落与晨光；Image 2 = 材质与暖金晨光锁',
    'audio': '【画外 VO】「这寺是先夫修造的，法本长老又是先夫剃度的；」（17 字）',
    'body': '''One camera setup outside Pujiu Temple, morning, wide horizontal view. Image 1 fixes the horizontal three-part composition: a slender multi-storey pagoda at the left, the great tiled main Buddha hall with wide eaves in the centre, and a timber bell tower at the right, framed by ancient pines and grey-tiled side corridors. Image 2 fixes the weathered timber, grey roof tiles and warm golden morning light. Rebuild the temple courtyard with the same architecture and light, completely without the bronze incense burner or any smoke in front of the central steps.

One warm golden morning sun from the upper right (azimuth 150°, altitude 35°) grazes the roof ridges and the pine needles, leaving clean transparent warm-gray shadows in the eaves; bright airy high-key sky, no haze, no rain, no cold blue grading.

FRAMING LOCK — Horizontal 16:9 exterior wide shot on a 24mm lens, matching Image 1's horizontal pagoda–hall–bell-tower cluster; do not crop to a single tall vertical pagoda, do not add a centered incense burner, do not add people.

''' + PRIORITY + '\n' + VISIBLE + '\n' + EXT_BLACK + '''

Moment: empty temple courtyard in morning light, pine boughs stirring faintly. NO incense burner, NO smoke, NO people, NO candles, NO text, no subtitles, no watermark.''',
    'pc': '''Static 24mm shot, locked camera, no move, no cut. 4.0 s. Only pine needles and one branch move gently in the morning breeze; no people, no smoke, no text, no subtitles.'''
  },
  {
    'shot': 'S01-C04-P2b', 'sec': 3.5, 'F': 'F2', 'A': 'A0',
    'kind': 'NEW · 外廊唐制宣纸折封家书＋朱砂方印＋少年竹青袖捧起（无脸）',
    'refs': ['00_全剧/drafts/D1_EP01/CROP-S01-CorridorWood.png'],
    'ref_duty': 'Image 1 = 仅借暗木与晨光光色（禁投正厅母版，防青瓷盏/盖罐泄漏）；0 头像（无脸特写）',
    'audio': '【画外 VO】「一壁写信往京师，唤郑恒来相扶回博陵。」（16 字）',
    'body': '''One camera setup on a dark timber side table in the veranda outside the main hall, morning. Image 1 is used for dark weathered wood tone and warm raking morning light only, not for its composition. Close-up, no face in frame.

A folded Tang-era letter made of natural unbleached xuan paper lies diagonally from lower left toward upper right, bound with a thin reddish-brown silk cord; at the fold is a small abstract vermilion square seal mark with no legible characters. From the right edge of the frame, a youth's pair of hands in deep bamboo-green narrow sleeves (matching Huanlang's robe colour) carefully lifts the sealed letter and carries it toward off-frame left. Warm morning side light from upper right picks out the paper fibre and the sleeve weave; clean transparent warm-gray shadow on the dark wood; bright and clear rather than gloomy.

FRAMING LOCK — Horizontal 16:9 close-up on a 55mm lens. The folded letter runs along a gentle diagonal with open dark-wood negative space at the left; only the youth's hands and forearms enter from screen right. No face, no head, no other person. No brush, no inkstone, no writing in progress — the letter is already folded and sealed.

''' + PRIORITY + '\n' + VISIBLE + '\n' + EXT_BLACK + '''

Moment: the hands have just closed around the folded letter and begin to lift it. NO Western red wax seal, NO modern kraft envelope, NO ribbon bow, NO writing brush, NO inkstone, NO celadon cup, NO teacup, NO letter on the matriarch's main-hall table. No legible characters, no text, no subtitles, no watermark.''',
    'pc': '''Static 55mm shot, locked camera, no move, no cut. 3.5 s. The bamboo-green sleeves lift the folded xuan-paper letter smoothly from the dark wood and carry it toward the left edge, then out of frame. No face, no text, no subtitles.'''
  },
  {
    'shot': 'S01-C07-P2', 'sec': 5.5, 'F': 'F2', 'A': 'A0',
    'kind': 'REPLACE · 西厢院角石阶淡绯杜鹃落花（替换原茶盏手 OS 后半）',
    'refs': ['00_全剧/drafts/D1_EP01/CROP-S01-GardenStep.png'],
    'ref_duty': 'Image 1 = 本地 16:9 裁切，锁青石阶、苔痕、白墙灰瓦与晨光斜影；花瓣颜色由提示词改为素雅淡绯杜鹃',
    'audio': '【OS·画外现代文后半】「博陵的旧坟还盼不到，血泪却先洒在杜鹃花上。」（19 字）',
    'body': '''One camera setup at a quiet corner of the western courtyard, morning. Image 1 fixes the weathered bluestone steps, the soft moss in the joints, the whitewashed wall and grey-tiled roof, and the single warm morning sun slanting across the stone; keep its geometry and light, and change only the fallen petals from white to a few restrained pale-blush azalea petals.

A handful of pale-blush azalea petals (soft natural pale coral-pink, never garish neon pink, never a thick carpet of blossoms) drift slowly down and settle on the mossy bluestone step and its damp moss seam. The whitewashed wall and grey tiles in the background fall into gentle shallow focus. Bright airy high-key morning light with clean transparent warm-gray shadows; quiet, restrained, unsentimental visual metaphor without any person or close-up of tears.

FRAMING LOCK — Horizontal 16:9 empty close-to-medium shot on a 50mm lens matching Image 1's low angle on the stone steps; leave open stone and wall negative space, never a vertical flower close-up, no people.

''' + PRIORITY + '\n' + VISIBLE + '\n' + EXT_BLACK + '''

Moment: two or three petals still floating, several already resting on the mossy step. No people, no tears, no candles, no text, no subtitles, no watermark.''',
    'pc': '''Static 50mm shot, locked camera, no move, no cut. 5.5 s. A few pale-blush azalea petals drift slowly downward in a light breeze and settle on the mossy stone step; nothing else moves. No people, no text, no subtitles.'''
  },
]

STAR = [
  ('S01-C03-P1', 'Anchor-B（C02-P1a 实帧，待 Gate B 验收晋升） + 头像_老夫人', 2, 'B 组 40mm 正厅近景；核心视觉重点 X，25% 缩略图只见老夫人；黑名单按正厅组'),
  ('S01-C04-P2a', 'Anchor-B + 头像_老夫人', 2, '回切正厅 3.0 s，防止连续画外切镜 >15 s；台词 12 字'),
  ('S01-C05-P1', 'Anchor-B + 头像_老夫人', 2, 'F1 尾帧只改「眼睑更低、唇线微收」；不带哭腔、不落泪'),
  ('S01-C06-P1', 'Anchor-B + 头像_老夫人', 2, '同 B 组光向与案沿，台词 23 字'),
  ('S01-C08-P1', 'Anchor-C（C07-P1 实帧）', 1, 'F1 尾帧只改「指尖离开茶盏边」；1 图直续锁死右手方向'),
  ('S01-C09-P1', 'Anchor-A（C01-P1_02 实帧） + 头像_老夫人', 2, 'A 组 35mm 定场中景，无缝接 C10 与冻结 Plate-D'),
]

def compile_prompt(body):
    return body.rstrip() + '\n\n' + HEAD + '\n\n' + TAIL

def check_fence(md, tag, expect=2):
    opens = md.count('~~~~text\n')
    closes = sum(1 for ln in md.splitlines() if ln.strip() == '~~~~')
    assert opens == expect, (tag, 'unexpected text blocks', opens, expect)
    assert closes == opens, (tag, 'unmatched fence', opens, closes)

def main():
    out_md = os.path.join(ROOT, 'EP01/drafts/D3_提示词包_S01重构_v2.md')
    packdir = os.path.join(ROOT, '_ledger/生图会话_开场指令_S01重构_v2')
    os.makedirs(packdir, exist_ok=True)
    manifest = {'version': 'Gate A paper v2', 'approved_by': None, 'generated': 0, 'shots': []}
    lines = []
    lines.append('# D3 提示词包 · EP01 S01 老夫人自叙段重构 v2（Gate A 纸面草案）\n')
    lines.append('> 状态：`草稿·纸面修订（未过闸、未生成、0 生图 / 0 额度）`　｜　起草：WorkBuddy　｜　日期：2026-12-27')
    lines.append('> 上游：`A3_剧本_佛殿惊艳_v7.md`｜`B7_导演分镜表_v2.md`｜`D2_两级分镜转换表_v2.md`（C01–C09＝71.0 s／15 片段）｜`_ledger/style_lock_bright02.json`（bright02-v2，逐字不改）｜`_ledger/reviews/EP01_S01_场景事实表_v1.md`｜已冻结 `Plate-D`\n')
    lines.append('---\n')
    lines.append('## 0 编译与冲突裁决口径（根治围栏污染与参考权威冲突）\n')
    lines.append('- **闭围栏硬规则**：每支 P-A／P-C 用 `~~~~text` 起始、独立一行 `~~~~` 结束；完整送图串＝`P-A body` → `global_style_head` 逐字 → `global_style_tail` 逐字。Compiler `d1_build_s01_batch_v2.py` 的围栏缺陷（以开围栏作闭条件）已修复，本包用双围栏类型隔离并由脚本硬断言 0 污染。')
    lines.append('- **冲突优先级**：' + PRIORITY)
    lines.append('- **可见铁律**：' + VISIBLE)
    lines.append('- **分组黑名单**：正厅组＝' + HALL_BLACK)
    lines.append('　外景／画外组＝' + EXT_BLACK)
    lines.append('- **≤3 图硬约束**：6 条新增/替换镜全部 ≤2 张参考图，100% 适配内置免费通道；旧片 9:16 抽帧 0 像素进参考链。')
    lines.append('- **门与陈设**：`Plate-D` 与 C10–C17 一刀不动；灵柩仅存独立偏殿 `Plate-Coffin`，禁入正厅同框。\n')
    lines.append('## 1 六条新增／替换镜（P-A 首帧／P-C 视频，F2／A0）\n')
    for i, s in enumerate(SHOTS, 1):
        p = compile_prompt(s['body'])
        sha = hashlib.sha256(p.encode('utf-8')).hexdigest()[:16]
        manifest['shots'].append({'shot': s['shot'], 'sec': s['sec'], 'F': s['F'], 'A': s['A'],
                                  'kind': s['kind'], 'refs': s['refs'], 'ref_duty': s['ref_duty'],
                                  'audio': s['audio'], 'prompt_chars': len(p), 'prompt_sha16': sha,
                                  'P_A_body': s['body'], 'P_C': s['pc']})
        lines.append('### 1.%d %s｜%.1f″｜%s｜%s\n' % (i, s['shot'], s['sec'], s['F'], s['kind']))
        lines.append('- **对应声道**：' + s['audio'])
        lines.append('- **参考位**：' + ('；'.join('`%s`' % r for r in s['refs']) if s['refs'] else '0 图（纯文生图，禁投正厅母版）'))
        lines.append('- **参考职责**：' + s['ref_duty'])
        lines.append('- **完整送图串**：`%d` 字符｜sha256 前16 `%s`\n' % (len(p), sha))
        lines.append('P-A 首帧：\n~~~~text\n' + s['body'].rstrip() + '\n\n' + HEAD + '\n\n' + TAIL + '\n~~~~\n')
        lines.append('P-C 视频（F2，无尾帧）：\n~~~~text\n' + s['pc'] + '\n~~~~\n')
        # batch pack per shot for Gate B
        pack = ('# 生图会话开场指令 · %s（Gate A 纸面草案，未批准生成）\n\n'
                '> 通道：仅内置免费；参考 ≤2 图；0 光豆。本文件仅供审阅，Gate B 未批准前禁止执行。\n'
                '> 完整送图串：%d 字符｜sha256 前16 `%s`\n'
                '> 参考位（按 Image 1 / Image 2 顺序放入）：%s\n\n'
                '~~~~text\n%s\n~~~~\n') % (s['shot'], len(p), sha,
                    ('\n'.join('- Image %d: `%s`' % (j+1, r) for j, r in enumerate(s['refs'])) or '- 0 图（纯文生图）'),
                    p)
        pp = os.path.join(packdir, '%s.md' % s['shot'])
        open(pp, 'w', encoding='utf-8', newline='').write(pack)
        check_fence(pack, s['shot'], expect=1)
    lines.append('## 2 正厅主轴星型锁锚（6 条衍生镜，0 新增 Plate）\n')
    lines.append('| 片段 | 参考位（≤3 图） | 张数 | 锁锚要点 |\n|---|---|---|---|')
    for sid, refs, n, note in STAR:
        lines.append('| `%s` | %s | %d | %s |' % (sid, refs, n, note))
    lines.append('')
    lines.append('> 星型锚晋升条件：`Anchor-A`（`C01-P1_02`）、`Anchor-B`（`C02-P1a`）、`Anchor-C`（`C07-P1`）须在 Gate B 由用户目视签核后方可作为权威衍生镜参考；未签核前不得自动升格。正厅通用黑名单与冲突裁决头同 §0，不再逐条重抄。\n')
    lines.append('## 3 与既有产物的关系\n')
    lines.append('- `Plate-D`（sha `a036e981…`）与 C10–C17（含 17:40 定时补跑 v4 四张）**零波及**；C3 白模 **0 新建**（6 处画外切镜全走 2D Plate／裁切／无脸特写，合 L3-Q67）。')
    lines.append('- Gate B 若获批准：① 先出 1 张 `Plate-Coffin` 走 Gate 0 签核；② 签核后按星型锚＋≤3 图内置优先出 5 张新首帧（`C02-P1b`／`C03b-P1`／`C04-P1b`／`C04-P2b`／`C07-P2`），`C04-P1a` 直接用 `Plate-Coffin`。共 6 张、0 光豆。\n')
    open(out_md, 'w', encoding='utf-8', newline='').write('\n'.join(lines))
    check_fence('\n'.join(lines), 'D3_v2', expect=12)
    mp = os.path.join(ROOT, '_ledger/_tools/d1_s01_restructure_v2_manifest.json')
    json.dump(manifest, open(mp, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('WROTE', out_md, os.path.getsize(out_md))
    print('WROTE', mp, len(manifest['shots']), 'shots')
    for s in manifest['shots']:
        print(' ', s['shot'], 'chars', s['prompt_chars'], 'sha16', s['prompt_sha16'], 'refs', len(s['refs']))

if __name__ == '__main__':
    main()
