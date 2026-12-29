# -*- coding: utf-8 -*-
"""P0 door-fix clearance & envelope audit on the rebaked rig blend.

Usage: blender -b -P p0_clearance_audit.py
Reads out/rig_ab_blocking_v2_door_fix.blend + out/telemetry.json, writes out/p0_clearance_audit.json.
"""
import bpy, json, math, sys
from pathlib import Path

P = Path(__file__).resolve().parent
TAG = (sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "v40")
OUT = P / "out" / TAG
SOLIDS = [(-4.20, -0.45, -0.12, 0.12), (0.45, 4.20, -0.12, 0.12),
          (-0.53, -0.45, -0.15, 0.15), (0.45, 0.53, -0.15, 0.15)]
ENVELOPES = [0.020, 0.030, 0.040]


def sd_rect(px, py, x0, x1, y0, y1):
    dx = max(x0 - px, 0.0, px - x1)
    dy = max(y0 - py, 0.0, py - y1)
    if dx == 0 and dy == 0:
        return -min(px - x0, x1 - px, py - y0, y1 - py)
    return math.hypot(dx, dy)


def clearance(x, y):
    return min(sd_rect(x, y, *s) for s in SOLIDS)


bpy.ops.wm.open_mainfile(filepath=str(OUT / ("rig_ab_blocking_%s.blend" % TAG)))
scene = bpy.context.scene
tele = json.loads((OUT / "telemetry.json").read_text(encoding="utf-8"))
rigs = {"A": bpy.data.objects["RIG_A_Yingying_proxy"],
        "B": bpy.data.objects["RIG_B_Hongniang_proxy"]}
arms = {"A": bpy.data.objects["RIG_A_Yingying_armature"],
        "B": bpy.data.objects["RIG_B_Hongniang_armature"]}

res = {"blend": ("rig_ab_blocking_%s.blend" % TAG), "frames": {}}
for f in range(1, 97):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    row = {}
    for key, ob in rigs.items():
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        M = ev.matrix_world
        pts = [(w.x, w.y, w.z) for w in (M @ v.co for v in me.vertices) if w.z < 2.9]
        ev.to_mesh_clear()
        raw = min(clearance(x, y) for x, y, z in pts)
        env = {str(e): round(raw - e, 5) for e in ENVELOPES}
        arm_ev = arms[key].evaluated_get(dg)
        err = {}
        for side in ("L", "R"):
            pb = arm_ev.pose.bones["foot." + side]
            h = arm_ev.matrix_world @ pb.head
            tgt = tele[key][f - 1]["foot" + side]
            err[side] = round(math.hypot(h.x - tgt[0], h.y - tgt[1]) * 1000.0, 3)
        row[key] = {"raw_clearance_m": round(raw, 5), "envelope_clearance_m": env,
                    "ankle_target_err_mm": err, "min_vert_z": round(min(z for x, y, z in pts), 4)}
    res["frames"][str(f)] = row

summary = {}
for key in ("A", "B"):
    for e in ["raw"] + [str(x) for x in ENVELOPES]:
        vals = [(f, row[key]["raw_clearance_m"] if e == "raw" else row[key]["envelope_clearance_m"][e])
                for f, row in res["frames"].items()]
        worst_f, worst_v = min(vals, key=lambda t: t[1])
        neg = [f for f, v in vals if v < 0]
        summary[f"{key}_{e}"] = {"min_m": worst_v, "at_frame": worst_f, "penetrating_frames": neg}
    summary[f"{key}_max_ankle_err_mm"] = max(max(row[key]["ankle_target_err_mm"].values())
                                             for row in res["frames"].values())
res["summary"] = summary
(OUT / "p0_clearance_audit.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
for k, v in summary.items():
    print("AUDIT", k, v, flush=True)
