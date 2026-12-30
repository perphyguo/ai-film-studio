"""Read-only structural check in Blender. Test actual meshes against the frame trace."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from basis import *
from projection import ranges
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
def geometry(src):
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False)
    sc=bpy.context.scene
    skip={c for c in bpy.data.collections if c.hide_render or any(k in c.name for k in ('人物','人偶','标记'))}
    verts=[];faces=[];owners=[]
    for obj in sc.objects:
        if obj.type!='MESH' or obj.hide_render or any(c in skip for c in obj.users_collection):continue
        base_index=len(verts)
        verts.extend(obj.matrix_world@v.co for v in obj.data.vertices)
        for p in obj.data.polygons:
            faces.append([base_index+i for i in p.vertices]);owners.append(obj.name)
    assert faces
    return BVHTree.FromPolygons(verts,faces),owners
def assess(scene,tree,labels):
    rays=defaultdict(list)
    bodies=defaultdict(list)
    heights=defaultdict(list)
    for line in read(out/(scene+'.jsonl')).splitlines():
        r=json.loads(line)
        cam=Vector(r['cam'])
        for a in r['actors']:
            head=Vector(a['head']);point=Vector(a['root'])
            # Geometry only. A center ray tests a point, not the complete silhouette.
            if a['uv'] and all(0<=v<=1 for v in a['uv']):
                ray=head-cam
                _,_,face,dist=tree.ray_cast(cam,ray.normalized(),ray.length-.005)
                if face is not None:rays[(r['id'],a['char'],labels[face])].append(r['i'])
                mid=point.lerp(head,.62)
                ray=mid-cam
                _,_,face,dist=tree.ray_cast(cam,ray.normalized(),ray.length-.005)
                if face is not None:bodies[(r['id'],a['char'],labels[face])].append(r['i'])
            if a['action'].startswith('Sitting'):continue
            p,_,idx,dist=tree.ray_cast(point+Vector((0,0,.90)),Vector((0,0,-1)),1.8)
            if p is not None and abs(p.z-point.z)>.01:
                heights[(r['id'],a['char'],labels[idx],round(p.z-point.z,3))].append(r['i'])
    return dict(head_blocked=[dict(id=k[0],char=k[1],mesh=k[2],frames=ranges(v)) for k,v in rays.items()],
                torso_ray=[dict(id=k[0],char=k[1],mesh=k[2],frames=ranges(v)) for k,v in bodies.items()],
                surface_above_root_m=[dict(id=k[0],char=k[1],mesh=k[2],delta=k[3],frames=ranges(v)) for k,v in heights.items()])
res={}
for group,mask in [(('S01',),'C3_T4_*v3*.blend'),(('S04','S05'),'C3_T6_*v2.blend')]:
    src,=base.parent.glob(mask)
    bvh,names=geometry(src)
    for scene in group:
        res[scene]=assess(scene,bvh,names)
        print(scene,res[scene],flush=True)
put(out/'structure.json',dump(dict(approved_by=None,scenes=res)))
