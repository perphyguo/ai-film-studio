import bpy, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mpfb_proxy
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
# raw normalized base mesh (no pose), height 1.78, at origin
mesh = mpfb_proxy._load_base()
H = 1.78
for v in mesh.vertices: v.co *= H
o = bpy.data.objects.new("BASE_RAW", mesh); sc.collection.objects.link(o)
m = bpy.data.materials.new("M"); m.diffuse_color=(0.3,0.58,0.85,1); o.data.materials.append(m)
sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=500; sc.render.resolution_y=600
sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'
sc.display.shading.background_type='VIEWPORT'; sc.display.shading.background_color=(0.8,0.8,0.8)
cd = bpy.data.cameras.new("C"); cam=bpy.data.objects.new("C",cd); sc.collection.objects.link(cam)
cam.data.lens=50; sc.camera=cam
tgt = bpy.data.objects.new("T",None); sc.collection.objects.link(tgt); tgt.location=(0,0,0.9)
c=cam.constraints.new('TRACK_TO'); c.target=tgt; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
for tag,loc in [("front",(0,-4.0,1.0)),("side",(-4.0,0,1.0))]:
    cam.location=loc
    sc.render.filepath=os.path.join(HERE,"_probe_base_%s.png"%tag)
    bpy.ops.render.render(write_still=True)
print("PROBE_BASE_DONE")
