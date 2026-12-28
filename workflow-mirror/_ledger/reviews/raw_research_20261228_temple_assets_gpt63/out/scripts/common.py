# Shared generator, executed in build script's namespace
import sys,os
from pathlib import Path
sys.dont_write_bytecode=True
libdir=Path(__file__).resolve().parent
sys.path.insert(0,str(libdir))
def include(n):exec(compile((libdir/(n+'.py')).read_text(encoding='utf8'),str(libdir/(n+'.py')),'exec'),globals())
include('craft')
from plan import units,root,save,progress
bpy.context.preferences.filepaths.temporary_directory=str(root/'tmp')
s.render.resolution_x=1600;s.render.resolution_y=900
s.render.image_settings.color_depth='8'
s.render.use_stamp=False;s.render.filepath='//../renders/'
s.cycles.adaptive_threshold=.04
s.cycles.max_bounces=3
s.cycles.sample_clamp_indirect=3
s.view_settings.exposure=.26
s.world=bpy.data.worlds.new('春晴');s.world.use_nodes=True
wt=s.world.node_tree
bg=wt.nodes.get('Background')
tex=nd(wt,'TexCoord',-990,0).outputs['Normal']
sep=nd(wt,'SeparateXYZ',-810,0);setin(wt,sep,0,tex)
inv=nd(wt,'Math',-674,0,operation='MULTIPLY');setin(wt,inv,0,sep.outputs[2]);setin(wt,inv,1,-1)
sky=ramp(wt,inv.outputs[0],[(0,(2.25,2.48,2.67)),(.26,(1.13,1.73,2.43)),(.72,(.29,.5,.87))],-530,0)
setin(wt,bg,0,sky);setin(wt,bg,1,.47)
ink=material('玄漆','100e11','413331','x',.27)
honey=material('榉木','63351e','cb8e4d','x',.42)
linen=material('练布','b29069','fff2cb','wall')
ivory=material('象牙釉','cfbca1','ffefd3','',.23)
celadon=material('越青釉','3f6865','bad5b8','',.19)
water=material('池光','1b423d','50847b','',.115,.32)
pink=material('褪红','c45365','ffd4c2','')
rose=material('胭脂','7c172a','c6324e')
petal=material('梨雪','eedacb','fff8f2',emit=.15)
emerald=[material('新叶',q) for q in ('374d23','66803b','94a550','314d31','afaf56','647c32')]
wax=material('烛泪','f4ce98')
fire=material('焰芯','ffb53f',emit=12)
def unit(idx):
    global uid
    uid=idx if isinstance(idx,str) else 'EXT-%02d'%idx
    collection(units[uid]['collection'])
    print('Build',uid,flush=True)
def cam(p,t,f,extra='',ortho=0,night=False):
    key=units[uid]['collection']+extra
    data=bpy.data.cameras.new(key);o=obj(key,data)
    o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
    data.lens=f;data.clip_end=700;data.clip_start=.035
    if ortho:data.type='ORTHO';data.ortho_scale=ortho
    o['unit']=uid;o['night']=night;o['png']='renders/'+key+'.png'
    return o
def stats(obs):
    obs=list(obs);mesh=[o.data for o in obs if o.type=='MESH']
    return dict(objects=len(obs),meshes=len(set(mesh)),faces=sum(len(m.polygons) for m in mesh),faces_unique=sum(len(m.polygons) for m in set(mesh)),materials=len({a for m in set(mesh) for a in m.materials if a}),lights=sum(o.type=='LIGHT' for o in obs),cameras=sum(o.type=='CAMERA' for o in obs))
def complete(kind):
    bpy.context.view_layer.update()
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            a=area.spaces.active;a.region_3d.view_perspective='CAMERA';a.overlay.show_overlays=False;a.shading.color_type='MATERIAL'
    s['approved_by']='null'
    target=root/('assets/pujuesi_'+kind+'.blend')
    if target.exists():raise FileExistsError(target)
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    records=dict(total=stats(s.objects),collections={c.name:stats(c.all_objects) for c in s.collection.children},views={o.name:[o['unit'],o['png']] for o in s.objects if o.type=='CAMERA'},build_s=round(time.perf_counter()-t0,2))
    save('logs/'+kind+'_build.json',records)
    print(records['total'],records['build_s'],flush=True)
    progress(('P1' if kind=='master' else 'P2')+' 建模落盘 '+str(target.relative_to(root))+'，'+str(records['total'])+'，转入试光和分镜渲染。')
def flush(name,bevel=0):
    if B.f:return finish(name,bevel)
def spin(z):return Matrix.Rotation(z,3,'Z')
def inc(x,y,z,k=1):
    lathe((x,y,z),[(a*k,b*k) for a,b in [(0,.116),(.033,.121),(.071,.096),(.12,.164),(.19,.186),(.22,.147),(.232,.173),(.251,.16),(.242,.13)]],bronze,28)
    for h,r in [(.04,.114),(.156,.178),(.228,.167)]:ring((x,y,z+h*k),r*k,.008*k,brass)
    for sign in (-1,1):
        ring((x+sign*.176*k,y,z+.206*k),.049*k,.012*k,brass,True)
    for j in (-1,0,1):
        a=V((x+.027*k*j,y,z+.239*k));b=a+V((.039*k*j,0,.36*k))
        rod(a,b,.004*k,cord);ball(b,.006*k,hot)
def candle(x,y,z,k=1):
    lathe((x,y,z),[(h*k,r*k) for h,r in [(0,.112),(.026,.112),(.063,.064),(.083,.044),(.21,.021),(.23,.052),(.26,.024),(.28,.087),(.301,.103),(.32,.103),(.303,.057)]],brass,24)
    rod((x,y,z+.302*k),(x,y,z+.5*k),.039*k,wax,20)
    rod((x,y,z+.5*k),(x,y,z+.53*k),.005*k,black)
    ball((x,y,z+.556*k),(.018*k,.019*k,.048*k),fire)
def newdoor(x,y,z,w,h,opening,name,angle=0):
    flush(name+' · 门楼')
    for a in (-1,1):
        u=-a*w*.25
        box((u,0,h/2),(w/2-.02,.104,h),door)
        for j in range(6):
            xx=-a*(j+.5)*w/12
            box((xx,-.058,h/2),(w/12-.009,.033,h-.03),red)
            for b in (.13,.34,.7,.9):ball((xx,-.097,h*b),(.031,.021,.031),brass,8,5)
        for j in (.12,.5,.87):box((u,.069,h*j),(w/2,.054,.108),beam)
        xx=-a*(w/2-.16)
        flower(xx,-.089,h*.47,.123,brass)
        ring((xx,-.145,h*.47-.068),.092,.017,brass,True)
        ob=finish(name+(' · 左轴' if a<0 else ' · 右轴'),.002)
        ob.location=V((x,y,z))+spin(angle)@V((a*w*.5,0,0))
        ob.rotation_euler.z=angle-a*opening
        ob['closed_Z']=angle;ob['open_Z']=angle-a*1.46
def lattice(x,y,z,w,h,m=paper,detail=1):
    if m:box((x,y,z+h*.5),(w,.018,h),m)
    for a in (-1,1):
        box((x+a*w/2,y,z+h*.5),(.082,.145,h+.12),beam)
        box((x,y,z+h*(a+1)/2),(w,.14,.085),beam)
    nx=max(3,round(w/.235));dx=w/nx
    for j in range(1,nx):
        xx=x-w/2+dx*j
        box((xx,y,z+h*.5),(.027 if j%4 else .05,.092,h),door)
    for f in (.13,.18,.82,.87,.5):box((x,y,z+h*f),(w,.089,.034),door)
    if detail:
        for j in range(nx):
            xx=x-w/2+(j+.5)*dx
            for f in (.09,.5,.91):
                box((xx,y,z+h*f),(.102,.093,.102),verm,Matrix.Rotation(pi/4,3,'Y'))
                ball((xx,y-.052,z+h*f),.022,brass,6,3)

