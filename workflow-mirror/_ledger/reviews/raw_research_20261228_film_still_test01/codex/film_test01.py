import bpy as b,bmesh,sys,time,random,numpy as np
from math import *
from mathutils import Vector as V
from pathlib import Path
D=Path(__file__).resolve().parent
R=D/'renders';R.mkdir(exist_ok=True)
P='preview' in sys.argv
b.ops.wm.open_mainfile(filepath=str(D.parents[1]/'raw_research_20261228_temple_assets_gpt63/out/assets/pujuesi_window.blend'))
s=b.context.scene
s.render.engine='CYCLES'
s.view_settings.exposure=1.7
s.cycles.samples=16 if P else 128
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.max_bounces=5;s.cycles.adaptive_threshold=.025
g=b.context.preferences.addons['cycles'].preferences
g.compute_device_type='CUDA';g.get_devices()
for d in g.devices:d.use=d.type=='CUDA'
s.render.resolution_x=960 if P else 2560
s.render.resolution_y=s.render.resolution_x*9//16
s.render.image_settings.file_format='PNG'
b.context.preferences.filepaths.save_version=0
M=b.data.materials
U=random.uniform;random.seed(9)
def aim(o,p):o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
c=s.camera=next(o for o in s.objects if o.name.endswith('七弦夜窗'))
c.location=(-.46,.87,1.24);aim(c,(.47,2.53,1.077))
c.data.lens=35
f=c.data.dof;f.use_dof=True;f.aperture_fstop=3.5;f.focus_distance=2.035
for o in list(s.objects):
 if o.type=='LIGHT':b.data.objects.remove(o,do_unlink=True);continue
 if o.name.startswith('琴桌'):
  h=bmesh.new();h.from_mesh(o.data)
  bmesh.ops.delete(h,geom=[p for p in h.faces if -.09<(o.matrix_world@p.calc_center_median()).x<1.36 or o.data.materials[p.material_index].name in ['焰芯','丝绦','香火']],context='FACES')
  for v in h.verts:
   d=V((.153,.255,0)) if (o.matrix_world@v.co).x<0 else V((.045,.065,0))
   v.co+=o.matrix_world.inverted().to_3x3()@d
  h.to_mesh(o.data)
 if o.name.startswith('客位'):o.hide_render=True
 if o.name.startswith('束腰'):
  a=o.modifiers.new('圆边','BEVEL');a.width=.003;a.segments=3
def mat(n,col,e=0):
 global t,p
 m=M.get(n) or M.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear()
 p=node('BsdfPrincipled');p.inputs[0].default_value=(*col,1)
 p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=e
 link(p,node('OutputMaterial'))
 return m
def node(n):return t.nodes.new('ShaderNode'+n)
def link(a,z,i=0,j=0):t.links.new(a.outputs[j],z.inputs[i])
def grain(scale,depth,lo,hi):
 v=node('VectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=scale;link(node('NewGeometry'),v)
 n=node('TexNoise');link(v,n);n.inputs['Scale'].default_value=1
 a=node('MapRange');link(n,a);a.inputs[3].default_value=lo;a.inputs[4].default_value=hi;link(a,p,'Roughness')
 q=node('Bump');link(n,q,'Height');q.inputs['Distance'].default_value=depth;link(q,p,'Normal')
 return n
t=M['黑胡桃'].node_tree;p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
grain((9,410,88),.00013,.24,.61)
def mottled(name,c1,c2,scale,depth):
 m=mat(name,c1);grain((310,290,480),depth,.31,.72)
 n=node('TexNoise');link(node('NewGeometry'),n);n.inputs['Scale'].default_value=scale
 r=node('ValToRGB');link(n,r)
 for a,x,col in zip(r.color_ramp.elements,[.29,.67],[c1,c2]):a.position=x;a.color=(*col,1)
 link(r,p,0);return m
red=mottled('褪辰砂',(.062,.025,.014),(.245,.136,.087),18,.00025)
mottled('粉墙',(.22,.166,.115),(.66,.57,.43),4,.00048)
for o in list(s.objects):
 if o.name.startswith('北'):
  h=bmesh.new();h.from_mesh(o.data)
  bmesh.ops.delete(h,geom=[f for f in h.faces if o.data.materials[f.material_index].name=='窗月' and (o.matrix_world@f.calc_center_median()).y>3.305],context='FACES_ONLY')
  h.to_mesh(o.data)
  for slot in o.material_slots:
   if slot.material.name.startswith('朱砂'):slot.material=red
L=mat('蛇腹',(.046,.012,.006));grain((126,7,13),.00016,.22,.41)
p.inputs['Coat Weight'].default_value=.44;p.inputs['Coat Roughness'].default_value=.19
W=mat('窗月',(.46,.51,.56));n=grain((750,12,190),.00021,.5,.85)
a=node('BsdfTranslucent');link(n,a,'Color')
q=node('TexNoise');link(node('NewGeometry'),q);q.inputs['Scale'].default_value=2
z=node('MixShader');link(q,z);link(p,z,1);link(a,z,2);link(z,next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL'))
def mesh(m,v,F):
 h=b.data.meshes.new(m.name);h.from_pydata(v,[],F);h.materials.append(m)
 o=b.data.objects.new(m.name,h);s.collection.objects.link(o)
 for x in h.polygons:x.use_smooth=True
 return o
def tube(m,r,*v):
 h=b.data.curves.new(m.name,'CURVE');h.dimensions='3D';h.bevel_depth=r;h.materials.append(m)
 a=h.splines.new('POLY');a.points.add(len(v)-1)
 for x,y in zip(a.points,v):x.co=(*y[:3],1);x.radius=y[3] if len(y)>3 else 1
 o=b.data.objects.new(m.name,h);s.collection.objects.link(o);return o
E=mat('紫檀',(.116,.037,.012))
I=mat('贝母',(.86,.71,.44),.54);p.inputs['Roughness'].default_value=.23
T=mat('熟丝',(.81,.65,.4),.043);p.inputs['Roughness'].default_value=.285
G=mat('旧金',(.53,.29,.098));p.inputs['Metallic'].default_value=.66
Y=2.505
def w(x):
 return .089+.037*x-.029*exp(-((x-.143)/.048)**4)-.033*exp(-((x-1.069)/.052)**4)-.015*exp(-((x-1.31)/.025)**2)
def drop(x):return .011/(1+exp((x-.029)*540))+.009/(1+exp((1.258-x)*530))
v=[];F=[]
for i,x in enumerate(np.linspace(0,1.31,525)):
 for j in range(96):
  a=tau*j/96;u=cos(a);k=len(v);l=i*96+(j+1)%96
  v.append((x,Y+w(x)*u,.733+.044*max(0,sin(a))**.155-drop(x) if j<=48 else .733-.015*abs(sin(a))**.37))
  if i:F.append((k-96,l-96,l,k))
o=mesh(L,v,F+[tuple(reversed(range(96))),tuple(range(k-95,k+1))])
o.data.materials.append(E)
for h in o.data.polygons:
 if h.index%96 in (45,46):h.material_index=1
def block(m,x,y,z,a,d,h,r):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
 o=b.context.object;o.data.transform(__import__('mathutils').Matrix.Diagonal((a,d,h,1)))
 o.data.materials.append(m);q=o.modifiers.new('磨圆','BEVEL');q.width=r;q.segments=3
for x in [.285,1.164]:block(E,x,Y,.711,.041,.15,.02,.004)
for x,z,d,h in [(.025,.775,.159,.022),(1.229,.781,.193,.032),(1.265,.773,.183,.018)]:
 block(E,x,Y,z,.019 if x<1.25 else .044,d,h,.003)
 tube(G,.0011,(x-.009,Y-d/2,z+h/2-.002),(x-.009,Y+d/2,z+h/2-.002))
for j in range(-3,4):
 y=Y+j*.0193
 tube(T,.00086+j*.000053,(.001,y,.728),(.02,y,.787),(.034,y,.787),(1.221,y,.798),(1.237,y,.798),(1.268,y,.784),(1.268,y,.778))
 tube(L,.003,(1.268,y,.78),(1.268,y,.783))
 tube(E,.006,(1.268,y,.728),(1.268,y,.71,1.24),(1.268,y,.703,.93))
 tube(G,.0068,(1.268,y,.706),(1.268,y,.708))
for j,r in enumerate([1/8,1/6,.2,.25,1/3,.4,.5,.6,2/3,.75,.8,5/6,7/8]):
 x=.025+1.204*r;dy=min(.071,w(x)*.76);u=dy/w(x)
 b.ops.mesh.primitive_uv_sphere_add(location=(x,Y+dy,.777+.044*((1-u*u)**.0775-1)+.00045))
 o=b.context.object;o.scale=(.0067-abs(j-6)*.00047,)*2+(.00093,);o.rotation_euler.x=-atan(.00682*u/w(x)*(1-u*u)**(-.9225));o.data.materials.append(I)
X=-.122;B=2.774
wax=mat('烛泪',(.83,.49,.204));grain((115,115,38),.00019,.31,.53)
p.inputs['Subsurface Weight'].default_value=.22;p.inputs['Subsurface Scale'].default_value=.012
for i in range(18):
 a=tau*i/18;x=X+.038*cos(a);y=B+.038*sin(a);z=U(1.057,1.18)
 tube(wax,U(.0027,.0058),(x,y,1.20,1.45),(x,y,z+.009,.57),(x,y,z,1),(x,y,z-.004,.11))
for r,e in [(.014,2),(.0085,24)]:
 m=mat(str(e),(1,.32,.036),e)
 if e==2:p.inputs['Alpha'].default_value=.36
 o=tube(m,r,(X,B,1.21,.05),(X,B,1.22,.82),(X,B,1.229),(X+.002,B,1.24,.83),(X+.004,B,1.254,.49),(X-.004,B,1.281,.01));o.visible_shadow=False
A=mat('灰',(.61,.53,.43),.028);H=mat('余烬',(.55,.092,.018),1.4)
J=mat('沉香',(.23,.083,.025))
S=mat('烟',(.41,.47,.55),.24);p.inputs['Alpha'].default_value=.047
for i in [-1,0,1]:
 x=1.572+i*.047;h=U(1.07,1.135)
 tube(J,U(.0021,.0025),(x-i*.024,2.555,.856),(x,2.555,h))
 tube(A,.0025,(x,2.555,h),(x,2.555,h+.009))
 tube(H,.0028,(x,2.555,h),(x,2.555,h+.003))
 for j in range(4):
  tube(S,.00085,*[(x+.003*j*t+(.01+.018*t)*sin(10*t+i+t*j),2.555,h+.009+.32*t,1-t) for t in np.linspace(0,1,50)])
for x,z,d in [(.15,1.6,1),(2.31,1.76,-1)]:
 tube(E,.012,(x-.39*d,3.402,z+.26),(x,3.41,z,.6),(x+.37*d,3.414,z-.21,.1))
 for u in [0,.19,.32]:
  a=x+u*d;h=z-u*.58
  tube(E,.004,(a,3.41,h),(a+.108*d,3.409,h+.041,.2))
  for angle in [-1.37,-.87,-.33,.25,.91]:
   t0=angle+U(-.19,.19);l=U(.14,.26)
   tube(E,U(.011,.024),*[(a+d*(.095+l*j*cos(t0)),3.405,h+.042+l*j*sin(t0)-.062*j*j,.018+sin(pi*j)**1.4) for j in np.linspace(0,1,15)])
tube(A,.002,(-3,3.29,1.29),(3,3.29,1.29))
def lamp(n,k,v):
 d=b.data.lights.new(n,k);o=b.data.objects.new(n,d);s.collection.objects.link(o);o.location=v;aim(o,(.65,Y,.78));return d
m=lamp('月','AREA',(.9,4.75,1.91));m.size=.36;east=lamp("东窗漫射","AREA",(4.53,.55,2.75));east.size=3
l=lamp('烛','POINT',(X,B,1.25));l.shadow_soft_size=.032
def strip(n,pos,width,height,target):
 d=lamp(n,'AREA',pos);d.shape='RECTANGLE';d.size=width;d.size_y=height;aim(s.objects[n],target)
 return d
glint=strip('窗台烛色反射',(.51,3.08,.948),1.32,.09,(.34,Y,.78))
sky=strip('北窗散射',(1.56,3.06,1.13),1.7,.19,(.92,Y,.78))
t=s.world.node_tree;t.nodes.clear();a=node('Background');a.inputs[0].default_value=(.09,.19,.42,1);link(a,node('OutputWorld'))
def grade():
 im=b.data.images.load(str(R/'FINAL_linear.exr'))
 y,x=1440,2560
 v=np.array(im.pixels[:],np.float32).reshape(y,x,4);u=v[:,:,:3]
 def blur(w,k):return sum(np.roll(w,i*k,j) for i in [-1,1] for j in [0,1])/4
 g=np.maximum(u-.7,0)
 for i in [1,2,3,5,8,13,21]:g=(g+blur(g,i))/2
 a,h=np.ogrid[-1:1:y*1j,-1:1:x*1j]
 u[:]=(u+.12*(u-blur(u,1))+g*[.057,.036,.028])*2**(-.14*(a*a+h*h))[:,:,None]*(1+np.random.default_rng(3).normal(0,.012,(y,x,1)))
 im.pixels.foreach_set(v.ravel());im.save_render(str(R/'FINAL_graded.png'))
for k in ('ABC' if P else sys.argv[-1]):
 l.energy,m.energy,a.inputs[1].default_value={'A':(5.4,1.1,.025),'B':(1.35,10,.076),'C':(3.45,4.3,.048)}[k]
 l.color=(1,.268,.032);m.color=(.22,.46,1)
 east.energy=42+m.energy*3;east.color=m.color
 glint.color=(1,.40,.107);glint.energy=l.energy*.021
 sky.color=m.color;sky.energy=.28+m.energy*.059
 s.render.filepath=str(R/('prev_'+k+'.png' if P else 'FINAL_clean.png'))
 if P and k=='C':b.ops.wm.save_as_mainfile(filepath=str(D/'film_test01.blend'))
 start=time.time();b.ops.render.render(write_still=True)
 dt=time.time()-start;print('TIME',k,dt,flush=True)
 if dt>60 and P:s.cycles.samples=8
 if not P:
  a=s.render.image_settings;a.file_format='OPEN_EXR';a.color_depth='16'
  b.data.images['Render Result'].save_render(str(R/'FINAL_linear.exr'));a.file_format='PNG';grade()


if P:
 im=b.data.images.new('ABC',960,1620,float_buffer=True)
 im.pixels.foreach_set(np.concatenate([b.data.images.load(str(R/('prev_'+k+'.png'))).pixels[:] for k in 'CBA']).astype('f'))
 im.filepath_raw=str(R/'ABC.png');im.file_format='PNG';im.save()


