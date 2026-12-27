# -*- coding: utf-8 -*-
"""S04-C12-P1 60mm 特写级柔雾三联对照板（零额度派生）。"""
import hashlib
import os
from PIL import Image, ImageDraw

ROOT = "D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01"
PANELS = [
    ("A  BASELINE  S04-C12-P1", "D1_EP01_S04-C12-P1_首帧_柔雾试验_基线_01.jpg"),
    ("B  GEN-SIDE soft mist", "D1_EP01_S04-C12-P1_首帧_柔雾试验_生成端_01.jpg"),
    ("C  POST-SIDE strong", "D1_EP01_S04-C12-P1_首帧_柔雾试验_后期端_01.jpg"),
]
PW, PH, BAR = 672, 378, 24
out = Image.new("RGB", (PW * 3, PH + BAR), (24, 24, 24))
draw = ImageDraw.Draw(out)
for i, (label, fn) in enumerate(PANELS):
    x = i * PW
    im = Image.open(os.path.join(ROOT, fn)).convert("RGB").resize((PW, PH), Image.Resampling.LANCZOS)
    out.paste(im, (x, BAR))
    draw.text((x + 10, 6), label, fill=(235, 235, 235))
dst = os.path.join(ROOT, "柔雾特写对照_S04C12P1_三联.jpg")
out.save(dst, "JPEG", quality=94, subsampling=0)
print(dst, os.path.getsize(dst), hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16])
