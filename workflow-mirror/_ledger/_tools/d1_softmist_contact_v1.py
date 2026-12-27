# -*- coding: utf-8 -*-
"""四格对照板：原图 / 生成端 / 后期端强档 / 后期端轻档（零额度派生）。"""
import hashlib
import os
from PIL import Image, ImageDraw

ROOT = "D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01"
PANELS = [
    ("ORIGINAL  S04-C18-P2_首帧_01", "D1_EP01_S04-C18-P2_首帧_01.jpg"),
    ("GEN-SIDE  soft mist variant", "D1_EP01_S04-C18-P2_首帧_柔雾生成端_01.jpg"),
    ("POST-SIDE  strong (v2)", "D1_EP01_S04-C18-P2_首帧_柔雾后期端_02.jpg"),
    ("POST-SIDE  mild (v1)", "D1_EP01_S04-C18-P2_首帧_柔雾后期端_01.jpg"),
]
PW, PH, BAR = 672, 378, 24
out = Image.new("RGB", (PW * 2, (PH + BAR) * 2), (24, 24, 24))
draw = ImageDraw.Draw(out)
for i, (label, fn) in enumerate(PANELS):
    col, row = i % 2, i // 2
    x, y = col * PW, row * (PH + BAR)
    im = Image.open(os.path.join(ROOT, fn)).convert("RGB").resize((PW, PH), Image.Resampling.LANCZOS)
    out.paste(im, (x, y + BAR))
    draw.text((x + 10, y + 6), label, fill=(235, 235, 235))
dst = os.path.join(ROOT, "柔雾对照_S04C18P2_四格.jpg")
out.save(dst, "JPEG", quality=94, subsampling=0)
print(dst, os.path.getsize(dst), hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16])
