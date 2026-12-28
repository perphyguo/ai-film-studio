# -*- coding: utf-8 -*-
"""Render a neutral-gray 'white model' (clay) of INT_06 莺莺闺房 from pujuesi_interiors_P3.blend.

Per the white-model-to-realism recipe (F path):
  - neutral gray #B8B8B8 (linear 0.479), roughness 0.88, spec 0.2, metallic 0
  - daylight rig kept but neutralised to white; candle point lights off; no emission (all mats overridden)
  - AgX; Cycles 40 spp + OIDN; 2304x1296

Usage: blender -b -P clay_INT06.py -- <out_png> [scale_percent] [samples] [exposure]
"""
import sys
import time
import bpy
import numpy as np

work = r"D:\漫剧\03_西厢记\21集_工作流\_ledger\reviews\raw_research_20261229_int06_clay_realism"
blend = r"D:\漫剧\03_西厢记\21集_工作流\_ledger\reviews\raw_research_20261228_temple_assets_gpt63\out\assets\pujuesi_interiors_P3.blend"
args = sys.argv[sys.argv.index("--") + 1:]
out_png = args[0]
scale = int(args[1]) if len(args) > 1 else 100
samples = int(args[2]) if len(args) > 2 else 40
exposure = float(args[3]) if len(args) > 3 else -0.48

bpy.ops.wm.open_mainfile(filepath=blend)
s = bpy.context.scene
ROOM = "INT_06_莺莺闺房"

for c in s.collection.children:
    c.hide_render = (c.name != ROOM)
    c.hide_viewport = (c.name != ROOM)

coll = bpy.data.collections[ROOM]

# neutral gray clay material
clay = bpy.data.materials.new("CLAY_neutral")
clay.use_nodes = True
bs = clay.node_tree.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value = (0.479, 0.479, 0.479, 1.0)
bs.inputs["Roughness"].default_value = 0.88
bs.inputs["Metallic"].default_value = 0.0
for key in ("Specular IOR Level", "Specular"):
    if key in bs.inputs:
        bs.inputs[key].default_value = 0.20
        break

n_mesh = n_slot = 0
for o in coll.objects:
    if o.type == "MESH":
        n_mesh += 1
        for i in range(len(o.material_slots)):
            o.material_slots[i].material = clay
            n_slot += 1
    elif o.type == "LIGHT":
        d = o.data
        if o.name.startswith("烛光"):
            o.hide_render = True
        else:
            d.color = (1.0, 1.0, 1.0)
            base = o.name.split(".")[0]
            k = {"东格主光": 1.5, "南窗": 0.55, "西窗": 0.35, "天花漫反射": 0.45, "早照": 1.0}.get(base, 1.0)
            d.energy = d.energy * k
# also loop link for collection children if any
print("CLAY meshes", n_mesh, "slots", n_slot, flush=True)

# camera
s.camera = bpy.data.objects[ROOM]

# render settings
s.render.engine = "CYCLES"
dev = "CPU"
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.refresh_devices()
    for d in prefs.devices:
        d.use = (d.type == "CUDA")
        if d.use:
            dev = d.name
except Exception as e:
    print("DEV ERR", e, flush=True)
s.cycles.device = "GPU" if dev != "CPU" else "CPU"
s.cycles.samples = samples
s.cycles.use_adaptive_sampling = True
s.cycles.use_denoising = True
try:
    s.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
s.render.resolution_x = 2304
s.render.resolution_y = 1296
s.render.resolution_percentage = scale
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = exposure
s.view_settings.gamma = 1.0
s.render.filepath = out_png
print("CLAY device", dev, "res", s.render.resolution_x, s.render.resolution_y, scale, "spp", samples, "exp", exposure, flush=True)
t0 = time.time()
bpy.ops.render.render(write_still=True)
print("CLAY render_s", round(time.time() - t0, 1), "->", out_png, flush=True)

# quick tonal stats
try:
    im = bpy.data.images.load(out_png)
    W, H = im.size
    b = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(b)
    a = b.reshape(H, W, 4)[:, :, :3]
    r, g, bl = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * bl
    mx = a.max(axis=-1); mn = a.min(axis=-1)
    sat = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
    print("CLAY stats size", W, H, "mean", round(float(lum.mean()), 3),
          "dark<0.08", str(round(float((lum < 0.08).mean() * 100), 1)) + "%",
          "p50", round(float(np.percentile(lum, 50)), 3),
          "p99", round(float(np.percentile(lum, 99)), 3),
          "sat", round(float(sat.mean()), 3), flush=True)
except Exception as e:
    print("STATS ERR", e, flush=True)
