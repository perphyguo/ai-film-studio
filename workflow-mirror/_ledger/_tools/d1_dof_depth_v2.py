# -*- coding: utf-8 -*-
"""Zero-credit depth-guided bokeh, gentle tier (max radius 18 px, depth map smoothed sigma=12)."""
from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np

ROOT = Path(r"D:/漫剧/03_西厢记/21集_工作流")
SRC = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_深度硬锁_HIGH_2K_01.jpg"
DEPTH = ROOT / "00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/DEPTH-S04-11_莺莺近景_近白远黑.png"
OUT = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_景深散景_深度图引导_02.jpg"

im = Image.open(SRC).convert("RGB")
W, H = im.size
d = np.asarray(Image.open(DEPTH).convert("L").resize((W, H), Image.LANCZOS), dtype=np.float32)
d = np.asarray(Image.fromarray(d.astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(12)), dtype=np.float32)

radius = np.clip((202.0 - d) / 52.0 * 18.0, 0.0, 18.0)
rm = Image.fromarray(radius.astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(8))
radius = np.asarray(rm, dtype=np.float32)

levels = [0.0, 2.0, 5.0, 9.0, 14.0, 18.0]
acc = np.zeros((H, W, 3), dtype=np.float32)
wsum = np.zeros((H, W), dtype=np.float32)
step = 3.0
for s in levels:
    cur = np.asarray(im, dtype=np.float32) if s == 0.0 else np.asarray(im.filter(ImageFilter.GaussianBlur(s)), dtype=np.float32)
    w = np.clip(1.0 - np.abs(radius - s) / step, 0.0, 1.0)
    if s == 0.0:
        w = np.maximum(w, (radius <= 1.0).astype(np.float32))
    acc += cur * w[..., None]
    wsum += w
out = np.clip(acc / np.maximum(wsum[..., None], 1e-5), 0, 255).astype(np.uint8)
Image.fromarray(out).save(OUT, quality=94)
print("OUT", OUT.name, Image.open(OUT).size, OUT.stat().st_size)
print("radius mean", round(float(radius.mean()), 2), "p10/50/90", np.percentile(radius, [10, 50, 90]).round(1))
