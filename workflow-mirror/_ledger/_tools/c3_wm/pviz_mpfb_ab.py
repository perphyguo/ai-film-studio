# -*- coding: utf-8 -*-
"""S02-C02-P1 人物白模 A/B 对照板：v2 色码方块人偶 vs 本机 MPFB 真人轮廓（零额度）"""
from PIL import Image, ImageDraw, ImageFont
import os, hashlib

FONT = ImageFont.truetype(r"C:/Windows/Fonts/msyh.ttc", 14)

ROOT = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/previz_EP01"
V2 = os.path.join(ROOT, "S02_十三镜横移_v2_差异化机位", "_frames")
AB = os.path.join(ROOT, "MPFB_人物白模_AB")
PAIRS = [("START", 49, 1), ("MID", 78, 31), ("END", 108, 60)]

W, H = 480, 270
board = Image.new("RGB", (2 * W + 30, len(PAIRS) * (H + 28) + 10), (244, 244, 244))
dr = ImageDraw.Draw(board)
for i, (tag, v2n, mn) in enumerate(PAIRS):
    y = 6 + i * (H + 28)
    a = Image.open(os.path.join(V2, "g_%04d.png" % v2n)).convert("RGB")
    b = Image.open(os.path.join(AB, "_frames", "m_%04d.png" % mn)).convert("RGB")
    dr.text((6, y), "v2 色码方块人偶 | S02-C02-P1 %s" % tag, fill="black", font=FONT)
    dr.text((W + 16, y), "MPFB CC0 真人轮廓白模 | S02-C02-P1 %s" % tag, fill="black", font=FONT)
    board.paste(a.resize((W, H), Image.LANCZOS), (6, y + 18))
    board.paste(b.resize((W, H), Image.LANCZOS), (W + 16, y + 18))
p = os.path.join(AB, "AB_S02-C02-P1_方块人偶_vs_MPFB白模.jpg")
board.save(p, quality=92)
print("AB_SHEET", os.path.basename(p), hashlib.sha256(open(p, "rb").read()).hexdigest()[:16])
for f in ["PREVIZ-EP01_S02-C02-P1_MPFB白模_7.5s.mp4"]:
    q = os.path.join(AB, f)
    print("SHA", hashlib.sha256(open(q, "rb").read()).hexdigest()[:16], os.path.getsize(q), f)
