# -*- coding: utf-8 -*-
"""X-MOS v1 P0 geometry audit: door-frame garment envelope + f62-f71 occlusion ROI.

Usage: blender -P p0_geometry_audit_a14.py (opens out/a14/rig_ab_blocking_a14.blend)
Reads the frozen rig A/B bake; writes p0_geometry_audit.json next to this script.
No modification to the .blend or to prior rig A/B artifacts.
"""
import bpy, json, math
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from pathlib import Path

P = Path(__file__).resolve().parent
OUT = P / "out" / "a14" / "p0_geometry_audit_a14.json"
RES_X, RES_Y = 1920, 1080
SOLIDS = [
    ("wall_L", -4.20, -0.45, -0.12, 0.12),
    ("wall_R", 0.45, 4.20, -0.12, 0.12),
    ("jamb_L", -0.53, -0.45, -0.15, 0.15),
    ("jamb_R", 0.45, 0.53, -0.15, 0.15),
]
ENVELOPES = [0.0, 0.020, 0.030, 0.040]


def sd_rect(px, py, x0, x1, y0, y1):
    dx = max(x0 - px, 0.0, px - x1)
    dy = max(y0 - py, 0.0, py - y1)
    if dx == 0 and dy == 0:
        return -min(px - x0, x1 - px, py - y0, y1 - py)
    return math.hypot(dx, dy)


def obstacle_clear(x, y):
    return min(sd_rect(x, y, *s[1:]) for s in SOLIDS)


def nearest_solid(x, y):
    return min(((sd_rect(x, y, *s[1:]), s[0]) for s in SOLIDS), key=lambda t: t[0])


bpy.ops.wm.open_mainfile(filepath=str(P / "out" / "a14" / "rig_ab_blocking_a14.blend"))
scene = bpy.context.scene
cam = scene.camera
rigs = {
    "A": dict(arm=bpy.data.objects["RIG_A_Yingying_armature"],
              mesh=bpy.data.objects["RIG_A_Yingying_proxy"]),
    "B": dict(arm=bpy.data.objects["RIG_B_Hongniang_armature"],
              mesh=bpy.data.objects["RIG_B_Hongniang_proxy"]),
}

# ---- 1. garment envelope audit on door frame -------------------------------
clear = {k: [] for k in ("A", "B")}
for f in range(1, 97):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for k in ("A", "B"):
        ev = rigs[k]["mesh"].evaluated_get(dg)
        me = ev.to_mesh()
        M = ev.matrix_world
        best = 1e9; best_pt = None; best_solid = None
        for v in me.vertices:
            w = M @ v.co
            if w.z >= 2.9:
                continue
            c, sname = nearest_solid(w.x, w.y)
            if c < best:
                best = c; best_pt = (round(w.x, 4), round(w.y, 4), round(w.z, 4)); best_solid = sname
        ev.to_mesh_clear()
        clear[k].append(dict(f=f, bare=round(best, 4), at=best_pt, solid=best_solid,
                             env={str(e): round(best - e, 4) for e in ENVELOPES}))

# ---- 2. joint projection for occlusion ROI (f62-f71) -----------------------
def proj(pt):
    c = world_to_camera_view(scene, cam, Vector(pt))
    return [round(c.x * RES_X, 1), round((1.0 - c.y) * RES_Y, 1)]  # top-left origin px

JOINTS = {
    "A": ["head", "hand.L", "hand.R", "forearm.L", "forearm.R", "shin.L", "shin.R"],
    "B": ["head", "hand.L", "hand.R", "forearm.L", "forearm.R", "shin.L", "shin.R"],
}
roi = []
for f in range(62, 72):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    d = {"f": f}
    for k in ("A", "B"):
        arm = rigs[k]["arm"].evaluated_get(bpy.context.evaluated_depsgraph_get())
        pts = {}
        for jn in JOINTS[k]:
            pb = arm.pose.bones[jn]
            h = arm.matrix_world @ pb.head
            t = arm.matrix_world @ pb.tail
            pts[jn] = dict(head=proj(h), mid=proj((h + t) * 0.5), tail=proj(t),
                           zh=round(h.z, 3), zt=round(t.z, 3))
        d[k] = pts
    roi.append(d)

# ---- 3. summary ------------------------------------------------------------
summary = {"res": [RES_X, RES_Y], "solids": SOLIDS, "envelopes_m": ENVELOPES,
           "clearance": clear, "roi_joints": roi}
OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
for k in ("A", "B"):
    for e in ENVELOPES:
        bad = [r["f"] for r in clear[k] if r["env"][str(e)] < 0]
        mn = min(clear[k], key=lambda r: r["env"][str(e)])
        print("CLEAR", k, "env=%.3f" % e, "min=%.4f@f%d" % (mn["env"][str(e)], mn["f"]),
              "neg_frames=%d" % len(bad), (str(bad[:12]) if bad else ""))
print("WROTE", OUT)
