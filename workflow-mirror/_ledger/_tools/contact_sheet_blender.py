# -*- coding: utf-8 -*-
"""Stitch preview PNGs into a contact sheet JPEG using Blender's bundled numpy (system python has no numpy/PIL).

Usage:
  blender -b -P contact_sheet_blender.py -- <out.jpg> <cols> <cell_w> <cell_h> <in1.png> <in2.png> ...
Cell images are scaled to cell_w x cell_h; sheet background near-black; JPEG q95; Standard view transform.
"""
import sys
import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
out = argv[0]
cols = int(argv[1])
cw = int(argv[2])
ch = int(argv[3])
files = argv[4:]

bpy.ops.wm.read_factory_settings(use_empty=True)
step = 8
rows = (len(files) + cols - 1) // cols
X = (cw + step) * cols + step
Y = (ch + step) * rows + step
sheet = np.ones((Y, X, 4), np.float32)
sheet[:, :, :3] = 0.008
for j, f in enumerate(files):
    im = bpy.data.images.load(f)
    im.scale(cw, ch)
    buf = np.empty(cw * ch * 4, np.float32)
    im.pixels.foreach_get(buf)
    x = step + (j % cols) * (cw + step)
    y = Y - (1 + j // cols) * (ch + step)
    sheet[y:y + ch, x:x + cw] = buf.reshape(ch, cw, 4)
    bpy.data.images.remove(im)

im = bpy.data.images.new("Sheet", width=X, height=Y, float_buffer=True)
im.pixels.foreach_set(sheet.ravel())
s = bpy.context.scene
s.view_settings.view_transform = "Standard"
s.view_settings.look = "None"
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 95
s.render.image_settings.color_mode = "RGB"
im.save_render(out, scene=s)
print("SHEET", out, X, Y, len(files))
