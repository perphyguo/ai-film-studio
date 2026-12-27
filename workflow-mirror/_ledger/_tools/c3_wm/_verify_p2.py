import sys,os,math,bpy
from mathutils import Vector
sys.path.insert(0,r'D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm')
import quat_proxy
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
a=quat_proxy.QuatActor('崔莺莺','T',(-5.2,-2.2,1.5),yaw_deg=270,action='Idle_Loop')
cd=bpy.data.cameras.new('C'); cam=bpy.data.objects.new('C',cd); sc.collection.objects.link(cam); cam.data.lens=40; sc.camera=cam
cam.location=(-3.6,-2.1,2.95)
tgt=bpy.data.objects.new('T',None); sc.collection.objects.link(tgt); tgt.location=(-5.2,-2.15,2.78)
c=cam.constraints.new('TRACK_TO'); c.target=tgt; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
sc.frame_set(10)
a.set_time(0.0,fps=8.0,speed=1.0,offset=18*3.0)
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=640; sc.render.resolution_y=360
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.background_type='VIEWPORT'; sh.background_color=(0.74,0.8,0.84)
print('ROT',round(math.degrees(a.arm.rotation_euler.z),1),'FWD',tuple(round(x,3) for x in (a.arm.matrix_world.to_3x3() @ Vector((0,-1,0)))))
print('CAM_TRACK',tuple(round(x,2) for x in cam.location),tuple(round(x,2) for x in tgt.location))
sc.render.filepath=r'D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm/_verify_p2_f1.png'
bpy.ops.render.render(write_still=True)
