import sys
from pathlib import Path
base=Path(__file__).with_name('pilot.py').read_text(encoding='utf-8-sig')
base=base.replace('show_cavity=True','show_cavity=False').replace('show_specular_highlight=True','show_specular_highlight=False').replace("'FXAA'","'OFF'").replace("out/'tmp'/sid","out/'optimized'/sid").replace('dest.mkdir(exist_ok=True)','dest.mkdir(parents=True,exist_ok=True)')
cut="""
bpy.context.view_layer.update()
P=np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=D.W,y=D.H) @ cam.matrix_world.inverted())
planes=np.vstack([P[3]+P[:3],P[3]-P[:3]])
counts={}
for col in list(s.collection.children):
    if not col.name.startswith('EXT_'):continue
    keep=0
    for ob in list(col.all_objects):
        if ob.hide_render:continue
        if ob.type in ('CAMERA','LIGHT'):continue
        if ob.type=='EMPTY' and ob.instance_type=='NONE':continue
        if ob.type=='MESH' and ob.instance_type=='NONE':
            box=np.array(ob.bound_box)
            if not (box==-1).all():
                M=planes@np.array(ob.matrix_world)
                if ((box@M[:,:3].T+M[:,3]).max(axis=0)<-.001).any():
                    ob.hide_render=True
                    continue
        keep+=1
    col.hide_render=col.hide_viewport=not keep
    counts[col.name]=keep
units=[c.name for c in s.collection.children if not c.hide_render]
print('CULL',counts,flush=True)
assert 0<sum(v>0 for v in counts.values())<16
"""
base=base.replace('cast=[]',cut+'\ncast=[]').replace("meta=dict(","meta=dict(frustum_objects=counts,")
exec(compile(base,__file__,'exec'))


