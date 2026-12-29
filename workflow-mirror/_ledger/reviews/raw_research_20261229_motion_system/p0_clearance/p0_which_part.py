# -*- coding: utf-8 -*-
import bpy, math
from pathlib import Path
from mathutils import Vector
P = Path(__file__).resolve().parent / "out"
def sd(px,py,x0,x1,y0,y1):
    dx=max(x0-px,0.0,px-x1); dy=max(y0-py,0.0,py-y1)
    if dx==0 and dy==0: return -min(px-x0,x1-px,py-y0,y1-py)
    return math.hypot(dx,dy)
SOLIDS=[(-4.20,-0.45,-0.12,0.12),(0.45,4.20,-0.12,0.12),(-0.53,-0.45,-0.15,0.15),(0.45,0.53,-0.15,0.15)]
def clr(x,y): return min(sd(x,y,*s) for s in SOLIDS)
bpy.ops.wm.open_mainfile(filepath=str(P/"d18/rig_ab_blocking_d18.blend"))
sc=bpy.context.scene; rig=bpy.data.objects["RIG_B_Hongniang_proxy"]; arm=bpy.data.objects["RIG_B_Hongniang_armature"]
for f in (60,69,70):
    sc.frame_set(f); bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); ev=rig.evaluated_get(dg); me=ev.to_mesh(); M=ev.matrix_world
    best=(1e9,None)
    for v in me.vertices:
        w=M@v.co
        if w.z>=2.9: continue
        c=clr(w.x,w.y)
        if c<best[0]: best=(c,w.copy())
    ev.to_mesh_clear()
    bones=[]
    for pb in arm.evaluated_get(dg).pose.bones:
        h=arm.matrix_world@pb.head; t=arm.matrix_world@pb.tail
        d=min((best[1]-h).length,(best[1]-t).length)
        bones.append((round(d,3),pb.name))
    bones.sort()
    root=arm.matrix_world.translation
    print(f, "clr %.1f mm"%(best[0]*1000), "pt", [round(x,3) for x in best[1]],
          "root",[round(root.x,3),round(root.y,3)], "nearest", bones[:4], flush=True)
