# -*- coding: utf-8 -*-
"""C3 T3 佛殿横屏 16:9 结构底图渲染（2026-12-22 14:52，用户明确裁定横屏）

依据：
 - 用户 14:52「我还是要横屏的 请你改 我明确这个要求」→ A0 v3 / B0 v2 改横屏 16:9。
 - _ledger/Gemini问答_白模技巧_结论_v1.md（联网调研，3 个官方 URL 已独立核验）：
   §2 灰盒端补 AO/Cavity/单向主光/Color-coded 色块，逐项点名可见结构构件；
   §4 camera distance / subject size / framing / ceiling 被烘焙进结构底图，
      须在 Blender 相机端原生把主体调到中上约 2/3，不靠文字喊「显大」；
   §5 灰盒须显式放陈设占位几何（Blockout Placeholders）锁住件数与摆位。

纪律：只读打开 C3_T3_佛殿灰盒_v1.blend（哈希 c21a7d9d… 不动），不调用 save_as_mainfile；
      全部 16:9 横屏 1344×756；输出到 renders_T3_v3_横屏候选/ 供总控目视挑选。
"""
import bpy, os
from mathutils import Vector

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
BLEND = os.path.join(BASE, "C3_T3_佛殿灰盒_v1.blend")
OUT_DIR = os.path.join(BASE, "renders_T3_v3_横屏候选3")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
print("OPENED:", BLEND, "orig_engine=", scene.render.engine)

# 1) 隐藏 EP04 夜景状态集合；保留 EP01 状态（2 幡 + 2 油灯座，01 晨光陈设占位锚点）
for c in bpy.data.collections:
    if c.name == "T3_EP04_状态":
        c.hide_render = True
        for ob in c.objects:
            ob.hide_render = True
print("HIDDEN: T3_EP04_状态; KEPT: T3_EP01_状态(2幡+2油灯座) + 供案3供碗/空香炉/2烛台/2瓶 + 5蒲团 + 5人形比例柱")

# 2) 隐藏外屋顶（视线遮挡），保留平闇_前厅与平闇格
for ob in bpy.data.collections["T3_结构_柱列墙顶平闇"].objects:
    if ob.name == "屋顶":
        ob.hide_render = True
    elif ob.name.startswith("平闇"):
        ob.hide_render = False

# 3) Color-coded / Material ID 平涂色块：把节点 Base Color 拷到 diffuse_color 供 Workbench 渲染
for m in bpy.data.materials:
    if m.use_nodes:
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            m.diffuse_color = bsdf.inputs["Base Color"].default_value
print("COLOR_CODED_MATERIALS:", len(bpy.data.materials))

# 4) Workbench + AO/Cavity + 阴影 + 轮廓（联网调研 §2 灰盒端预处理）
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
print("SHADE:", "engine=", scene.render.engine, "light=", sh.light,
      "cavity=", sh.show_cavity, getattr(sh, "cavity_type", None),
      "shadows=", sh.show_shadows, "outline=", sh.show_object_outline)

def make_cam(name, loc, target, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_end = 1000
    cam = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(cam)
    cam.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return cam

# 5) 16:9 横屏候选：相机端原生把主体（主尊+背光+须弥座+供案）推到中上约 2/3，
#    同时保留柱网纵深、最外排出画、三级踏跺/东高窗/陈设占位可读。
CANDS = [
    ("H13_殿内偏南18mm_平视",   (0.0, 0.5, 4.0),  (0.0, 18.0, 7.0), 18),
    ("H14_殿内偏南20mm_微俯",   (0.0, 1.5, 5.0),  (0.0, 17.0, 6.5), 20),
    ("H15_殿内偏南17mm_略仰",   (0.0, 2.0, 3.5),  (0.0, 18.0, 8.0), 17),
    ("H16_月台22mm_含踏跺",     (0.0, -1.0, 4.5), (0.0, 18.0, 7.5), 22),
    ("H17_高机位18mm_俯视陈设", (0.0, 0.0, 6.5),  (0.0, 16.0, 4.5), 18),
    ("H18_更高20mm_俯视陈设",   (0.0, 3.0, 8.0),  (0.0, 16.0, 3.5), 20),
]

scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 1344
scene.render.resolution_y = 756
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'

for name, loc, target, lens in CANDS:
    cam = make_cam("CAM_" + name, loc, target, lens)
    scene.camera = cam
    fname = os.path.join(OUT_DIR, name + ".png")
    scene.render.filepath = fname
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", fname)
print("DONE: 6 candidates, 1344x756, 16:9; .blend NOT SAVED")
