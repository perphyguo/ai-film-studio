# -*- coding: utf-8 -*-
"""Local 0-generation 24-piece restructured S01 silent animatic + burned subtitles.
Uses existing draft first frames only; 0 generation / 0 quota; does not touch v1 MP4.
"""
import hashlib, subprocess
from pathlib import Path

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
D1 = W / '00_全剧' / 'drafts' / 'D1_EP01'
OUT = W / 'EP01' / 'drafts' / 'D1_EP01_首帧视频_S01_v2_重构'
SEG = OUT / 'segments'
SEG.mkdir(parents=True, exist_ok=True)
ASS = OUT / 'EP01_S01_重构_字幕_v2.ass'
MUTE = OUT / 'EP01_S01_重构_静音_16x9_v2.mp4'
DST = OUT / 'EP01_S01_重构_加字幕_v2.mp4'

# (piece, dur, img_filename, size, status, kind, speaker, text)
R = [
 ('S01-C01-P1', 6.0, 'D1_EP01_S01-C01-P1_首帧_02.jpg', '中景', '旧帧', 'action', '', '定场：老夫人独坐，把茶盏放回桌面正中，抬眼'),
 ('S01-C02-P1a', 4.5, 'D1_EP01_S01-C02-P1_首帧_01.jpg', '近景', '旧帧', 'dialogue', '崔老夫人', '老身姓郑，先夫官拜前朝相国，不幸因病告殂。'),
 ('S01-C02-P1b', 3.5, 'D1_EP01_S01-C02-P1b_首帧_v2.jpg', '近景', '新增v2', 'vo', '画外 VO·老夫人', '只生得一个女儿，小字莺莺，年一十九岁。'),
 ('S01-C03-P1', 7.5, 'D1_EP01_S01-C03-P1_首帧_01.jpg', '近景', '旧帧', 'dialogue', '崔老夫人', '先夫在日，曾许下我侄儿、郑尚书的长子郑恒为妻；只因孩儿父丧未满，未得成合。'),
 ('S01-C03b-P1', 6.0, 'D1_EP01_S01-C03b-P1_首帧_v2.jpg', '中景', '新增v2', 'vo', '画外 VO·老夫人', '又有个小妮子，是自幼伏侍孩儿的，唤做红娘。一个小厮儿，唤做欢郎。'),
 ('S01-C04-P1a', 5.0, 'Plate-Coffin_EP01_偏殿寄柩空景_v1.jpg', '空景', 'Gate0锚', 'vo', '画外 VO·老夫人', '扶柩往博陵安葬，路途有阻，暂把这灵柩寄在普救寺内。'),
 ('S01-C04-P1b', 4.0, 'D1_EP01_S01-C04-P1b_首帧_v1.jpg', '远景', '新增v1', 'vo', '画外 VO·老夫人', '这寺是先夫修造的，法本长老又是先夫剃度的；'),
 ('S01-C04-P2a', 3.0, 'D1_EP01_S01-C04-P1_首帧_01.jpg', '近景', '旧帧', 'dialogue', '崔老夫人', '西厢下有一座宅子，权且安下。'),
 ('S01-C04-P2b', 3.5, 'D1_EP01_S01-C04-P2b_首帧_v1.jpg', '特写', '新增v1', 'dialogue', '崔老夫人', '一壁写信往京师，唤郑恒来相扶回博陵。'),
 ('S01-C05-P1', 4.0, 'D1_EP01_S01-C05-P1_首帧_01.jpg', '近景', '旧帧', 'action', '', '垂眼，手不离茶盏，气息一沉（不带哭腔）'),
 ('S01-C06-P1', 5.5, 'D1_EP01_S01-C06-P1_首帧_01.jpg', '近景', '旧帧', 'dialogue', '崔老夫人', '先夫在日，食前方丈，从者数百；今日至亲，只剩这三四口人。'),
 ('S01-C07-P1', 5.5, 'D1_EP01_S01-C07-P1_首帧_01.jpg', '特写', '旧帧', 'os', '画外现代文·老夫人', '丈夫在京城没了，我们母子一路孤苦，连棺木也只能暂寄在这座寺里。'),
 ('S01-C07-P2', 5.5, 'D1_EP01_S01-C07-P2_首帧_v1.jpg', '空景', '新增v1', 'os', '画外现代文·老夫人', '博陵的旧坟还盼不到，血泪却先洒在杜鹃花上。'),
 ('S01-C08-P1', 4.0, 'D1_EP01_S01-C08-P1_首帧_v3.jpg', '特写', 'v3草稿', 'action', '', '指尖在茶盏边停住约两秒，才松开'),
 ('S01-C09-P1', 3.5, 'D1_EP01_S01-C09-P1_首帧_v3.jpg', '中景', 'v3草稿', 'dialogue', '崔老夫人', '今日暮春天气，好生困人。红娘何在？'),
 ('S01-C10-P1', 4.5, 'D1_EP01_S01-C10-P1_首帧_01.jpg', '中景', '旧帧', 'dialogue', '红娘', '夫人吩咐。'),
 ('S01-C11-P1', 5.0, 'D1_EP01_S01-C11-P1_首帧_v3.jpg', '中景', 'v3草稿', 'dialogue', '崔老夫人', '你看佛殿上没人烧香呵，和小姐闲散心耍一回去来。'),
 ('S01-C12-P1', 2.0, 'D1_EP01_S01-C12-P1_首帧_01.jpg', '中景', '旧帧', 'dialogue', '红娘', '谨依严命。'),
 ('S01-C13-P1', 5.0, 'D1_EP01_S01-C13-P1_首帧_v5.jpg', '中景', 'v5草稿', 'dialogue', '红娘', '小姐有请。'),
 ('S01-C14-P1', 5.0, 'D1_EP01_S01-C14-P1_首帧_v5.jpg', '中景', 'v5草稿', 'action', '', '莺莺上，素手执花枝，未施浓妆；红娘随半步之后'),
 ('S01-C15-P1', 3.5, 'D1_EP01_S01-C15-P1_首帧_v5.jpg', '中景', 'v5草稿', 'action', '', '红娘侧身让出门，莺莺先迈一步'),
 ('S01-C16-P1', 5.5, 'D1_EP01_S01-C16-P1_首帧_01.jpg', '近景', '旧帧', 'os', '画外现代文·莺莺', '暮春了，人困在蒲郡城东，重门深掩，只剩这座冷清的寺。'),
 ('S01-C16-P2', 6.0, 'D1_EP01_S01-C16-P2_首帧_01.jpg', '近景', '旧帧', 'os', '画外现代文·莺莺', '花落了，水把红色带走；满心说不出的愁，一句也道不出，只能怨这东风。'),
 ('S01-C17-P1', 5.0, 'D1_EP01_S01-C17-P1_首帧_v5.jpg', '中景', 'v5草稿', 'action', '', '莺莺举稳花枝、抬步向门外；红娘跟上；廊下脚步渐远'),
]
assert len(R) == 24
assert abs(sum(r[1] for r in R) - 112.5) < 0.01
assert abs(sum(r[1] for r in R[:15]) - 71.0) < 0.01
for row in R:
    assert (D1 / row[2]).is_file(), row[2]

# 1) silent segments + concat
concat = []
for i, (pid, dur, img, *_rest) in enumerate(R, 1):
    seg = SEG / f'{i:02d}_{pid}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', '24',
                    '-i', str(D1 / img), '-t', f'{dur:.3f}', '-vf', 'scale=1280:720:flags=lanczos',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-an', '-video_track_timescale', '24000', str(seg)], check=True)
    concat.append(f"file '{seg.as_posix()}'")
(OUT / 'concat.txt').write_text('\n'.join(concat) + '\n', encoding='utf-8')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
                '-i', str(OUT / 'concat.txt'), '-c', 'copy', '-an', '-movflags', '+faststart', str(MUTE)], check=True)

# 2) ASS subtitles
def ts(sec):
    cs = int(round(sec * 100))
    return f'{cs // 360000}:{(cs // 6000) % 60:02d}:{(cs // 100) % 60:02d}.{cs % 100:02d}'

BADGE_BG = {
    '新增v2': r'{\1c(&H90005520)}', '新增v1': r'{\1c(&H90005520)}',
    'Gate0锚': r'{\1c(&H90008020)}', 'v3草稿': r'{\1c(&H900060D8)}',
    'v5草稿': r'{\1c(&H900060D8)}', '旧帧': r'{\1c(&H88000000)}',
}
header = """[Script Info]
Title: EP01 S01 重构 24 片段 112.5s 加字幕样片（全草稿，approved_by: null）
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
lines = [header,
         f'Dialogue: 5,{ts(0.0)},{ts(5.0)},Notice,,0,0,0,,S01 重构草案 24 片段 112.5s（背景段 C01–C09＝71.0s）· 全草稿未签核']
t = 0.0
for idx, (pid, dur, _img, size, status, kind, speaker, text) in enumerate(R, 1):
    s, e = t, t + dur
    lines.append(f'Dialogue: 4,{ts(s)},{ts(e)},Badge,,0,0,0,,{BADGE_BG[status]}{idx:02d}/24  {pid}  {size}  {dur:.1f}s  {status}')
    if speaker:
        lines.append(f'Dialogue: 2,{ts(s)},{ts(e)},Speaker,,0,0,0,,{speaker}')
    style = {'dialogue': 'Sub', 'vo': 'SubOS', 'os': 'SubOS', 'action': 'SubAct'}[kind]
    body = text if kind != 'action' else f'（{text}）'
    lines.append(f'Dialogue: 3,{ts(s)},{ts(e)},{style},,0,0,0,,{body}')
    t = e
ASS.write_text('\n'.join(lines) + '\n', encoding='utf-8-sig')

def ass_path(p: Path) -> str:
    return str(p).replace('\\', '/').replace(':', '\\:')

subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(MUTE),
                '-vf', f"ass='{ass_path(ASS)}'", '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                '-pix_fmt', 'yuv420p', '-an', '-movflags', '+faststart', str(DST)], check=True)
for p in (MUTE, ASS, DST):
    print('OUT', p.name, p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest())
