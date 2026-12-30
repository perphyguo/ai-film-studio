import bpy,sys
from pathlib import Path
from mathutils import Vector
from collections import Counter
d=Path(__file__).resolve().parents[2]/'raw_research_20261228_temple_assets_gpt63/out/assets'
bpy.ops.wm.open_mainfile(filepath=str(d/'pujuesi_master_P3.blend'))
for c in bpy.context.scene.collection.children:
 if c.name.startswith('EXT_03'):
  seen=Counter()
  for o in c.objects:
   if o.type!='MESH':continue
   k=o.data.name.split('.')[0];seen[k]+=1
   if seen[k]>2:continue
   v=list(zip(*[o.matrix_world@Vector(p) for p in o.bound_box]))
   print(k,o.name,len(o.data.vertices),[(round(min(p),3),round(max(p),3)) for p in v],','.join(m.name for m in o.data.materials)[:140])
  print(seen)
