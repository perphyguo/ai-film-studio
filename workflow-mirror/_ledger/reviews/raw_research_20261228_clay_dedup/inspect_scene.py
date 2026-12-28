import bpy, json, collections
objs = [o for o in bpy.data.objects if o.type=='MESH']
print('TOTAL mesh objects', len(objs), 'unique meshes', len(bpy.data.meshes))
grp = collections.defaultdict(list)
for o in objs:
    grp[o.data.name].append(o)
rows = []
for mname, os_ in grp.items():
    me = bpy.data.meshes[mname]
    rows.append((len(os_), len(me.vertices), len(me.polygons), mname))
rows.sort(reverse=True)
print('TOP SHARED MESHES (n_objects, verts, polys, mesh_name)')
for r in rows[:45]:
    print(r)
print('COUNTS by group size:', collections.Counter(len(v) for v in grp.values()))
print('COLLECTIONS:')
for c in bpy.data.collections:
    print(' ', c.name, len(c.objects))
# sample names for the big groups
for r in rows[:14]:
    mname = r[3]
    print('NAMES', mname, [o.name for o in grp[mname][:4]])
print('MODIFIERS:', collections.Counter(mod.type for o in objs for mod in o.modifiers))
print('PARENTS:', sum(1 for o in objs if o.parent))
