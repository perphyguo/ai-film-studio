# -*- coding: utf-8 -*-
"""S02-C02-P1 对照板：MPFB 静态真人轮廓＋大马 vs Quaternius UAL1 动态假人＋缩马（零额度）"""
from PIL import Image, ImageDraw, ImageFont
import os, hashlib

FONT = ImageFont.truetype(r"C:/Windows/Fonts/msyh.ttc", 14)
ROOT = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/previz_EP01"
MPFB = os.path.join(ROOT, "MPFB_人物白模_AB", "_frames")
QUAT = os.path.join(ROOT, "QUAT_动态白模_AB", "_frames")
OUT = os.path.join(ROOT, "QUAT_动态白模_AB")
PAIRS = [("START", 1), ("MID", 31), ("END", 60)]

W, H = 480, 270
board = Image.new("RGB", (2 * W + 30, len(PAIRS) * (H + 28) + 10), (244, 244, 244))
dr = ImageDraw.Draw(board)
for i, (tag, n) in enumerate(PAIRS):
    y = 6 + i * (H + 28)
    a = Image.open(os.path.join(MPFB, "m_%04d.png" % n)).convert("RGB")
    b = Image.open(os.path.join(QUAT, "q_%04d.png" % n)).convert("RGB")
    dr.text((6, y), "MPFB 静态真人轮廓＋旧大马 | S02-C02-P1 %s" % tag, fill="black", font=FONT)
    dr.text((W + 16, y), "Quaternius CC0 动态假人＋缩马 | S02-C02-P1 %s" % tag, fill="black", font=FONT)
    board.paste(a.resize((W, H), Image.LANCZOS), (6, y + 18))
    board.paste(b.resize((W, H), Image.LANCZOS), (W + 16, y + 18))
p = os.path.join(OUT, "AB_S02-C02-P1_MPFB静态大马_vs_QUAT动态缩马.jpg")
board.save(p, quality=92)
print("AB_SHEET", os.path.basename(p), hashlib.sha256(open(p, "rb").read()).hexdigest()[:16])

# 动态步态 6 帧联系表（同机位连续时间采样）
SEQ = [1, 10, 20, 30, 40, 50, 60]
sw, sh = 320, 180
cols = 4
rows = 2
sheet = Image.new("RGB", (cols * (sw + 12) + 10, rows * (sh + 26) + 10), (244, 244, 244))
d2 = ImageDraw.Draw(sheet)
for idx, n in enumerate(SEQ):
    c, r = idx % cols, idx // cols
    x, y = 10 + c * (sw + 12), 6 + r * (sh + 26)
    im = Image.open(os.path.join(QUAT, "q_%04d.png" % n)).convert("RGB")
    d2.text((x, y), "QUAT 动态帧 %02d  t=%.2fs" % (n, (n - 1) / 8.0), fill="black", font=FONT)
    sheet.paste(im.resize((sw, sh), Image.LANCZOS), (x, y + 18))
p2 = os.path.join(OUT, "QUAT_动态步态_7帧联系表.jpg")
sheet.save(p2, quality=92)
print("MOTION_SHEET", os.path.basename(p2), hashlib.sha256(open(p2, "rb").read()).hexdigest()[:16])
for f in ["PREVIZ-EP01_S02-C02-P1_QUAT动态白模_缩马_7.5s.mp4"]:
    q = os.path.join(OUT, f)
    print("SHA", hashlib.sha256(open(q, "rb").read()).hexdigest()[:16], os.path.getsize(q), f)
