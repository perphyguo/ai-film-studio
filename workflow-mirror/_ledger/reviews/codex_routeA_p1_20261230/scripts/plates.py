import bpy,sys,json,time
from pathlib import Path
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'out'
dest=out/'renders';dest.mkdir(exist_ok=True)
series=sys.argv[-1].split(',')
ext=series[0]=='ext'
fp=out/('pujuesi_master_P3.blend' if ext else 'pujuesi_interiors_P3.blend')
bpy.ops.wm.open_mainfile(filepath=str(fp))
s=bpy.context.scene
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='CUDA';prefs.refresh_devices()
for d in prefs.devices:d.use=d.type=='CUDA'
s.cycles.device='GPU'
s.render.resolution_x=1024;s.render.resolution_y=576;s.cycles.samples=12;s.cycles.adaptive_min_samples=4
s.cycles.adaptive_threshold=.059;s.render.use_persistent_data=False
s.cycles.max_bounces=4;s.cycles.denoising_use_gpu=False
s.render.image_settings.file_format='PNG'
views=[]
def shot(id,p,t,lens,expo=0):
 if len(series)>1 and id not in series:return
 for c in s.collection.children:
  if not ext:c.hide_render=c.hide_viewport=not c.name.startswith(id[:6])
  elif id[:6] in ['EXT_11','EXT_12','EXT_13']:c.hide_render=c.hide_viewport=c.name[:6] not in ['EXT_00','EXT_03','EXT_11','EXT_12','EXT_13']
  elif id=='EXT_04_front':c.hide_render=c.hide_viewport=c.name[:6] not in ['EXT_00','EXT_02','EXT_03','EXT_04','EXT_05','EXT_06']
  elif id=='EXT_05_court':c.hide_render=c.hide_viewport=c.name[:6] not in ['EXT_00','EXT_02','EXT_03','EXT_04','EXT_05','EXT_11','EXT_15']
  else:c.hide_render=c.hide_viewport=False
 for c in bpy.data.collections:
  if c.name.startswith('STATE_'):c.hide_render=c.hide_viewport=(c.name.endswith('04')!=('EP04' in id))
  if c.name.startswith('EP15'):c.hide_render=c.hide_viewport='EP15' not in id
  if c.name.startswith('EP06'):c.hide_render=c.hide_viewport='EP06' not in id
 o=bpy.data.objects.new(id,bpy.data.cameras.new(id));s.collection.objects.link(o)
 o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
 o.data.lens=lens;o.data.clip_start=.03;o.data.clip_end=750
 s.camera=o;s.view_settings.exposure=expo
 s.render.filepath=str(dest/(id+'.png'))
 start=time.monotonic();bpy.ops.render.render(write_still=True)
 entry=dict(id=id,cam=p,tgt=t,lens=lens,exposure=expo,seconds=round(time.monotonic()-start,2),samples=s.cycles.samples,source=fp.name,approved_by=None)
 print(entry,flush=True);views.append(entry)
 (out/'tmp'/(id+'.json')).write_text(json.dumps(entry,ensure_ascii=False),encoding='utf8')
if not ext:
 shot('INT_01_EP01',(0,-4.87,1.94),(0,2.36,3.06),14.6,-.25)
 shot('INT_01_EP04',(0,-4.87,2.49),(0,2.3,2.64),11.25,.24)
 shot("INT_01_EP04_axis",(0,-4.94,6.91),(0,-1.14,.33),10.6,.31)
 shot('INT_01_EP04_west',(-2.43,-4.1,2.17),(-6.43,1.06,1.24),26,.5)
 shot('INT_04_main',(.02,-4.54,1.69),(-.13,2.49,1.43),19,-.42)
 shot('INT_04_EP15',(-.27,-3.67,1.65),(-2.41,3.29,1.44),27,-.42)
 shot('INT_07_study',(.16,-2.296,1.59),(-.23,1.061,1.12),15,-.39)
 shot('INT_02_main',(.19,-6.11,2.21),(0,2.7,2.3),15,-.29)
 shot('INT_02_EP06',(5.3,-3.43,1.8),(.67,3.19,1.76),22,-.32)
 shot('INT_05_tokens',(.42,-.85,3.61),(.42,.12,.78),23,-.39)
 shot('INT_11_rows',(0,-4.63,2.67),(0,.21,1.03),11.8,-.42)
 shot('INT_11_east',(-2,-.22,1.62),(5.17,0,1.59),25,-.31)
 shot('INT_01_high',(-1.8,-4,2.19),(10,0,4.26),24,-.37)
 shot('INT_05_detail',(1.675,-.516,1.639),(1.807,.126,.801),34,-.19)
 shot('INT_01_EP04_bier',(-10.77,-1.04,2.4),(-7.935,3.1,1.09),33,.65)
else:exec((Path(__file__).parent/'views.py').read_text(encoding='utf-8-sig'))

