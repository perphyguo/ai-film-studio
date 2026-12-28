# -*- coding: utf-8 -*-
"""TEST-01 post/grade pass (总控 regenerated: the in-script grade() saved the graded buffer through
save_render without re-applying exposure 1.7 -> ~1.7 stops too dark). Works in display space on
FINAL_clean.png and writes a raw PNG (verified byte-exact round-trip).
  blender -b -P grade_test01.py
"""
from pathlib import Path
import bpy
import numpy as np

R = Path(r"D:\漫剧\03_西厢记\21集_工作流\_ledger\reviews\raw_research_20261228_film_still_test01\codex\renders")
src = R / "FINAL_clean.png"
dst = R / "FINAL_graded.png"

im = bpy.data.images.load(str(src))
W, H = im.size
buf = np.empty(W * H * 4, np.float32)
im.pixels.foreach_get(buf)
a = buf.reshape(H, W, 4)[..., :3].astype(np.float32)
u = a.copy()


def blur(x, k):
    return sum(np.roll(x, i * k, axis=j) for i in (-1, 1) for j in (0, 1)) / 4.0


lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]

# 1) highlight bloom (soft, warm)
m = np.clip((lum - 0.70) / 0.30, 0, 1) ** 1.3
g = m
for k in (2, 4, 8, 16, 32):
    g = (g + blur(g, k)) / 2.0
u = u + g[..., None] * np.array([0.085, 0.043, 0.021], np.float32)

# 2) halation on the hottest areas (flame / bright paper)
m2 = np.clip((lum - 0.88) / 0.12, 0, 1)
hb = blur(m2, 10) + blur(m2, 22)
mx = float(hb.max())
if mx > 0:
    hb = hb / mx
u = u + hb[..., None] * np.array([0.040, 0.016, 0.007], np.float32)

# 3) gentle unsharp to recover micro contrast
u = u + 0.16 * (u - blur(u, 1))

# 4) vignette (~0.12 stop at corners)
ay, ax = np.ogrid[-1:1:H * 1j, -1:1:W * 1j]
r2 = ax * ax + ay * ay
u = u * (1.0 - 0.115 * r2)[..., None]

# 5) film grain (luma-dominant)
rng = np.random.default_rng(20261228)
gr = rng.normal(0, 0.0085, (H, W, 1)).astype(np.float32)
gc = rng.normal(0, 0.0022, (H, W, 3)).astype(np.float32)
u = u + gr + gc

u = np.clip(u, 0, 1)
out = np.empty((H, W, 4), np.float32)
out[..., :3] = u
out[..., 3] = 1.0
n = bpy.data.images.new("graded", width=W, height=H, alpha=False, float_buffer=False)
n.pixels.foreach_set(out.ravel())
n.filepath_raw = str(dst)
n.file_format = "PNG"
n.save()
print("GRADED", dst, W, H, "mean", float(u.mean()), "clip_hi", float((a >= 0.999).mean()))
