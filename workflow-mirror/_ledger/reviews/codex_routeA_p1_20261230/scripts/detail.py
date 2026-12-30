exec(open(__file__.replace('detail.py','probe.py'),encoding='utf-8-sig').read().split('for c in bpy.context.scene')[0])
import numpy as np
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 if o.name.startswith(('供炉','五间','须弥台基','正脊 ·','廊柱 ·')):
  print(o.name)
  for i,m in enumerate(o.data.materials):
   p=np.array([o.matrix_world@o.data.vertices[j].co for f in o.data.polygons if f.material_index==i for j in f.vertices])
   if len(p):
    print(m.name,len(p),p.min(0).round(3),p.max(0).round(3),Counter(np.round(p[:,2],2).tolist()).most_common(6))
    if o.name.startswith('须弥台基'):print([(round(float(z),3),round(float(min(p[p[:,2]==z,1])),3)) for z in sorted(set(p[:,2]))][:60])
 if o.users_collection[0].name.startswith(('EXT_11','EXT_12','EXT_13','EXT_02')) and o.name.startswith(('朱柱','条石','踏跺','回廊','粉墙','卷檐','格扇','槐','花园','蹬石','青绿','后堂','朱扉')):
  v=list(zip(*[o.matrix_world@Vector(p) for p in o.bound_box]));print(o.name,[(round(min(p),2),round(max(p),2)) for p in v])
