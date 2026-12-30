import sys,math,time,json
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import ep01_previs_data as DATA
import bpy, bmesh
from mathutils import Vector
import quat_proxy as Q
root=here.parents[3]
assets=root/'00_全剧/drafts/C3_场景与道具'
out=assets/'previz_EP01/EP01_gpt63_astra_白模动画_v2'
import hashlib
digest=hashlib.sha256(Path(DATA.__file__).read_bytes()).hexdigest()
assert digest=='dec05b943fa1979468e587f407c22a5cf1cd68ff4c33efc6cb637b9684885870'
assert (DATA.FPS,DATA.W,DATA.H)==(8,640,360)
scene=sys.argv[-1]
assert scene in {d['scene'] for d in DATA.SEGMENTS}
trace=(out/(scene+'.jsonl')).open('a',encoding='utf8',buffering=1)
print('SOURCE',digest,'BLENDER',bpy.app.version_string,'SCENE',scene,flush=True)
begin=time.time()
if scene in ('S01','S04','S05'):
    f=next(assets.glob('C3_T4_*v3*.blend' if scene=='S01' else 'C3_T6_*v2.blend'))
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False)
else:bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
for c in bpy.data.collections:
    if any(k in c.name for k in ('人物','人偶','标记')): c.hide_render=True
for obj in sc.objects:
    if obj.type=='FONT':obj.hide_render=True
sc.timeline_markers.clear()
sc.use_nodes=False
r=sc.render
r.engine='BLENDER_WORKBENCH'
r.resolution_x,r.resolution_y,r.resolution_percentage=640,360,100
r.fps=8
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.compression=12
r.film_transparent=False
r.use_stamp=False
r.use_border=False
sh=sc.display.shading
sh.light='STUDIO'
sh.color_type='MATERIAL'
sh.show_cavity=True
sh.cavity_type='WORLD'
sh.show_specular_highlight=True
sc.display.render_aa='FXAA'
sc.view_settings.view_transform='Standard'
sc.view_settings.exposure=0
sc.world=bpy.data.worlds.new('晨')
sc.world.color=(.62,.69,.74)
def link(n,d=None,parent=None):
    ob=bpy.data.objects.new(n,d)
    sc.collection.objects.link(ob)
    ob.parent=parent
    return ob
cam=link('摄影',bpy.data.cameras.new('镜头'))
sc.camera=cam
cam.data.sensor_width=36
cam.data.clip_start=.025
cam.data.clip_end=400
def part(p,size,col,parent=None,round=False):
    me=bpy.data.meshes.new('form')
    bm=bmesh.new()
    if round:bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=.5)
    else:bmesh.ops.create_cube(bm,size=1)
    bm.to_mesh(me);bm.free()
    ob=link('block',me,parent)
    ob.location=p
    ob.scale=size
    mat=bpy.data.materials.get(str(col)) or bpy.data.materials.new(str(col))
    mat.diffuse_color=(*col,1)
    me.materials.append(mat)
    return ob
if scene=='S01':
    hand=link('手')
    skin=(.53,.32,.58)
    part((.17,.12,.1),(.15,.12,.065),skin,hand,True)
    part((.23,.26,.13),(.115,.32,.10),skin,hand,True).rotation_euler.z=-.4
    for i in range(4):
        part((.093,.061+i*.024,.098-i*.005),(.109,.022,.024),skin,hand,True).rotation_euler.z=.21
    part((.125,.052,.08),(.079,.034,.03),skin,hand,True).rotation_euler.z=.85
    for h,rad,d in [(.009,.075,.018),(.041,.101,.058),(.076,.119,.016)]:
        part((-31,46.62,.80+h),(rad,rad,d),(.25,.56,.54),None,True)
if scene in ('S02','S03'):
    exec((here/'street.py').read_text('utf8'))
def mix(x,y,p):return Vector(x).lerp(Vector(y),p)
def yaw(a,p):
    if 'yaw_keys' in a:
        for (i,x),(j,y) in zip(a['yaw_keys'],a['yaw_keys'][1:]):
            if p<=j:return DATA.qyaw(x+(y-x)*(p-i)/(j-i))
    return a['yaw0']+((a['yaw1']-a['yaw0']+180)%360-180)*p
start=1
for d in DATA.SEGMENTS:
    n=round(d['dur']*8)
    first=start;start+=n
    if d['scene']!=scene:continue
    sid=d['id']
    print('BEGIN',sid,first,first+n-1,flush=True)
    cast=[]
    for a in d['actors']:
        for act in filter(None,(a['action'],a['alt_action'])):
            q=Q.QuatActor(a['char'],sid,action=act)
            assert q.action==Q.load_template()['actions'][act]
            if not q.action.get("looped"):
                for layer in q.action.layers:
                    for strip in layer.strips:
                        for bag in strip.channelbags:
                            for fc in bag.fcurves:fc.modifiers.new("CYCLES")
                q.action["looped"]=True
            cast.append((q,a,act))
    cam.data.lens=d['lens']
    assert cam.data.lens==d['lens']
    if scene=='S01':
        for child in hand.children:child.hide_render=bool(cast)
    for k in range(n):
        t=k/8
        u=k/(n-1)
        v=t/d['dur'] if d['move']=='drift_y' else u*u*(3-2*u)
        pos=mix(d['cam'],d['cam_end'] or d['cam'],v)
        target=mix(d['tgt'],d['tgt_end'] or d['tgt'],v)
        cam.location=pos
        cam.rotation_euler=(target-pos).to_track_quat('-Z','Y').to_euler()
        if scene=='S01':hand.location=Vector(DATA.S01_CUP)+Vector((.09,.045,.018))*max(0,(t-2)/2 if 'C08' in sid else 0)
        if scene in ('S02','S03'):travel()
        active=[]
        for q,a,act in cast:
            q.mesh.hide_render=bool(a['phase'] and ((t<a['phase'])!=(act==a['alt_action'])))
            xy=mix(a['p0'],a['p1'],u)
            z=a['z'] or 0
            ang=yaw(a,u)
            if scene=='S02':
                rider=a['char']=='张生'
                xy=(horse.location.x,0) if rider else (horse.location.x-.88,-.78)
                z=1.52-.539*(1.78/1.829) if rider else .69
                ang=-90
            q.arm.location=(*xy,z)
            q.arm.rotation_euler.z=math.radians(ang)
            if not q.mesh.hide_render:active.append((q,a,act))
        clock=1+t*30
        sc.frame_set(int(clock),subframe=clock%1)
        assert (cam.location-pos).length<.0001 and (cam.matrix_world.to_quaternion()@Vector((0,0,-1))).dot((target-pos).normalized())>.99999
        path=out/'_frames'/f'g_{first+k:04}.png'
        assert len(active)==len(d['actors']) and sc.camera==cam and cam.data.lens==d['lens']
        view=cam.matrix_world.inverted()
        actors=[]
        for q,a,act in active:
            arm=q.arm
            head=next((b for b in arm.pose.bones if b.name.lower()=='head'),None)
            point=arm.matrix_world@((head.head+head.tail)*.5) if head else arm.location+Vector((0,0,Q.HEIGHTS[a['char']]-.12))
            x,y,z=view@point
            uv=[.5-x*cam.data.lens/(36*z),.5+y*cam.data.lens/(20.25*z)] if z<0 else None
            actors.append(dict(char=a['char'],action=act,root=list(arm.location),yaw=math.degrees(arm.rotation_euler.z),head=list(point),bone=bool(head),uv=uv))
        record=dict(i=first+k,id=sid,cam=list(cam.matrix_world.translation),axis=list(cam.matrix_world.to_quaternion()@Vector((0,0,-1))),tgt=list(target),lens=cam.data.lens,actors=actors)
        if path.exists():continue
        r.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        print(json.dumps(record,ensure_ascii=False),file=trace)
    for q,a,act in cast:
        q.mesh.hide_render=True
        q.arm.hide_render=True
    print('DONE',sid,time.time()-begin,flush=True)
trace.close()
(out/(scene+'.time')).write_text(f'{begin} {time.time()}')

