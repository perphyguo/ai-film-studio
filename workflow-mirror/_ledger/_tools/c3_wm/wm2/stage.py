"""WM2. Local metres, +Y north, +Z up. Geometry buffered per component."""
import bpy,bmesh,sys,time,json,os,math
import numpy as np
from pathlib import Path
from math import pi,sin,cos,radians as rad,sqrt
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
root=here.parents[3]
dst=root/'00_全剧/drafts/C3_场景与道具'
out=dst/'renders_WM2_S01-C03b-P1'
out.mkdir(exist_ok=True)
sys.dont_write_bytecode=True
sys.path.insert(0,str(here.parent))
import mpfb_proxy,wm_lib
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
X,Y,Z=map(V,[(1,0,0),(0,1,0),(0,0,1)])
I=M.Identity(3)
def rot(d,a='Z'): return M.Rotation(rad(d),3,a)
def axes(a,b,c):return M((a,b,c)).transposed()
def unit(v):return V(v).normalized()
def ortho(a,b):return unit(a-b*a.dot(b))
def frame(d,h=X):
 k=unit(d); i=ortho(h if abs(unit(h).dot(k))<.998 else Y,k)
 return axes(i,k.cross(i),k)
def mix(a,b,t):return a*(1-t)+b*t
def group(n):
 global col,tag
 tag=''
 col=bpy.data.collections.new(n);S.collection.children.link(col)
 return col
def object3(n,data):
 ob=bpy.data.objects.new(n,data);col.objects.link(ob);return ob
palette=dict(clay=(.61,.59,.55),stone=(.51,.465,.393),base=(.33,.304,.269),wall=(.73,.68,.59),
 slate=(.165,.17,.174),wood=(.285,.205,.148),oak=(.398,.261,.156),dark=(.142,.092,.066),
 red=(.436,.125,.078),paper=(.72,.57,.36),sand=(.424,.337,.235),white=(.87,.828,.71),
 coral=(.665,.244,.158),silk=(.79,.39,.245),sash=(.405,.093,.064),ivory=(.821,.745,.622),
 jade=(.078,.20,.189),teal=(.044,.101,.108),pine=(.131,.289,.256),pant=(.208,.259,.25),
 ink=(.05,.035,.032),hair=(.073,.051,.042),skin=(.735,.529,.389),gold=(.65,.41,.177),leaf=(.185,.28,.154))
mats={}
for name,v in palette.items():
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*v,1)
 bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=.84
 bs.inputs['Specular IOR Level'].default_value=.17;mats[name]=m
buffers={}
def add(n,m,vs,fs,smooth=True,b=0):
 a,f=buffers.setdefault((tag+n,m,smooth,b),([],[]));idx=len(a)
 a.extend(vs);f.extend([tuple(idx+j for j in face) for face in fs])
def flush():
 result={}
 for (n,m,smooth,b),(vs,fs) in buffers.items():
  me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs)
  bm=bmesh.new();bm.from_mesh(me)
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  bm.to_mesh(me);bm.free()
  me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),smooth,dtype=bool))
  ob=object3(n,me);me.materials.append(mats[m]);result[n]=ob
  if b:
   mod=ob.modifiers.new('圆棱','BEVEL');mod.width=b;mod.segments=3;mod.harden_normals=True
   ob.modifiers.new('平面法线','WEIGHTED_NORMAL')
 buffers.clear()
 return result
def box(n,m,p,size,b=.004,R=I):
 a,c,d=[R.col[j]*size[j]*.5 for j in range(3)]
 add(n,m,[V(p)+a*i+c*j+d*k for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
 [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],False,b)
def rail(n,m,a,b,w,h,be=.004):
 a,b=V(a),V(b);box(n,m,(a+b)/2,(w,h,(b-a).length),be,frame(b-a))
def loft(n,m,rings,smooth=True):
 k=len(rings[0]);l=len(rings)
 fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(l-1) for j in range(k)]
 fs.extend([tuple(reversed(range(k))),tuple(range(k*(l-1),k*l))])
 add(n,m,[v for ring in rings for v in ring],fs,smooth)
def angles(N):return [2*pi*i/N for i in range(N)]
def oval(p,a,b,R=I,N=32):
 return [V(p)+R@V((a*cos(t),b*sin(t),0)) for t in angles(N)]
def ell(n,m,p,r,R=I,N=20):
 loft(n,m,[oval(V(p)+R.col[2]*(r[2]*sin(t)),r[0]*cos(t),r[1]*cos(t),R,N) for t in np.linspace(-1.56,1.56,N//2+1)])
def lathe(n,m,p,profile,N=48,R=I):
 loft(n,m,[oval(V(p)+R.col[2]*h,r,r,R,N) for h,r in profile])
def tube(n,m,path,r,N=12,h=X):
 pts=list(map(V,path));rings=[]
 for i,p in enumerate(pts):
  R=frame(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)],h);h=R.col[0].copy()
  a=r if isinstance(r,(int,float)) else r[i]
  rings.append(oval(p,a,a,R,N))
 loft(n,m,rings)
def spline(pts,L=5):
 u=list(map(V,pts));u=[u[0]]+u+[u[-1]]
 return [p+(.5*t)*((q-a)+t*((2*a-5*p+4*q-b)+t*(3*(p-q)+b-a))) for a,p,q,b in zip(u,u[1:],u[2:],u[3:]) for t in (j/L for j in range(L))]+[u[-1]]
def build_hall(tile=.455,gap=.006,bay=2.55):
 global hall
 hall=group('01 • 外廊 | 建筑共用')
 for i in range(-3,4):
  for j in range(-7,13):
   box('大方石','stone',(.18+tile*i,tile*j,-.046),(tile-gap,tile-gap,.092),.0035)
 box('灰缝','base',(.17,1.2,-.12),(3.19,9.1,.21))
 for j in range(-7,13):
  box('沿阶','stone',(-1.53,tile*j,-.11),(.246,tile-.004,.22),.009)
 for i in range(10):
  for j in range(-6,16):
   box('院石','base',(-1.9-i*.5,j*.5,-.25),(.494,.494,.10),.004)
 for i in range(4):
  y=-1.04+i*bay
  p=(-1.156,y,0)
  lathe('覆盆柱础','base',p,[(0,.226),(.04,.226),(.05,.203),(.073,.218),(.102,.224),(.139,.205),(.155,.172),(.17,.165),(.18,.185),(.202,.184),(.21,.176)])
  lathe('收分朱柱','red',p,[(.204,.159),(.214,.163),(.223,.165),(1.9,.156),(2.93,.148),(2.95,.143)],64)
  for z,w,h in [(2.79,.375,.10),(2.90,.5,.135),(3.02,.76,.13)]:
   box('柱头承托','wood',(-1.156,y,z),(w,.44,h),.012)
  box('横梁','wood',(.04,y,3.14),(3.73,.22,.225),.012)
  box('梁下线脚','dark',(.04,y,3.011),(3.76,.235,.045),.005)
  for k in (-1,1):
   rail('撑拱','wood',(-1.156,y,2.62),(-1.156,y+k*.51,2.982),.119,.12,.008)
 box('额枋','wood',(-1.156,1.86,2.965),(.25,8.64,.25),.01)
 box('枋下缘','dark',(-1.156,1.86,2.836),(.26,8.66,.036))
 for i in range(6):
  x=-1.89+i*.717;z=3.25+i*.129
  tube('檩木','wood',[(x,-2.52,z),(x,6.39,z)],.093,28)
 for j in range(42):
  y=-2.36+j*.212
  rail('挑檐椽','oak',(-2.18,y,3.32),(1.84,y,4.047),.092,.116,.008)
 box('望板','wood',(-.135,1.91,3.77),(4.22,8.74,.08),.006,rot(-10.23,'Y'))
 box('檐口','dark',(-2.2,1.91,3.42),(.095,8.83,.19),.008)
 # Eastern wall, true openings
 for z,d,mat in [(.085,.17,'base'),(.432,.53,'sand'),(.71,.042,'wood'),(2.912,1.06,'wall')]:
  box('东墙'+mat,mat,(1.63,2.58 if z>2 else 1.38,z),(.224,7.43 if z>2 else 9.83,d),.006)
 for j in range(1,4):
  y=-2.4+j*2.45
  for l in (-1,1):
   box('格窗立框','wood',(1.61,y+l*1.15,1.552),(.24,.151,1.68),.006)
   box('格窗横框','wood',(1.61,y,1.56+l*.789),(.262,2.16,.112),.008)
  for k in range(-4,5):
   box('窗棂纵','wood',(1.644,y+k*.219,1.56),(.058,.024 if k else .054,1.49),.002)
  for k in [-.615,-.488,-.245,0,.245,.488,.615]:
   box('窗棂横','wood',(1.627,y,1.56+k),(.047,2.16,.023),.002)
  for k in range(-5,5):
   for z in (.999,2.111):
    box('回纹短棂','wood',(1.623,y+.219*(k+.5),z),(.035,.014,.125),.002)
 # north hall entrance
 cy=5.47;cx=.0
 for l in (-1,1):
  for z,h,m in [(.09,.18,'base'),(.445,.53,'sand'),(.735,.05,'wood'),(1.69,1.86,'wall')]:
   box('山墙'+m,m,(cx+l*1.80,cy,z),(1.82,.346,h),.004)
  box('门框','dark',(cx+l*.874,cy-.12,1.31),(.163,.287,2.62),.009)
  box('抱框线','wood',(cx+l*.963,cy-.272,1.31),(.036,.04,2.62))
  pivot=V((cx+l*.79,cy-.22,0));R=rot(l*78)
  def door(n,m,x,y,z,w,d,h):
   box(n,m,pivot+R@V((-l*x,y,z)),(w,d,h),.005,R)
  door('门芯','oak',.39,0,1.295,.74,.066,2.28)
  for x in (.051,.734):door('门梃','wood',x,0,1.3,.098,.114,2.33)
  for z in (.215,.771,2.375):door('门带','wood',.392,0,z,.594,.11,.143)
  for x in (.128,.66):door('门边线','wood',x,-.039,1.569,.024,.025,1.45)
  for z in (.44,2.07):door('门铰','slate',.107,-.064,z,.222,.018,.066)
  tube('门轴','dark',[pivot+.05*Z,pivot+2.53*Z],.039,18)
 box('过梁','wall',(cx,cy,3.215),(5.42,.346,1.31))
 box('门楣','dark',(cx,cy-.125,2.55),(2.03,.298,.188),.01)
 box('石门槛','base',(cx,cy-.18,.072),(1.68,.49,.144),.017)
 box('厅地','base',(cx,7.4,.018),(5,4,.1))
 box('厅空墙','dark',(cx,9.35,1.75),(5,.32,3.55))
 for k in (-1,1):box('厅侧','wood',(cx+2.4*k,7.45,1.7),(.22,4.2,3.48))
 box('厅顶','dark',(cx,7.35,3.53),(5,4.27,.19))
 # courtyard coping and grey pantile rows
 for x,y,a,L in [(-4.78,6.76,0,6.6),(-5.35,1.85,90,10.6)]:
  R=rot(a);o=V((x,y,0))
  for z,h,w,m in [(1.01,2.35,.31,'wall'),(.035,.465,.38,'base'),(2.18,.08,.42,'wood'),(2.27,.1,.63,'base'),(2.61,.107,.115,'slate')]:
   box('院墙'+m,m,o+z*Z,(L,w,h),.006,R)
  for k in [-1,1]:
   box('瓦面','slate',o+Z*2.418+k*.235*(R@Y),(L,.558,.062),.005,R@rot(-k*32,'X'))
   for j in range(int(L/.165)):
    q=o+R@X*(j*.165-L/2)
    tube('筒瓦','slate',[q+2.61*Z,q+R@V((0,k*.501,2.29))],.057,12)
 for y in [3.91]:
  p=V((-.842,y,2.30))
  tube('悬绳','dark',[p+.22*Z,p+.81*Z],.008)
  lathe('素纱灯 无火','paper',p,[(-.237,.065),(-.212,.101),(-.169,.129),(-.12,.138),(.12,.138),(.17,.129),(.214,.098),(.237,.065)])
  for k in (-1,1):lathe('灯足','wood',p+Z*k*.232,[(-.016,.079),(.016,.079)])
  for z in np.arange(-.19,.2,.025):
   r=.14-max(0,abs(z)-.12)**2*4.7
   lathe('篾骨','sand',p+Z*z,[(-.002,r),(.002,r)],32)
 flush()








