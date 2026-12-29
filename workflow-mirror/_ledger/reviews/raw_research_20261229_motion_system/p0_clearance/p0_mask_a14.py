# -*- coding: utf-8 -*-
"""Pixel-accurate silhouette masks for the rig A/B (occlusion truth vs conservative bbox).

Opens rig_ab_blocking_v1.blend, renders each character alone with film_transparent
(960x540, 8 TAA), then measures per-frame silhouette area, true pixel overlap and
per-row horizontal screen gap.  Output: out/masks/mask_sil_{A,B}_{f:04d}.png + summary.json

Usage: blender -b -P mask_overlap_rig_ab.py -- [frames]
"""
import sys, os, json, time
import bpy
import numpy as np

ROOT = r"D:\漫剧\03_西厢记\21集_工作流\_ledger\reviews\raw_research_20261229_motion_system\p0_clearance"
OUT = os.path.join(ROOT, "out")
MASK_DIR = os.path.join(OUT, "a14", "masks")
os.makedirs(MASK_DIR, exist_ok=True)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if argv:
    FRAMES = [int(x) for x in argv[0].split(",")]
else:
    FRAMES = [1, 42, 48] + list(range(58, 75)) + [96]

bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, os.path.join("a14", "rig_ab_blocking_a14.blend")))
sc = bpy.context.scene
sc.render.film_transparent = True
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 8
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.image_settings.color_depth = "8"

meshes = {"A": bpy.data.objects["RIG_A_Yingying_proxy"], "B": bpy.data.objects["RIG_B_Hongniang_proxy"]}
all_objs = list(sc.objects)
orig_hide = {o.name: o.hide_render for o in all_objs}

t0 = time.time()
paths = {}
for f in FRAMES:
    sc.frame_set(f)
    for key in ("A", "B"):
        tgt = meshes[key]
        for o in all_objs:
            o.hide_render = (o != tgt)
        fp = os.path.join(MASK_DIR, "mask_sil_%s_%04d.png" % (key, f))
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        paths[(key, f)] = fp
for o in all_objs:
    o.hide_render = orig_hide[o.name]
print("MASK_RENDER_DONE", len(FRAMES) * 2, "in %.1fs" % (time.time() - t0), flush=True)


def load_alpha(fp):
    im = bpy.data.images.load(fp)
    w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(px)
    a = px.reshape(h, w, 4)[:, :, 3] > 0.5
    bpy.data.images.remove(im)
    return a


summary = []
for f in FRAMES:
    aA = load_alpha(paths[("A", f)])
    aB = load_alpha(paths[("B", f)])
    H, W = aA.shape
    ov = int(np.logical_and(aA, aB).sum())
    # per-row horizontal gap: A is screen-right, B screen-left
    gap_min = None
    for row in range(H):
        ra = np.flatnonzero(aA[row]); rb = np.flatnonzero(aB[row])
        if ra.size and rb.size:
            g = int(ra.min()) - int(rb.max()) - 1
            if gap_min is None or g < gap_min:
                gap_min = g
    summary.append(dict(f=f, coverA=int(aA.sum()), coverB=int(aB.sum()), overlap_px=ov,
                        row_gap_px_halfres=gap_min, row_gap_px=(None if gap_min is None else gap_min * 2)))
    print("MASKCMP f%03d coverA %6d coverB %6d overlap %5d row_gap_half %s" % (f, aA.sum(), aB.sum(), ov, gap_min), flush=True)

with open(os.path.join(MASK_DIR, "summary.json"), "w", encoding="utf-8") as fh:
    json.dump(dict(res=[W, H], full_res=[1920, 1080], note="alpha>0.5, row gap = min over rows of (min x of A - max x of B - 1), A right of B", frames=summary), fh, indent=1)
print("MASK_SUMMARY_DONE", flush=True)
