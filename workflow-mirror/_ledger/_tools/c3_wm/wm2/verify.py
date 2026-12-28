"""Independent on-disk validation. Run in Blender with saved sample open."""
from pathlib import Path
import bpy,json,numpy as np
home=Path(__file__).parent
info=json.loads((home/'measured.json').read_text(encoding='utf8'))
S=bpy.context.scene
assert bpy.app.version[:3]==(5,2,2)
assert S.render.engine=='BLENDER_EEVEE' and S.camera.data.lens==28
assert S.eevee.use_fast_gi and S.eevee.use_raytracing
assert len([o for o in S.objects if o.type=='LIGHT'])==1
assert len([o for o in S.objects if 'MPFB' in o.name])==8
assert len(info['checks'])==9
assert len([c for c in S.collection.children if c.name.startswith('1')])==4
assert [c.name[:2] for c in S.collection.children if not c.hide_render and c.name.startswith('1')]==['11']
for c,objects in info['objects'].items():
 for n,v,f in objects:
  ob=bpy.data.collections[c].objects[n]
  assert (len(ob.data.vertices),len(ob.data.polygons))==(v,f)
base=Path(bpy.data.filepath).parent
for n,stats in info['checks'].items():
 path=base/n
 assert path.is_file() and path.stat().st_size==stats[0]
 im=bpy.data.images.load(str(path),check_existing=False)
 assert im.size[:]==(1344,756) and im.file_format=='PNG'
 data=np.empty(1344*756*4,np.float32);im.pixels.foreach_get(data)
 rgb=data.reshape(-1,4)[:,:3]
 assert np.std(rgb)>.03 and np.isfinite(rgb).all()
 bpy.data.images.remove(im)
 print(n,stats)
print('REOPEN OK',len(S.objects),'objects',len(bpy.data.texts),'texts',S.view_settings.view_transform,S.eevee.taa_render_samples,S.render.filepath)
print('MEASURED',info['timing'],info['metrics'])

