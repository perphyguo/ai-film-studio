# -*- coding: utf-8 -*-
import bpy, sys
from mathutils import Vector
blend = r"D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_assets_gpt63/out/assets/pujuesi_interiors_P3.blend"
bpy.ops.wm.open_mainfile(filepath=blend)
for c in bpy.data.collections:
    if "INT_06" in c.name:
        print("COLL", c.name, len(c.objects))
        for o in c.objects:
            if o.type == "MESH":
                d = o.dimensions
                print("  MESH", o.name, [round(x,3) for x in d], [round(x,2) for x in o.location[:]])
            elif o.type == "CAMERA":
                cd = o.data
                print("  CAM", o.name, [round(x,2) for x in o.location[:]], "lens", round(cd.lens,1), "sens", round(cd.sensor_width,1))
        mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3)
        for o in c.objects:
            if o.type == "MESH":
                for k in o.bound_box:
                    w = o.matrix_world @ Vector(k)
                    for i in range(3):
                        mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
        print("  BBOX", [round(v,2) for v in mn], [round(v,2) for v in mx], "size", [round(mx[i]-mn[i],2) for i in range(3)])
