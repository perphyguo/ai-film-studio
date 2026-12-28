# -*- coding: utf-8 -*-
"""Inspect helper (Blender numpy) for big renders.
  blender -b -P view_helpers.py -- view <in.png> <out.jpg> <w> <h>
  blender -b -P view_helpers.py -- crop <in.png> <out.png> <x> <y> <w> <h>   (x,y = top-left pixel coords)
"""
import sys
import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
mode = a[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.view_settings.view_transform = "Standard"
s.view_settings.look = "None"
s.render.image_settings.color_mode = "RGB"
if mode == "view":
    src, out, w, h = a[1], a[2], int(a[3]), int(a[4])
    im = bpy.data.images.load(src)
    im.scale(w, h)
    buf = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(buf)
    n = bpy.data.images.new("v", width=w, height=h)
    n.pixels.foreach_set(buf)
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 88
    n.save_render(out, scene=s)
    print("VIEW", out, w, h)
else:
    src, out, x, y, w, h = a[1], a[2], int(a[3]), int(a[4]), int(a[5]), int(a[6])
    im = bpy.data.images.load(src)
    W, H = im.size
    buf = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(buf)
    arr = buf.reshape(H, W, 4)            # rows bottom-up
    y0 = H - (y + h)                      # convert top-left y to bottom-up start
    crop = np.ascontiguousarray(arr[y0:y0 + h, x:x + w, :].copy())
    n = bpy.data.images.new("c", width=w, height=h)
    n.pixels.foreach_set(crop.ravel())
    s.render.image_settings.file_format = "PNG"
    n.save_render(out, scene=s)
    print("CROP", out, w, h, "from", W, H)
