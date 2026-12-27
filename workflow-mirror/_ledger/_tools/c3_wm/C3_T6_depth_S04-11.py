# -*- coding: utf-8 -*-
"""Render camera-space depth map for the WM-S04-11 camera from T6 v2 (local, zero credits).
Reads the v2 blend only; never saves the blend. Near=white, far=black (0.5m..25m).
"""
import bpy, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import wm_lib

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
OUT_DIR = os.path.join(BASE, "renders_T6_EP01_山门至廊下")
scene = bpy.context.scene
DOLLS = wm_lib.ensure_collection("WM_EP01_人偶")
P1 = 1.5

# Rebuild exactly the WM-S04-11 blocking dolls and camera
wm_lib.clear_collection(DOLLS)
for (char, x, y, z0, yaw, arms, tilt) in [
    ('崔莺莺', -5.6, -2.15, P1, -55, 'down', 0),
    ('红娘', -6.9, -1.55, P1, -50, 'down', 0),
]:
    wm_lib.make_doll(char, "WM_人偶_" + char, x, y, z0, yaw, 'stand', 0.0, arms,
                     collection=DOLLS, tilt_deg=tilt)

loc, target, lens = (-3.4, -2.0, 2.95), (-5.6, -2.15, 2.97), 60
cd = bpy.data.cameras.new("CAM_DEPTH_S04-11")
cam = bpy.data.objects.new("CAM_DEPTH_S04-11", cd)
scene.collection.objects.link(cam)
cam.location = loc
cam.rotation_euler = (Vector(target) - Vector(loc)).normalized().to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = lens
cam.data.sensor_width = 36.0
cam.data.clip_start = 0.1
cam.data.clip_end = 500
scene.camera = cam

# Depth material: camera View Z Depth -> Map Range (0.5..25m -> 1..0) -> Emission
m = bpy.data.materials.new("WM_DEPTH_NEAR_WHITE")
m.use_nodes = True
nt = m.node_tree
nt.nodes.clear()
out_n = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission")
cdata = nt.nodes.new("ShaderNodeCameraData")
mr = nt.nodes.new("ShaderNodeMapRange")
mr.clamp = True
mr.inputs['From Min'].default_value = 0.5
mr.inputs['From Max'].default_value = 25.0
mr.inputs['To Min'].default_value = 1.0
mr.inputs['To Max'].default_value = 0.0
nt.links.new(cdata.outputs['View Z Depth'], mr.inputs['Value'])
nt.links.new(mr.outputs['Result'], em.inputs['Color'])
nt.links.new(em.outputs['Emission'], out_n.inputs['Surface'])

for obj in bpy.data.objects:
    if obj.type == 'MESH':
        obj.data.materials.clear()
        obj.data.materials.append(m)
    elif obj.type == 'LIGHT':
        obj.hide_render = True

scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.color_depth = '8'
scene.render.filepath = os.path.join(OUT_DIR, "DEPTH-S04-11_莺莺近景_近白远黑.png")
bpy.ops.render.render(write_still=True)
print("DEPTH_RENDERED:", scene.render.filepath)
