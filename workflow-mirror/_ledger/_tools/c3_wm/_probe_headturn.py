import sys,os,math,bpy
sys.path.insert(0,r'D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm')
import quat_proxy
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
a=quat_proxy.QuatActor('崔莺莺','T',(-5.2,-2.2,1.5),yaw_deg=235,action='Idle_Loop')
sc.frame_set(10)
cd=bpy.data.cameras.new('C'); cam=bpy.data.objects.new('C',cd); sc.collection.objects.link(cam); cam.data.lens=40; sc.camera=cam
cam.location=(-3.6,-2.1,2.95)
tgt=bpy.data.objects.new('T',None); sc.collection.objects.link(tgt); tgt.location=(-5.2,-2.15,2.78)
c=cam.constraints.new('TRACK_TO'); c.target=tgt; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=320; sc.render.resolution_y=240
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.background_type='VIEWPORT'; sh.background_color=(0.8,0.8,0.8)
for deg in (0,120,-120,150,-150):
    for bn in ('Head','neck_01'):
        pb=a.arm.pose.bones[bn]; pb.rotation_mode='XYZ'; pb.rotation_euler.y=math.radians(deg if bn=='Head' else deg*0.25)
    sc.render.filepath=os.path.join(r'D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm','_probe_head_%+d.png'%deg)
    bpy.ops.render.render(write_still=True)
print('HEAD_PROBE_DONE')
