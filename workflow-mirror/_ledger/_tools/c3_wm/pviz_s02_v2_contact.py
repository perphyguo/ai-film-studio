# -*- coding: utf-8 -*-
"""S02 十三镜横移白模 v2：首尾联系表 + v1/v2 重复度量化对照（零额度）"""
from PIL import Image, ImageDraw
import numpy as np, json, os, hashlib

ROOT = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/previz_EP01"
V1 = os.path.join(ROOT, "S02_十三镜横移")
V2 = os.path.join(ROOT, "S02_十三镜横移_v2_差异化机位")
SHOTS = json.load(open(os.path.join(V2, "_shots.json"), encoding="utf-8"))

def load(base, n):
    return Image.open(os.path.join(base, "_frames", "g_%04d.png" % n)).convert("RGB")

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
        a, b = load(V2, s["start"]), load(V2, s["end"])
        dx, dy = shift_est(a, b)
        dr.text((6, y), "%s | %s | %.1fs | %dmm" %
                (s["shot"], s["scale"], s["dur"], s["lens"]), fill="black")
        dr.text((W + 16, y), "%s END | bg shift dx=%d dy=%d" % (s["shot"], dx, dy), fill="black")
        board.paste(a.resize((W, H), Image.LANCZOS), (6, y + 18))
        board.paste(b.resize((W, H), Image.LANCZOS), (W + 16, y + 18))
    p = os.path.join(V2, "PREVIZ-S02_v2_十三镜首尾联系表_%s.jpg" % part)
    board.save(p, quality=90)
    print("SHEET", os.path.basename(p), hashlib.sha256(open(p, "rb").read()).hexdigest()[:16])

# pairwise start-frame MAE (0–255)
def mat(base, start_key):
    return [np.asarray(load(base, s[start_key]), dtype=float) for s in SHOTS]

def pairs(arr, tag):
    out = []
    for i in range(len(arr)):
        for j in range(i + 1, len(arr)):
            out.append((float(np.mean(np.abs(arr[i] - arr[j]))), SHOTS[i]["shot"], SHOTS[j]["shot"]))
    out.sort()
    print("=== %s closest 10 pairs (start-frame MAE) ===" % tag)
    for v, a, b in out[:10]:
        print("  %5.2f  %s vs %s" % (v, a, b))
    print("  median %.2f  min %.2f  max %.2f" %
          (np.median([x[0] for x in out]), out[0][0], out[-1][0]))
    return out

p1 = pairs(mat(V1, "start"), "V1")
p2 = pairs(mat(V2, "start"), "V2")
print("=== V2 bg shift ===")
for s in SHOTS:
    dx, dy = shift_est(load(V2, s["start"]), load(V2, s["end"]))
    print(s["shot"], "lens", s["lens"], "drift_m", s["drift_m"], "bg_shift", (dx, dy))
for f in ["PREVIZ-EP01_S02_十三镜横移_v2_总片_108.5s.mp4", "_shots.json"]:
    p = os.path.join(V2, f)
    if os.path.exists(p):
        print("SHA", hashlib.sha256(open(p, "rb").read()).hexdigest()[:16], len(open(p, "rb").read()), f)
