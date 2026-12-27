# -*- coding: utf-8 -*-
"""Zero-credit depth-guided bokeh experiment on v36 (2K) using the local Blender depth map.
Per-pixel variable-radius Gaussian blur driven by depth values (near white = sharp focus plane,
far darker = progressively stronger defocus). No hand-drawn ellipse mask; reversible experiment.
"""
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np

ROOT = Path(r"D:/漫剧/03_西厢记/21集_工作流")
SRC = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_深度硬锁_HIGH_2K_01.jpg"
DEPTH = ROOT / "00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/DEPTH-S04-11_莺莺近景_近白远黑.png"
OUT = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_景深散景_深度图引导_01.jpg"

im = Image.open(SRC).convert("RGB")
W, H = im.size
d = np.asarray(Image.open(DEPTH).convert("L").resize((W, H), Image.LANCZOS), dtype=np.float32)

# Focus plane: Yingying's near-white depth (>=202). Radius grows with depth distance.
radius = np.clip((202.0 - d) / 52.0 * 26.0, 0.0, 26.0)
# Smooth radius map slightly to avoid depth-map aliasing edges
rm = Image.fromarray(radius.astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(6))
radius = np.asarray(rm, dtype=np.float32)

levels = [0.0, 3.0, 7.0, 13.0, 20.0, 26.0]
acc = np.zeros((H, W, 3), dtype=np.float32)
wsum = np.zeros((H, W), dtype=np.float32)
step = 4.0
for s in levels:
    if s == 0.0:
        cur = np.asarray(im, dtype=np.float32)
    else:
        cur = np.asarray(im.filter(ImageFilter.GaussianBlur(s)), dtype=np.float32)
    w = np.clip(1.0 - np.abs(radius - s) / step, 0.0, 1.0)
    # Ensure coverage everywhere (gap-free between levels)
    if s == 0.0:
        w = np.maximum(w, (radius <= 1.5).astype(np.float32))
    acc += cur * w[..., None]
    wsum += w
out = np.clip(acc / np.maximum(wsum[..., None], 1e-5), 0, 255).astype(np.uint8)
Image.fromarray(out).save(OUT, quality=94)
print("OUT", OUT.name, Image.open(OUT).size, OUT.stat().st_size)
print("radius mean", round(float(radius.mean()), 2), "p10/50/90", np.percentile(radius, [10, 50, 90]).round(1))
