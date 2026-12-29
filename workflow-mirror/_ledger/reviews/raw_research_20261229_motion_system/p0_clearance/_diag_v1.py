# -*- coding: utf-8 -*-
import bpy, json, math
from pathlib import Path
P = Path(__file__).resolve().parent / "out"
SOLIDS = [("wall_L", -4.20, -0.45, -0.12, 0.12), ("wall_R", 0.45, 4.20, -0.12, 0.12),
          ("jamb_L", -0.53, -0.45, -0.15, 0.15), ("jamb_R", 0.45, 0.53, -0.15, 0.15)]
def sd(px,py,x0,x1,y0,y1):
    dx=max(x0-px,0.0,px-x1); dy=max(y0-py,0.0,py-y1)
    if dx==0 and dy==0: return -min(px-x0,x1-px,py-y0,y1-py)
    return math.hypot(dx,dy)
bpy.ops.wm.open_mainfile(filepath=str(P/"D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261229_rig_ab/out/rig_ab_blocking_v1.blend"))
sc=bpy.context.scene
rig=bpy.data.objects["RIG_B_Hongniang_proxy"]
for f in range(55,77):
    sc.frame_set(f); bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); ev=rig.evaluated_get(dg); me=ev.to_mesh(); M=ev.matrix_world
    best=(1e9,None,None)
    for v in me.vertices:
        w=M@v.co
        if w.z>=2.9: continue
        for nm,*b in SOLIDS:
            c=sd(w.x,w.y,*b)
            if c<best[0]: best=(c,nm,(round(w.x,3),round(w.y,3),round(w.z,3)))
    ev.to_mesh_clear()
    print(f, round(best[0]*1000,1),"mm", best[1], best[2], flush=True)
