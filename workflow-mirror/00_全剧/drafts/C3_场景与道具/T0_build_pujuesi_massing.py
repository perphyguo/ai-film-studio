# -*- coding: utf-8 -*-
"""C3 T0 普救寺总平面沙盘 v1 构建脚本（2026-12-22）
坐标：+X 东、+Y 北、+Z 上，单位米。
仅体量 + 10 个人形比例柱 + 4 机位；不做雕饰、不做材质细节。
"""
import bpy, math, sys
from mathutils import Vector

OUT_BLEND = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/C3_T0_普救寺总平面沙盘_v1.blend"
OUT_DIR = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/renders_T0_v1"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

def mat(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    return m

M_GROUND = mat("地面", (0.87, 0.85, 0.80))
M_SITE = mat("寺内地面", (0.88, 0.82, 0.68))
M_PLAZA = mat("广场", (0.80, 0.80, 0.78))
M_ROAD = mat("官道", (0.78, 0.74, 0.67))
M_PATH = mat("甬道", (0.93, 0.90, 0.84))
M_WALL = mat("院墙", (0.70, 0.66, 0.57))
M_BODY = mat("建筑体", (0.88, 0.84, 0.74))
M_ROOF = mat("屋顶", (0.36, 0.35, 0.33))
M_PLAT = mat("台基", (0.76, 0.75, 0.72))
M_WALLSEP = mat("隔墙", (0.88, 0.42, 0.16))
M_GARDEN = mat("花园地面", (0.62, 0.72, 0.52))
M_WOOD = mat("香案", (0.55, 0.42, 0.28))
M_ROCK = mat("太湖石", (0.58, 0.61, 0.62))
M_PEOPLE = mat("人形比例柱", (0.05, 0.30, 0.45))

def link(ob, coll):
    coll.objects.link(ob)

COLL_GROUND = bpy.data.collections.new("T0_地面"); scene.collection.children.link(COLL_GROUND)
COLL_AXIS = bpy.data.collections.new("T0_中轴"); scene.collection.children.link(COLL_AXIS)
COLL_WEST = bpy.data.collections.new("T0_西路"); scene.collection.children.link(COLL_WEST)
COLL_EAST = bpy.data.collections.new("T0_东路"); scene.collection.children.link(COLL_EAST)
COLL_PEOPLE = bpy.data.collections.new("T0_人物比例柱"); scene.collection.children.link(COLL_PEOPLE)
COLL_CAM = bpy.data.collections.new("T0_机位"); scene.collection.children.link(COLL_CAM)

def box(name, x0, x1, y0, y1, z0, z1, m, coll):
    mesh = bpy.data.meshes.new(name)
    verts = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
             (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    faces = [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    mesh.from_pydata(verts, [], faces); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); link(ob, coll); return ob

def plane(name, x0, x1, y0, y1, z, m, coll):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)], [], [(0,1,2,3)]); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); link(ob, coll); return ob

def roof(name, x0, x1, y0, y1, z_eave, z_ridge, m, coll):
    ym = (y0+y1)/2.0
    verts = [(x0,y0,z_eave),(x1,y0,z_eave),(x1,y1,z_eave),(x0,y1,z_eave),
             (x0,ym,z_ridge),(x1,ym,z_ridge)]
    faces = [(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)]
    mesh = bpy.data.meshes.new(name); mesh.from_pydata(verts, [], faces); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); link(ob, coll); return ob

def hall(name, xc, xw, y0, y1, z_base, wall_h, ridge_h, coll, plat_margin=1.2, plat_h=0.3):
    x0, x1 = xc - xw/2.0, xc + xw/2.0
    if plat_h > 0:
        box(name+"_台基", x0-plat_margin, x1+plat_margin, y0-plat_margin, y1+plat_margin, 0, z_base, M_PLAT, coll)
    box(name+"_身", x0, x1, y0, y1, z_base, z_base+wall_h, M_BODY, coll)
    roof(name+"_顶", x0-plat_margin*0.6, x1+plat_margin*0.6, y0-plat_margin*0.6, y1+plat_margin*0.6, z_base+wall_h, z_base+ridge_h, M_ROOF, coll)

def cyl(name, x, y, z0, h, r, m, coll, verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(x, y, z0 + h/2.0))
    ob = bpy.context.active_object; ob.name = name
    for c in list(ob.users_collection): c.objects.unlink(ob)
    ob.data.materials.append(m); link(ob, coll)
    bpy.ops.object.shade_smooth()
    return ob

# ---------- 地面 ----------
plane("大地面", -140, 140, -110, 170, 0.0, M_GROUND, COLL_GROUND)
plane("寺内地面", -48, 48, -6, 112, 0.02, M_SITE, COLL_GROUND)
plane("山门外广场", -40, 40, -46, -8, 0.015, M_PLAZA, COLL_GROUND)
plane("官道", -5, 5, -100, -46, 0.012, M_ROAD, COLL_GROUND)
plane("中轴甬道", -3, 3, -6, 46, 0.035, M_PATH, COLL_GROUND)

# ---------- 寺墙（南墙留山门缺口 X -8..8） ----------
box("寺墙_西", -48.6, -48.0, -6, 112, 0, 3.0, M_WALL, COLL_GROUND)
box("寺墙_东", 48.0, 48.6, -6, 112, 0, 3.0, M_WALL, COLL_GROUND)
box("寺墙_北", -48.6, 48.6, 111.4, 112.0, 0, 3.0, M_WALL, COLL_GROUND)
box("寺墙_南西", -48.6, -8.0, -6.3, -5.7, 0, 3.0, M_WALL, COLL_GROUND)
box("寺墙_南东", 8.0, 48.6, -6.3, -5.7, 0, 3.0, M_WALL, COLL_GROUND)

# ---------- 中轴 ----------
# 山门
box("山门_台基", -9.5, 9.5, -6.5, 2.0, 0, 0.6, M_PLAT, COLL_AXIS)
box("山门_身", -8.0, 8.0, -5.0, 1.0, 0.6, 6.6, M_BODY, COLL_AXIS)
roof("山门_顶", -10.0, 10.0, -6.2, 2.2, 6.6, 9.8, M_ROOF, COLL_AXIS)

# 佛殿（面阔五间 ≈ 21m，进深四间 ≈ 15m，台基 1.5m，檐柱 5.5m，脊 17m）
box("佛殿_台基", -12.5, 12.5, 43.0, 62.5, 0, 1.5, M_PLAT, COLL_AXIS)
box("佛殿_踏跺", -3.2, 3.2, 40.6, 43.0, 0, 1.5, M_PLAT, COLL_AXIS)
box("佛殿_身", -10.5, 10.5, 46.0, 61.0, 1.5, 7.0, M_BODY, COLL_AXIS)
roof("佛殿_顶", -13.0, 13.0, 44.5, 62.6, 7.0, 17.0, M_ROOF, COLL_AXIS)

# 法堂（面阔 16m，进深 12m，台基 0.6m，主位阶）
box("法堂_台基", -9.2, 9.2, 79.0, 93.0, 0, 0.6, M_PLAT, COLL_AXIS)
box("法堂_身", -8.0, 8.0, 80.0, 92.0, 0.6, 6.2, M_BODY, COLL_AXIS)
roof("法堂_顶", -9.8, 9.8, 79.0, 93.0, 6.2, 10.2, M_ROOF, COLL_AXIS)
box("法堂_阶上主位台", -3.0, 3.0, 88.6, 91.6, 0.6, 1.05, M_PLAT, COLL_AXIS)

# 方丈（面阔 13m，进深 9.6m）
box("方丈_台基", -7.4, 7.4, 99.2, 110.0, 0, 0.4, M_PLAT, COLL_AXIS)
box("方丈_身", -6.5, 6.5, 100.0, 109.0, 0.4, 4.8, M_BODY, COLL_AXIS)
roof("方丈_顶", -7.9, 7.9, 99.4, 109.6, 4.8, 7.6, M_ROOF, COLL_AXIS)

# ---------- 西路：西厢院 + 花园 ----------
plane("西厢院地面", -44, -14, 18, 50, 0.04, M_SITE, COLL_WEST)
plane("后花园地面", -44, -14, 50, 72, 0.04, M_GARDEN, COLL_WEST)

# 西厢院墙（高 2.8，厚 0.4；东墙留院门 Y 30..32）
box("西厢院墙_西", -44.4, -44.0, 18, 50, 0, 2.8, M_WALL, COLL_WEST)
box("西厢院墙_南", -44.4, -14, 17.6, 18.0, 0, 2.8, M_WALL, COLL_WEST)
box("西厢院墙_东北段", -14.0, -13.6, 32.0, 50, 0, 2.8, M_WALL, COLL_WEST)
box("西厢院墙_东南段", -14.0, -13.6, 18.0, 30.0, 0, 2.8, M_WALL, COLL_WEST)
box("院门_门楣", -14.1, -13.5, 30.0, 32.0, 2.2, 2.8, M_WALL, COLL_WEST)

# 隔墙（书房↔花园，高 2.3，厚 0.35，长 30m）
box("隔墙", -44.0, -14.0, 49.825, 50.175, 0, 2.3, M_WALLSEP, COLL_WEST)
# 角门标记（花园南墙东段，Y 60..61.2 缺口已含在花园围墙分段里）
box("花园墙_北", -44.4, -14.0, 71.6, 72.0, 0, 2.6, M_WALL, COLL_WEST)
box("花园墙_西", -44.4, -44.0, 50, 72, 0, 2.6, M_WALL, COLL_WEST)
box("花园墙_东_北段", -14.0, -13.6, 61.2, 72, 0, 2.6, M_WALL, COLL_WEST)
box("花园墙_东_南段", -14.0, -13.6, 50, 60.0, 0, 2.6, M_WALL, COLL_WEST)

# 张生书房（贴隔墙南侧）
box("书房_台基", -41.4, -36.2, 44.6, 50, 0, 0.25, M_PLAT, COLL_WEST)
box("书房_身", -41.0, -36.6, 45.0, 49.85, 0.25, 3.4, M_BODY, COLL_WEST)
roof("书房_顶", -41.6, -36.0, 44.3, 50.0, 3.4, 5.0, M_ROOF, COLL_WEST)

# 西厢正厅（复用 08/15/20/21）
box("正厅_台基", -27.0, -15.0, 40.6, 50, 0, 0.3, M_PLAT, COLL_WEST)
box("正厅_身", -26.0, -16.0, 41.4, 49.4, 0.3, 4.0, M_BODY, COLL_WEST)
roof("正厅_顶", -27.4, -14.6, 40.6, 49.8, 4.0, 6.8, M_ROOF, COLL_WEST)

# 莺莺闺房
box("闺房_台基", -42.2, -35.8, 20.0, 26.2, 0, 0.25, M_PLAT, COLL_WEST)
box("闺房_身", -41.6, -36.4, 20.6, 25.6, 0.25, 3.2, M_BODY, COLL_WEST)
roof("闺房_顶", -42.4, -35.6, 20.0, 26.2, 3.2, 4.8, M_ROOF, COLL_WEST)

# 红娘下房（欢郎同院）
box("下房_台基", -26.4, -17.6, 20.0, 25.2, 0, 0.25, M_PLAT, COLL_WEST)
box("下房_身", -25.8, -18.2, 20.4, 24.8, 0.25, 3.0, M_BODY, COLL_WEST)
roof("下房_顶", -26.4, -17.6, 20.0, 25.2, 3.0, 4.4, M_ROOF, COLL_WEST)

# 花园陈设：香案、太湖石
box("香案", -31.6, -30.4, 54.6, 55.4, 0, 0.85, M_WOOD, COLL_WEST)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(-37.5, 55.5, 1.25))
rock = bpy.context.active_object; rock.name = "太湖石"; rock.scale = (1.2, 1.0, 1.5)
for c in list(rock.users_collection): c.objects.unlink(rock)
rock.data.materials.append(M_ROCK); link(rock, COLL_WEST)

# ---------- 东路：僧舍、斋堂·香积厨 ----------
box("僧舍_台基", 19.6, 36.4, 59.6, 72.4, 0, 0.4, M_PLAT, COLL_EAST)
box("僧舍_身", 21.0, 35.0, 61.0, 71.0, 0.4, 4.2, M_BODY, COLL_EAST)
roof("僧舍_顶", 20.2, 35.8, 60.2, 71.8, 4.2, 7.0, M_ROOF, COLL_EAST)

box("斋堂_台基", 19.6, 34.4, 43.6, 56.4, 0, 0.4, M_PLAT, COLL_EAST)
box("斋堂_身", 21.0, 33.0, 45.0, 55.0, 0.4, 4.0, M_BODY, COLL_EAST)
roof("斋堂_顶", 20.2, 33.8, 44.2, 55.8, 4.0, 6.6, M_ROOF, COLL_EAST)

# ---------- 10 个人形比例柱（身高取自 A2） ----------
people = [
    ("张生_178", 0.0, 49.2, 1.5, 1.78),
    ("莺莺_164", 2.2, 49.4, 1.5, 1.64),
    ("红娘_156", 3.4, 49.0, 1.5, 1.56),
    ("老夫人_162", -2.4, 49.6, 1.5, 1.62),
    ("欢郎_150", -3.6, 49.2, 1.5, 1.50),
    ("法本_172", 0.0, 85.5, 0.6, 1.72),
    ("惠明_178", 0.0, -3.0, 0.6, 1.78),
    ("杜确_182", 8.0, -24.0, 0.0, 1.82),
    ("孙飞虎_185", -10.0, -24.0, 0.0, 1.85),
    ("郑恒_174", 14.0, -22.0, 0.0, 1.74),
    ("张生_墙外_178", -31.0, 47.6, 0.0, 1.78),
    ("莺莺_墙内_164", -31.0, 52.4, 0.0, 1.64),
]
for n, x, y, z0, h in people:
    cyl(n, x, y, z0, h, 0.22, M_PEOPLE, COLL_PEOPLE)

# ---------- 灯光与世界 ----------
world = bpy.data.worlds.new("World"); scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.80, 0.85, 0.92, 1.0)
bg.inputs[1].default_value = 0.35

sun_data = bpy.data.lights.new("Sun", type='SUN')
sun_data.energy = 3.6
sun_data.angle = math.radians(3.0)
sun = bpy.data.objects.new("Sun", sun_data); scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(52), 0.0, math.radians(32))

def make_cam(name, loc, target, lens=None, ortho=None, res=(1200, 1600)):
    cam_data = bpy.data.cameras.new(name)
    if ortho:
        cam_data.type = 'ORTHO'; cam_data.ortho_scale = ortho
    else:
        cam_data.lens = lens or 35
    cam_data.clip_end = 1000
    cam = bpy.data.objects.new(name, cam_data); COLL_CAM.objects.link(cam)
    cam.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam["res"] = res
    return cam

cams = [
    make_cam("CAM_T0_总平面_俯视", (0, 36, 200), (0, 36, 0), ortho=160, res=(1200, 1600)),
    make_cam("CAM_T0_西路鸟瞰", (-78, 0, 48), (-28, 44, 1), lens=32, res=(1500, 1000)),
    make_cam("CAM_T0_隔墙内外", (-31, 80, 5.2), (-31, 50, 2.2), lens=35, res=(1400, 900)),
    make_cam("CAM_T0_中轴", (0, -34, 30), (0, 56, 2), lens=28, res=(1200, 1500)),
]

# ---------- 渲染设置 ----------
eng_set = None
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE', 'CYCLES'):
    try:
        scene.render.engine = eng; eng_set = eng; break
    except Exception:
        pass
print("ENGINE:", eng_set)
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = -0.15
if eng_set == 'CYCLES':
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
else:
    try:
        scene.eevee.taa_render_samples = 32
    except Exception:
        pass

import os
os.makedirs(OUT_DIR, exist_ok=True)
for cam in cams:
    scene.camera = cam
    w, h = cam["res"]
    scene.render.resolution_x = int(w); scene.render.resolution_y = int(h); scene.render.resolution_percentage = 100
    fname = os.path.join(OUT_DIR, cam.name.replace("CAM_", "") + ".png")
    scene.render.filepath = fname
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", fname)

scene.camera = cams[0]
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("SAVED:", OUT_BLEND)
