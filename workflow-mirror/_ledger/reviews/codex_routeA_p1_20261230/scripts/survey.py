"""Read saved scenes. Floor, support, view-line sampling. Blender -P survey.py -- all."""
import bpy,json,sys,math
from mathutils import Vector as V
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'out'
plan=json.loads((out/'tmp/plan.json').read_text(encoding='utf8'))['segments']
test={};aud={};meshlog={}
def rr(vec):return [round(x,5) for x in vec]
def extents(o):
 p=list(zip(*[o.matrix_basis@V(v) for v in o.bound_box]))
 return [rr(map(min,p)),rr(map(max,p))]
def trace(p,q):
 p,q=V(p),V(q);d=q-p
 if d.length<.001:return None
 hit,pt,_,_,obj,_=s.ray_cast(dg,p,d.normalized(),distance=d.length-.002)
 if hit:return [obj.name,rr(pt)]
def check(r):
 checks=[];alerts=set()
 for t in [0,.25,.5,.75,1]:
  cam=V(r['cam']).lerp(V(r['cam_end']),t);target=V(r['tgt']).lerp(V(r['tgt_end']),t)
  rec=dict(t=t,actors=[])
  for j,a in enumerate(r['actors']):
   p=V((*a['p0'],a['z'])).lerp(V((*a['p1'],a['z'])),t)
   ref=1.02 if a['char']=='老夫人' else .91 if 'Crouch' in a['action'] else dict(张生=1.65,法聪=1.59,崔莺莺=1.51,红娘=1.44)[a['char']]
   eye=p+V((0,0,ref));hit=trace(cam,eye)
   support=trace(p+V((0,0,.17)),p-V((0,0,.22)))
   fwd=(target-cam).normalized();right=fwd.cross(V((0,0,1))).normalized();up=right.cross(fwd)
   def project(pt):
    dv=pt-cam;f=r['lens']/max(.00001,dv.dot(fwd));return rr([.5+dv.dot(right)*f/36,.5+dv.dot(up)*f/20.25])
   screen=project(eye);top=project(eye+V((0,0,.13)))
   rec['actors'].append(dict(char=a['char'],eye_ray_hit=hit,foot=support,eye_uv=screen,top_uv=top))
   if hit:alerts.add(a['char']+'视线遇'+hit[0])
   if not support and a['char']!='老夫人':alerts.add(a['char']+'查脚下')
   if j==0 and (min(screen)<0 or max(screen)>1):alerts.add(a['char']+'眼出幅')
   if j==0 and top[1]>.98:alerts.add(a['char']+'顶缘')
   for direction in [(1,0),(-1,0),(0,1),(0,-1)]:
    if a['char']=='老夫人':continue
    h=trace(p+V((0,0,.78)),p+V((.21*direction[0],.21*direction[1],.78)))
    if h:alerts.add(a['char']+'腰遇'+h[0])
  if not r['actors']:rec['empty_axis_hit']=trace(cam,target)
  checks.append(rec)
 test[r['id']]=dict(alerts=sorted(alerts),samples=checks)
 if alerts:print(r['id'],sorted(alerts))
for kind in ['window','ritual','interiors','master','interiors_P3','master_P3']:
 if sys.argv[-1]=='fast' and 'P3' not in kind:continue
 bpy.ops.wm.open_mainfile(filepath=str(out/('pujuesi_'+kind+'.blend')),load_ui=False)
 s=bpy.context.scene
 summary=dict(objects=len(s.objects),faces=sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'),units={},states={},approved_by=None)
 for c in s.collection.children:
  summary['units'][c.name]=len(c.all_objects)
 for c in bpy.data.collections:
  if c.name.startswith(('STATE','EP06','EP15')):
   summary['states'][c.name]=dict(off=c.hide_render,parts=[o.name for o in c.objects])
  if c.name.startswith('INT_01'):
   assert len([o for o in c.objects if o.name.startswith(('金身','胁侍菩萨','弟子'))])==5
  if c.name.startswith('INT_11'):assert len([o for o in c.objects if o.name.startswith('尊者')])==16
 for c in bpy.data.collections:
  if c.name.startswith('STATE_'):
   day=c.name.endswith('01')
   assert c.hide_render==c.hide_viewport
   assert sum(o.name.startswith('线香') for o in c.objects)==(0 if day else 3)
   if 'master' not in kind:
    assert sum(o.name.startswith('幡 ·') for o in c.objects)==(2 if day else 6)
    if not day:
     assert sum(o.type=='LIGHT' for o in c.objects)==1
     assert sum(o.name.startswith('中轴蒲团') for o in c.objects)==5
 assert not any(o.name.startswith(('无款','绛纱灯','八角石灯')) for o in s.objects)
 if 'master' in kind:assert len([o for o in s.objects if o.name.startswith('八棱素纸灯')])==4
 aud[kind]=summary
 if 'P3' not in kind:continue
 for c in s.collection.children:
  c.hide_viewport=False
 bpy.context.view_layer.update()
 for c in s.collection.children:
  unit=c.name[:6];meshlog[unit]={}
  for o in c.all_objects:
   if o.type=='MESH' and not any(t in o.name for t in ('叶花簇','瓦当','三跳','竹叶','繁叶','松针','草石','竹梢','小枝','苔痕')):
    meshlog[unit][o.name]=extents(o)
 if kind.startswith('interiors'):
  for c in s.collection.children:c.hide_viewport=not c.name.startswith('INT_04')
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for r in plan:
  if r['scene'] in (['S04','S05'] if kind.startswith('master') else ['S01']):check(r)
 if kind.startswith('master'):
  extra={'相望':trace((-2.77,22.37,1.66),(-3.62,34.65,3.494)),'冲槐':trace((-56,59.95,1.12),(-61.8,57.4,1.12)),'门望塔':trace((0,95.85,2.21),(-31,32,34.6)),'便门扉':trace((-28,98.58,1.5),(-24,98.58,1.5)),'门心':trace((-29.5,94.4,1.3),(-29.5,97.1,1.3))}
  pub=next(o for o in s.objects if o.name=='寺夹道便门 · 门闩')
  pub.hide_viewport=True
  for o in s.objects:
   if o.name.startswith('寺夹道便门·'):o.rotation_euler.z=o['open_Z']
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  extra['开闩后同射线']=trace((-28,98.58,1.5),(-24,98.58,1.5))
  print(extra)
  for sid in ['EXT_03','EXT_11','EXT_12','EXT_13']:
   for key,val in meshlog[sid].items():
    if key.startswith(('贴墙','书院','寺夹','蹬石','花园角门','铜炉','槐 · 枝干','回廊','瘦皱','八棱')):print(key,val)
if sys.argv[-1]=='fast':aud=json.loads((out/'几何复测.json').read_text(encoding='utf8'))['assets']
for path,value in [('几何复测',dict(assets=aud,bounds_min_max_m=meshlog,lines=extra)),('机位静态抽检',dict(samples_per_segment=5,checks=test))]:
 (out/(path+'.json')).write_text(json.dumps(dict(approved_by=None,**value),ensure_ascii=False,indent=1),encoding='utf8')
print('audited',len(aud),len(test))
