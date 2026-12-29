import bpy, time, sys
p = r"D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261229_capsule_blocking/out/capsule_blocking_v1.blend"
bpy.ops.wm.open_mainfile(filepath=p)
s = bpy.context.scene
prop = bpy.types.RenderSettings.bl_rna.properties['engine']
print("ENGINES", [e.identifier for e in prop.enum_items])
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_WORKBENCH"):
    try:
        s.render.engine = eng
    except Exception as e:
        print("ENG fail", eng, e); continue
    s.frame_set(46)
    s.render.filepath = r"D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261229_capsule_blocking/logs/probe_%s.png" % eng
    t0 = time.time()
    try:
        bpy.ops.render.render(write_still=True)
        print("ENG ok", eng, round(time.time()-t0, 2), "s")
    except Exception as e:
        print("ENG render fail", eng, e)
