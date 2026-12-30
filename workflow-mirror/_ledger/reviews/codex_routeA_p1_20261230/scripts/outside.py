import bmesh,numpy as np
from mathutils import Vector
with bpy.data.libraries.load(str(baseline/'assets/pujuesi_master_P3.blend'),link=False) as (source,target):
 target.collections=[n for n in source.collections if n.startswith('EXT_')]
for c in sorted(target.collections,key=lambda c:c.name):s.collection.children.link(c)
def use(i):
 global col,uid
 uid='EXT-%02d'%i;col=bpy.data.collections[units[uid]['collection']]
def rm(obs):
 bpy.data.batch_remove(ids=list(obs))
def bounds(o):
 return np.array([tuple(o.matrix_world@V(v)) for v in o.bound_box])
def mid(o):return bounds(o).mean(axis=0)
bpy.context.view_layer.update()
use(0);s.camera=next(o for o in col.objects if o.name.endswith('_俯视'))
arch=read('architecture').split('def rafter(')[1].split('def front(')[0]
arch=arch[:arch.index('                for j in range(3):')]+arch[arch.index('        if main:\n            # closed'):]
arch=arch.replace('min(.63,h*.32)','min(.145,h*.09)').replace('return (a*(W+r),0,h+b)','return (a*(W+r*.64),0,h+.27+(b-.27)*.38)').replace('h+.5),.067','h+.388),.067')
exec('def rafter('+arch,globals())
# Preserve planted courtyard and imported temple. Remove all replicated lanterns and stone lamps.
rm(o for o in s.objects if o.type=='MESH' and o.data.name.startswith(('绛纱灯','八角石灯')))
use(2)
for o in col.objects:
 if o.type=='MESH' and abs(mid(o)[0])<1 and mid(o)[1]>90:o.location.y-=4.6
use(11)
drop=[]
for o in col.objects:
 if o.type!='MESH':continue
 x,y,z=mid(o)
 if (-43<x<-31 and 83.2<y<94.15 and not o.name.startswith(('槐','桂','草石','疏竹'))) or o.name.startswith('后堂便门'):drop.append(o)
 elif o.name.startswith(('回廊','卷檐灰筒瓦 · gallery')) and -52<x<-50 and 56<y<59:
  o.location.x+=2.63
  if o.name.startswith('回廊'):
   o.location.x+=50.86*(.39-1);o.scale.x=.39
  else:o.scale.x=.39
rm(drop)
# Rebuild roofs using the source profiles, without procession animals.
roofs=[]
for c in s.collection.children:
 for o in c.objects:
  if o.name.startswith('卷檐灰筒瓦 · roof'):
   x,y,z=o.location
   d={1:7,4:13,5:9 if x<10 else 8,7:10,8:8,9:6,10:8,15:6}.get(int(c.name[4:6]))
   if c.name.startswith('EXT_11'):d=10 if y<68 else 5 if y<71 else 5.35 if y<83 else 7
   w=round(o.dimensions.x-1.1-2.72)
   roofs.append((o,c,x,y,z,w,d))
print('Profiles',[(q[2],q[3],q[-2],q[-1]) for q in roofs],flush=True)
for o,c,x,y,z,w,d in roofs:
 col=c;rafter(x,y,z,w+2.72,d+3.1,d*.28)
rm(q[0] for q in roofs)
for i in [6,14]:
 use(i)
 for o in col.objects:
  if o.name.startswith('翼角'):
   x,y,_=mid(o);bb=bounds(o);r=(bb[:,0].max()-bb[:,0].min())/2-.25
   for v in o.data.vertices:
    a,b=sorted([abs(v.co.x-x),abs(v.co.y-y)])
    v.co.z-=.36*min(1,(a/r)**4)
# Common courtyard wood coating
for m in bpy.data.materials:
 if not m.name.startswith(('朱漆','朱砂','槅扇','风化楠木','椽木','花青','石绿','榉木')) or not m.node_tree:continue
 nt=m.node_tree
 for n in nt.nodes:
  if n.type=='BUMP':n.inputs['Strength'].default_value=.105
  if n.type=='MIX_RGB' and n.blend_type=='MIX' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type=='VALTORGB':
   msk=n.inputs[0].links[0].from_node.color_ramp.elements
   for e in msk:e.color=tuple(q*.055 for q in e.color[:3])+(1,)
# rear door, x centered
use(11)
for a in [-1,1]:box((-56+3.975*a,72.7,2.8),(6.05,.25,4.4),plaster)
box((-56,72.7,4.245),(1.9,.25,1.51),plaster);flush('正厅后墙 · 中门')
plain(-56,72.7,.6,1.9,2.89,'后堂轻扉',pi)
# Study, one structural bay
rouge=material('纸 · 淡朱','bb6351','f2a48c','wall',emit=.19)
x=-37;y=90.1
for h,t,w,d,m in [(0,.33,6.62,6.08,base),(.33,.12,6.78,6.24,stone)]:box((x,y-.16,h+t/2),(w,d,t),m)
flush('书院台明',.007);stair(x,86.82,.45,2.04)
for a in [-1,1]:
 for b in [-1,1]:pillar(x+a*2.9,y+b*2.6,.45,3.42,.16)
 box((x+a*2.9,y,2.16),(.2,5.2,3.42),plaster)
 box((x,y+a*2.6,3.95),(6.1,.26,.32),beam)
 box((x,y+a*2.6,3.79),(6.05,.26,.085),honey)
box((x,y,4.19),(6.6,5.94,.21),beam)
flush('书院 · 一间两柱')
for side,holes in [(-1,[(-2.3814,-.94,.92),(-.68,.68,0),(.94,2.3814,.92)]),(1,[(-1.728,1.728,.95)])]:
 v=y+side*2.6;start=-2.9
 for l,r,low in holes:
  box((x+(start+l)/2,v,2.16),(l-start,.22,3.42),plaster)
  u=x+(l+r)/2;top=2.93 if low else 2.7
  box((u,v,.45+(top+3.42)/2),(r-l,.22,3.42-top),plaster)
  if low:
   box((u,v,.45+low/2),(r-l,.22,low),plaster)
   lattice(u,v,.45+low,r-l,top-low,rouge)
  start=r
 box((x+(start+2.9)/2,v,2.16),(2.9-start,.22,3.42),plaster)
 flush('书院 · 红纸'+('北窗' if side==1 else '南窗'))
plain(x,87.5,.46,1.36,2.67,'书斋素扉')
rafter(x,y,4.36,7.43,6.82,1.47)
# Passage and two actual openings
use(12);rm(o for o in col.objects if o.type=='MESH')
def sidegate(x,y,a,label,opening):
 for k in [-1,1]:
  u=V((x,y,1.067))+spin(a)@V((k*.619,0,0));box(u,(.158,.235,2.13),beam,spin(a))
 box((x,y,2.114),(1.56,.31,.112),beam,spin(a))
 box((x,y,2.218),(1.68,.78,.107),stone,spin(a))
 flush(label+' · 门框')
 plain(x,y,.038,1.08,2.006,label,a,opening)
 if not opening:
  box(V((x,y,1.01))+spin(a)@V((0,.096,0)),(1.296,.083,.082),honey,spin(a))
  ob=finish(label+' · 门闩');ob['开门前隐藏']=True
wallseg(-68,96,-30.19,96,2.10);wallseg(-28.81,96,-26,96,2.10)
sidegate(-29.5,96,0,'花园角门',1.55)
for X,Y,w,h in [(-37,95.57,.98,.37),(-36.21,95.61,.55,.205)]:
 box((X,Y,(h+.01)/2),(w,.35,h-.01),stone)
 flush('贴墙扁石',.033)
use(13)
rm(o for o in col.objects if o.name.startswith(('粉墙','卷檐灰筒瓦 · wall')) and abs(mid(o)[0]+26)<.1 and mid(o)[1]>99)
wallseg(-26,96,-26,98.11);wallseg(-26,99.49,-26,115)
sidegate(-26,98.8,pi/2,'寺夹道便门',0);pave(-25.25,98.8,4,1.27,.026)
# Retain exact bronze casting. The source assigns materials 4…7 only to the sticks.
use(3);main=col
day=child(main,'STATE_EP01');night=child(main,'STATE_EP04',True)
for o in list(s.objects):
 if o.type=='LIGHT' and (o.name.startswith(('斜日','月台反射'))):move(o,day)
f=next(o for o in main.objects if o.name.startswith('供炉'))
mesh=bmesh.new();mesh.from_mesh(f.data)
bmesh.ops.delete(mesh,geom=[p for p in mesh.faces if p.material_index>=4],context='FACES')
mesh.to_mesh(f.data);mesh.free();f.name='铜炉 · 灰床'
col=night;sticks((.2635,23.554,1.909),2.52)
light('银蓝月','SUN',(7,-3,9),2.8,'9bc7ff',.086,(0,0,0))
col=main
# Attenuate the diagonal rise, including the eave disks. Lower ridge animal relief separately.
for o in main.objects:
 if o.type!='MESH':continue
 def lower(x,y):return 1.29*min(1,max(0,(abs(x)-10.9)/5.45))**2*min(1,max(0,(abs(y-40)-4.62)/5.53))**1.55
 if o.name.startswith('莲花纹瓦当'):o.location.z-=lower(*o.location[:2])
 if o.name.startswith(('合瓦','正脊')):
  M=o.matrix_world;inv=M.inverted()
  ridge=o.name.startswith('正脊')
  for v in o.data.vertices:
   q=M@v.co;dx=abs(q.x);dy=abs(q.y-40)
   if ridge and dx>10 and dy>4:
    top=12.05+max(0,8.9-dy)*.41
    if q.z>top:q.z-=.67*(q.z-top)
   q.z-=lower(q.x,q.y);v.co=inv@q
# Paired unpainted, octagonal paper lamps
veil=material('麻纸 · 琥珀','e5b973','fff1c6','wall',emit=.5)
for i,xx,yy,zz,k in [(3,4.92,33.11,7.68,1.22),(4,4.19,65.07,6.31,.96)]:
 use(i)
 for sign in [-1,1]:
  p=V((sign*xx,yy,zz))
  rod(p,p-Z*.57*k,.013,black)
  lathe(p-Z*1.44*k,[(.08*k,.227*k),(.19*k,.32*k),(.71*k,.32*k),(.82*k,.227*k)],veil,8)
  for j in range(8):
   t=j*pi/4;d=V((cos(t),sin(t),0))
   path([p+k*(Z*z+d*r) for z,r in [(-1.36,.23),(-1.25,.32),(-.73,.32),(-.62,.23)]],.014,beam)
  for z in [-1.397,-.64]:lathe(p+Z*z*k,[(0,.263*k),(.075*k,.263*k)],beam,8)
  flush('八棱素纸灯 · 唐意')
s.view_settings.exposure=-.235
save_asset('master_P3')
s.camera=next(o for o in main.objects if o.type=='CAMERA')
day.hide_render=day.hide_viewport=True;night.hide_render=night.hide_viewport=False
save_asset('master')
