# -*- coding: utf-8 -*-
"""Zero-credit bokeh experiment with GrabCut subject protection on v36 (2K).
Protects Yingying's silhouette from the generated image itself; everything else gets
depth-weighted blur from the local white-model depth map. No hand-drawn ellipse mask.
"""
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np, cv2

ROOT = Path(r"D:/漫剧/03_西厢记/21集_工作流")
SRC = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_深度硬锁_HIGH_2K_01.jpg"
DEPTH = ROOT / "00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/DEPTH-S04-11_莺莺近景_近白远黑.png"
OUT = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_景深散景_主体分割_03.jpg"
MASK_DBG = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_景深散景_主体分割诊断.png"

im = Image.open(SRC).convert("RGB")
W, H = im.size
arr = np.asarray(im)
S = 1344.0 / W  # coordinate scale to 1344x756 reference

# GrabCut at half resolution (1360x765) for speed
small = cv2.resize(arr, (1360, 765), interpolation=cv2.INTER_AREA)
k = 1360.0 / 1344.0
mask = np.full(small.shape[:2], cv2.GC_PR_BGD, np.uint8)
bgd = np.zeros((1, 65), np.float64)
fgd = np.zeros((1, 65), np.float64)

def rect(x1, y1, x2, y2, val):
    cv2.rectangle(mask, (int(x1*k), int(y1*k)), (int(x2*k), int(y2*k)), val, -1)

def circ(x, y, r, val):
    cv2.circle(mask, (int(x*k), int(y*k)), int(r*k), val, -1)

# Strong foreground seeds: Yingying head, chignon, face, chest, shoulders
circ(675, 205, 72, cv2.GC_FGD)   # face
circ(660, 95, 62, cv2.GC_FGD)    # chignon
circ(660, 430, 110, cv2.GC_FGD)  # chest
circ(555, 400, 45, cv2.GC_FGD)   # left shoulder
circ(780, 400, 42, cv2.GC_FGD)   # right shoulder
# Strong background seeds: Hongniang, columns, wall, courtyard
circ(940, 175, 55, cv2.GC_BGD)   # Hongniang face
circ(950, 380, 85, cv2.GC_BGD)   # Hongniang jacket
circ(260, 300, 90, cv2.GC_BGD)   # left column
circ(1100, 60, 90, cv2.GC_BGD)   # courtyard foliage
circ(1250, 300, 80, cv2.GC_BGD)  # right wall
rect(0, 0, 1344, 756, cv2.GC_PR_BGD)
# Probable foreground corridor for Yingying only (stops before Hongniang)
rect(470, 20, 860, 756, cv2.GC_PR_FGD)

cv2.grabCut(small, mask, None, bgd, fgd, 8, cv2.GC_INIT_WITH_MASK)
fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 1, 0).astype(np.uint8)
# Largest connected component containing Yingying's face
n, labels, stats, _ = cv2.connectedComponentsWithStats(fg, 8)
face_lbl = labels[int(205*k), int(675*k)]
fg = (labels == face_lbl).astype(np.uint8)
# Morphological close + feather
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
protect = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 9.0)
protect = np.asarray(Image.fromarray((protect*255).astype(np.uint8)).resize((W, H), Image.LANCZOS), dtype=np.float32)/255.0
Image.fromarray((protect*255).astype(np.uint8)).save(MASK_DBG)

# Depth-guided blur on everything except protected Yingying
d = np.asarray(Image.open(DEPTH).convert("L").resize((W, H), Image.LANCZOS), dtype=np.float32)
d = np.asarray(Image.fromarray(d.astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(10)), dtype=np.float32)
radius = np.clip((202.0 - d)/52.0 * 22.0, 0.0, 22.0)
radius = radius * (1.0 - protect)
radius = np.asarray(Image.fromarray(radius.astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(6)), dtype=np.float32)

levels = [0.0, 2.0, 5.0, 9.0, 14.0, 22.0]
acc = np.zeros((H, W, 3), dtype=np.float32)
wsum = np.zeros((H, W), dtype=np.float32)
step = 3.2
for s in levels:
    cur = np.asarray(im, dtype=np.float32) if s == 0.0 else np.asarray(im.filter(ImageFilter.GaussianBlur(s)), dtype=np.float32)
    w = np.clip(1.0 - np.abs(radius - s)/step, 0.0, 1.0)
    if s == 0.0:
        w = np.maximum(w, (radius <= 1.0).astype(np.float32))
    acc += cur * w[..., None]
    wsum += w
out = np.clip(acc / np.maximum(wsum[..., None], 1e-5), 0, 255).astype(np.uint8)
Image.fromarray(out).save(OUT, quality=94)
print("OUT", OUT.name, Image.open(OUT).size, OUT.stat().st_size, "fg ratio", round(float(fg.mean()), 3))
