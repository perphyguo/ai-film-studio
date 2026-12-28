"""blender -b --factory-startup --python build.py -- [test|empty|final]"""
from pathlib import Path
import sys
def module(n):
 path=Path(__file__).parent/(n+'.py')
 exec(compile(path.read_text(encoding='utf-8-sig'),str(path),'exec'),globals())
module('stage');module('props')
mode=sys.argv[-1]
final=mode=='final'
A=group('00 • F2 | 日光')
cd=bpy.data.cameras.new('F2 28mm');cam=object3(cd.name,cd);S.camera=cam
def camera(x=0,y=-2.86,z=1.16,shift=-.108,lens=28):
 cam.location=(x,y,z);cam.rotation_euler=(rad(90),0,0)
 cd.lens=lens;cd.sensor_width=36;cd.shift_y=shift;cd.clip_start=.04
camera()
sun=object3('东南晨光',bpy.data.lights.new('az150 alt35','SUN'))
def daylight(az=150,alt=35):
 a,e=rad(az),rad(alt);v=V((sin(a)*cos(e),cos(a)*cos(e),sin(e)))
 sun.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 sun.data.energy=4.7;sun.data.color=(1,.865,.716);sun.data.angle=rad(3.6)
 sun.data.use_shadow=True;sun.data.use_shadow_jitter=True
 S.world=bpy.data.worlds.new('柔天');S.world.use_nodes=True
 bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=( .84,.842,.835,1);bg.inputs[1].default_value=.385
daylight()
R=S.render;R.engine='BLENDER_EEVEE';R.resolution_x=1344;R.resolution_y=756;R.resolution_percentage=100
R.image_settings.file_format='PNG';R.image_settings.color_mode='RGBA'
ee=S.eevee;ee.taa_render_samples=48 if final else 5;ee.use_shadows=True;ee.shadow_ray_count=3;ee.shadow_step_count=8
ee.use_raytracing=True;ee.ray_tracing_options.trace_max_roughness=.15;ee.use_fast_gi=True;ee.fast_gi_method='AMBIENT_OCCLUSION_ONLY';ee.fast_gi_distance=1.35;ee.fast_gi_quality=.8;ee.fast_gi_ray_count=4;ee.fast_gi_step_count=12;ee.fast_gi_resolution='1'
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure= .44
timing={}
def render(f):
 R.filepath=str(f);t=time.perf_counter();bpy.ops.render.render(write_still=True)
 timing[f.name]=round(time.perf_counter()-t,3)
 print('TIME',f.name,timing[f.name],flush=True)
build_hall();build_props()
if mode=='empty':render(here/'empty.png')
else:
 module('cast');module('shoot')



