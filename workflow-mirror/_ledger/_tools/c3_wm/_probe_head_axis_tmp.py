import sys,bpy,math
from mathutils import Vector
sys.path.insert(0,r'D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm')
import quat_proxy
bpy.ops.wm.read_factory_settings(use_empty=True)
a=quat_proxy.QuatActor('崔莺莺','T',(-5.2,-2.2,1.5),yaw_deg=DATA_qyaw if False else 235,action='Idle_Loop')
bpy.context.scene.frame_set(10); bpy.context.view_layer.update()
pb=a.arm.pose.bones['Head']
def fwd():
    d = pb.matrix @ pb.bone.matrix_local.inverted()
    v = (a.arm.matrix_world.to_3x3() @ d.to_3x3() @ Vector((0,-1,0))).normalized()
    return (round(v.x,3),round(v.y,3),round(v.z,3))
print('AXIS_BASE', fwd(), 'armyaw', round(math.degrees(a.arm.rotation_euler.z),1))
for ax in 'XYZ':
    for deg in (60,-60):
        pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,0); pb.rotation_euler['XYZ'.index(ax)]=math.radians(deg)
        bpy.context.view_layer.update()
        print('AXIS',ax,deg,fwd())
