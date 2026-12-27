import bpy, os
p=r"D:/漫剧/03_西厢记/21集_工作流/_ledger/_assets/Quaternius_UAL1_Standard/Universal Animation Library[Standard]/Unreal-Godot/UAL1_Standard.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=p)
print("OBJECTS",[(o.name,o.type) for o in bpy.data.objects][:20])
for o in bpy.data.objects:
    if o.type=='MESH':
        bb=[o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
        print("MESH",o.name,"verts",len(o.data.vertices),"bbox",[round(min(v[i] for v in bb),3) for i in range(3)],[round(max(v[i] for v in bb),3) for i in range(3)],"dims",[round(x,3) for x in o.dimensions],"rot",[round(x,3) for x in o.rotation_euler],"scale",[round(x,3) for x in o.scale])
        print("MATS",[m.name for m in o.data.materials])
arm=[o for o in bpy.data.objects if o.type=='ARMATURE']
for a in arm:
    print("ARM",a.name,"bones",len(a.data.bones),"rot",[round(x,3) for x in a.rotation_euler],"scale",[round(x,3) for x in a.scale])
    print("BONES_ROOT",[b.name for b in a.data.bones if b.parent is None])
print("ACTIONS",len(bpy.data.actions),[a.name for a in bpy.data.actions][:50])
