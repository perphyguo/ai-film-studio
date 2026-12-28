# Local procedural toolkit excerpted from temple_direct_render.py (03).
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
s.cycles.samples=4 if pre else 24
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.025
s.cycles.adaptive_min_samples=2 if pre else 6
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
s.view_settings.look='AgX - Medium High Contrast'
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
        patina=noise(t,p,sc,3,-1060,480,.54)
        small=noise(t,grain,4.3 if wood else 35,4,-1010,-40,2.35 if wood else .24)
        c=ramp(t,patina,[(.29,lo),(.69,hi)],-760,480)
        tone=ramp(t,small,[(.29,'514136' if wood else '767371'),(.66,'ffffff')],-740,20)
        c=mix(t,.67 if wood else .46,c,tone,-420,420,'MULTIPLY')
        if wood or kind in ('metal','rock','tile','flag','wall'):
            chip=noise(t,p,18,2,-1040,850,.5)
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
silk=material('灯笼绢','a31302','ff5611','wall',.58,0,0.12)
cord=material('丝绦','a91808')
hot=material('香火','ff5b09',emit=5)
shadow=material('幽暗','110c08')
leaves=[material('银杏',c,emit=.09) for c in ['d4800d','f6ad0c','ffcf29','9c590b','ffdf52','be8415']]
needles=[material('松针',c) for c in ['101d18','263722','41502d','546135','1b3023']]
grass=[material('草',c) for c in ['41461a','6e711e','858637','2e390c']]
def collection(name):
    global col
    col=bpy.data.collections.new(name);s.collection.children.link(col)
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
def pillar(x,y,z,h,r):
    lathe((x,y,z),[(0,r*1.6),(.13,r*1.6),(.17,r*1.43),(.21,r*1.16),(.26,r*1.41),(.36,r*1.37),(.41,r*1.06)],stone,32)
    lathe((x,y,z),[(.4,r),(.49,r*1.04,black),(.54,r*1.04,brass),(.57,r),(.95*h,r*.92),(h,r,verm)],red,32)
    for zz in (.68,h-.42,h-.32):ring((x,y,z+zz),r*(1-.075*zz/h),.016,brass)
    box((x,y,z+h),(.65,.63,.24),verm)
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
def light(name,kind,p,energy,c,size,target=None):
    l=bpy.data.lights.new(name,kind);l.energy=energy
    l.color=color(c)[:3]
    o=obj(name,l);o.location=p
    if kind=='SUN':l.angle=size
    elif kind=='AREA':l.shape='DISK';l.size=size
    else:l.shadow_soft_size=size
    if target is not None:o.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    return o

