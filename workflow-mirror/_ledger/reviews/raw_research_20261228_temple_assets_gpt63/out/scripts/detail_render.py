from pathlib import Path
import sys
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
def relight(o):
    from mathutils import Vector
    c=bpy.data.collections[o.name.split('_')[0]+'_'+o.name.split('_')[1]+'_'+o.name.split('_')[2]]
    if o['night']:
        for l in c.objects:
            if l.type!='LIGHT':continue
            d=l.data
            if l.name.startswith('烛光'):
                d.energy*=3.5
            elif l.name.startswith('莲座'):
                d.energy=57;d.color=(1,.491,.156)
            else:
                d.color=(.23,.482,1)
                d.energy*=.137 if d.type!='SUN' else .556
        s.view_settings.exposure=-.55
        bs=bpy.data.materials['窗月'].node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Color'].default_value=(.119,.324,.701,1)
        bs.inputs['Emission Strength'].default_value=.626
        s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.073
    else:
        s.view_settings.exposure=-.48
    if o['night'] or 'proof' in args:pass
    else:
        o['png']=o['png'][:-4]+'_精修.png'
    if not proof:s.cycles.samples=28
script=(here/'render.py').read_text(encoding='utf8').replace("kind=='interiors'","kind.startswith('interiors')").replace("    to=root/","    relight(o)\n    to=root/").replace("save('logs/'+o.name+'.json',rec)","save('logs/'+to.stem+'.json',rec)")
exec(compile(script,'render.py','exec'))
