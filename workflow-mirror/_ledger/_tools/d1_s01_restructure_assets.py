# -*- coding: utf-8 -*-
"""Gate A 本地 0 生成资产：4 张 CROP + 1 张双人联卡 + 1 张分镜对照示意。
严格只读原始母版/定妆，输出另存；不调用任何生图/视频/TTS。
"""
import os
import hashlib
from PIL import Image, ImageDraw, ImageFont

ROOT = r'D:/漫剧/03_西厢记/21集_工作流'
ASSET = r'D:/漫剧/03_西厢记/资产/02_场景'
D1 = os.path.join(ROOT, '00_全剧/drafts/D1_EP01')
REV = os.path.join(ROOT, '_ledger/reviews')
os.makedirs(D1, exist_ok=True)
os.makedirs(REV, exist_ok=True)

def sha16(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]

def save16(im, path, quality=95):
    if path.lower().endswith('.png'):
        im.save(path)
    else:
        im.save(path, quality=quality)
    print(os.path.basename(path), im.size, os.path.getsize(path), 'sha16', sha16(path))

# 1) CROP-S01-Boudoir.png：闺房格窗晨光＋榻，避开地面小青砖
src = Image.open(os.path.join(ASSET, '崔寓母版_闺房门内_v1_ref1920.jpg')).convert('RGB')
save16(src.crop((620, 250, 1520, 756)), os.path.join(D1, 'CROP-S01-Boudoir.png'))

# 2) CROP-S01-Temple.png：普救寺上半横向群落，邻域石阶覆盖香炉与烟（B5 S04 空炉口径）
src = Image.open(os.path.join(ASSET, '普救寺母版_山门至佛殿回廊_EP01_v1_ref1920.jpg')).convert('RGB')
crop = src.crop((240, 40, 1800, 917))  # 1560x877 = 16:9
# 香炉/烟在全图坐标约 x=880..1040, y=650..960 -> 裁切内 x=640..800, y=610..877
# 用左侧相邻石阶/台阶带填补，淡羽化边缘
patch = crop.crop((430, 610, 590, 877)).resize((160, 267), Image.LANCZOS)
mask = Image.new('L', (160, 267), 0)
dm = ImageDraw.Draw(mask)
for x in range(160):
    a = min(255, int(255 * min(x, 159 - x) / 24.0))
    dm.line([(x, 0), (x, 267)], fill=a)
crop.paste(patch, (640, 610), mask)
save16(crop, os.path.join(D1, 'CROP-S01-Temple.png'))

# 3) CROP-S01-GardenStep.png：石阶苔痕与落花质感（花瓣色由文字改淡绯杜鹃）
src = Image.open(os.path.join(ASSET, '崔寓母版_后花园_梨花深院_v2_ref1920.jpg')).convert('RGB')
save16(src.crop((600, 540, 1560, 1080)), os.path.join(D1, 'CROP-S01-GardenStep.png'))

# 4) CROP-S01-CorridorWood.png：廊柱暗木与晨光光色（仅借木质光色，禁投正厅母版）
src = Image.open(os.path.join(ASSET, '崔寓母版_廊道望门_v1_ref1920.jpg')).convert('RGB')
save16(src.crop((400, 80, 1360, 620)), os.path.join(D1, 'CROP-S01-CorridorWood.png'))

# 5) 联卡_红娘_欢郎_v1.jpg：横向双半幅并列，8.08% 白中缝，无文字
a = Image.open(os.path.join(ROOT, '00_全剧/drafts/C3_场景与道具/face_refs/头像_红娘.jpg')).convert('RGB')
b = Image.open(os.path.join(ROOT, '00_全剧/approved/C2_定妆/C2_定妆-欢郎_v1.jpg')).convert('RGB')
H = 1024
a = a.resize((H, H), Image.LANCZOS)                     # 1024x1024 原比例
b = b.resize((int(H * b.width / b.height), H), Image.LANCZOS)  # 667x1024 原比例
seam = 180                                               # 180/(1024+180+667)=9.58%
out = Image.new('RGB', (a.width + seam + b.width, H), (255, 255, 255))
out.paste(a, (0, 0))
out.paste(b, (a.width + seam, 0))
save16(out, os.path.join(D1, '联卡_红娘_欢郎_v1.jpg'))
print('seam_pct', round(seam / out.width * 100, 2))

# 6) 分镜对照示意（用于回答 C02-P1b 是哪个）：旧 11 片段 vs 新 15 片段
old = [
    ('C01-P1 6.0', 'A 正厅中景·定场'), ('C02-P1 8.0', 'B 正厅近景·家世'),
    ('C03-P1 7.5', 'B 正厅近景·郑恒'), ('C04-P1 9.0', 'B 正厅近景·扶柩/寺'),
    ('C04-P2 6.5', 'B 正厅近景·西厢/信'), ('C05-P1 4.0', 'B 正厅近景·垂眼'),
    ('C06-P1 5.5', 'B 正厅近景·三四口'), ('C07-P1 5.5', 'C 茶盏手特写'),
    ('C07-P2 5.5', '茶盏手/OS(旧)'), ('C08-P1 4.0', 'C 指尖盏边'),
    ('C09-P1 3.5', 'A 正厅中景·唤红娘'),
]
new = [
    ('C01-P1 6.0', 'A 正厅中景·定场', 'OK'),
    ('C02-P1a 4.5', 'B 正厅近景·家世前半', 'OK'),
    ('C02-P1b 3.5', '★ 闺房窗侧·莺莺素白背影(不露正脸)', 'NEW'),
    ('C03-P1 7.5', 'B 正厅近景·郑恒(视觉重点X)', 'OK'),
    ('C03b-P1 6.0', '★ 廊下·红娘＋欢郎候命(原著28字)', 'NEW'),
    ('C04-P1a 5.0', '★ 偏殿·灵柩空景=Plate-Coffin', 'NEW'),
    ('C04-P1b 4.0', '★ 普救寺殿塔外景', 'NEW'),
    ('C04-P2a 3.0', 'B 正厅近景·西厢权且安下', 'SPLIT'),
    ('C04-P2b 3.5', '★ 外廊·唐制家书朱砂印＋竹青袖手', 'NEW'),
    ('C05-P1 4.0', 'B 正厅近景·垂眼沉气', 'OK'),
    ('C06-P1 5.5', 'B 正厅近景·三四口人', 'OK'),
    ('C07-P1 5.5', 'C 茶盏与右手特写', 'OK'),
    ('C07-P2 5.5', '★ 院角石阶·淡绯杜鹃落花(替换旧)', 'NEW'),
    ('C08-P1 4.0', 'C 指尖盏边', 'OK'),
    ('C09-P1 3.5', 'A 正厅中景·唤红娘', 'OK'),
]
W, H2 = 1500, 1060
img = Image.new('RGB', (W, H2), (245, 243, 238))
d = ImageDraw.Draw(img)
f = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 20)
fb = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 26)
fs = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 17)
d.text((36, 22), 'EP01 S01 老夫人自叙段：旧 11 片段 65.0s  →  重构 15 片段 71.0s（仅 +6.0s）', font=fb, fill=(30, 30, 30))
d.text((36, 60), '★ = 新增/替换的画外切镜（共 6 处）｜C02-P1b 是第 3 行：闺房窗侧莺莺素白背影 3.5s，不露正脸', font=f, fill=(160, 40, 40))
# left column old
d.rounded_rectangle((30, 100, 700, 1030), radius=10, fill=(255, 255, 255), outline=(200, 200, 200), width=2)
d.text((50, 116), '现行 D2 v1（C01–C09＝65.0 s／11 片段）', font=f, fill=(60, 60, 60))
y = 165
for code, desc in old:
    d.rounded_rectangle((50, y, 680, y + 66), radius=6, fill=(246, 246, 246))
    d.text((66, y + 8), code + '  |  ' + desc, font=f, fill=(40, 40, 40))
    y += 76
# right column new
d.rounded_rectangle((720, 100, 1470, 1030), radius=10, fill=(255, 255, 255), outline=(200, 200, 200), width=2)
d.text((740, 116), '重构草案 v2（C01–C09＝71.0 s／15 片段）', font=f, fill=(60, 60, 60))
y = 165
for code, desc, tag in new:
    is_new = tag in ('NEW', 'SPLIT')
    bg = (255, 241, 236) if tag == 'NEW' else ((240, 246, 255) if tag == 'SPLIT' else (246, 246, 246))
    d.rounded_rectangle((740, y, 1450, y + 50), radius=6, fill=bg)
    d.text((754, y + 14), code, font=fs, fill=(150, 35, 35) if tag == 'NEW' else (40, 40, 40))
    d.text((940, y + 14), desc, font=fs, fill=(150, 35, 35) if tag == 'NEW' else (40, 40, 40))
    y += 56
outp = os.path.join(REV, 'S01_重构分镜对照示意_v1.jpg')
img.save(outp, quality=92)
print(os.path.basename(outp), img.size, os.path.getsize(outp), 'sha16', sha16(outp))
