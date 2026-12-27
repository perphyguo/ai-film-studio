# -*- coding: utf-8 -*-
"""C3 T3 佛殿减柱造 v2/v2C 横屏 16:9 结构底图渲染（2026-12-22 15:12）

与 T3_render_landscape_16x9.py 的 H13 机位/Workbench 参数逐项一致，只替换 .blend：
  T3_V2_BLEND / T3_V2_OUT 由环境变量指定；只读打开，不保存 .blend。
"""
import bpy, os
from mathutils import Vector

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
BLEND = os.environ.get("T3_V2_BLEND", os.path.join(BASE, "C3_T3_佛殿灰盒_v2_减柱.blend"))
OUT = os.environ.get("T3_V2_OUT", os.path.join(BASE, "renders_T3_v4_减柱横屏", "T3_横屏16x9_结构底图_v2_减柱.png"))
os.makedirs(os.path.dirname(OUT), exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
print("OPENED:", BLEND, "columns=", len([o for o in bpy.data.objects if o.name.startswith("柱_")]))

for c in bpy.data.collections:
    if c.name == "T3_EP04_状态":
        c.hide_render = True
        for ob in c.objects:
            ob.hide_render = True
for ob in bpy.data.collections["T3_结构_柱列墙顶平闇"].objects:
    if ob.name == "屋顶":
        ob.hide_render = True
    elif ob.name.startswith("平闇"):
        ob.hide_render = False
for m in bpy.data.materials:
    if m.use_nodes:
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            m.diffuse_color = bsdf.inputs["Base Color"].default_value

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
for k, v in [
    ("light", 'STUDIO'),
    ("color_type", 'MATERIAL'),
    ("show_cavity", True),
    ("cavity_type", 'BOTH'),
    ("cavity_ridge_factor", 1.6),
    ("cavity_valley_factor", 1.6),
    ("show_shadows", True),
    ("show_object_outline", True),
    ("background_type", 'VIEWPORT'),
]:
    try:
        setattr(sh, k, v)
    except Exception as e:
        print("SHADE_SKIP:", k, e)
try:
    sh.background_color = (0.86, 0.87, 0.89)
except Exception as e:
    print("BG_SKIP:", e)

# H13 与 v1 底图逐项一致
cd = bpy.data.cameras.new("CAM_H13_减柱")
cd.lens = 18
cd.clip_end = 1000
cam = bpy.data.objects.new("CAM_H13_减柱", cd)
scene.collection.objects.link(cam)
cam.location = Vector((0.0, 0.5, 4.0))
d = Vector((0.0, 18.0, 7.0)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 1344
scene.render.resolution_y = 756
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("RENDERED:", OUT, "1344x756, .blend NOT SAVED")
