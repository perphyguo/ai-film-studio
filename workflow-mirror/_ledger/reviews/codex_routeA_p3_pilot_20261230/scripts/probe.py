from pathlib import Path
import sys
src=Path(__file__).with_name('pilot.py').read_text(encoding='utf-8-sig')
exec(src.split("print('PREP'")[0])
print('PARAM',d,flush=True)
for ob in s.collection.children['INT_04'].all_objects if 'INT_04' in s.collection.children else next(c for c in s.collection.children if not c.hide_render).all_objects:
    if ob.type!='MESH':continue
    box=np.array([ob.matrix_world@Vector(b) for b in ob.bound_box])
    lo,hi=box.min(0),box.max(0)
    if lo[1]<3.9 and hi[1]>1 and hi[2]>.6 and lo[2]<1.2 and abs((lo[0]+hi[0])/2-d['actors'][0]['p0'][0])<1.8:
        print('OBJ',ob.name,lo.round(3),hi.round(3),ob.parent and ob.parent.name)
