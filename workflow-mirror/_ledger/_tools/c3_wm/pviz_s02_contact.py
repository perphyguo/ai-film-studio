# -*- coding: utf-8 -*-
"""S02 十三镜横移白模：首尾联系表 + 背景位移粗测（零额度）"""
from PIL import Image, ImageDraw
import numpy as np, json, os, hashlib

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/previz_EP01/S02_十三镜横移"
SHOTS = json.load(open(os.path.join(BASE, "_shots.json"), encoding="utf-8"))

def load(n):
    return Image.open(os.path.join(BASE, "_frames", "g_%04d.png" % n)).convert("RGB")

def shift_est(a, b):
    A = np.asarray(a.convert("L"), dtype=float)[70:230, :]
    B = np.asarray(b.convert("L"), dtype=float)[70:230, :]
    best = (1e9, 0, 0)
    for dy in range(-10, 11, 2):
        for dx in range(-20, 21, 2):
            bs = B[12 + dy:A.shape[0] - 12 + dy, 24 + dx:A.shape[1] - 24 + dx]
            ar = A[12:A.shape[0] - 12, 24:A.shape[1] - 24]
            if bs.shape != ar.shape:
                continue
            v = float(np.mean((ar - bs) ** 2))
            if v < best[0]:
                best = (v, dx, dy)
    return best[1], best[2]

for part, rows in [("1", SHOTS[:7]), ("2", SHOTS[7:])]:
    W, H = 320, 180
    board = Image.new("RGB", (2 * W + 30, len(rows) * (H + 26) + 10), (244, 244, 244))
    dr = ImageDraw.Draw(board)
    for i, s in enumerate(rows):
        y = 6 + i * (H + 26)
        a, b = load(s["start"]), load(s["end"])
        dx, dy = shift_est(a, b)
        dr.text((6, y), "%s START | %s | %.1fs | drift %.3fm" %
                (s["shot"], "riders" if s["riders"] else "empty", s["dur"], s["drift_m"]), fill="black")
        dr.text((W + 16, y), "%s END | bg shift dx=%d dy=%d" % (s["shot"], dx, dy), fill="black")
        board.paste(a.resize((W, H), Image.LANCZOS), (6, y + 18))
        board.paste(b.resize((W, H), Image.LANCZOS), (W + 16, y + 18))
    p = os.path.join(BASE, "PREVIZ-S02_十三镜首尾联系表_%s.jpg" % part)
    board.save(p, quality=90)
    print("SHEET", os.path.basename(p), hashlib.sha256(open(p, "rb").read()).hexdigest()[:16])

print("--- SHIFT ---")
for s in SHOTS:
    dx, dy = shift_est(load(s["start"]), load(s["end"]))
    print(s["shot"], "drift_m", s["drift_m"], "bg_shift", (dx, dy))
for f in ["PREVIZ-EP01_S02_十三镜横移_总片_108.5s.mp4", "_shots.json"]:
    p = os.path.join(BASE, f)
    print("SHA", hashlib.sha256(open(p, "rb").read()).hexdigest()[:16], len(open(p, "rb").read()), f)
