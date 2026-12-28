"""Fill-light views of the set, temporary camera coordinates stored in log."""
from pathlib import Path
p=Path(__file__).parent
exec((p/'ext_render.py').read_text(encoding='utf8').split('exec(compile(script,')[0])
def second(o):
    from mathutils import Vector as V
    name=o.name
    loc,t,lens,lamps={
        'EXT_11_西厢崔寓_后窗夹道':((-32.183,95.234,1.53),(-36.66,94.438,1.29),19,[((-35,95.27,2.42),(-37,93.52,1.486),88,2.46),((-38.3,94.92,2.32),(-37,95.37,.311),64,2)]),
        'EXT_11_西厢崔寓_厅前':((-57.066,53.467,1.77),(-56.048,66,3.293),21,[((-56,58.22,4.51),(-56,63.18,2.26),485,5.42)]),
        'EXT_13_梨花深院_花阴':((-35.264,103.891,1.64),(-40.058,99.717,1.56),29,[((-37.9,100.878,4.436),(-39.828,98.846,1.13),329,3.79),((-41.255,102.5,4.283),(-39.81,99.58,1.16),216,3.155)])}[name]
    o.location=loc;o.rotation_euler=(V(t)-V(loc)).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
    o['png']=o['png'][:-4]+'_补光.png'
    for item in s.objects:
        if item.name.startswith('补景反光'):item.hide_render=True
    for v,tar,en,w in lamps:
        data=bpy.data.lights.new('补景反光','AREA');data.energy=en;data.shape='DISK';data.size=w
        data.color=(1,.854,.688)
        ob=bpy.data.objects.new('补景反光',data);o.users_collection[0].objects.link(ob);ob.location=v
        ob.rotation_euler=(V(tar)-V(v)).to_track_quat('-Z','Y').to_euler()
    s.view_settings.exposure=.28
script=script.replace("    exterior(o)","    exterior(o)\n    second(o)").replace("save('logs/P3_'+o.name","save('logs/P3_'+to.stem")
exec(compile(script,'render.py','exec'))
