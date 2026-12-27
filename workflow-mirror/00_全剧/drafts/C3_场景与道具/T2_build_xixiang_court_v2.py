# -*- coding: utf-8 -*-
"""C3 T2 西厢连通院灰盒 v2 构建脚本（2026-12-22 13:22 用户裁「用1方案」）
范围：西厢院 + 张生书房 + 隔墙 + 后花园（含香案/太湖石/角门/院门/院廊），供 03/09/12 三集共用。
坐标与 T0 沙盘同一套：+X 东、+Y 北、+Z 上，单位米。

【方案 1 · 西路整体西移】用户采纳初验 §5-B 选项①：为保住佛殿 40 m 面阔，
把整条西路（v1 的 X -44.4…-13.6）沿 X 平移 -10 m 至 X -54.4…-23.6，
与 T0 v3 的佛殿台基西缘 -21.0 留 2.6 m 夹道（屋顶西缘 -21.2 → 2.4 m）。
做法：完全复制 v1 的几何定义，在渲染前对**所有对象（含机位）**统一 ob.location.x -= X_SHIFT，
因此几何/洞口/家具体量/人物比例柱/机位相对关系与 v1 逐项不变，仅全局坐标对齐 T0 v3。
v1 的 .blend / 脚本 / renders_T2_v1 全部保留不动。
只做结构/洞口/家具体量 + 人物比例柱；不做雕饰、不做材质细节、不作画面。
书房不加屋盖（剖视），仅四墙 + 洞口；正式屋盖留给画面阶段（2D 母版）。
"""
import bpy, math, os
from mathutils import Vector

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
OUT_BLEND = os.path.join(BASE, "C3_T2_西厢连通院灰盒_v2.blend")
OUT_DIR = os.path.join(BASE, "renders_T2_v2")
X_SHIFT = -10.0  # 方案 1：西路整体西移 10 m（对齐 T0 v3 场地）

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

M_COURT   = mat("院内地面", (0.86, 0.81, 0.70))
M_GARDEN  = mat("花园地面", (0.62, 0.72, 0.52))
M_WALL    = mat("院墙", (0.72, 0.68, 0.60))
M_BODY    = mat("建筑体", (0.88, 0.84, 0.75))
M_ROOF    = mat("屋顶", (0.36, 0.35, 0.33))
M_PLAT    = mat("台基", (0.76, 0.75, 0.72))
M_SEPWALL = mat("隔墙", (0.90, 0.44, 0.16))
M_WOOD    = mat("家具", (0.55, 0.42, 0.28))
M_DOOR    = mat("门扇", (0.42, 0.30, 0.20))
M_ROCK    = mat("太湖石", (0.58, 0.61, 0.62))
M_PEOPLE  = mat("人形比例柱", (0.05, 0.30, 0.45))
M_MARK    = mat("落点净空", (0.92, 0.86, 0.20))
M_PATH    = mat("甬路", (0.92, 0.89, 0.82))
M_TREE    = mat("树", (0.30, 0.45, 0.28))
M_GLASS   = mat("洞口", (0.12, 0.13, 0.15))

COLL_GROUND = bpy.data.collections.new("T2_地面");  scene.collection.children.link(COLL_GROUND)
COLL_WALL   = bpy.data.collections.new("T2_院墙");  scene.collection.children.link(COLL_WALL)
COLL_BUILD  = bpy.data.collections.new("T2_建筑");  scene.collection.children.link(COLL_BUILD)
COLL_STUDY  = bpy.data.collections.new("T2_书房");  scene.collection.children.link(COLL_STUDY)
COLL_SEP    = bpy.data.collections.new("T2_隔墙");  scene.collection.children.link(COLL_SEP)
COLL_GARDEN = bpy.data.collections.new("T2_花园");  scene.collection.children.link(COLL_GARDEN)
COLL_PEOPLE = {
    "03": bpy.data.collections.new("T2_人物_03"),
    "09": bpy.data.collections.new("T2_人物_09"),
    "12": bpy.data.collections.new("T2_人物_12"),
}
for _c in COLL_PEOPLE.values():
    scene.collection.children.link(_c)
COLL_MARK   = bpy.data.collections.new("T2_标记");  scene.collection.children.link(COLL_MARK)
COLL_CAM    = bpy.data.collections.new("T2_机位");  scene.collection.children.link(COLL_CAM)

def link(ob, coll):
    coll.objects.link(ob)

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

def cyl(name, x, y, z0, h, r, m, coll, verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(x, y, z0 + h/2.0))
    ob = bpy.context.active_object; ob.name = name
    for c in list(ob.users_collection): c.objects.unlink(ob)
    ob.data.materials.append(m); link(ob, coll)
    bpy.ops.object.shade_smooth()
    return ob

def panel(name, hx, hy, length, angle_deg, thick, h, m, coll, z0=0.0):
    """门扇/薄板：以 hx,hy 为铰点，沿局部 +X 伸 length，绕 Z 旋转 angle_deg。"""
    mesh = bpy.data.meshes.new(name)
    t = thick/2.0
    verts = [(0,-t,0),(length,-t,0),(length,t,0),(0,t,0),
             (0,-t,h),(length,-t,h),(length,t,h),(0,t,h)]
    faces = [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    mesh.from_pydata(verts, [], faces); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m)
    ob.location = (hx, hy, z0)
    ob.rotation_euler = (0, 0, math.radians(angle_deg))
    link(ob, coll); return ob

# ================= 地面 =================
plane("院外地面", -70, 10, 10, 80, 0.0, mat("底", (0.86, 0.85, 0.80)), COLL_GROUND)
plane("西厢院地面", -44.0, -14.0, 18.0, 50.0, 0.04, M_COURT, COLL_GROUND)
plane("后花园地面", -44.0, -14.0, 50.0, 71.6, 0.04, M_GARDEN, COLL_GROUND)
# 院内甬路：院门 → 书房门前 → 正厅前
plane("甬路_南", -38.0, -14.0, 18.6, 19.8, 0.05, M_PATH, COLL_GROUND)
plane("甬路_院门", -26.0, -14.0, 30.2, 31.6, 0.05, M_PATH, COLL_GROUND)
plane("甬路_书房", -40.45, -39.75, 43.0, 44.0, 0.05, M_PATH, COLL_GROUND)

# ================= 西厢院墙（高2.8 厚0.4；东墙留院门 Y30.0..31.8） =================
W_H, W_T = 2.8, 0.4
box("院墙_西", -44.4, -44.0, 17.6, 50.0, 0, W_H, M_WALL, COLL_WALL)
box("院墙_南", -44.4, -13.6, 17.6, 18.0, 0, W_H, M_WALL, COLL_WALL)
box("院墙_东北段", -14.0, -13.6, 31.8, 50.0, 0, W_H, M_WALL, COLL_WALL)
box("院墙_东南段", -14.0, -13.6, 18.0, 30.0, 0, W_H, M_WALL, COLL_WALL)
box("院门_过梁", -14.0, -13.6, 30.0, 31.8, 2.2, W_H, M_WALL, COLL_WALL)
box("院门_门槛", -14.15, -13.45, 30.0, 31.8, 0, 0.12, M_PLAT, COLL_WALL)
# 院门双扇（内开约70°，示意）
panel("院门_南扇", -14.0, 30.0, 0.88, 160, 0.06, 2.1, M_DOOR, COLL_WALL, 0.06)
panel("院门_北扇", -14.0, 31.8, 0.88, 200, 0.06, 2.1, M_DOOR, COLL_WALL, 0.06)

# ================= 西厢院建筑（体量） =================
# 正厅：面阔10 × 进深7，台基0.25，主位台0.2（08/15/20/21）
box("正厅_台基", -27.0, -15.6, 40.2, 49.6, 0, 0.25, M_PLAT, COLL_BUILD)
box("正厅_身", -26.0, -16.0, 40.8, 48.8, 0.25, 4.25, M_BODY, COLL_BUILD)
roof("正厅_顶", -27.4, -14.6, 40.2, 49.4, 4.25, 6.9, M_ROOF, COLL_BUILD)
box("正厅_主位台", -22.4, -19.6, 46.2, 48.4, 0.25, 0.45, M_PLAT, COLL_BUILD)
box("正厅_台阶下", -22.2, -19.8, 39.6, 40.2, 0, 0.12, M_PLAT, COLL_BUILD)
box("正厅_台阶上", -22.2, -19.8, 39.9, 40.2, 0.12, 0.25, M_PLAT, COLL_BUILD)
box("正厅_门位", -22.0, -20.2, 40.76, 40.82, 0.25, 2.55, M_DOOR, COLL_BUILD)

# 闺房：4.2 × 4.5（门在东面，接南廊）
box("闺房_台基", -41.3, -36.1, 20.1, 25.6, 0, 0.25, M_PLAT, COLL_BUILD)
box("闺房_身", -40.8, -36.6, 20.6, 25.1, 0.25, 3.2, M_BODY, COLL_BUILD)
roof("闺房_顶", -41.4, -36.0, 20.0, 25.7, 3.2, 4.8, M_ROOF, COLL_BUILD)
box("闺房_门位", -36.62, -36.56, 22.0, 22.9, 0.25, 2.35, M_DOOR, COLL_BUILD)

# 下房（红娘/欢郎）：7.6 × 4.4
box("下房_台基", -26.2, -17.8, 20.0, 25.2, 0, 0.25, M_PLAT, COLL_BUILD)
box("下房_身", -25.8, -18.2, 20.4, 24.8, 0.25, 3.25, M_BODY, COLL_BUILD)
roof("下房_顶", -26.4, -17.6, 20.0, 25.3, 3.25, 4.6, M_ROOF, COLL_BUILD)
box("下房_门位", -22.5, -21.6, 24.74, 24.8, 0.25, 2.35, M_DOOR, COLL_BUILD)

# 院廊（L形：东段沿东墙 Y18.0..29.6，南段沿南墙 X-38.0..-14.0；净宽1.4，柱高2.6）
for i in range(6):
    yy = 18.7 + i * 2.2
    cyl(f"廊柱_东_{i}", -15.4, yy, 0.04, 2.6, 0.09, M_WOOD, COLL_BUILD)
for i in range(11):
    xx = -37.4 + i * 2.3
    cyl(f"廊柱_南_{i}", xx, 19.4, 0.04, 2.6, 0.09, M_WOOD, COLL_BUILD)
box("廊梁_东", -15.5, -15.0, 18.0, 29.6, 2.6, 2.78, M_WOOD, COLL_BUILD)
box("廊梁_南", -38.0, -15.4, 19.3, 19.8, 2.6, 2.78, M_WOOD, COLL_BUILD)

# ================= 隔墙（高2.3 厚0.35，X-44..-14；东端留角门 X-15.9..-14.9） =================
SEP_Y0, SEP_Y1, SEP_H = 49.825, 50.175, 2.3
box("隔墙_西段", -44.0, -15.9, SEP_Y0, SEP_Y1, 0, SEP_H, M_SEPWALL, COLL_SEP)
box("隔墙_角门过梁", -15.9, -14.9, SEP_Y0, SEP_Y1, 2.0, SEP_H, M_SEPWALL, COLL_SEP)
box("隔墙_东段", -14.9, -14.0, SEP_Y0, SEP_Y1, 0, SEP_H, M_SEPWALL, COLL_SEP)
# 墙根石基（花园侧，高0.30，宽0.325）
box("隔墙_花园侧墙基", -44.0, -14.0, SEP_Y1, SEP_Y1 + 0.325, 0, 0.30, M_PLAT, COLL_SEP)
# 角门门扇（半开约65°）
panel("角门_扇", -15.9, 50.0, 0.95, -65, 0.05, 2.0, M_DOOR, COLL_SEP, 0.02)
# 蹬石（夹道侧、翻墙点，高0.35）
box("蹬石_夹道侧", -38.6, -38.0, SEP_Y0 - 0.30, SEP_Y0, 0, 0.35, M_PLAT, COLL_SEP)

# ================= 张生书房（剖视：四墙+洞，无顶；外 5.0×4.5，内 4.5×4.0，墙高2.9） =================
SX0, SX1 = -41.45, -36.45
SY0, SY1 = 44.0, 48.5
SH = 2.9
T = 0.25
# 南墙（Y 44.0..44.25）：门洞 X-40.6..-39.65（h0..2.1），前窗 X-38.6..-37.4（0.95..2.05）
box("书房_南墙_西", SX0, -40.6, SY0, SY0 + T, 0, SH, M_BODY, COLL_STUDY)
box("书房_南墙_门楣", -40.6, -39.65, SY0, SY0 + T, 2.1, SH, M_BODY, COLL_STUDY)
box("书房_南墙_中", -39.65, -38.6, SY0, SY0 + T, 0, SH, M_BODY, COLL_STUDY)
box("书房_南墙_窗下", -38.6, -37.4, SY0, SY0 + T, 0, 0.95, M_BODY, COLL_STUDY)
box("书房_南墙_窗上", -38.6, -37.4, SY0, SY0 + T, 2.05, SH, M_BODY, COLL_STUDY)
box("书房_南墙_东", -37.4, SX1, SY0, SY0 + T, 0, SH, M_BODY, COLL_STUDY)
# 北墙（Y 48.25..48.5）：后窗 X-39.5..-38.7（1.35..2.05）
box("书房_北墙_西", SX0, -39.5, SY1 - T, SY1, 0, SH, M_BODY, COLL_STUDY)
box("书房_北墙_窗下", -39.5, -38.7, SY1 - T, SY1, 0, 1.35, M_BODY, COLL_STUDY)
box("书房_北墙_窗上", -39.5, -38.7, SY1 - T, SY1, 2.05, SH, M_BODY, COLL_STUDY)
box("书房_北墙_东", -38.7, SX1, SY1 - T, SY1, 0, SH, M_BODY, COLL_STUDY)
# 东西墙
box("书房_西墙", SX0, SX0 + T, SY0 + T, SY1 - T, 0, SH, M_BODY, COLL_STUDY)
box("书房_东墙", SX1 - T, SX1, SY0 + T, SY1 - T, 0, SH, M_BODY, COLL_STUDY)
# 窗洞示意板（薄片，标示窗位置）
box("书房_前窗示意", -38.6, -37.4, SY0 + 0.02, SY0 + 0.04, 0.95, 2.05, M_GLASS, COLL_STUDY)
box("书房_后窗示意", -39.5, -38.7, SY1 - 0.04, SY1 - 0.02, 1.35, 2.05, M_GLASS, COLL_STUDY)
# 家具：琴桌（后窗下）、书案（东墙）、烛台、方凳
box("书房_琴桌", -39.6, -38.7, 47.85, 48.25, 0, 0.72, M_WOOD, COLL_STUDY)
box("书房_书案", -37.3, -36.7, 45.4, 46.8, 0, 0.75, M_WOOD, COLL_STUDY)
cyl("书房_烛台", -37.0, 46.6, 0.75, 0.28, 0.05, M_DOOR, COLL_STUDY, 10)
box("书房_方凳", -39.55, -39.15, 47.0, 47.4, 0, 0.45, M_WOOD, COLL_STUDY)
# 书房顶梁示意（一圈，不封顶）
box("书房_顶梁", SX0, SX1, SY0, SY0 + 0.18, SH, SH + 0.16, M_WOOD, COLL_STUDY)

# ================= 后花园 =================
box("花园墙_西", -44.4, -44.0, 50.0, 72.0, 0, 2.6, M_WALL, COLL_GARDEN)
box("花园墙_北", -44.4, -13.6, 71.6, 72.0, 0, 2.6, M_WALL, COLL_GARDEN)
box("花园墙_东_北段", -14.0, -13.6, 61.2, 71.6, 0, 2.6, M_WALL, COLL_GARDEN)
box("花园墙_东_南段", -14.0, -13.6, 50.0, 60.0, 0, 2.6, M_WALL, COLL_GARDEN)
box("花园东便门_过梁", -14.0, -13.6, 60.0, 61.2, 2.2, 2.6, M_WALL, COLL_GARDEN)

# 香案（1.2 × 0.8 × 0.85），距墙 3.2m
box("香案", -31.6, -30.4, 53.4, 54.2, 0, 0.85, M_WOOD, COLL_GARDEN)
cyl("香炉", -31.0, 53.8, 0.85, 0.22, 0.16, M_DOOR, COLL_GARDEN, 12)

# 太湖石（A 靠墙可蹬；B 远处装点）
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(-34.8, 52.3, 1.2))
r = bpy.context.active_object; r.name = "太湖石_A"; r.scale = (0.75, 0.65, 1.2)
for c in list(r.users_collection): c.objects.unlink(r)
r.data.materials.append(M_ROCK); link(r, COLL_GARDEN)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(-42.0, 63.0, 1.0))
r2 = bpy.context.active_object; r2.name = "太湖石_B"; r2.scale = (0.7, 0.8, 1.0)
for c in list(r2.users_collection): c.objects.unlink(r2)
r2.data.materials.append(M_ROCK); link(r2, COLL_GARDEN)

# 示意树 2 株
for i, (tx, ty) in enumerate([(-41.6, 67.5), (-19.0, 65.8)], 1):
    cyl(f"树_{i}_干", tx, ty, 0.04, 2.6, 0.16, M_WOOD, COLL_GARDEN, 10)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.7, location=(tx, ty, 3.6))
    cr = bpy.context.active_object; cr.name = f"树_{i}_冠"
    for c in list(cr.users_collection): c.objects.unlink(cr)
    cr.data.materials.append(M_TREE); link(cr, COLL_GARDEN)

# ================= 标记 =================
plane("落点净空_1.2x1.2", -38.9, -37.7, 50.5, 51.7, 0.06, M_MARK, COLL_MARK)

# ================= 人物比例柱（03/09/12） =================
people = [
    ("03", "03_莺莺_香案前", -31.0, 54.7, 0.04, 1.64),
    ("03", "03_红娘_香案侧", -29.5, 54.3, 0.04, 1.56),
    ("03", "03_张生_夹道听", -39.0, 49.0, 0.04, 1.78),
    ("09", "09_莺莺_园内听", -31.4, 52.0, 0.04, 1.64),
    ("09", "09_红娘_园内伴", -30.0, 51.6, 0.04, 1.56),
    ("09", "09_张生_书房琴位", -39.1, 47.2, 0.04, 1.78),
    ("12", "12_张生_翻墙起点", -38.3, 48.9, 0.04, 1.78),
    ("12", "12_红娘_落点", -38.3, 51.2, 0.04, 1.56),
    ("12", "12_莺莺_园内", -36.9, 52.4, 0.04, 1.64),
]
for ep, n, x, y, z0, h in people:
    cyl(n, x, y, z0, h, 0.22, M_PEOPLE, COLL_PEOPLE[ep])

# ================= 灯光 / 世界 =================
world = bpy.data.worlds.new("World"); scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.80, 0.85, 0.92, 1.0)
bg.inputs[1].default_value = 0.35
sun_data = bpy.data.lights.new("Sun", type='SUN')
sun_data.energy = 3.6
sun_data.angle = math.radians(3.0)
sun = bpy.data.objects.new("Sun", sun_data); scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(35), 0.0, math.radians(32))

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
    make_cam("CAM_T2_俯视平面", (-29.0, 44.5, 100), (-29.0, 44.5, 0), ortho=62, res=(1100, 1500)),
    make_cam("CAM_T2_院落鸟瞰", (4, 8, 30), (-29, 38, 0), lens=30, res=(1500, 1000)),
    make_cam("CAM_T2_03隔墙内外", (-24, 62, 8.5), (-35, 51.5, 1.2), lens=33, res=(1400, 950)),
    make_cam("CAM_T2_03墙内视角", (-28.4, 59.6, 1.55), (-30.9, 51.6, 1.35), lens=30, res=(1400, 950)),
    make_cam("CAM_T2_09听琴墙内", (-26.0, 55.2, 4.6), (-35.8, 50.2, 1.25), lens=24, res=(1400, 950)),
    make_cam("CAM_T2_12跳墙落点", (-45.5, 58.0, 7.5), (-38.3, 50.6, 0.8), lens=32, res=(1400, 950)),
    make_cam("CAM_T2_书房剖视", (-34.6, 41.6, 6.6), (-39.2, 46.4, 1.0), lens=27, res=(1400, 950)),
    make_cam("CAM_T2_夹道平面放大", (-39.0, 49.6, 50), (-39.0, 49.6, 0), ortho=11, res=(1200, 1000)),
]

VIEW_EPS = {
    "CAM_T2_俯视平面": ["03", "09", "12"],
    "CAM_T2_院落鸟瞰": ["03", "09", "12"],
    "CAM_T2_03隔墙内外": ["03"],
    "CAM_T2_03墙内视角": ["03"],
    "CAM_T2_09听琴墙内": ["09"],
    "CAM_T2_12跳墙落点": ["12"],
    "CAM_T2_书房剖视": ["09"],
    "CAM_T2_夹道平面放大": ["12"],
}

# ================= 方案 1：全局西移（含机位，几何相对关系不变） =================
shifted = 0
for ob in bpy.data.objects:
    ob.location.x += X_SHIFT
    shifted += 1
print("WEST_SHIFTED:", shifted, "objects by", X_SHIFT, "m on X")
bpy.context.view_layer.update()

# 边界自检（对象世界包围盒 X）
_xmin, _xmax = 1e9, -1e9
for ob in bpy.data.objects:
    if ob.type != 'MESH' or ob.name.startswith("院外地面"):
        continue  # 排除铺底大地面，只量建筑/墙/家具/标记
    for corner in ob.bound_box:
        wx = ob.matrix_world @ Vector(corner)
        _xmin = min(_xmin, wx.x); _xmax = max(_xmax, wx.x)
print("X_BOUNDS_STRUCT: %.2f .. %.2f (expect -54.40 .. -23.45，院门扇铰点略出)" % (_xmin, _xmax))
print("X_BOUNDS_GROUND: 院外地面 -80.00 .. 0.00（铺底，不参与场地碰撞）")

# ================= 渲染 =================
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

os.makedirs(OUT_DIR, exist_ok=True)
for cam in cams:
    visible = set(VIEW_EPS.get(cam.name, ["03", "09", "12"]))
    for k, c in COLL_PEOPLE.items():
        c.hide_render = k not in visible
    scene.camera = cam
    w, h = cam["res"]
    scene.render.resolution_x = int(w); scene.render.resolution_y = int(h); scene.render.resolution_percentage = 100
    fname = os.path.join(OUT_DIR, cam.name.replace("CAM_", "") + ".png")
    scene.render.filepath = fname
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", fname)

for c in COLL_PEOPLE.values():
    c.hide_render = False
scene.camera = cams[0]
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("SAVED:", OUT_BLEND)
