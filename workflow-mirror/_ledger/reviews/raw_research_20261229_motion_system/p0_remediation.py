# -*- coding: utf-8 -*-
"""X-MOS v1 P0 remediation estimate: minimal +X lateral path shift for B to clear jamb_L
under garment-envelope margins. Read-only on the frozen .blend; writes p0_remediation.json.
"""
import bpy, json, math
from mathutils import Vector
from pathlib import Path

P = Path(__file__).resolve().parent
SOLIDS = [(-4.20, -0.45, -0.12, 0.12), (0.45, 4.20, -0.12, 0.12),
          (-0.53, -0.45, -0.15, 0.15), (0.45, 0.53, -0.15, 0.15)]


def sd_rect(px, py, x0, x1, y0, y1):
    dx = max(x0 - px, 0.0, px - x1)
    dy = max(y0 - py, 0.0, py - y1)
    if dx == 0 and dy == 0:
        return -min(px - x0, x1 - px, py - y0, y1 - py)
    return math.hypot(dx, dy)


def clearance(x, y):
    return min(sd_rect(x, y, *s) for s in SOLIDS)


scene = bpy.context.scene
rig = bpy.data.objects["RIG_B_Hongniang_proxy"]
pts_by_frame = {}
for f in range(1, 97):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = rig.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
    pts_by_frame[f] = [(w.x, w.y, w.z) for w in (M @ v.co for v in me.vertices) if w.z < 2.9]
    ev.to_mesh_clear()

out = {"direction": "+X (toward door centre, away from jamb_L)",
       "envelopes_m": [0.020, 0.030, 0.040], "frames": {}}
for e in out["envelopes_m"]:
    worst = []
    for f, pts in pts_by_frame.items():
        need = 0.0
        for x, y, z in pts:
            if clearance(x, y) >= e:
                continue
            # monotonic search for +dx making clearance(x+dx, y) >= e
            lo, hi = 0.0, 0.5
            for _ in range(30):
                mid = (lo + hi) / 2
                if clearance(x + mid, y) >= e:
                    hi = mid
                else:
                    lo = mid
            need = max(need, hi)
        if need > 0.0:
            worst.append((f, round(need, 4)))
    out["frames"][str(e)] = worst
    mx = max(worst, key=lambda t: t[1]) if worst else None
    print("ENV %.3f affected=%d max_shift=%.4f m at f%s" % (
        e, len(worst), mx[1] if mx else 0.0, mx[0] if mx else "-"))
(P / "p0_remediation.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
