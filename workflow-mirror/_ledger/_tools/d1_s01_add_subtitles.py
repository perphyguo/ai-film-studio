# -*- coding: utf-8 -*-
"""Burn review subtitles onto existing S01 silent first-frame animatic v1.
Local ffmpeg/libass only; 0 generation / 0 quota. Source v1 MP4 untouched.
"""
import hashlib, subprocess
from pathlib import Path

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
OUT = W / 'EP01' / 'drafts' / 'D1_EP01_首帧视频_S01_v1'
SRC = OUT / 'EP01_S01_首帧视频_静音_16x9_v1.mp4'
ASS = OUT / 'EP01_S01_字幕预览_v1.ass'
DST = OUT / 'EP01_S01_首帧视频_加字幕预览_v1.mp4'

# (shot, duration, shot_size, status, bottom_kind, speaker, text)
# status: P0=共同返工不一致, P1=复核/分歧, OK=候选/无异议
ROWS = [
    ('S01-C01-P1', 6.0, '中景', 'P1·分歧', 'action', '', '定场：老夫人独坐，把茶盏放回桌面正中，抬眼'),
    ('S01-C02-P1', 8.0, '近景', 'OK', 'dialogue', '崔老夫人', '老身姓郑，先夫官拜前朝相国，不幸因病告殂。只生得一个女儿，小字莺莺，年一十九岁。'),
    ('S01-C03-P1', 7.5, '近景', 'OK', 'dialogue', '崔老夫人', '先夫在日，曾许下我侄儿、郑尚书的长子郑恒为妻；只因孩儿父丧未满，未得成合。'),
    ('S01-C04-P1', 9.0, '近景', 'OK', 'dialogue', '崔老夫人', '扶柩往博陵安葬，路途有阻，暂把这灵柩寄在普救寺内。这寺是先夫修造的，法本长老又是先夫剃度的；'),
    ('S01-C04-P2', 6.5, '近景', 'P1·复核', 'dialogue', '崔老夫人', '西厢下有一座宅子，权且安下。一壁写信往京师，唤郑恒来相扶回博陵。'),
    ('S01-C05-P1', 4.0, '近景', 'P1·复核', 'action', '', '垂眼，手不离茶盏，气息一沉（不带哭腔）'),
    ('S01-C06-P1', 5.5, '近景', 'P1·复核', 'dialogue', '崔老夫人', '先夫在日，食前方丈，从者数百；今日至亲，只剩这三四口人。'),
    ('S01-C07-P1', 5.5, '特写', 'OK', 'os', '画外现代文·老夫人', '丈夫在京城没了，我们母子一路孤苦，连棺木也只能暂寄在这座寺里。'),
    ('S01-C07-P2', 5.5, '特写', 'P1·复核', 'os', '画外现代文·老夫人', '博陵的旧坟还盼不到，血泪却先洒在杜鹃花上。'),
    ('S01-C08-P1', 4.0, '特写', 'P0·不一致', 'action', '', '指尖在茶盏边停住约两秒，才松开'),
    ('S01-C09-P1', 3.5, '中景', 'P0·不一致', 'dialogue', '崔老夫人', '今日暮春天气，好生困人。红娘何在？'),
    ('S01-C10-P1', 4.5, '中景', 'P1·分歧', 'dialogue', '红娘', '夫人吩咐。'),
    ('S01-C11-P1', 5.0, '中景', 'P0·不一致', 'dialogue', '崔老夫人', '你看佛殿上没人烧香呵，和小姐闲散心耍一回去来。'),
    ('S01-C12-P1', 2.0, '中景', 'P1·分歧', 'dialogue', '红娘', '谨依严命。'),
    ('S01-C13-P1', 5.0, '中景', 'P0·不一致', 'dialogue', '红娘', '小姐有请。'),
    ('S01-C14-P1', 5.0, '中景', 'P0·不一致', 'action', '', '莺莺上，素手执花枝，未施浓妆；红娘随半步之后'),
    ('S01-C15-P1', 3.5, '中景', 'P0·不一致', 'action', '', '红娘侧身让出门，莺莺先迈一步'),
    ('S01-C16-P1', 5.5, '近景', 'P1·复核', 'os', '画外现代文·莺莺', '暮春了，人困在蒲郡城东，重门深掩，只剩这座冷清的寺。'),
    ('S01-C16-P2', 6.0, '近景', 'OK', 'os', '画外现代文·莺莺', '花落了，水把红色带走；满心说不出的愁，一句也道不出，只能怨这东风。'),
    ('S01-C17-P1', 5.0, '中景', 'P0·不一致', 'action', '', '莺莺举稳花枝、抬步向门外；红娘跟上；廊下脚步渐远'),
]
assert abs(sum(r[1] for r in ROWS) - 106.5) < 0.01 and len(ROWS) == 20


def ts(sec):
    cs = int(round(sec * 100))
    return f'{cs // 360000}:{(cs // 6000) % 60:02d}:{(cs // 100) % 60:02d}.{cs % 100:02d}'


BADGE_BG = {
    'P0·不一致': r'{\1c(&H900018C8)}',   # semi red
    'P1·分歧': r'{\1c(&H900060D8)}',     # semi amber
    'P1·复核': r'{\1c(&H900060D8)}',
    'OK': r'{\1c(&H88000000)}',          # semi dark
}

header = """[Script Info]
Title: EP01 S01 首帧视频 v1 加字幕预览（场景不一致旧帧）
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Microsoft YaHei,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H70000000,0,0,0,0,100,100,0,0,3,7,0,2,70,70,34,1
Style: SubOS,Microsoft YaHei,32,&H00E8F6FF,&H00E8F6FF,&H00000000,&H70000000,0,1,0,0,100,100,0,0,3,7,0,2,70,70,34,1
Style: SubAct,Microsoft YaHei,26,&H00D8D8D8,&H00D8D8D8,&H00000000,&H60000000,0,0,0,0,100,100,0,0,3,6,0,2,70,70,34,1
Style: Speaker,Microsoft YaHei,22,&H00A8E6FF,&H00A8E6FF,&H00000000,&H78000000,1,0,0,0,100,100,0,0,3,6,0,2,70,70,90,1
Style: Badge,Microsoft YaHei,21,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,3,9,0,7,20,20,18,1
Style: Notice,Microsoft YaHei,20,&H00C8F0FF,&H00C8F0FF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,3,8,0,9,20,20,18,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

lines = [header]
t = 0.0
# opening note
lines.append(f'Dialogue: 5,{ts(0.0)},{ts(4.0)},Notice,,0,0,0,,S01 首帧视频 v1（含场景不一致旧帧）· 加字幕预览｜27 镜 P0 已另出 v3/v4，本片保留原帧供对照')
for idx, (sid, dur, size, status, kind, speaker, text) in enumerate(ROWS, 1):
    s, e = t, t + dur
    badge = f'{idx:02d}/20  {sid}  {size}  {dur:.1f}s  {status}'
    lines.append(f'Dialogue: 4,{ts(s)},{ts(e)},Badge,,0,0,0,,{BADGE_BG[status]}{badge}')
    if speaker:
        lines.append(f'Dialogue: 2,{ts(s)},{ts(e)},Speaker,,0,0,0,,{speaker}')
    style = {'dialogue': 'Sub', 'os': 'SubOS', 'action': 'SubAct'}[kind]
    body = text if kind != 'action' else f'（{text}）'
    lines.append(f'Dialogue: 3,{ts(s)},{ts(e)},{style},,0,0,0,,{body}')
    t = e

ASS.write_text('\n'.join(lines) + '\n', encoding='utf-8-sig')

# libass path escaping on Windows (drive colon + backslashes)
def ass_path(p: Path) -> str:
    return str(p).replace('\\', '/').replace(':', '\\:')

cmd = [
    'ffmpeg', '-y', '-loglevel', 'error', '-i', str(SRC),
    '-vf', f"ass='{ass_path(ASS)}'",
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
    '-an', '-movflags', '+faststart', str(DST)
]
subprocess.run(cmd, check=True)
print('ASS', ASS, ASS.stat().st_size, hashlib.sha256(ASS.read_bytes()).hexdigest())
print('MP4', DST, DST.stat().st_size, hashlib.sha256(DST.read_bytes()).hexdigest())
