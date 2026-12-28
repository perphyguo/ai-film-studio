from pathlib import Path
import sys
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
def exterior(o):
    for ob in s.objects:
        if ob.name.startswith('层峦'):ob.hide_render=o['unit']=='EXT-00'
    s.view_settings.exposure=-.14
    sun=bpy.data.objects['斜日']
    if o['night']:
        s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.075
        sun.data.color=(.29,.49,1.);sun.data.energy=1.46
        s.view_settings.exposure=.31
    else:
        sun.data.energy=6.01
        s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.41
    if not proof:
        o['png']='renders/P3/'+o.name+'.png'
        s.cycles.samples=26
script=(here/'render.py').read_text(encoding='utf8').replace('    to=root/','    exterior(o)\n    to=root/').replace("save('logs/'+o.name+'.json',rec)","save('logs/P3_'+o.name+'.json',rec)")
exec(compile(script,'render.py','exec'))
