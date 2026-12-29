import sys,os,bpy
sys.path.insert(0,r'D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm')
import quat_proxy
bpy.ops.wm.read_factory_settings(use_empty=True)
a=quat_proxy.QuatActor('张生','T',(0,0,0),yaw_deg=50,action='Idle_Loop')
print('ARM', a.arm, a.arm.type, a.arm.data, 'POSE', a.arm.pose, 'T', quat_proxy._TEMPLATES.keys())
print('BONES', [b.name for b in a.arm.data.bones])
