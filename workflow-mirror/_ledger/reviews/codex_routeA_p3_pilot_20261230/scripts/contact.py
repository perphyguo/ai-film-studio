"""Read-only Blender follow-up on INT-04. No rendered frames or saves."""
import bpy,sys,json,math
from pathlib import Path
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
pilot=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(pilot.parents[1]/'_tools/c3_wm'))
import ep01_previs_data as D,quat_proxy as Q
d=next(x for x in D.SEGMENTS if x['id']=='S01-C01-P1')
a=d['actors'][0]
bpy.ops.wm.open_mainfile(filepath=str(pilot.parent/'codex_routeA_p1_20261230/out/pujuesi_interiors_P3.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
for c in s.collection.children:c.hide_viewport=c.hide_render=not c.name.startswith('INT_04')
s.render.fps=30
s.render.fps_base=1
q=Q.QuatActor(a['char'],'check',loc=(*a['p0'],a['z']),action=a['action'],yaw_deg=a['yaw0'])
s.render.fps=8
for layer in q.action.layers:
    for st in layer.strips:
        for bag in st.channelbags:
            for fc in bag.fcurves:fc.modifiers.new('CYCLES')
def tree(o):
    ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    pts=[ob.matrix_world@v.co for v in ob.data.vertices]
    return BVHTree.FromPolygons(pts,[tuple(f.vertices) for f in ob.data.polygons]),pts
bpy.context.view_layer.update()
objects={name:tree(s.objects[name])[0] for name in ['主位','束腰案.003','主案 · 盏心','主位台 200mm']}
seat=objects['主位'].ray_cast((0,3.36,1.1),(0,0,-1))[0].z
samples=[]
for i in range(48):
    f=1+30*i/8
    s.frame_set(int(f),subframe=f%1)
    mesh,pts=tree(q.mesh)
    rec={}
    for name,obj in objects.items():
        pairs=obj.overlap(mesh)
        rec[name]=len(pairs)
    # Restrict to central seat footprint, excluding hands, shins & feet.
    rear=[v.z for v in pts if abs(v.x)<.135 and 3.27<v.y<3.54]
    samples.append(dict(frame=i+1,surface_pairs=rec,central_min_z=min(rear) if rear else None,sole_z=min(v.z for v in pts)))
result=dict(approved_by=None,seat_center_z=seat,samples=samples)
(pilot/'out/INT04_contact.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
print('seat',seat,samples[0],samples[-1])
