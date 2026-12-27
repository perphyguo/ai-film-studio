import bpy, os
p=r"D:/漫剧/03_西厢记/21集_工作流/_ledger/_assets/Quaternius_UAL1_Standard/Universal Animation Library[Standard]/Unreal-Godot/UAL1_Standard.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=p)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in list(bpy.data.objects):
    if o.name=='Icosphere': bpy.data.objects.remove(o,do_unlink=True)
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=320; sc.render.resolution_y=420
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.background_type='VIEWPORT'; sh.background_color=(0.8,0.8,0.8)
cd=bpy.data.cameras.new('C'); cam=bpy.data.objects.new('C',cd); sc.collection.objects.link(cam); cam.data.lens=50; sc.camera=cam
tgt=bpy.data.objects.new('T',None); sc.collection.objects.link(tgt); tgt.location=(0,0,0.9)
c=cam.constraints.new('TRACK_TO'); c.target=tgt; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
cam.location=(-3.6,0,1.1)
for name in ['Sitting_Idle_Loop','Sitting_Talking_Loop','Driving_Loop','Idle_Talking_Loop','Walk_Formal_Loop']:
    act=bpy.data.actions[name]
    arm.animation_data.action=act; arm.animation_data.action_slot=act.slots[0]
    f=int(act.frame_range[0]+(act.frame_range[1]-act.frame_range[0])*0.25)
    sc.frame_set(f)
    sc.render.filepath=os.path.join(r'D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm','_probe_act_%s.png'%name)
    bpy.ops.render.render(write_still=True)
    print("ACT",name,"f",f,"range",tuple(act.frame_range))
