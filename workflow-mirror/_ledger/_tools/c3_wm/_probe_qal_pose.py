import bpy, os, math
from mathutils import Vector
p=r"D:/漫剧/03_西厢记/21集_工作流/_ledger/_assets/Quaternius_UAL1_Standard/Universal Animation Library[Standard]/Unreal-Godot/UAL1_Standard.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=p)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
mesh=[o for o in bpy.data.objects if o.type=='MESH' and o.name=='Mannequin'][0]
for o in list(bpy.data.objects):
    if o.name=='Icosphere': bpy.data.objects.remove(o,do_unlink=True)
print("SLOTS",[(a.name,len(a.slots)) for a in bpy.data.actions if a.name in ('Walk_Formal_Loop','Sitting_Idle_Loop','Idle_Loop','Driving_Loop')])
act=bpy.data.actions['Walk_Formal_Loop']
arm.animation_data_create()
arm.animation_data.action=act
try:
    arm.animation_data.action_slot=act.slots[0]
    print("SLOT_SET",act.slots[0].identifier)
except Exception as e: print("SLOT_ERR",e)
print("FRAME_RANGE",act.frame_range)
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=360; sc.render.resolution_y=480
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.background_type='VIEWPORT'; sh.background_color=(0.8,0.8,0.8)
cd=bpy.data.cameras.new('C'); cam=bpy.data.objects.new('C',cd); sc.collection.objects.link(cam); cam.data.lens=50; sc.camera=cam
tgt=bpy.data.objects.new('T',None); sc.collection.objects.link(tgt); tgt.location=(0,0,0.9)
c=cam.constraints.new('TRACK_TO'); c.target=tgt; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
for tag,loc in [('front',(0,-3.8,1.1)),('side',(-3.8,0,1.1))]:
    for f in [1,12,24]:
        sc.frame_set(f)
        cam.location=loc
        sc.render.filepath=os.path.join(r'D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm','_probe_qal_%s_%02d.png'%(tag,f))
        bpy.ops.render.render(write_still=True)
print("PROBE_POSE_DONE")
