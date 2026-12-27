import sys,os,bpy
sys.path.insert(0,r'D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm')
import quat_proxy
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
cd=bpy.data.cameras.new('C'); cam=bpy.data.objects.new('C',cd); sc.collection.objects.link(cam); cam.data.lens=40; sc.camera=cam
cam.location=(-3.6,-2.1,2.95)
tgt=bpy.data.objects.new('T',None); sc.collection.objects.link(tgt); tgt.location=(-5.2,-2.15,2.78)
c=cam.constraints.new('TRACK_TO'); c.target=tgt; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
sc.frame_set(10)
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=320; sc.render.resolution_y=240
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.background_type='VIEWPORT'; sh.background_color=(0.8,0.8,0.8)
for yaw in (90,155,235,270):
    a=quat_proxy.QuatActor('崔莺莺','T_%d'%yaw,(-5.2,-2.2,1.5),yaw_deg=yaw,action='Idle_Loop')
    sc.render.filepath=os.path.join(r'D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm','_probe_p2c_%03d.png'%yaw)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(a.mesh,do_unlink=True); bpy.data.objects.remove(a.arm,do_unlink=True)
print('P2CAM_DONE')
