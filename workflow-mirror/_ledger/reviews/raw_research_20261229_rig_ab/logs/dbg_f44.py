import bpy, math, json
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=r"D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261229_rig_ab/out/rig_ab_blocking_v1.blend")
sc = bpy.context.scene
arm = bpy.data.objects["RIG_A_Yingying_armature"]
tel = json.load(open(r"D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261229_rig_ab/out/telemetry.json", encoding="utf-8"))
for f in (42,43,44,45,46):
    sc.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    for k in ("L",):
        pb = ae.pose.bones["foot."+k]
        hw = ae.matrix_world @ pb.head
        rt = ae.pose.bones["thigh."+k]; sh = ae.pose.bones["shin."+k]
        print("f%d foot.%s head (%.3f,%.3f,%.3f) | thigh.L loc_basis %s | rot %s"%(f,k,hw.x,hw.y,hw.z, [round(v,4) for v in ae.pose.bones["thigh."+k].location], [round(v,3) for v in ae.pose.bones["thigh."+k].rotation_quaternion]))
    t = tel["A"][f-1]
    print("    tele footL", t["footL"], "footR", t["footR"])
# raw fcurve values at 44 for thigh.L
act = arm.animation_data.action if arm.animation_data else None
print("action", act)
if act:
    for fc in act.fcurves if hasattr(act,'fcurves') else []:
        if "thigh.L" in fc.data_path and "quaternion" in fc.data_path:
            print(fc.data_path, fc.array_index, [round(fc.evaluate(f),4) for f in (43,44,45)])
