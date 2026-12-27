# -*- coding: utf-8 -*-
"""Build S01 silent first-frame animatic (16:9) + 20-frame contact sheet from adopted/generated D1 drafts.
Local ffmpeg/PIL only; 0 generation / 0 quota.
"""
import json, subprocess, hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
D1 = W / '00_全剧' / 'drafts' / 'D1_EP01'
OUT = W / 'EP01' / 'drafts' / 'D1_EP01_首帧视频_S01_v1'
OUT.mkdir(parents=True, exist_ok=True)
MAN = json.load(open(W / '_ledger' / '_tools' / 'd1_s01_manifest.json', encoding='utf-8'))
# D2 S01 exact durations (sum 106.5 s)
DUR = {
    'S01-C01-P1': 6.0, 'S01-C02-P1': 8.0, 'S01-C03-P1': 7.5, 'S01-C04-P1': 9.0,
    'S01-C04-P2': 6.5, 'S01-C05-P1': 4.0, 'S01-C06-P1': 5.5, 'S01-C07-P1': 5.5,
    'S01-C07-P2': 5.5, 'S01-C08-P1': 4.0, 'S01-C09-P1': 3.5, 'S01-C10-P1': 4.5,
    'S01-C11-P1': 5.0, 'S01-C12-P1': 2.0, 'S01-C13-P1': 5.0, 'S01-C14-P1': 5.0,
    'S01-C15-P1': 3.5, 'S01-C16-P1': 5.5, 'S01-C16-P2': 6.0, 'S01-C17-P1': 5.0,
}
assert abs(sum(DUR.values()) - 106.5) < 0.01

shots = MAN['shots']
assert len(shots) == 20
missing = [s['shot'] for s in shots if not Path(s['out_path']).is_file()]
if missing:
    raise SystemExit('MISSING FRAMES: ' + ', '.join(missing))

# 1) contact sheet 5x4
cw, ch, cols = 384, 216 + 28, 5
rows = 4
sheet = Image.new('RGB', (cw * cols, ch * rows), (18, 18, 18))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype('C:/Windows/Fonts/consola.ttf', 17)
except Exception:
    font = ImageFont.load_default()
for i, s in enumerate(shots):
    im = Image.open(s['out_path']).convert('RGB').resize((cw, 216), Image.LANCZOS)
    x, y = (i % cols) * cw, (i // cols) * ch
    sheet.paste(im, (x, y))
    draw.text((x + 8, y + 220), f"{s['shot']}  {DUR[s['shot']]:.1f}s", fill=(235, 235, 235), font=font)
sheet_p = OUT / 'S01_20帧联系表_v1.jpg'
sheet.save(sheet_p, quality=88)

# 2) silent animatic segments (S01 camera discipline = fixed, no zoom/pan)
seg_files = []
for i, s in enumerate(shots):
    sid = s['shot']; dur = DUR[sid]
    seg = OUT / f'seg_{i:02d}_{sid}.mp4'
    subprocess.run([
        'ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', s['out_path'],
        '-vf', 'scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,format=yuv420p',
        '-t', f'{dur:.3f}', '-r', '24', '-an', '-c:v', 'libx264', '-preset', 'veryfast',
        '-crf', '18', '-pix_fmt', 'yuv420p', str(seg)
    ], check=True)
    seg_files.append(seg)

concat_txt = OUT / 'concat.txt'
concat_txt.write_text('\n'.join(f"file '{p.as_posix()}'" for p in seg_files), encoding='utf-8')
mp4 = OUT / 'EP01_S01_首帧视频_静音_16x9_v1.mp4'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0',
                '-i', str(concat_txt), '-c', 'copy', '-movflags', '+faststart', str(mp4)], check=True)

h = hashlib.sha256(mp4.read_bytes()).hexdigest()
print('OK', mp4, mp4.stat().st_size, 'sha256', h, 'dur', sum(DUR.values()))
print('SHEET', sheet_p, sheet_p.stat().st_size)
