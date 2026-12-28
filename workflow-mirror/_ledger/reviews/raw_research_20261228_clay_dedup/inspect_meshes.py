import bpy
for me in sorted(bpy.data.meshes, key=lambda m: -len(m.vertices)):
    users = [o for o in bpy.data.objects if o.type=='MESH' and o.data==me]
    cols = set()
    for o in users:
        for c in o.users_collection: cols.add(c.name)
    print(f"{me.name!r:42s} v={len(me.vertices):6d} p={len(me.polygons):6d} objs={len(users):3d} cols={sorted(cols)}")
