import bpy,sys,json,math
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from plan import *
from mathutils import Vector
all_data={}
for k in ('master','interiors','master_P3','interiors_P3','ritual'):
    f=root/('assets/pujuesi_'+k+'.blend')
    rec=json.loads((root/('logs/'+k+'_build.json')).read_text(encoding='utf8'))
    bpy.ops.wm.open_mainfile(filepath=str(f))
    s=bpy.context.scene
    expected=rec['total']
    meshes=[o.data for o in s.objects if o.type=='MESH']
    assert len(s.objects)==expected['objects'] and sum(len(m.polygons) for m in meshes)==expected['faces']
    assert len(set(meshes))==expected['meshes']
    for o in s.objects:
        assert all(math.isfinite(v) for row in o.matrix_world for v in row)
    assert len(bpy.data.libraries)==0
    assert len([im for im in bpy.data.images if im.source=='FILE' and im.filepath and not im.packed_file])==0
    assert len([m for m in set(meshes) if not len(m.polygons)])==0
    assert len([o for o in s.objects if o.type=='LIGHT'])==expected['lights']
    assert len([o for o in s.objects if o.type=='CAMERA'])==expected['cameras']
    for c in s.collection.children:
        assert len(c.all_objects)==rec['collections'][c.name]['objects']
        assert c.name in [u['collection'] for u in units.values()]
    entry=dict(bytes=f.stat().st_size,**rec,filename=str(f.relative_to(root).as_posix()),cameras={},linked_libraries=0,external_textures=0)
    for o in s.objects:
        if o.type=='CAMERA':
            entry['cameras'][o.name]=dict(position=[round(v,3) for v in o.location],mm=round(o.data.lens,2),collection=o.users_collection[0].name,projection=o.data.type,night=o.get('night',False))
    print(k,len(s.objects),flush=True)
    all_data[k]=entry
save('logs/asset_audit.json',all_data)
progress('五个工程已独立复开核验。对象、面数、分组、相机与建模日志一致，工程无链接库或外部贴图。详见 logs/asset_audit.json。')

