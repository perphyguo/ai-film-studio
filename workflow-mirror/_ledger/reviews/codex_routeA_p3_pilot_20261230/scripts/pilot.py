"""Blender 5.2, one process per pilot. No save operations."""
import sys,time,json,math,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
clock=time.perf_counter
begin=clock()
import bpy,numpy as np
from mathutils import Vector
pilot=Path(__file__).resolve().parents[1]
out=pilot/'out'
assets=pilot.parent/'codex_routeA_p1_20261230/out'
sys.path.insert(0,str(pilot.parents[1]/'_tools/c3_wm'))
import ep01_previs_data as D,quat_proxy as Q
sid=sys.argv[-1]
assert sid in ['S01-C01-P1','S04-C18-P3','S05-C07-P1']
assert hashlib.sha256(Path(D.__file__).read_bytes()).hexdigest()=='00b64faef7d65f98346bb8a87a728390627319fbeb2d97299eb9100263f2011d'
d=next(x for x in D.SEGMENTS if x['id']==sid)
assert d['move']=='fixed' and d['cam']==d['cam_end'] and d['tgt']==d['tgt_end']
indoor=d['scene']=='S01'
asset=assets/('pujuesi_interiors_P3.blend' if indoor else 'pujuesi_master_P3.blend')
t=clock()
bpy.ops.wm.open_mainfile(filepath=str(asset),load_ui=False,use_scripts=False)
load=clock()-t
s=bpy.context.scene
for c in s.collection.children:
    c.hide_viewport=c.hide_render=indoor and not c.name.startswith('INT_04')
for c in bpy.data.collections:
    if c.name.startswith('STATE_EP'):assert c.hide_render==c.hide_viewport==c.name.endswith('04')
    if c.name.startswith(('EP15','EP06')):assert c.hide_render
bpy.context.view_layer.update()
units=[c.name for c in s.collection.children if not c.hide_render]
assert not indoor or len(units)==1
mats=list(bpy.data.materials)
unique=len(set(tuple(m.diffuse_color) for m in mats))
changed=0
if unique<=2:
    for m in mats:
        bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m.node_tree else None
        if bs:
            m.diffuse_color=(*bs.inputs['Base Color'].default_value[:3],1)
            changed+=1
r=s.render
r.engine='BLENDER_WORKBENCH'
s.timeline_markers.clear()
r.use_compositing=False
r.use_sequencer=False
r.resolution_x,r.resolution_y,r.resolution_percentage=D.W,D.H,100
r.pixel_aspect_x=r.pixel_aspect_y=1
r.use_stamp=r.use_border=r.film_transparent=False
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.image_settings.compression=12
sh=s.display.shading
sh.light='STUDIO'
sh.color_type='MATERIAL'
sh.show_cavity=True
sh.cavity_type='WORLD'
sh.show_specular_highlight=True
s.display.render_aa='FXAA'
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.view_settings.exposure=0
s.view_settings.gamma=1
s.world=bpy.data.worlds.new('晨')
s.world.color=(.62,.69,.74)
cam=bpy.data.objects.new(sid,bpy.data.cameras.new(sid))
s.collection.objects.link(cam)
s.camera=cam
cam.location=d['cam']
direction=Vector(d['tgt'])-cam.location
cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
cam.data.sensor_width=36
cam.data.lens=d['lens']
cam.data.clip_start=.025
cam.data.clip_end=750
r.fps_base=1
r.fps=30
cast=[]
for a in d['actors']:
    assert not a.get('phase') and not a.get('alt_action')
    q=Q.QuatActor(a['char'],sid+a['char'],action=a['action'],yaw_deg=a['yaw0'])
    assert q.action==Q.load_template()['actions'][a['action']]
    if not q.action.get('looped'):
        for layer in q.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:fc.modifiers.new('CYCLES')
        q.action['looped']=True
    cast.append((q,a))
r.fps=D.FPS
n=round(d['dur']*D.FPS)
dest=out/'tmp'/sid
dest.mkdir(exist_ok=True)
def actor_read(q,a,dg,view):
    mesh=q.mesh.evaluated_get(dg)
    vs=mesh.data.vertices
    arr=np.empty(len(vs)*3,dtype=np.float32)
    vs.foreach_get('co',arr)
    mat=np.array(mesh.matrix_world)
    pts=arr.reshape((-1,3))@mat[:3,:3].T+mat[:3,3]
    h=q.arm.pose.bones['Head'] if 'Head' in q.arm.pose.bones else next(b for b in q.arm.pose.bones if b.name.lower()=='head')
    head=q.arm.matrix_world@((h.head+h.tail)*.5)
    def proj(p):
        x,y,z=(p@view[:3,:3].T+view[:3,3]).T
        return .5-x*d['lens']/(36*z),.5+y*d['lens']/(20.25*z)
    u,v=proj(pts)
    result=dict(char=a['char'],root=list(q.arm.location),yaw=math.degrees(q.arm.rotation_euler.z),head_uv=proj(np.array(head)),head_xyz=list(head),
        bbox_uv=[u.min(),v.min(),u.max(),v.max()],bottom_top_m=[pts[:,2].min(),pts[:,2].max()])
    if indoor:
        seat=pts[(pts[:,1]>3.17)&(pts[:,1]<3.6)&(pts[:,2]>.59)]
        result['rear_lower_z_m']=seat[:,2].min() if len(seat) else None
    return result
meta=dict(approved_by=None,id=sid,source=asset.name,units=units,load_s=load,blender=bpy.app.version_string,
          state='STATE_EP01',studio=sh.studio_light,material_colors=unique,base_colors_copied=changed,
          actions={a['char']:[a['action'],q.frame_range] for q,a in cast},camera=d,frames=[])
print('PREP',meta,flush=True)
meta['setup_s']=clock()-begin
for i in range(n):
    start=clock()
    u=i/(n-1)
    for q,a in cast:
        q.arm.location=(*Vector(a['p0']).lerp(Vector(a['p1']),u),a['z'])
        q.arm.rotation_euler.z=math.radians(a['yaw0']+(a['yaw1']-a['yaw0'])*u)
    f=1+30*i/D.FPS
    s.frame_set(int(f),subframe=f%1)
    assert s.camera==cam and abs(cam.data.lens-d['lens'])<1e-5 and (cam.matrix_world.translation-Vector(d['cam'])).length<.00001
    assert (cam.matrix_world.to_quaternion()@Vector((0,0,-1))).dot(direction.normalized())>.99999
    dg=bpy.context.evaluated_depsgraph_get()
    actors=[actor_read(q,a,dg,np.array(cam.matrix_world.inverted())) for q,a in cast]
    path=dest/f'{i+1:04}.png'
    r.filepath=str(path)
    t=clock()
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    end=clock()
    assert path.is_file()
    meta['frames'].append(dict(frame=i+1,t_s=i/8,frame_s=end-start,render_write_s=end-t,actors=actors))
    print('FRAME',sid,i+1,round(end-start,4),flush=True)
meta['script_s']=clock()-begin
(out/(sid+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=1,default=float,allow_nan=False),encoding='utf8')
