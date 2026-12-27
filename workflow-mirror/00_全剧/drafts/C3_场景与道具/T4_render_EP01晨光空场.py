# -*- coding: utf-8 -*-
"""T4 追加：EP01 S01 晨光（上午）空场核对渲染
- 打开 v3 blend（含人偶、两套日光、机位）；改为 EP01 上午口径：太阳 az 150°、alt 35°（与 EP05 同套）；
  energy 6.0；World (0.62,0.74,0.92) strength 0.62；AgX Medium High Contrast；exposure -0.85。
- 隐藏全部人偶集合、窗示意板；只出正厅三机位「空场」1344×756，用于核对 EP01 S01 陈设版母版的入射光斑位置。
- 输出 renders_T4_E01晨光/；不改 v3 blend（不保存）。
"""
import bpy, math, os
from mathutils import Vector

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
IN_BLEND = os.path.join(BASE, "C3_T4_崔寓灰盒_v3_人物白模光影.blend")
OUT_DIR = os.path.join(BASE, "renders_T4_E01晨光")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
scene = bpy.context.scene

sun = bpy.data.objects.get("太阳_日光")
sun_data = sun.data
world = scene.world
_bg = world.node_tree.nodes.get("Background")

az, alt = 150.0, 35.0
a, e = math.radians(az), math.radians(alt)
s = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
d = (-s).normalized()
sun.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sun_data.energy = 6.0
_bg.inputs[0].default_value = (0.62, 0.74, 0.92, 1.0)
_bg.inputs[1].default_value = 0.62
scene.view_settings.exposure = -0.85
scene.render.engine = 'BLENDER_EEVEE'
try:
    scene.eevee.taa_render_samples = 64
except Exception as ex:
    print("EEVEE_SKIP:", ex)
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 1344
scene.render.resolution_y = 756
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as ex:
    print("LOOK_SKIP:", ex)

# 隐藏所有人物与人偶集合、窗示意板
for ob in bpy.data.objects:
    if "窗示意" in ob.name:
        ob.hide_render = True
for c in bpy.data.collections:
    if c.name.startswith("人偶_") or c.name.startswith("T4_人物"):
        c.hide_render = True
        for ob in c.objects:
            ob.hide_render = True

CAMS = [
    ("EP01晨光_空场_正厅_南门入视_az150_alt35.png", "CAM_08S01_正厅_南门入视"),
    ("EP01晨光_空场_正厅_主位反打_az150_alt35.png", "CAM_08S01_正厅_主位反打"),
    ("EP01晨光_空场_正厅_东南斜视_az150_alt35.png", "CAM_08S02_正厅_东南斜视"),
]
log = []
for fn, camname in CAMS:
    scene.camera = bpy.data.objects.get(camname)
    scene.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True)
    log.append(fn)
    print("RENDERED:", fn)

with open(os.path.join(OUT_DIR, "_render_log.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(log) + "\n")
print("EP01_MORNING_DONE", len(log))
