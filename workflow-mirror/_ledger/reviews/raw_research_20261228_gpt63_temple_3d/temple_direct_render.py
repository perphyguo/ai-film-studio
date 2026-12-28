# -*- coding: utf-8 -*-
"""秋山 · 雨歇 | A completely procedural courtyard. Blender 5.2
blender -b --factory-startup -P temple_direct_render.py
Optional after -- : preview | build | wide middle detail eaves (any subset)
Outputs must be new files. No textures or linked libraries needed.
"""
import bpy, math, random, os, sys, time, json, gc
from math import sin,cos,pi,sqrt,exp
from mathutils import Vector as V, Matrix, Euler
from pathlib import Path
from array import array
t0=time.perf_counter()
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
pre='preview' in args
prefix='quick_' if pre else ''
def output(name):
    path=root/(prefix+name)
    if path.exists(): raise FileExistsError(str(path))
    return str(path)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.unit_settings.system='METRIC'
s.render.engine='CYCLES'
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='16'
s.render.use_file_extension=True
s.render.use_persistent_data=False
bpy.context.preferences.filepaths.save_version=0
s.cycles.samples=6 if pre else 40
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.025
s.cycles.adaptive_min_samples=4 if pre else 10
s.cycles.max_bounces=4
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=2
s.cycles.transmission_bounces=2
s.cycles.transparent_max_bounces=8
s.cycles.sample_clamp_indirect=4
s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.use_light_tree=True
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - High Contrast'
s.view_settings.exposure=.03
device='CPU'
try:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='CUDA'
    prefs.refresh_devices()
    for dev in prefs.devices:
        dev.use=dev.type=='CUDA'
        if dev.use:device=dev.name
    if device!='CPU':s.cycles.device='GPU'
except Exception as e:print(e)
print('Device:',device,flush=True)
random.seed(31227)
R=random.uniform
pick=random.choice
tau=2*pi
Z=V((0,0,1))
def color(c):
    if isinstance(c,str):
        return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
    return tuple(c)+(1,) if len(c)==3 else c
def nd(t,k,x,y,**a):
    n=t.nodes.new('ShaderNode'+k);n.location=(x,y)
    for i,v in a.items():setattr(n,i,v)
    return n
def setin(t,n,i,v):
    if isinstance(v,bpy.types.NodeSocket):t.links.new(v,n.inputs[i])
    else:n.inputs[i].default_value=v
def noise(t,p,sc,d,x,y,dist=.25):
    n=nd(t,'TexNoise',x,y)
    for i,v in [('Vector',p),('Scale',sc),('Detail',d),('Roughness',.67),('Distortion',dist)]:setin(t,n,i,v)
    return n.outputs[0]
def ramp(t,v,st,x,y):
    n=nd(t,'ValToRGB',x,y);setin(t,n,0,v)
    a=n.color_ramp.elements
    for j,(p,c) in enumerate(st):
        e=a[j] if j<2 else a.new(p)
        e.position=p;e.color=color(c)
    return n.outputs[0]
def mix(t,f,a,b,x,y,mode='MIX'):
    n=nd(t,'MixRGB',x,y,blend_type=mode)
    for i,v in enumerate([f,a,b]):setin(t,n,i,v)
    return n.outputs[0]
def material(name,lo,hi=None,kind='',rough=.64,metal=0,emit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    t=m.node_tree;bs=t.nodes.get('Principled BSDF');bs.location=(380,200)
    t.nodes.get('Material Output').location=(700,200)
    c=color(lo)
    if hi:
        p=nd(t,'NewGeometry',-1450,180).outputs['Position']
        grain=p
        wood=kind in ['x','z','y']
        if wood:
            a=nd(t,'VectorMath',-1230,-140,operation='MULTIPLY')
            setin(t,a,0,p);setin(t,a,1,{'z':(12,12,.52),'x':(.39,12,12),'y':(9,.36,9)}[kind])
            grain=a.outputs[0]
        sc={'rock':1.6,'flag':1.9,'tile':4,'metal':5,'gold':13,'wall':.88,'bark':2}.get(kind,2.5)
        patina=noise(t,p,sc,6,-1060,480,.54)
        small=noise(t,grain,4.3 if wood else 35,4,-1010,-40,2.35 if wood else .24)
        c=ramp(t,patina,[(.29,lo),(.69,hi)],-760,480)
        tone=ramp(t,small,[(.29,'514136' if wood else '767371'),(.66,'ffffff')],-740,20)
        c=mix(t,.67 if wood else .46,c,tone,-420,420,'MULTIPLY')
        if wood or kind in ('metal','rock','tile','flag','wall'):
            chip=noise(t,p,18,5,-1040,850,.5)
            mask=mix(t,.32,patina,chip,-740,790)
            dirt={'rock':'475134','flag':'3b3828','metal':'58968a','wall':'776448','tile':'868369'}.get(kind,'ad8453')
            mask=ramp(t,mask,[(.33,'ffffff'),(.411 if wood else .377,'000000')],-470,800)
            c=mix(t,mask,c,color(dirt),-120,530)
        if kind in ('tile','metal','rock','x','y','z'):
            rough=ramp(t,small,[(.264,(max(.119,rough-.164),)*3),(.72,(rough+.171,)*3)],-345,-347)
        if kind=='tile':
            setin(t,bs,'Specular IOR Level',.29)
            salt=noise(t,p,23,6,-1050,1130,.84)
            wear=mix(t,.53,salt,patina,-713,1140)
            lichen=ramp(t,wear,[(.355,(.85,)*3),(.426,(0,)*3)],-398,1166)
            c=mix(t,lichen,c,color('75724d'),148,859)
        h=nd(t,'Bump',65,-110);setin(t,h,'Strength',.38 if kind!='flag' else .29)
        if kind=='flag':
            setin(t,bs,'Coat Weight',.41);setin(t,bs,'Coat Roughness',rough)
            setin(t,h,'Strength',.135)
        setin(t,h,'Distance',.008 if wood else .013 if kind in ['rock','wall','flag','bark'] else .006 if kind=='tile' else .005)
        setin(t,h,'Height',small);setin(t,bs,'Normal',h.outputs[0])
        if kind=='flag':
            wet=noise(t,p,.83,5,-760,-400,.42)
            rough=ramp(t,wet,[(.493,(.041,)*3),(.565,(.44,)*3)],-370,-380)
            c=mix(t,rough,c,color((1.9,1.8,1.7)),120,570,'MULTIPLY')
    setin(t,bs,'Base Color',c);setin(t,bs,'Roughness',rough);setin(t,bs,'Metallic',metal)
    if emit:setin(t,bs,'Emission Color',color(hi or lo));setin(t,bs,'Emission Strength',emit)
    m.diffuse_color=color(hi or lo)
    return m
red=material('朱漆 · 立柱','400f0c','ad3920','z',.4)
verm=material('朱砂 · 栱','622319','bd4526','x',.52)
beam=material('风化楠木','251814','713823','x')
door=material('槅扇 · 栗','240f0c','773119','z',.42)
raf=material('椽木','462318','955333','y')
jade=material('石绿','112b2a','328678','x')
blue=material('花青','0b1d29','235165','x')
gold=material('沥粉贴金','744117','ffd27a','gold',.37,.54)
brass=material('古铜鎏金','553119','bd8942','metal',.39,.68)
bronze=material('青铜铜绿','101817','735136','metal',.36,.73)
black=material('漆铁','121112','342e28','metal',.48,.55)
plaster=material('粉墙','928465','ede1be','wall')
stone=material('花岗石','524e43','b9b3a0','rock')
lightstone=material('汉白玉旧色','736f66','ddd6bf','rock')
base=material('青石','292d2e','858782','rock')
tiles=[material('筒瓦 %02d'%i,l,h,'tile',.33) for i,(l,h) in enumerate([('171c20','485458'),('232832','5d686b'),('12181a','414e55'),('1c2023','505655')])]
end=material('莲瓣瓦当','172224','576569','tile',.54)
flags=[material('湿石 %02d'%i,l,h,'flag') for i,(l,h) in enumerate([('313538','83817a'),('262c31','757574'),('454340','949189'),('303335','747973'),('23282c','66686a')])]
soil=material('苔土','13140c','464327','wall')
moss=material('青苔','16200b','787729','rock')
bark=material('树皮','1a1511','584734','bark')
paper=material('窗纱','7e4923','f9b95c','wall',.65,0,.11)
silk=material('灯笼绢','a31302','ff5611','wall',.58,0,1.25)
cord=material('丝绦','a91808')
hot=material('香火','ff5b09',emit=5)
shadow=material('幽暗','110c08')
leaves=[material('银杏',c,emit=.09) for c in ['d4800d','f6ad0c','ffcf29','9c590b','ffdf52','be8415']]
needles=[material('松针',c) for c in ['101d18','263722','41502d','546135','1b3023']]
grass=[material('草',c) for c in ['41461a','6e711e','858637','2e390c']]
def collection(name):
    global col
    col=bpy.data.collections.new(name);s.collection.children.link(col)
collection('01 | 山门外 · 庭院')
def obj(name,data):
    o=bpy.data.objects.new(name,data);col.objects.link(o);return o
# Buffered editable polygons. Repeat motifs share mesh data.
class Mesh:
    def __init__(self):
        self.v=[];self.f=[];self.index=[];self.m={};self.sm=[]
    def face(self,idx,m,smooth=False):
        self.f.append(idx);self.index.append(self.m.setdefault(m,len(self.m)));self.sm.append(smooth)
    def poly(self,vs,m):
        i=len(self.v);self.v.extend(vs);self.face(tuple(range(i,i+len(vs))),m)
    def done(self,name,bev=0,asset=False):
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        for m in self.m:me.materials.append(m)
        me.polygons.foreach_set('material_index',array('i',self.index))
        me.polygons.foreach_set('use_smooth',array('b',self.sm))
        me.update()
        self.__init__()
        if asset:return me
        return place(me,(0,0,0),bev=bev)
B=Mesh()
def place(me,p,rot=0,sc=1,bev=0):
    o=obj(me.name,me);o.location=p
    o.rotation_euler=rot if isinstance(rot,tuple) else (0,0,rot)
    o.scale=sc if isinstance(sc,tuple) else (sc,)*3
    if bev:
        b=o.modifiers.new('磨边','BEVEL');b.width=bev;b.segments=2;b.harden_normals=True
        b.use_clamp_overlap=False
    return o
def box(p,d,m,rot=None):
    x,y,z=(a*.5 for a in d);i=len(B.v)
    for c in [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]:
        B.v.append(V(p)+(rot@V(c) if rot is not None else V(c)))
    for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        B.face(tuple(i+j for j in f),m)
def bar(a,b,w,m,h=None):
    v=V(b)-V(a)
    box((V(a)+V(b))*.5,(w,h or w,v.length),m,v.to_track_quat('Z','Y').to_matrix())
def lathe(p,profile,m,n=24,axis=None,caps=True,flute=0):
    i=len(B.v);p=V(p)
    rot=V(axis).to_track_quat('Z','Y').to_matrix() if axis is not None else None
    for k,(z,r,*ma) in enumerate(profile):
        for j in range(n):
            t=j*tau/n;rr=r*(1+flute*cos(t*12))
            v=V((cos(t)*rr,sin(t)*rr,z))
            B.v.append(p+(rot@v if rot else v))
            a=i+k*n+j;b=i+k*n+(j+1)%n
            if k:B.face((a-n,b-n,b,a),ma[0] if ma else m,True)
    if caps:
        B.face(tuple(range(i+n-1,i-1,-1)),m)
        B.face(tuple(range(len(B.v)-n,len(B.v))),m)
def rod(a,b,r,m,n=10,r2=None):
    v=V(b)-V(a)
    if v.length>.00005:lathe(a,[(0,r),(v.length,r if r2==None else r2)],m,n,v)
def ball(p,d,m,n=12,l=7):
    i=len(B.v);x,y,z=p
    if not isinstance(d,tuple):d=(d,)*3
    for k in range(l+1):
        t=(k/l-.5)*3.139
        for j in range(n):
            a=j*tau/n
            B.v.append((x+cos(t)*cos(a)*d[0],y+cos(t)*sin(a)*d[1],z+sin(t)*d[2]))
            a=i+k*n+j;b=i+k*n+(j+1)%n
            if k:B.face((a-n,b-n,b,a),m,True)
def path(pts,r,m,n=8,closed=False):
    pts=list(map(V,pts));i=len(B.v);N=len(pts);side=None
    for k,p in enumerate(pts):
        v=(pts[(k+1)%N if closed else min(k+1,N-1)]-pts[k-1 if closed or k else 0]).normalized()
        if side is None:side=v.orthogonal().normalized()
        other=v.cross(side).normalized();side=other.cross(v)
        rr=r[k] if isinstance(r,list) else r
        for j in range(n):
            a=j*tau/n;B.v.append(p+rr*(side*cos(a)+other*sin(a)))
            if k or closed:
                a=i+k*n+j;b=i+k*n+(j+1)%n
                off=-n if k else (N-1)*n
                B.face((a+off,b+off,b,a),m,True)
def ring(p,r,w,m,vertical=False,n=24):
    x,y,z=p
    path([(x+r*cos(a*tau/n),y if vertical else y+r*sin(a*tau/n),z+r*sin(a*tau/n) if vertical else z) for a in range(n)],w,m,7,True)
def flower(x,y,z,r,m=gold,n=8):
    for j in range(n):
        a=j*tau/n
        vs=[(x+r*f*cos(a+t),y-d*r,z+r*f*sin(a+t)) for f,t,d in [(.13,0,.04),(.65,-2.3/n,.06),(1,0,0),(.65,2.3/n,.06)]]
        q=(x+r*.57*cos(a),y-.19*r,z+r*.57*sin(a))
        for k in range(4):B.poly([vs[k-1],vs[k],q],m)
    ball((x,y-.06*r,z),r*.2,m,10,5)
def finish(name,bevel=0):return B.done(name,bevel)
box((0,0,-.135),(115,150,.22),soil)
finish('夯土')
# staggered wet paving, clipped corners and individual worn arrises
def slab(x,y,w,d,z,m):
    i=len(B.v)
    pts=[]
    for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]:
        u=R(.008,.052);v=R(.008,.046)
        pts.extend([(a*w/2,b*(d/2-v)),(a*(w/2-u),b*d/2)] if a==b else [(a*(w/2-u),b*d/2),(a*w/2,b*(d/2-v))])
    for j in range(3):
        for k,(a,b) in enumerate(pts):
            f=.009 if j==2 else 0
            B.v.append((x+a*(1-2*f/w),y+b*(1-2*f/d),z+[-.09,-.012,0][j]))
            a=i+j*8+k;b=i+j*8+(k+1)%8
            if j:B.face((a-8,b-8,b,a),m)
    B.face(tuple(range(i+16,i+24)),m)
for j in range(34):
    y=-21+j*.72
    for x0,x1 in [(-12,-2.45),(-2.27,2.27),(2.45,12)]:
        N=pick([7,8,9]) if x1>3 or x0<-3 else pick([3,4])
        X=[x0]+[x0+(x1-x0)*k/N+R(-.235,.235) for k in range(1,N)]+[x1]
        for a,b in zip(X,X[1:]):
            slab((a+b)/2,y,b-a-R(.009,.02),.707,R(-.007,.009),pick(flags))
    for a in [-2.36,2.36]:slab(a,y,.164,.707,.012,base)
finish('雨后错缝铺墁')
def course(x,y,z,w,d,h,m,count):
    for i in range(count):box((x-w/2+w/count*(i+.5),y,z),(w/count-.012,d,h),m)
for j in range(4):course(0,4.1,.15+.28*j,17.9,10.96,.27,base if j%2==0 else stone,13+j%2)
course(0,4.1,1.18,18.3,11.42,.2,stone,14)
course(0,4.1,.13,18.25,11.32,.26,stone,12)
course(0,4.1,1.025,18.1,11.14,.11,lightstone,14)
for j in range(8):
    y=-4.37+j*.39
    course(0,y,.08+j*.16,4.7,.41,.156,stone,3+j%2)
    course(0,y-.179,.136+j*.16,4.74,.092,.055,lightstone,3+j%2)
    box((0,y,-.025+j*.08),(4.62,.39,.16*j+.04),base)
for a in [-1,1]:
    bar((a*2.49,-4.65,.095),(a*2.49,-1.45,1.41),.305,lightstone,.29)
    for j in range(8):box((a*2.49,-4.37+j*.39,.08+j*.08),(.29,.394,.16+j*.16),stone)
finish('须弥台基 · 八级踏跺',.012)
def post():
    box((0,0,.46),(.26,.26,.92),stone)
    for z,w,h in [(.08,.36,.16),(.22,.295,.08),(.85,.3,.07),(.94,.34,.092)]:box((0,0,z),(w,w,h),lightstone)
    lathe((0,0,1),[(0,.14),(.044,.15),(.084,.082),(.125,.143),(.18,.16),(.27,.13),(.365,.022)],lightstone,48,flute=.079)
    flower(0,-.132,.58,.108,lightstone)
    return B.done('莲苞望柱',asset=True)
finial=post()
for a in [-1,1]:
    for i in range(6):place(finial,(a*(2.5+i*1.26),-1.36,1.28),bev=.006)
    for i in range(2):place(finial,(a*2.5,-4.48+i*1.56,.055+i*.64),bev=.006)
    for z in [.29,.77]:
        bar((a*2.5,-4.48,z+.055),(a*2.5,-1.36,z+1.335),.132,lightstone)
    for i in range(5):
        x=a*(3.13+i*1.26)
        for z,h,w in [(1.42,.15,.19),(1.87,.1,.14),(2.045,.115,.185)]:box((x,-1.36,z),(1.12,w,h),lightstone)
        for j in [-1,0,1]:
            xx=x+j*.31
            box((xx,-1.36,1.65),(.1,.135,.36),stone)
            box((xx,-1.36,1.65),(.18,.16,.16),lightstone,Matrix.Rotation(pi/4,3,'Y'))
        for j in range(4):
            xx=a*2.5;yy=-4.48+.39*(2*j+1)
            if i==0:box((xx,yy,.674+j*.32),(.13,.115,.49),stone)
finish('石栏 · 寻杖及蜀柱',.009)
collection('02 | 大殿 · 木作')
def pillar(x,y,z,h,r):
    lathe((x,y,z),[(0,r*1.6),(.13,r*1.6),(.17,r*1.43),(.21,r*1.16),(.26,r*1.41),(.36,r*1.37),(.41,r*1.06)],stone,32)
    lathe((x,y,z),[(.4,r),(.49,r*1.04,black),(.54,r*1.04,brass),(.57,r),(.95*h,r*.92),(h,r,verm)],red,32)
    for zz in (.68,h-.42,h-.32):ring((x,y,z+zz),r*(1-.075*zz/h),.016,brass)
    box((x,y,z+h),(.65,.63,.24),verm)
cols=[-8,-4.8,-1.65,1.65,4.8,8]
for y in (0,8):
    for x in cols:pillar(x,y,1.28,3.87,.244)
for x in (-8,8):
    for y in (2.66,5.33):pillar(x,y,1.28,3.87,.244)
    box((x*.969,4.73,3.26),(.38,6.75,3.96),plaster)
    box((x*.97,4.73,1.69),(.45,6.81,.82),base)
box((0,7.86,3.41),(15.8,.31,4.28),plaster)
box((0,4,6.28),(16.06,7.85,.3),beam)
box((0,1.72,3.46),(15.85,.13,4.35),shadow)
finish('廊柱 · 覆盆柱础')
for x in cols:box((x,1.43,3.33),(.215,.31,4.1),red)
for j,(a,b) in enumerate(zip(cols,cols[1:])):
    w=(b-a-.22)/4
    for k in range(4):
        x=a+.11+w*(k+.5)
        box((x,1.518,3.2),(w-.014,.08,3.78),door)
        for dx in (-1,1):box((x+dx*(w/2-.043),1.425,3.16),(.077,.141,3.75),verm)
        for z,h in [(1.39,.16),(2.17,.095),(2.46,.106),(4.46,.095),(4.82,.115),(5.02,.143)]:
            box((x,1.414,z),(w-.04,.148,h),beam)
            box((x,1.331,z+h*.37),(w-.05,.012,.014),brass)
        box((x,1.409,1.795),(w-.2,.054,.554),verm)
        for z in (1.8,2.315,4.641):flower(x,1.363,z,.148 if z==1.8 else .083,brass)
        W=w-.17
        box((x,1.461,3.46),(W,.024,1.91),paper)
        for ii in range(3):
            xx=x+(ii-1)*W/3
            box((xx-W/6,1.394,3.46),(.024,.07,1.89),beam)
            for l in range(7):
                z=2.504+1.91/7*(l+.5)
                dx=W/6;dz=1.91/14
                for u in [-1,1]:
                    for v in [-1,1]:bar((xx+u*dx,1.383,z),(xx,1.383,z+dz*v),.019,door,.044)
                if ii==1:box((xx,1.394,z+dz),(W,.045,.022),beam)
        if k in (1,2):
            xx=x+(1 if k==1 else -1)*(w*.5-.082)
            rod((xx,1.3,2.32),(xx,1.38,2.32),.066,brass,20)
            ring((xx,1.278,2.265),.065,.013,brass,True)
finish('五间 · 菱花槅扇',.0028)
def frieze(w):
    for z,h,d,m in [(4.92,.24,.29,verm),(5.18,.34,.38,blue),(5.41,.106,.45,jade),(5.493,.065,.48,verm)]:
        box((0,0,z),(w,d,h),m)
    for z in (5.032,5.313,5.46,4.84):box((0,-.207,z),(w,.028,.028),gold)
    for k in range(round(w/.19)):
        for z in [4.953,4.904]:
            box((-w/2+(k+.5)*w/round(w/.19),-.151,z),(.034,.018,.034),brass,Matrix.Rotation(pi/4,3,'Y'))
    for j in range(round(w/.8)):
        x=(j+.5)*w/round(w/.8)-w/2
        flower(x,-.207,5.175,.127)
        for a in (-1,1):
            path([(x+a*(.095+.296*i/12),-.208,5.175+.084*sin(i/12*tau)) for i in range(13)],.014,jade)
            for k in (1,-1):ball((x+a*.245,-.218,5.175+k*.067),(.068,.018,.024),gold,8,4)
    return B.done('青绿旋花额枋',asset=True)
for w,placements in [(16.9,[(0,0,0),(0,8,pi)]),(8.52,[(8,4,pi/2),(-8,4,-pi/2)])]:
    me=frieze(w)
    for x,y,t in placements:place(me,(x,y,0),t,bev=.004)
def bracket():
    def block(x,y,z,w,h,m):
        box((x,y,z),(w*.75,w*.75,h*.52),m)
        box((x,y,z+h*.33),(w,w,h*.49),m)
        box((x,y,z+h*.14),(w*1.02,w*1.02,.023),gold)
    block(0,0,0,.41,.24,verm)
    for k in range(3):
        z=.17+k*.255;y=-.21*k;w=.39+k*.134
        box((0,y+.11,z),(.155,.87+k*.28,.153),jade if k==1 else verm)
        box((0,y,z),(.94*w,.187,.128),blue)
        for a in [-1,1]:
            bar((a*.14,y,z-.012),(a*w,y,z+.158),.149,jade,.173)
            block(a*w,y,z+.188,.206,.142,verm if k!=1 else blue)
            box((a*w,y-.109,z+.212),(.129,.02,.055),gold)
            bar((a*.1,y-.099,z+.001),(a*w,y-.099,z+.15),.02,gold)
        block(0,y-.27,z+.167,.219,.157,jade)
    for k in range(3):
        y=-.21*k;z=.17+k*.255
        for a in [-1,1]:
            w=.39+k*.134
            bar((a*.13,y-.107,z-.026),(a*w,y-.107,z+.129),.012,blue)
            flower(a*w,y-.113,z+.189,.038,gold,5)
    bar((0,.27,.75),(0,-1.25,.43),.176,verm)
    box((0,-1.24,.43),(.185,.11,.2),blue)
    flower(0,-1.303,.43,.084)
    box((0,-.45,.924),(1.43,.292,.145),verm)
    return B.done('三跳斗栱 · 昂嘴',asset=True)
dg=bracket()
for j in range(11):
    for y,t in [(0,0),(8,pi)]:place(dg,(-8+j*1.6,y,5.48),t,bev=.007)
for i in [-1,1]:
    for j in range(1,5):place(dg,(8*i,j*1.6,5.48),i*pi/2,bev=.007)

# painted spandrels and interlocking cloud scrolls, in relief
for x in cols:
    for a in [-1,1]:
        if x*a>7:continue
        def qp(u,v,d=-.128):return (x+u*a,d,4.84-v)
        def edge(u):return .044+.635*(1-u)**2.8+.038*sin(5*pi*u)*(1-u)
        for j in range(30):
            t=j/30;u=t+1/30
            for y in [-.125,.118]:
                B.poly([qp(.18+v,off,y) for v,off in [(t,0),(u,0),(u,edge(u)),(t,edge(t))]],blue)
            B.poly([qp(.18+v,edge(v),y) for v,y in [(t,-.125),(u,-.125),(u,.118),(t,.118)]],verm)
        for off,r,m in [(0,.035,verm),(-.039,.012,gold)]:
            path([qp(.18+t/32,edge(t/32)+off) for t in range(33)],r,m)
        for l in range(3):
            p=.323+l*.149;z=.122-l*.029;f=.078-l*.016
            path([qp(p+f*(1-k/35)*cos(k*.283),z+f*(1-k/35)*sin(k*.283),-.145) for k in range(30)],.014,jade)
            ball(qp(p,z,-.159),.022,gold)
        flower(x+a*.296,-.149,4.556,.071,gold,6)
        box((x+a*.191,-.026,4.456),(.112,.214,.412),verm)
    for z in [4.56,4.625,4.708]:
        ring((x,0,z),.232,.012,brass)
    for k in range(12):
        t=tau*k/12
        ball((x+.229*cos(t),.229*sin(t),4.666),.0147,gold,8,4)
finish('雀替 · 如意云头')
for x in cols:
    box((x,-.325,5.156),(.62,.026,.214),blue)
    flower(x,-.342,5.157,.101,gold)
    for a in (-1,1):
        for b in (-1,1):
            bar((x+a*.12,-.346,5.156),(x+a*.246,-.346,5.156+.073*b),.015,jade)
            ball((x+a*.252,-.346,5.156+b*.073),.021,gold)
for y in (-.975,8.975):
    for z,h,d,m in [(5.955,.117,.158,blue),(6.057,.12,.263,verm),(6.171,.12,.286,jade),(6.238,.044,.307,gold)]:
        box((0,y,z),(17.2,d,h),m)
for k in range(-20,21):
    x=.409*k
    bar((x-.18,-1.058,5.954),(x+.18,-1.058,5.954),.018,gold)
    box((x,-1.066,5.955),(.062,.029,.062),gold,Matrix.Rotation(pi/4,3,'Y'))
finish('廊檩与金线',.003)

# paper lantern with silk ribs, cap, knotted pendant and individual threads
def lantern():
    path([(0,0,.34),(0,0,1.43)],.012,black)
    prof=[(-.385,.136),(-.357,.214),(-.291,.276),(-.168,.307),(0,.322),(.168,.307),(.291,.276),(.357,.214),(.385,.136)]
    lathe((0,0,0),prof,silk,48)
    for i in range(29):
        z=-.344+.0245*i
        for (u,r),(v,q) in zip(prof,prof[1:]):
            if u<=z<v:
                ring((0,0,z),r+(q-r)*(z-u)/(v-u)+.001,.0016,cord,False,48)
    for z in (-.333,-.307,.333,.307):
        ring((0,0,z),.242 if abs(z)>.32 else .268,.0065,gold,False,48)
    for i in range(27):
        z=.47+i*.031
        if i%2:ring((0,0,z),.022,.005,brass,True,10)
        else:ball((0,0,z),.018,brass,8,4)
    for z,r in prof[1:-1]:ring((0,0,z),r,.005,cord,False,48)
    for j in range(20):
        a=j*tau/20
        path([((r+.003)*cos(a),(r+.003)*sin(a),z) for z,r in prof],.006,cord,5)
    for z in [-.417,.373]:
        lathe((0,0,z),[(0,.162),(.023,.178,gold),(.036,.162),(.087,.146)],black,24)
    rod((0,0,-.61),(0,0,-.4),.021,gold)
    ball((0,0,-.54),(.056,.056,.08),cord)
    for j in range(12):
        a=j*tau/12
        for z in [-.386,.406]:ball((.157*cos(a),.157*sin(a),z),.009,gold,8,5)
    for i in range(30):
        x,y=R(-.034,.034),R(-.034,.034)
        rod((x,y,-.59),(x*1.3+.028,y*1.33,R(-.92,-.86)),.007,cord if i%5 else gold,5)
    return B.done('绛纱灯',asset=True)
lan=lantern()
for x in [-7.16,-4.04,-2.46,2.46,4.04,7.16]:
    place(lan,(x,-.97,4.66),sc=.93)
collection('03 | 庑殿 · 屋面瓦作')
# curved hip roof in four local systems. Pitch continuous across diagonal rows.
W,D,H=10.53,6.48,6.02
L=W-D
def rise(x,t,w=W,d=D):
    return 3.98*(.43*t+.57*t*t)+1.14*(max(0,(abs(x)-(w-d*.68))/(d*.68))**2.45)*(1-t)
def pt(x,t):return (x,-D+D*t,H+rise(x,t))
def tilecap():
    lathe((0,0,0),[(0,.118),(.058,.118),(.068,.107),(.079,.116),(.094,.112)],end,28,(0,-1,0))
    ring((0,-.096,0),.095,.009,end,True)
    flower(0,-.097,0,.079,end,9)
    for j in range(18):
        a=j*tau/18
        ball((.086*sin(a),-.096,.086*cos(a)),.0056,end,6,4)
    return B.done('莲花纹瓦当',asset=True)
cap=tilecap()
def roofside(w):
    N=round(w*2/.248)
    dx=w*2/N;step=1/19
    def P(x,t,z=0):return (x,-D+D*t,H+rise(x,t,w,D)+z)
    for i in range(N):
        x=-w+dx*i
        for k in range(20):
            t1=min(.99999,k*step);t2=min(1,(k+1)*step)
            if abs(x+dx/2)>w-D*t1+dx:break
            a,b=max(x,-w+D*t1),min(x+dx,w-D*t1)
            c,d=max(x,-w+D*t2),min(x+dx,w-D*t2)
            if a>=b:break
            if c>d:c=d=math.copysign(w-D*t2,x)
            m=pick(tiles)
            B.poly([P(a,t1,.014),P(b,t1,.014),P(d,t2,-.008),P(c,t2,-.008)],m)
            B.poly([P(a,t1,-.024),P(b,t1,-.024),P(b,t1,.014),P(a,t1,.014)],m)
            if t2==1:break
        if i%2==0:
            v=x+dx/2
            p=V(P(v,0,-.32));q=V(P(v,min(.332,(w-abs(v))/D*.89),-.36))
            rod(p,q,.089,raf,10)
            rod(p,p+V((0,-.04,0)),.087,jade,12)
            flower(v,p.y-.043,p.z,.064,gold,6)
        for z,th,m,dy in [(-.103,.165,verm,0),(-.22,.067,jade,.03),(-.428,.092,verm,.21),(-.49,.04,gold,.24)]:
            p=V(P(x,0,z));q=V(P(x+dx,0,z))
            bar(p+V((0,dy,0)),q+V((0,dy,0)),th,m,.165)
    for i in range(N+1):
        x=-w+dx*i;top=min(1,(w-abs(x))/D)
        for j in range(19):
            t=j*step;u=min(top,t+step)
            if t>=u:break
            p=V(P(x,t,.018));q=V(P(x,u,.018))
            v=(q-p).normalized()
            lathe(p-v*.042,[(0,.08),(.024,.082),(.037,.073),((q-p).length+.063,.069)],pick(tiles),16,v,False)
    for k in range(24):
        t=k/24;u=(k+1)/24
        for j in range(32):
            a,b=(j/16-1),(j/16-15/16)
            B.poly([P(a*(w-D*t),t,-.066),P(b*(w-D*t),t,-.066),P(b*(w-D*u),u,-.066),P(a*(w-D*u),u,-.066)],beam)
    return B.done('合瓦 · 飞椽',asset=True),dx,N
for w,keys in [(W,[(0,4,0),(0,4,pi)]),(D,[(L,4,pi/2),(-L,4,-pi/2)])]:
    me,dx,N=roofside(w)
    for x,y,t in keys:
        place(me,(x,y,.49),t)
        for i in range(N+1):
            u=-w+i*dx
            p=Matrix.Rotation(t,3,'Z')@V((u,-D-.022,H+rise(u,0,w,D)+.006))
            place(cap,p+V((x,y,.49+.003*sin(i*14.91))),(0,.12*sin(i*13.36),t),1+.014*sin(i*9.72))
for i in [-1,1]:
    for j in [-1,1]:
        points=[]
        for k in range(45):
            t=k/44
            points.append(V((i*(W-D*t),4+j*D*(1-t),H+rise(W-D*t,t))))
        for z,r,m in [(-.11,.225,tiles[2]),(.026,.212,tiles[2]),(.09,.182,end),(.245,.125,tiles[0]),(.342,.072,tiles[1])]:
            path([p+Z*z for p in points],r,m,18)
        for k in range(1,len(points)-1):
            v=points[k+1]-points[k]
            rod(points[k]+Z*.328,points[k]+Z*.328+v*.058,.094,tiles[0],12)
        for k in range(5):
            p=points[2+k*2]+Z*.338
            f=V((i*.707107,j*.707107,0));side=Z.cross(f)
            r=[.156,.132,.158,.144,.201][k]
            def beast(u,v,z):
                q=max(0,z-1.28)
                u+=q*[.041,.24,-.1,-.07,-.104][k]
                v+=q*[-.153,.06,.28,-.12,.047][k]
                z+=q*[.041,-.269,.198,-.032,.095][k]
                return p+r*(f*u+side*v+Z*z)
            def relief(seq,widths,ma=end,n=9):
                path([beast(*v) for v in seq],[r*w for w in widths],ma,n)
            def orb(u,v,z,size,m=end):
                d=size*r
                ball(beast(u,v,z),d,m,12,8)
            lathe(p,[(-.046,r*1.056),(.018,r*1.13),(.038,r)],tiles[2],14)
            relief([(-.65,0,.68),(-.23,0,.81),(.16,0,1.14),(.36,0,1.57),(.44,0,1.9)],[.425,.676,.56,.46,.52],tiles[1],14)
            relief([(.21,0,1.97),(.59,0,2.14),(.99,0,2.07),(1.238,0,2.081),(1.45,0,2.16)],[.49,.622,.388,.323,.208],end,14)
            relief([(.66,0,1.91),(1.1,0,1.699),(1.479,0,1.815)],[.28,.171,.075])
            for v in (-1,1):
                orb(-.489,.405*v,.673,.476,tiles[1])
                relief([(-.61,.52*v,.634),(-.273,.61*v,.408),(-.462,.593*v,.195),(-.083,.622*v,.202)],[.22,.211,.16,.141])
                relief([(.18,.382*v,1.191),(.39,.494*v,.821),(.48,.454*v,.293),(.86,.444*v,.197)],[.248,.192,.152,.122])
                for b in range(3):orb(.821,v*(.337+b*.106),.216,.101)
                orb(.86,.475*v,2.184,.148,tiles[2])
                orb(.912,.539*v,2.187,.086,end)
                orb(1.393,.181*v,2.225,.057,tiles[2])
                if k in (1,3):
                    relief([(-.184,.412*v,1.095),(-.45,.718*v,1.658),(-.757,.826*v,2.18),(-.961,.868*v,2.656)],[.251,.182,.152,.003])
                    for j0 in range(5):
                        relief([(-.206,.471*v,1.12+j0*.125),(-.726,.62*v,1.019+j0*.197),(-1.086,.71*v,1.139+j0*.265)],[.171,.136,.002],tiles[1])
                if k!=1:relief([(.41,.35*v,2.45),(.18,.49*v,2.72),(-.13,.591*v,2.88+k*.036),(-.25,.68*v,3.23+k*.08)],[.157,.119,.064,.005])
                relief([(.984,.432*v,2.274),(.666,.59*v,2.448),(.252,.57*v,2.333),(-.15,.61*v,2.54)],[.042,.111,.101,.009])
                for b in range([3,1,3,2,5][k]):
                    relief([(.37-b*.119,.426*v,2.19-b*.211),(.106-b*.13,.59*v,2.042-b*.207),(-.489-b*.126,.465*v,2.163-b*.212)],[.149,.126,.007])
                relief([(1.22,.255*v,2.035),(1.084,.44*v,1.856),(.761,.566*v,1.751),(.614,.65*v,1.882)],[.059,.041,.024,.009])
                rod(beast(1.29,.212*v,1.919),beast(1.227,.216*v,1.782),.037*r,lightstone,7,.004)
            relief([(-.67,0,.54),(-1.23,0,.695),(-1.405,0,1.096),(-1.259,0,1.39),(-1.373,0,1.643),(-1.569,0,1.721)],[.21,.182,.15,.128,.069,.004])
            for v in [-1,1]:
                for j0 in range(7):
                    a=tau*j0/7
                    orb(-.485+.286*cos(a),v*.775,.68+.279*sin(a),.081,end)
                orb(-.485,.871*v,.68,.115,end)
            for b in range(4):
                u=-.23+b*.255
                relief([(u,0,1.365+b*.343),(u-.214,0,1.571+b*.344),(u-.328,0,1.865+b*.322)],[.16,.127,.008])
        path([points[2]+Z*.2,points[0]+Z*.27,points[0]+V((i*.267,j*.267,.61)),points[0]+V((i*.31,j*.31,.96))],[.18,.21,.101,.013],tiles[1],12)
        p=points[0]-Z*.39
        rod(p,p-Z*.325,.012,brass)
        lathe(p-Z*.58,[(0,.15),(.05,.148),(.11,.098),(.224,.082),(.266,.025)],bronze)
        for r0,z0 in [(.103,-.462),(.146,-.547),(.089,-.413)]:ring(p+Z*z0,r0,.009,brass)
        path([p-Z*.57,p-Z*.78,p-Z*1.0+V((.05,0,0))],.011,bronze)
        ball(p-Z*.698,.056,bronze)
        box(p-Z*.92+V((.04,0,0)),(.145,.012,.261),bronze,Euler((.031,-.13,.44)).to_matrix())
for z,h,d,m in [(10.035,.24,.48,tiles[0]),(10.29,.37,.379,end),(10.5,.1,.48,tiles[0]),(10.599,.12,.39,end)]:
    box((0,4,z),(8.45,d,h),m)
for k in range(-14,15):
    ring((k*.269,3.806,10.299),.114,.015,tiles[0],True)
    flower(k*.269,3.799,10.299,.094,end)
for i in (-1,1):
    def chi(x,z,y=0):return (i*(4+x),4+y,10+z)
    path([chi(-.36,.28),chi(.056,.31),chi(.35,.57),chi(.462,.96),chi(.34,1.37),chi(.035,1.63),chi(-.35,1.66)],[.26,.429,.401,.292,.196,.102,.012],tiles[1],16)
    for j in range(6):
        path([chi(.16+j*.065,.24+.125*j),chi(.6+j*.038,.385+.132*j),chi(.84+.039*j,.76+.123*j)],[.14,.105,.012],end)
    for j in [-1,1]:
        ball(chi(-.1,.49,j*.338),.122,end)
        ring(chi(-.1,.49,j*.443),.082,.018,brass,True)
        path([chi(-.42,.144,j*.251),chi(-.58,.442,j*.238),chi(-.444,.75,j*.23)],[.07,.042,.009],end)
finish('正脊 · 鸱吻 · 蹲兽及檐铃').location.z=.49
print('Hall',time.perf_counter()-t0,flush=True)


collection('04 | 两庑与山墙')
def smallroof(w,d,z,h,name,dt=.225):
    # curved long gable with swept corners
    for j in [-1,1]:
        def p(x,u,dz=0):
            return V((x,j*d*(1-u),z+h*(.49*u+.51*u*u)+.42*max(0,1-(w-abs(x))/1.75)**2*(1-u)+dz))
        N=round(2*w/dt)
        for k in range(N):
            x=-w+2*w*k/N;xx=x+2*w/N
            for l in range(6):
                a,b=l/6,(l+1)/6
                B.poly([p(x,a),p(xx,a),p(xx,b),p(x,b)],pick(tiles))
            path([p(x,l/6) for l in range(7)],.062,pick(tiles),7)
            rod(p(x,0),p(x,0)+V((0,.08*j,0)),.091,end,10)
            for r,m in [(-.11,beam),(-.25,verm)]:
                bar(p(x,0,r),p(xx,0,r),.14,m,.14)
        for x in [-w,w]:path([p(x,l/6,.08) for l in range(7)],.112,end)
    box((0,0,z+h+.09),(w*2+.19,.28,.26),end)
    return B.done(name,asset=True)
gal=smallroof(12.5,2.24,3.67,1.38,'回廊筒瓦')
for i in [-1,1]:
    place(gal,(i*11.8,-3.1,0),pi/2)
    box((i*11.85,-3,.16),(3.86,25,.32),stone)
    box((i*13.5,-3,1.97),(.37,25,3.4),plaster)
    box((i*11.74,-3,3.46),(3.8,24.94,.29),beam)
    for x in [10.19,13.13]:
        box((i*x,-3,3.165),(.34,25,.36),verm)
        box((i*x,-3,2.96),(.36,25,.092),jade)
        for j in range(10):
            y=-15.12+j*2.69
            pillar(i*x,y,.32,2.737,.16)
            if x<11 and j%2:place(lan,(i*9.88,y+.6,2.56),sc=.64)
    box((i*7.8,11.7,1.91),(17,.48,3.84),plaster)
    box((i*7.8,11.7,.45),(17,.58,.9),base)
finish('两庑')
walltop=smallroof(8.62,.69,3.79,.48,'墙瓦')
for i in [-1,1]:place(walltop,(i*7.8,11.7,0))
# distant mountain pagoda
def tower(x,y,z):
    for k in range(7):
        w=3.38-.282*k;h=3.27-.213*k
        lathe((x,y,z),[(0,w*.91),(h*.7,w*.87),(h*.82,w,verm)],plaster,8)
        for j in range(8):
            a=tau*j/8
            rod((x+.88*w*cos(a),y+.88*w*sin(a),z),(x+.88*w*cos(a),y+.88*w*sin(a),z+h*.79),.127,red)
            a+=pi/8
            box((x+.823*w*cos(a),y+.823*w*sin(a),z+h*.42),(.15,.63,h*.54),beam,Matrix.Rotation(a,3,'Z'))
        z+=h*.71
        for j in range(8):
            a=tau*j/8
            def roofp(t,u):
                r=w*(1.37-.72*u)
                return V((x+r*((1-t)*cos(a)+t*cos(a+pi/4)),y+r*((1-t)*sin(a)+t*sin(a+pi/4)),z+1.28*u**1.53+(2*t-1)**4*.53*(1-u)))
            for q in range(8):
                for l in range(4):
                    B.poly([roofp(q/8,l/4),roofp((q+1)/8,l/4),roofp((q+1)/8,(l+1)/4),roofp(q/8,(l+1)/4)],tiles[0])
                bar(roofp(q/8,0),roofp((q+1)/8,0),.158,beam)
            path([roofp(0,q/5) for q in range(6)],.085,end)
        z+=1.04
    lathe((x,y,z),[(0,1.26),(.7,.55),(.95,.285),(3.9,.04)],bronze,8)
    for i in range(8):ring((x,y,z+1+.279*i),.59-.059*i,.066,brass)
    ball((x,y,z+3.7),.21,brass)
tower(-19,21,-1.4)
finish('远山 · 七层塔')
collection('05 | 庭燎与香炉')
def stone_lamp():
    lathe((0,0,0),[(0,.45),(.12,.45),(.168,.38),(.23,.38),(.297,.271),(.361,.232),(.408,.271),(.485,.165),(.977,.15),(1.044,.204),(1.103,.268),(1.171,.306),(1.24,.45),(1.313,.445),(1.373,.352)],stone,8)
    lathe((0,0,1.36),[(0,.258),(.514,.258)],paper,8)
    for k in range(8):
        a=tau*k/8+pi/8
        for z,r in [(.437,.226),(1.131,.269)]:
            ball((r*cos(a),r*sin(a),z),.033,lightstone,9,4)
        for b in range(3):
            z=.57+.102*b
            p=V((.146*cos(a),.146*sin(a),z))
            rod(p,p+V((.018*cos(a),.018*sin(a),.078)),.021,stone,7)
    for j in range(8):
        a=j*tau/8;x,y=.288*cos(a),.288*sin(a)
        rod((x,y,1.354),(x,y,1.907),.034,base,8)
        for k in [1.46,1.79]:
            bar((x,y,k),(.288*cos(a+pi/4),.288*sin(a+pi/4),k),.033,base)
        def P(t,u):
            r=(.62-.53*u)
            return (r*(cos(a)*(1-t)+cos(a+pi/4)*t),r*(sin(a)*(1-t)+sin(a+pi/4)*t),1.93+.31*u*u+.095*(2*t-1)**2*(1-u))
        for l in range(5):
            for k in range(4):B.poly([P(l/5,k/4),P((l+1)/5,k/4),P((l+1)/5,(k+1)/4),P(l/5,(k+1)/4)],stone)
            bar(P(l/5,0),P((l+1)/5,0),.069,base)
        path([P(0,j/6) for j in range(7)],.039,lightstone)
    lathe((0,0,1.861),[(0,.347),(.052,.481),(.136,.43),(.37,.113),(.404,.13),(.461,.105),(.514,.145),(.57,.126),(.687,.01)],stone,12)
    return B.done('八角石灯',asset=True)
sl=stone_lamp()
for i in (-1,1):
    for x,y,f in [(3.88,-3.22,.92),(5.23,-9.97,1.19),(7.83,-6,.72)]:
        place(sl,(x*i,y,0),R(-.3,.3),f)
# cast bronze tripod
bx,by=.17,-6.61
def bp(x,y,z):return (x+bx,y+by,z)
lathe(bp(0,0,0),[(0,1.02),(.11,1.02),(.15,.95),(.191,.94),(.22,.863)],base,12)
for i in range(3):
    a=tau*i/3+pi/6
    def leg(d,h):return bp(d*cos(a),d*sin(a),h)
    path([leg(.55,.226),leg(.575,.294),leg(.51,.49),leg(.549,.64),leg(.474,.75)],[.096,.104,.065,.122,.146],bronze,14)
    ball(leg(.584,.29),(.116,.111,.072),bronze)
    ring(leg(.516,.448),.068,.013,brass)
lathe(bp(0,0,0),[(.553,.279),(.58,.431),(.689,.614),(.786,.711),(.854,.749),(.89,.764,brass),(.921,.764),(1.09,.71),(1.11,.72,brass),(1.157,.686),(1.21,.628),(1.28,.632),(1.306,.743),(1.352,.771),(1.391,.763,brass),(1.41,.715),(1.388,.604),(1.23,.57),(1.191,.54)],bronze,72)
rod(bp(0,0,1.19),bp(0,0,1.235),.58,stone,48)
for k in range(36):
    a=k*tau/36
    rod(bp(.744*cos(a),.744*sin(a),.943),bp(.718*cos(a+.072),.718*sin(a+.072),1.07),.021,brass,7)
    ball(bp(.658*cos(a),.658*sin(a),.749),(.056,.056,.076),bronze,8,5)
for i in [-1,1]:
    path([bp(i*x,0,z) for x,z in [(.63,1.018),(.814,1.092),(.962,1.42),(.963,1.65),(.83,1.694),(.805,1.57),(.871,1.548)]],[.079,.065,.046,.06,.038,.036,.019],bronze,12)
    ball(bp(i*.951,0,1.423),.068,brass)
# Overlapping cast lotus petals on the lower belly and recessed meander band
for k in range(30):
    a=tau*k/30
    def surf(r,t,z):
        return bp(r*cos(a+t),r*sin(a+t),z)
    path([surf(.748,0,.877),surf(.735,-.077,.831),surf(.676,-.073,.731),surf(.581,0,.645),surf(.676,.073,.731),surf(.735,.077,.831),surf(.748,0,.877)],.009,brass,6)
    path([surf(.74,0,.858),surf(.702,0,.79),surf(.657,0,.721)],.013,bronze,6)
    for v in [-1,1]:
        path([surf(.687,.088*v,1.161),surf(.658,.088*v,1.196),surf(.661,.018*v,1.196),surf(.694,.019*v,1.161)],.009,brass,5)
for i in [-1,1]:
    for k in range(4):ball(bp(i*.956,-.034,1.452+k*.046),.015,brass,9,4)
    if i<0:
        for z in [1.205,1.269]:ring(bp(0,0,z),.638,.008,brass)
    ring(bp(i*.847,-.024,1.527),.059,.012,brass,True)
for k in range(37):
    x,y=R(-.304,.304),R(-.255,.255)
    p=V(bp(x,y,1.23));q=p+V((x*.29,y*.25,R(.14,.57)))
    rod(p,q,.0087,cord if k%3 else gold,6)
    rod(q,q+Z*.041,.009,black,6)
    ball(q+Z*.041,.01,hot,6,4)
finish('供炉 · 线香')


collection('06 | 银杏 · 老松')
def leaf(p,size,ma,a,tilt=0,flat=False):
    x=V((cos(a),sin(a),0))*size
    y=V((-sin(a)*cos(tilt),cos(a)*cos(tilt),sin(tilt)))*size
    p=V(p)
    if flat:
        v=[p,p+y*.71-x*.52,p+y*.94-x*.24,p+y*.841,p+y*.99+x*.24,p+y*.7+x*.49]
        for i in range(1,5):B.poly([p,v[i],v[i+1]+Z*size*.065],ma)
        bar(p,p-y*.49,size*.028,ma)
    else:
        B.poly([p,p+y*.77-x*.51,p+y,p+y*.81+x*.45],ma)
def spray(pine):
    for i in range(26 if pine else 13):
        a=R(0,tau);r=R(.14,.84)
        p=V((r*cos(a),r*sin(a)*.83,.184-.3*r+R(-.084,.085)))
        rod((0,0,-.17),p,.012,bark,4,.003)
        for j in range(14 if pine else 12):
            q=p+V((R(-.127,.127),R(-.113,.113),R(-.08,.093)))
            if pine:
                v=V((R(-.152,.152),R(-.152,.152),R(.045,.176)))
                B.poly([q-V((.045,.024,0)),q+V((.045,.027,0)),q+v],pick(needles))
            else:leaf(q,R(.065,.129),pick(leaves),R(0,tau),R(-1.45,1.4))
    return B.done('松簇' if pine else '杏叶簇',asset=True)
sprays=[[spray(f) for i in range(5)] for f in [False,True]]
def tree(x,y,h,pine=False,spread=1):
    root0=V((x,y,0))
    lean=V((R(-.15,.15),R(-.095,.095),0))*h
    def trunk(t):
        return root0+Z*h*t+lean*t+V((.036*h*sin(t*8),.016*h*sin(t*14),0))
    path([trunk(i/20) for i in range(21)],[h*(.032*(1-i/21)**.84+.021*exp(-i*1.66)) for i in range(21)],bark,12)
    for j in range(8):
        a=j*.785
        path([trunk(.074),root0+V((cos(a),sin(a),.41))*h*.04,root0+V((cos(a),sin(a),-.05))*h*.107],[.12,.19,.008],bark,7)
    for j in range(19):
        t=.245+.723*j/19
        a=j*2.4+R(-.38,.38)
        v=V((cos(a),sin(a),0))
        pp=V((-sin(a),cos(a),0))
        w=h*R(.26,.421)*(1.35-t)*spread
        p=trunk(t);q=p+v*w*.5+Z*w*R(.086,.393)
        u=q+v*w*.5+Z*w*(R(-.065,.23) if pine else R(.21,.733))+pp*w*R(-.22,.22)
        path([p,p.lerp(q,.48)+Z*.123,q,u],[h*.013*(1.32-t),h*.009,h*.006,.016],bark,8)
        for k in range(6):
            b=q.lerp(u,k/6)
            c=b+pp*(1 if k%2 else -1)*w*R(.11,.42)+Z*R(.16,.79)+v*R(-.15,.51)
            path([b,b.lerp(c,.56)+Z*.139,c],[.046,.028,.007],bark,5)
            for l in range(2 if pine else 3):
                cen=c+V((R(-.52,.52),R(-.52,.52),R(-.19,.24)))
                rad=h*R(.055,.12)
                place(pick(sprays[int(pine)]),cen,(R(-.27,.27),R(-.36,.36),R(0,tau)),(rad,rad,rad*(.82 if pine else 1.39)))
    finish('山松' if pine else '银杏')
tree(-8.84,-8.55,13.45,False,.734)
tree(9.31,-3.91,5.38,True,.79)
tree(12.77,-14.2,13.41,False,.626)
tree(-12.8,10.76,12,True)
tree(13.1,10.52,14.8,False)
tree(-6.82,14.3,14,True)
tree(5.31,14.57,13.6,True)
tree(19.71,12.2,10.43,True,1.33)
tree(24.57,14.23,9.44,True,1.26)
collection('07 | 苔石 · 落叶')
scatter_state=random.getstate()
for a,x,y in [(-1,8.84,-8.55),(1,9.31,-3.91),(1,12.77,-14.2),(-1,7.68,-2.67),(1,6.8,-2.63),(-1,8.2,-13.6)]:
    x*=a
    ball((x,y,-.14),(2.12,1.76,.431),moss,22,9)
    for i in range(46):
        t=R(0,tau);r=R(.21,1.94);f=R(.22,.649)
        p=(x+cos(t)*r,y+sin(t)*r*.829,.018)
        idx=len(B.v)
        ball(p,(f,f*R(.62,1.22),f*R(.52,1.55)),pick([base,base,moss]),15,8)
        for k in range(idx,len(B.v)):
            pt=V(B.v[k]);B.v[k]=V(p)+(pt-V(p))*(1+.088*sin(pt.x*13+pt.z*14)*cos(pt.y*9)+R(-.039,.039))
    for k in range(275):
        t=R(0,tau);r=R(.79,2.29);p=V((x+cos(t)*r,y+sin(t)*r*.838,.011))
        for l in range(9):
            v=V((R(-.159,.159),R(-.16,.16),R(.09,.55)))
            w=v.cross(Z).normalized()*R(.005,.028)
            q=p+v*.62+Z*.037
            ma=pick(grass)
            B.poly([p-w,p+w,q+w*.52,q-w*.52],ma)
            B.poly([q-w*.52,q+w*.52,p+v],ma)
    state=random.getstate()
    for k in range(52):
        t=R(0,tau);r=R(1.18,2.17)
        p=V((x+cos(t)*r,y+sin(t)*r*.81,.025))
        for j in range(4):
            a=j*1.57+R(-.36,.36)
            w=V((cos(a),sin(a),0))
            v=V((-sin(a),cos(a),0))
            L=R(.204,.624)
            pts=[p+L*(w*(.03+.88*fr*fr)+Z*(1.79*fr-1.31*fr*fr)) for fr in [b/9 for b in range(10)]]
            path(pts,[.004*(1-b/11) for b in range(10)],grass[0],4)
            for b in range(2,10):
                for sign in [-1,1]:
                    q=pts[b];u=(pts[b]-pts[b-1]).normalized()
                    endp=q+L*(sign*v*.193+u*.125)*(1.28-b*.096)
                    B.poly([q-u*.009,q.lerp(endp,.49)-u*.012-Z*.008,endp,q.lerp(endp,.47)+u*.019],pick(grass))
    random.setstate(state)
    finish('池石与草丛')
random.seed(20591)
for i in range(2850):
    x=R(-10,10);y=R(-17,-1.66)
    if abs(x)<2.5 and random.random()<.78:continue
    z=.021
    if abs(x)<2.42 and -4.56<y<-1.62:z=.16*(1+int((y+4.56)/.39))+.011
    if i<103:y=R(-11,-2);z=R(.21,8.6)
    if i<103 and abs(x)<5 and z>3 and y>-5:continue
    leaf((x,y,z),R(.048,.123),pick(leaves),R(0,tau),R(-1,1) if i<103 else R(.016,.155),True)
finish('风中散叶')
collection('08 | 远岫')
def hills(y,h,ma,k):
    rng=random.Random(k)
    def f(x):return h+sin(.084*x+1.7*k)*4+sin(.195*x+2*k)*1.4+cos(x*.41)*.76+sin(x*.96)*.36+R(-.25,.25)
    prev=None
    for j in range(561):
        x=-126+.45*j;z=f(x)
        v=(x,y,z)
        if prev:B.poly([(prev[0],y,-3),(x,y,-3),v,prev],ma)
        prev=v
        for n in range(2):
            u=x+R(-.29,.29);w=R(.185,.64)
            B.poly([(u-w,y-.11,z-.84),(u+w,y-.11,z-.84),(u,y-.11,z+w*R(.36,1.37))],ma)
    finish('叠嶂 %d'%k)
for k,(y,h,lo,hi) in enumerate([(31,12.71,'142c33','3e5149'),(47,18,'2c4248','5e6a67'),(71,23,'435763','87918c'),(102,33,'657881','b6bab0')]):
    hills(y,h,material('烟岚',lo,hi,'wall',.96,0,.29+k*.093),k)


# solid foothill behind the bell, irregular conifer silhouettes
woodline=bpy.data.materials.get('烟岚')
prev=None
for j in range(240):
    x=17+j*.16;y=15+.78*sin(j*.15)
    h=6.27+.7*sin(j*.067)+.51*cos(j*.146)+R(-.17,.19)
    if prev:
        B.poly([(prev[0],prev[1],-1),(x,y,-1),(x,y,h),prev],woodline)
    prev=(x,y,h)
    q=x+R(-.16,.16);w=R(.086,.34);v=R(.31,.79)
    for i in range(6):
        d=w*(1-i/7)
        B.poly([(q-d,y-.23,h-.34+v*i/6),(q+d,y-.23,h-.34+v*i/6),(q,y-.23,h+v*(i+1)/6)],woodline)
finish('近山松麓')


# Lantern silk with a radial warm core, darker seams and textile grain
t=silk.node_tree;bs=t.nodes.get('Principled BSDF')
co=nd(t,'TexCoord',-1060,-550).outputs['Object']
sp=nd(t,'SeparateXYZ',-860,-550);setin(t,sp,0,co)
ab=nd(t,'Math',-665,-550,operation='ABSOLUTE');setin(t,ab,0,sp.outputs[2])
tone=ramp(t,ab.outputs[0],[(0,(2.62,.41,.03)),(.18,(1.74,.137,.009)),(.356,(.41,.014,.001))],-434,-575)
st=noise(t,co,129,3,-670,-824)
setin(t,bs,'Emission Color',mix(t,.61,tone,st,-55,-465,'MULTIPLY'))
setin(t,bs,'Emission Strength',1.07)
# Atmosphere and localized smoke
def fog(name,clr,density,ani):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear()
    v=nd(t,'VolumeScatter',110,0);setin(t,v,'Color',color(clr));setin(t,v,'Density',density);setin(t,v,'Anisotropy',ani)
    out=nd(t,'OutputMaterial',380,0);setin(t,out,'Volume',v.outputs[0])
    return m,t,v
air,_,_=fog('山岚','bbd4f0',.00245,.45)
box((0,19,21),(156,99,45),air)
finish('薄雾').display_type='WIRE'
smoke,t,v=fog('炉烟','eaf1ff',1.5,.22)
co=nd(t,'TexCoord',-1580,0).outputs['Generated']
sp=nd(t,'SeparateXYZ',-1400,340);setin(t,sp,0,co)
def mathn(op,a,b,x,y):
    n=nd(t,'Math',x,y,operation=op);setin(t,n,0,a);setin(t,n,1,b);return n.outputs[0]
def vec(op,a,b,x,y):
    n=nd(t,'VectorMath',x,y,operation=op);setin(t,n,0,a);setin(t,n,1,b);return n.outputs[0]
n=nd(t,'TexNoise',-1370,-210)
setin(t,n,0,co);setin(t,n,'Scale',3.83);setin(t,n,'Detail',4);setin(t,n,'Distortion',1.22)
p=vec('SUBTRACT',n.outputs[1],(.5,.5,.5),-1100,-310)
p=vec('MULTIPLY',p,(.63,.52,0),-902,-310)
p=vec('ADD',co,p,-705,-310)
p=vec('MULTIPLY',p,(1,1,0),-484,-310)
d=nd(t,'VectorMath',-293,-280,operation='DISTANCE');setin(t,d,0,p);setin(t,d,1,(.49,.5,0))
mask=ramp(t,d.outputs[1],[(.006,(1,)*3),(.113,(0,)*3)],-113,-312)
f=ramp(t,sp.outputs[2],[(0,(0,)*3),(.115,(1,)*3),(.55,(.23,)*3),(.95,(0,)*3)],-733,380)
den=mathn('MULTIPLY',mask,f,-415,188)
setin(t,v,'Density',mathn('MULTIPLY',den,1.55,-155,177))
box((bx,by,2.98),(2,1.7,2.92),smoke)
finish('一炷香').display_type='WIRE'
s.cycles.volume_bounces=1


collection('09 | 天光与镜头')
world=bpy.data.worlds.new('秋霁')
s.world=world;world.use_nodes=True
t=world.node_tree
bg=t.nodes.get('Background')
tex=nd(t,'TexCoord',-990,0).outputs['Normal']
sep=nd(t,'SeparateXYZ',-810,0);setin(t,sep,0,tex)
inv=nd(t,'Math',-674,0,operation='MULTIPLY');setin(t,inv,0,sep.outputs[2]);setin(t,inv,1,-1)
sky=ramp(t,inv.outputs[0],[(0,(2.01,2.27,2.93)),(.26,(1.31,1.82,2.77)),(.72,(.21,.41,.71))],-530,0)
setin(t,bg,0,sky);setin(t,bg,1,.41)
def light(name,kind,p,energy,c,size,target=None):
    l=bpy.data.lights.new(name,kind);l.energy=energy
    l.color=color(c)[:3]
    o=obj(name,l);o.location=p
    if kind=='SUN':l.angle=size
    elif kind=='AREA':l.shape='DISK';l.size=size
    else:l.shadow_soft_size=size
    if target is not None:o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    return o
light('斜阳','SUN',(-14,-4.85,8.8),9.5,'ffdfa9',.048,(0,0,0))
light('天井反光','AREA',(0,-6,5.05),495,'ffeddb',9,(0,1,3))
for x in [-7.16,-4.04,-2.46,2.46,4.04,7.16]:light('灯火','POINT',(x,-.55,4.61),24,'ff7b27',.35)
light('檐下柔光','AREA',(-3,-2.08,5.254),26,'b5d6ff',4,(-3,0,6.4))
light('檐下反照','AREA',(-3,-2.4,3.78),78,'ffe6c1',3,(-3,0,5.7))
cams={}
def camera(key,p,t,f,stop):
    data=bpy.data.cameras.new(key);o=obj(key,data)
    o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
    data.lens=f;data.clip_end=440
    data.dof.use_dof=True;data.dof.focus_distance=(V(t)-V(p)).length;data.dof.aperture_fstop=stop
    data.dof.aperture_blades=9
    cams[key]=o
camera('wide',(7.25,-26.7,3.21),(-.15,1.3,5.11),30,8)
camera('middle',(-3.45,-15.55,2.05),(-.15,-.49,2.704),31,6.3)
camera('detail',(-6.96,-5.43,3.66),(-3.75,-.96,4.944),39,2.4)
camera('eaves',(6.19,-7.042,7.47),(9.26,-2.16,7.533),47,1.42)
s.camera=cams['wide']
s.render.resolution_x,s.render.resolution_y=(860,464) if pre else (2400,1296)
s.render.filepath='//render_'
s.render.use_stamp=False
s.render.use_overwrite=False
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
        area.spaces.active.shading.color_type='MATERIAL'
gc.collect()
stats={'objects':len(s.objects),'meshes':len(bpy.data.meshes),'faces_unique':sum(len(m.polygons) for m in bpy.data.meshes),'faces_placed':sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'),'materials':len(bpy.data.materials),'lights':len(bpy.data.lights),'device':device,'build_seconds':round(time.perf_counter()-t0,2)}
print(stats,flush=True)
if not pre and (not args or 'build' in args):bpy.ops.wm.save_as_mainfile(filepath=output('temple_scene.blend'),compress=True)
for k,o in cams.items():
    if args and k not in args and not (pre and len(args)==1):continue
    s.camera=o
    s.render.filepath=output(k+'.png')
    start=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    elapsed=time.perf_counter()-start
    im=bpy.data.images.load(s.render.filepath,check_existing=False)
    assert s.render.resolution_percentage==100 and tuple(im.size)==(s.render.resolution_x,s.render.resolution_y)
    import numpy as np
    W0,H0=im.size
    a=np.empty(W0*H0*4,dtype=np.float32);im.pixels.foreach_get(a);a=a.reshape(H0,W0,4)
    assert np.isfinite(a).all() and np.std(a[:,:,1])>.014
    metrics=dict(stats,render_seconds=round(elapsed,2),samples=s.cycles.samples,size=list(im.size),pct=s.render.resolution_percentage,linear_percentiles=np.percentile(a[:,:,1],[1,50,99]).tolist())
    # Native-pixel inspections. Each 640 x 432 extract is a direct array slice
    # of the decoded final PNG, linear RGB -> sRGB, no resampling.
    if not pre:
        centers={'wide':[(.44,.275),(.39,.824)],'middle':[(.447,.68),(.66,.723)],'detail':[(.282,.47),(.576,.245)],'eaves':[(.52,.445),(.322,.733)]}
        metrics['native_windows']=[]
        for j,(cx,cy) in enumerate(centers[k]):
            x=int(W0*cx)-320;y=H0-int(H0*cy)-216
            patch=a[y:y+432,x:x+640].copy()
            assert patch.shape==(432,640,4)
            check=bpy.data.images.new('Native inspection',640,432,alpha=False,float_buffer=True)
            check.file_format='PNG'
            check.pixels.foreach_set(patch.ravel())
            check.filepath_raw=output('Native_'+k+str(j+1)+'.png')
            check.save()
            metrics['native_windows'].append({'x':x,'y_top':H0-432-y,'green_rms':round(float(patch[:,:,1].std()),6)})
            bpy.data.images.remove(check)
    print(k,metrics,flush=True)
    with open(output(k+'.json'),'x',encoding='utf-8') as fp:json.dump(metrics,fp,indent=2,ensure_ascii=False)
    bpy.data.images.remove(im)
    del a

