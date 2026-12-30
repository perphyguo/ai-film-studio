# Run after build.py -- ext. Increase clearance around the rings. Re-space gallery posts.
import bpy
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'out'
bpy.ops.wm.open_mainfile(filepath=str(out/'pujuesi_master_P3.blend'))
s=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
for name in ['花园角门','寺夹道便门']:
 a,b=[bpy.data.objects[name+'·'+side] for side in ['左','右']]
 for o,k in [(a,1),(b,-1)]:
  o['open_Z']=o['closed_Z']+k*1.663
  if name=='花园角门':o.rotation_euler.z=o['open_Z']
bpy.context.view_layer.update()
a,b=[bpy.data.objects['花园角门·'+side] for side in ['左','右']]
gap=min((b.matrix_world@v.co).x for v in b.data.vertices)-max((a.matrix_world@v.co).x for v in a.data.vertices)
print('NET',gap,flush=True);assert 1<=gap<=1.1
# Stored gallery has independent connected components for each lathe. Preserve their circular plan.
import bmesh
ob=bpy.data.objects['回廊 · 梁柱.009']
if ob.scale.x<.5 and max(v.co.x for v in ob.data.vertices)-min(v.co.x for v in ob.data.vertices)<8.6:
 mesh=bmesh.new();mesh.from_mesh(ob.data)
 touched=set()
 for v in mesh.verts:
  if v in touched:continue
  stack=[v];island=[]
  while stack:
   p=stack.pop()
   if p in touched:continue
   touched.add(p);island.append(p)
   stack.extend(e.other_vert(p) for e in p.link_edges)
  lo=min(p.co.x for p in island);hi=max(p.co.x for p in island);center=(lo+hi)/2
  if hi-lo<.71:
   for p in island:p.co.x=center+(p.co.x-center)/ob.scale.x
 mesh.to_mesh(ob.data);mesh.free()
for i in [1,4]:
 for c in bpy.data.collections:
  if c.name.startswith('STATE_'):c.hide_viewport=c.hide_render=not c.name.endswith(f'{i:02}')
 if i==4:s.camera=next(o for o in s.objects if o.name.startswith('EXT_03') and o.type=='CAMERA')
 bpy.ops.wm.save_as_mainfile(filepath=str(out/('pujuesi_master_P3.blend' if i==1 else 'pujuesi_master.blend')),compress=True,check_existing=False)
