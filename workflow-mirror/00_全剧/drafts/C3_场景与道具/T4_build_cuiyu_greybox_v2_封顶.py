# -*- coding: utf-8 -*-
"""C3 T4 崔寓灰盒 v2 封顶版（2026-12-23，EP05／EP08 样本用）
在 v1 基础上：① 补屋架封顶（正厅／内室／闺房，遮住墙顶以上的天光）；② 补 05-02 廊道北墙与院墙、
书院廊下西端墙＋书房门＋院墙；③ 正厅主位台补「主位案」（EP08 剧本「茶盏按在案上」需要）；
④ 机位按分镜几何修正/新增：CAM_05S02 改为「廊道望闺房门」、CAM_08S01 主位反打北移入内室门口、
新增 CAM_08S03 席次对坐（08-04）。
坐标沿用 v1（T2 v2 西移 -10 m 全局坐标）。
只作结构参考：不进 approved/、不作 2D 母版、无活人。
"""
import bpy, math, os
from mathutils import Vector

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
OUT_BLEND = os.path.join(BASE, "C3_T4_崔寓灰盒_v2_封顶.blend")
OUT_DIR = os.path.join(BASE, "renders_T4_v2_封顶")
os.makedirs(OUT_DIR, exist_ok=True)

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

M_FLOOR  = mat("室内地面", (0.87, 0.84, 0.78))
M_WALL   = mat("墙体", (0.80, 0.76, 0.68))
M_PLAT   = mat("台基与踏跺", (0.76, 0.75, 0.72))
M_WOOD   = mat("家具", (0.55, 0.42, 0.28))
M_DOOR   = mat("门扇", (0.42, 0.30, 0.20))
M_COL    = mat("廊柱", (0.62, 0.22, 0.16))
M_ROOF   = mat("屋顶与檐口", (0.36, 0.35, 0.33))
M_WIN    = mat("窗洞示意", (0.55, 0.72, 0.85))
M_MAT    = mat("席垫", (0.72, 0.60, 0.40))
M_LUTE   = mat("琴囊", (0.30, 0.22, 0.16))
M_MARK   = mat("落点净空", (0.92, 0.86, 0.20))
M_PEOPLE = mat("人形比例柱", (0.05, 0.30, 0.45))
M_BEAM   = mat("梁架木", (0.50, 0.36, 0.24))
M_CEIL   = mat("望板", (0.56, 0.45, 0.33))

C_GROUND = bpy.data.collections.new("T4_地面");   scene.collection.children.link(C_GROUND)
C_ZT     = bpy.data.collections.new("T4_正厅");   scene.collection.children.link(C_ZT)
C_ZS     = bpy.data.collections.new("T4_内室");   scene.collection.children.link(C_ZS)
C_LX     = bpy.data.collections.new("T4_书院廊下"); scene.collection.children.link(C_LX)
C_GF     = bpy.data.collections.new("T4_闺房");   scene.collection.children.link(C_GF)
C_LD     = bpy.data.collections.new("T4_闺房门前廊道"); scene.collection.children.link(C_LD)
C_ROOF   = bpy.data.collections.new("T4_屋架");   scene.collection.children.link(C_ROOF)
C_MARK   = bpy.data.collections.new("T4_标记");   scene.collection.children.link(C_MARK)
C_CAM    = bpy.data.collections.new("T4_机位");   scene.collection.children.link(C_CAM)
C_P05    = bpy.data.collections.new("T4_人物_05"); scene.collection.children.link(C_P05)
C_P08    = bpy.data.collections.new("T4_人物_08"); scene.collection.children.link(C_P08)

def box(name, x0, x1, y0, y1, z0, z1, m, coll):
    mesh = bpy.data.meshes.new(name)
    verts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    faces = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    mesh.from_pydata(verts, [], faces); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); coll.objects.link(ob); return ob

def plane(name, x0, x1, y0, y1, z, m, coll):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); coll.objects.link(ob); return ob

def cyll(name, x, y, z0, h, r, m, coll, n=16):
    mesh = bpy.data.meshes.new(name)
    verts, faces = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        verts.append((x + r * math.cos(a), y + r * math.sin(a), z0))
    for i in range(n):
        a = 2 * math.pi * i / n
        verts.append((x + r * math.cos(a), y + r * math.sin(a), z0 + h))
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    faces.append(tuple(range(n - 1, -1, -1)))
    faces.append(tuple(range(n, 2 * n)))
    mesh.from_pydata(verts, [], faces); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); coll.objects.link(ob); return ob

# ============================================================
# 1 崔寓正厅：内净 9.6 × 8.0，地面 z=0.25；v2 墙高 3.85→4.60（到椽底）
# ============================================================
ZX0, ZX1, ZY0, ZY1 = -35.8, -26.2, 40.8, 48.8
ZF, ZW, ZH = 0.25, 0.40, 4.60
plane("正厅_地面", ZX0, ZX1, ZY0, ZY1, ZF, M_FLOOR, C_ZT)
box("正厅_台基", ZX0 - 0.6, ZX1 + 0.6, ZY0 - 0.6, ZY1 + 0.6, 0, ZF, M_PLAT, C_ZT)
# 南墙：门洞 X -32.0…-30.2（1.8 宽），高 2.3（z 0.25…2.55）
box("正厅_南墙_西段", ZX0 - ZW, -32.0, ZY0 - ZW, ZY0, ZF, ZH, M_WALL, C_ZT)
box("正厅_南墙_门楣", -32.0, -30.2, ZY0 - ZW, ZY0, 2.55, ZH, M_WALL, C_ZT)
box("正厅_南墙_东段", -30.2, ZX1 + ZW, ZY0 - ZW, ZY0, ZF, ZH, M_WALL, C_ZT)
# 北墙：内室门洞 X -31.8…-30.4（1.4 宽），高 2.3
box("正厅_北墙_西段", ZX0 - ZW, -31.8, ZY1, ZY1 + ZW, ZF, ZH, M_WALL, C_ZT)
box("正厅_北墙_门楣", -31.8, -30.4, ZY1, ZY1 + ZW, 2.55, ZH, M_WALL, C_ZT)
box("正厅_北墙_东段", -30.4, ZX1 + ZW, ZY1, ZY1 + ZW, ZF, ZH, M_WALL, C_ZT)
# 西墙：窗洞 Y 43.0…45.2，z 1.10…2.40
box("正厅_西墙_南段", ZX0 - ZW, ZX0, ZY0, 43.0, ZF, ZH, M_WALL, C_ZT)
box("正厅_西墙_窗下", ZX0 - ZW, ZX0, 43.0, 45.2, ZF, 1.10, M_WALL, C_ZT)
box("正厅_西墙_窗上", ZX0 - ZW, ZX0, 43.0, 45.2, 2.40, ZH, M_WALL, C_ZT)
box("正厅_西墙_北段", ZX0 - ZW, ZX0, 45.2, ZY1, ZF, ZH, M_WALL, C_ZT)
# 东墙：窗洞 Y 42.6…44.8，z 1.10…2.40
box("正厅_东墙_南段", ZX1, ZX1 + ZW, ZY0, 42.6, ZF, ZH, M_WALL, C_ZT)
box("正厅_东墙_窗下", ZX1, ZX1 + ZW, 42.6, 44.8, ZF, 1.10, M_WALL, C_ZT)
box("正厅_东墙_窗上", ZX1, ZX1 + ZW, 42.6, 44.8, 2.40, ZH, M_WALL, C_ZT)
box("正厅_东墙_北段", ZX1, ZX1 + ZW, 44.8, ZY1, ZF, ZH, M_WALL, C_ZT)
box("正厅_西窗示意", ZX0 - ZW + 0.03, ZX0 - ZW + 0.06, 43.0, 45.2, 1.10, 2.40, M_WIN, C_ZT)
box("正厅_东窗示意", ZX1 + ZW - 0.06, ZX1 + ZW - 0.03, 42.6, 44.8, 1.10, 2.40, M_WIN, C_ZT)
# 主位台（老夫人坐位）：Y 46.2…48.4，高 0.20（z 0.25…0.45）
box("正厅_主位台", -32.4, -29.6, 46.2, 48.4, ZF, 0.45, M_PLAT, C_ZT)
box("正厅_主位座", -31.3, -30.7, 47.0, 47.9, 0.45, 0.95, M_WOOD, C_ZT)
# v2 新增：主位案（台面上、主位座前；EP08「茶盏按在案上」）
box("正厅_主位案", -31.55, -30.45, 46.30, 46.95, 0.45, 0.80, M_WOOD, C_ZT)
# 席次：张生客席（东侧、坐东朝西）；莺莺席（西侧、坐西朝东）
box("正厅_张生席垫", -29.4, -28.2, 42.9, 44.5, ZF, ZF + 0.05, M_MAT, C_ZT)
box("正厅_张生席案", -30.4, -29.6, 43.2, 44.2, ZF, 0.72, M_WOOD, C_ZT)
box("正厅_莺莺席垫", -33.8, -32.6, 42.9, 44.5, ZF, ZF + 0.05, M_MAT, C_ZT)
box("正厅_莺莺席案", -32.0, -31.2, 43.2, 44.2, ZF, 0.72, M_WOOD, C_ZT)
box("正厅_酒壶位", -29.75, -29.55, 45.4, 45.6, 0.45, 0.78, M_DOOR, C_ZT)
# ---- v2 正厅屋架（封顶）：阑额 → 梁 → 檩 → 椽 → 望板 ----
box("正厅_阑额_西", ZX0, ZX0 + 0.22, ZY0, ZY1, 3.45, 3.85, M_BEAM, C_ROOF)
box("正厅_阑额_东", ZX1 - 0.22, ZX1, ZY0, ZY1, 3.45, 3.85, M_BEAM, C_ROOF)
box("正厅_阑额_南", ZX0, ZX1, ZY0, ZY0 + 0.22, 3.45, 3.85, M_BEAM, C_ROOF)
box("正厅_阑额_北", ZX0, ZX1, ZY1 - 0.22, ZY1, 3.45, 3.85, M_BEAM, C_ROOF)
for _x in (-34.4, -31.0, -27.6):
    box("正厅_梁_%.1f" % _x, _x - 0.16, _x + 0.16, ZY0, ZY1, 3.85, 4.25, M_BEAM, C_ROOF)
for _y in (41.10, 42.95, 44.80, 46.65, 48.50):
    box("正厅_檩_%.2f" % _y, ZX0, ZX1, _y - 0.10, _y + 0.10, 4.25, 4.48, M_BEAM, C_ROOF)
_n = 0
_x = ZX0 + 0.25
while _x < ZX1 - 0.2:
    _n += 1
    box("正厅_椽_%02d" % _n, _x - 0.04, _x + 0.04, ZY0, ZY1, 4.48, 4.60, M_BEAM, C_ROOF)
    _x += 0.42
box("正厅_望板", ZX0 - 0.4, ZX1 + 0.4, ZY0 - 0.4, ZY1 + 0.4, 4.60, 4.72, M_CEIL, C_ROOF)

# ============================================================
# 2 内室（莺莺入厅方向，北侧）：X -34.0…-28.0，Y 48.8…52.0；v2 封顶
# ============================================================
ZSH = 3.45
plane("内室_地面", -34.0, -28.0, ZY1, 52.0, ZF, M_FLOOR, C_ZS)
box("内室_西墙", -34.4, -34.0, ZY1, 52.0, ZF, ZSH, M_WALL, C_ZS)
box("内室_东墙", -28.0, -27.6, ZY1, 52.0, ZF, ZSH, M_WALL, C_ZS)
box("内室_北墙", -34.4, -27.6, 52.0, 52.4, ZF, ZSH, M_WALL, C_ZS)
box("内室_屏位", -32.2, -29.8, 51.4, 51.6, ZF, 1.75, M_WOOD, C_ZS)
for _x in (-32.3, -30.9, -29.5):
    box("内室_梁_%.1f" % _x, _x - 0.10, _x + 0.10, ZY1, 52.0, ZSH - 0.22, ZSH, M_BEAM, C_ROOF)
box("内室_望板", -34.4, -27.6, ZY1, 52.4, ZSH, ZSH + 0.12, M_CEIL, C_ROOF)

# ============================================================
# 3 书院廊下：正厅南侧檐廊 X -36.0…-26.0，Y 37.4…40.4；v2 补西端墙＋书房门＋院墙
# ============================================================
plane("廊下_地面", -36.0, -26.0, 37.4, 40.4, 0.05, M_PLAT, C_LX)
for i, cx in enumerate([-35.6, -33.2, -30.8, -28.4, -26.4], 1):
    cyll("廊下_柱_%d" % i, cx, 37.65, 0.05, 3.0, 0.16, M_COL, C_LX, 14)
box("廊下_檐口", -36.4, -25.6, 37.2, 40.5, 3.05, 3.18, M_ROOF, C_LX)
box("廊下_台阶下", -32.2, -29.8, 40.4, 40.8, 0.0, 0.13, M_PLAT, C_LX)
box("廊下_台阶上", -32.2, -29.8, 40.4, 40.8, 0.13, 0.25, M_PLAT, C_LX)
# 琴囊案（EP08 S04 琴囊搁案上，未起琴声）
box("廊下_琴囊案", -27.8, -26.6, 38.4, 39.4, 0.05, 0.72, M_WOOD, C_LX)
box("廊下_琴囊", -27.55, -26.85, 38.55, 39.25, 0.72, 0.92, M_LUTE, C_LX)
# v2 西端墙＋书房门（08-05「引往书房方向」的落点）
box("廊下_西端墙", -36.4, -36.0, 37.4, 40.4, 0.05, 3.05, M_WALL, C_LX)
box("廊下_书房门", -36.02, -35.96, 38.30, 39.20, 0.05, 2.25, M_DOOR, C_LX)
# v2 院地＋院墙（南侧；镜头向左看见的院子）
plane("廊下_院地", -38.0, -24.0, 28.0, 37.4, 0.02, M_PLAT, C_LX)
box("廊下_院墙", -38.0, -24.0, 28.0, 28.35, 0.0, 2.2, M_WALL, C_LX)
box("廊下_院墙西", -38.0, -37.65, 28.0, 37.4, 0.0, 2.2, M_WALL, C_LX)
box("廊下_院墙东", -24.35, -24.0, 28.0, 37.4, 0.0, 2.2, M_WALL, C_LX)

# ============================================================
# 4 崔寓闺房：内净 5.2 × 5.0，地面 z=0.25；v2 墙高 3.25→3.80（到椽底）
# ============================================================
GX0, GX1, GY0, GY1 = -51.2, -46.0, 20.4, 25.4
GF, GW, GH = 0.25, 0.40, 3.80
plane("闺房_地面", GX0, GX1, GY0, GY1, GF, M_FLOOR, C_GF)
box("闺房_台基", GX0 - 0.5, GX1 + 0.5, GY0 - 0.5, GY1 + 0.5, 0, GF, M_PLAT, C_GF)
box("闺房_南墙", GX0 - GW, GX1 + GW, GY0 - GW, GY0, GF, GH, M_WALL, C_GF)
box("闺房_北墙", GX0 - GW, GX1 + GW, GY1, GY1 + GW, GF, GH, M_WALL, C_GF)
# 东墙：门洞 Y 22.4…23.3（0.9 宽），高 2.2（z 0.25…2.45）
box("闺房_东墙_南段", GX1, GX1 + GW, GY0, 22.4, GF, GH, M_WALL, C_GF)
box("闺房_东墙_门楣", GX1, GX1 + GW, 22.4, 23.3, 2.45, GH, M_WALL, C_GF)
box("闺房_东墙_北段", GX1, GX1 + GW, 23.3, GY1, GF, GH, M_WALL, C_GF)
# 西墙：窗洞 Y 22.3…24.1，z 0.90…2.10
box("闺房_西墙_南段", GX0 - GW, GX0, GY0, 22.3, GF, GH, M_WALL, C_GF)
box("闺房_西墙_窗下", GX0 - GW, GX0, 22.3, 24.1, GF, 0.90, M_WALL, C_GF)
box("闺房_西墙_窗上", GX0 - GW, GX0, 22.3, 24.1, 2.10, GH, M_WALL, C_GF)
box("闺房_西墙_北段", GX0 - GW, GX0, 24.1, GY1, GF, GH, M_WALL, C_GF)
box("闺房_西窗示意", GX0 - GW + 0.03, GX0 - GW + 0.06, 22.3, 24.1, 0.90, 2.10, M_WIN, C_GF)
# 榻（西窗下）、妆台（东北角）、圆凳、衣桁
box("闺房_榻", GX0, GX0 + 1.0, 21.6, 23.8, GF, 0.72, M_WOOD, C_GF)
box("闺房_榻帐架", GX0 + 0.02, GX0 + 0.10, 21.6, 21.7, 0.72, 2.05, M_WOOD, C_GF)
box("闺房_妆台", -47.8, -46.6, 23.8, 25.0, GF, 0.98, M_WOOD, C_GF)
box("闺房_妆镜", -47.5, -46.9, 24.85, 24.92, 0.98, 1.72, M_WIN, C_GF)
cyll("闺房_圆凳", -48.6, 23.4, GF, 0.46, 0.22, M_WOOD, C_GF, 14)
box("闺房_衣桁", -48.9, -47.2, 25.1, 25.2, GF, 1.85, M_WOOD, C_GF)
# ---- v2 闺房屋架（封顶） ----
box("闺房_阑额_西", GX0, GX0 + 0.20, GY0, GY1, 3.05, 3.25, M_BEAM, C_ROOF)
box("闺房_阑额_东", GX1 - 0.20, GX1, GY0, GY1, 3.05, 3.25, M_BEAM, C_ROOF)
box("闺房_阑额_南", GX0, GX1, GY0, GY0 + 0.20, 3.05, 3.25, M_BEAM, C_ROOF)
box("闺房_阑额_北", GX0, GX1, GY1 - 0.20, GY1, 3.05, 3.25, M_BEAM, C_ROOF)
for _y in (21.20, 22.90, 24.60):
    box("闺房_梁_%.1f" % _y, GX0, GX1, _y - 0.14, _y + 0.14, 3.25, 3.52, M_BEAM, C_ROOF)
for _x in (-50.90, -49.75, -48.60, -47.45, -46.30):
    box("闺房_檩_%.2f" % _x, _x - 0.09, _x + 0.09, GY0, GY1, 3.52, 3.70, M_BEAM, C_ROOF)
_n = 0
_y = GY0 + 0.22
while _y < GY1 - 0.15:
    _n += 1
    box("闺房_椽_%02d" % _n, GX0, GX1, _y - 0.035, _y + 0.035, 3.70, 3.80, M_BEAM, C_ROOF)
    _y += 0.40
box("闺房_望板", GX0 - 0.4, GX1 + 0.4, GY0 - 0.4, GY1 + 0.4, 3.80, 3.92, M_CEIL, C_ROOF)

# ============================================================
# 5 闺房门前廊道：X -46.0…-26.0，Y 21.6…23.9；v2 补北墙＋院地＋院墙
# ============================================================
plane("廊道_地面", -46.0, -26.0, 21.6, 23.9, 0.05, M_PLAT, C_LD)
for i, cx in enumerate([-45.4, -41.4, -37.4, -33.4, -29.4], 1):
    cyll("廊道_柱_%d" % i, cx, 21.85, 0.05, 2.9, 0.15, M_COL, C_LD, 12)
box("廊道_檐口", -46.4, -25.6, 21.5, 24.0, 2.95, 3.07, M_ROOF, C_LD)
# v2 北墙（廊道内侧实墙，05-02 望门时在镜头右侧）
box("廊道_北墙", -45.6, -26.0, 23.9, 24.3, 0.05, 2.95, M_WALL, C_LD)
# v2 院地＋院墙（南侧，镜头左侧）
plane("廊道_院地", -48.0, -24.0, 12.0, 21.6, 0.02, M_PLAT, C_LD)
box("廊道_院墙", -48.0, -24.0, 12.0, 12.35, 0.0, 2.2, M_WALL, C_LD)
box("廊道_院墙西", -48.0, -47.65, 12.0, 21.6, 0.0, 2.2, M_WALL, C_LD)

# ============================================================
# 6 标记：落点净空／廊下轴点
# ============================================================
plane("标记_正厅厅心", -31.8, -30.2, 44.8, 46.0, ZF + 0.012, M_MARK, C_MARK)
plane("标记_廊下琴案前", -29.6, -28.0, 38.4, 39.6, 0.06, M_MARK, C_MARK)

# ============================================================
# 7 人物比例柱（仅调度态；截面半径 0.22）
# ============================================================
P05 = [
    ("05_莺莺_榻边", -49.9, 22.7, ZF, 1.64),
    ("05_莺莺_门内", -47.6, 22.85, ZF, 1.64),
    ("05_红娘_门内", -46.9, 23.0, ZF, 1.56),
]
P08 = [
    ("08_老夫人_主位", -31.0, 47.45, 0.95, 1.62),
    ("08_张生_客席", -28.8, 43.7, ZF + 0.05, 1.78),
    ("08_莺莺_席", -33.2, 43.7, ZF + 0.05, 1.64),
    ("08_莺莺_内室门口", -31.1, 48.4, ZF, 1.64),
    ("08_红娘_夫人侧", -29.2, 46.2, ZF, 1.56),
    ("08_张生_廊下", -30.6, 38.8, 0.05, 1.78),
    ("08_红娘_廊下", -29.8, 39.1, 0.05, 1.56),
]
for n, x, y, z0, h in P05:
    cyll(n, x, y, z0, h, 0.22, M_PEOPLE, C_P05, 18)
for n, x, y, z0, h in P08:
    cyll(n, x, y, z0, h, 0.22, M_PEOPLE, C_P08, 18)

# ============================================================
# 8 机位（v2：05-02 改望门；08-02 主位反打北移入内室门口；新增 08-04 席次对坐）
# ============================================================
def make_cam(name, loc, target, lens=None, ortho=None, tag=None):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.lens = lens or 28
    cd.clip_end = 1000
    ob = bpy.data.objects.new(name, cd); C_CAM.objects.link(ob)
    ob.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    ob["ep_tag"] = tag or ""
    return ob

CAMS = [
    ("CAM_05S01_闺房_门内视", (-46.55, 22.85, 1.55), (-50.8, 22.6, 1.15), 22, None, "05"),
    ("CAM_05S01_闺房_榻侧反打", (-50.4, 23.6, 1.50), (-46.4, 22.7, 1.25), 22, None, "05"),
    ("CAM_05S02_廊道_望闺房门", (-42.4, 22.70, 1.50), (-46.0, 22.85, 1.25), 24, None, "05"),
    ("CAM_08S01_正厅_南门入视", (-31.1, 40.1, 1.55), (-31.0, 47.9, 1.25), 22, None, "08"),
    ("CAM_08S01_正厅_主位反打", (-30.58, 49.00, 1.78), (-30.95, 42.00, 1.08), 22, None, "08"),
    ("CAM_08S02_正厅_东南斜视", (-27.2, 41.6, 1.95), (-32.6, 45.2, 1.15), 22, None, "08"),
    ("CAM_08S03_正厅_席次对坐", (-29.85, 41.05, 1.22), (-29.95, 43.70, 1.00), 32, None, "08"),
    ("CAM_08S04_廊下_东向西", (-25.4, 39.55, 1.55), (-34.2, 38.75, 1.15), 22, None, "08"),
    ("CAM_T4_正厅俯视", (-31.0, 44.8, 60.0), (-31.0, 44.8, 0.0), None, 16.0, "08"),
    ("CAM_T4_闺房俯视", (-48.6, 23.0, 60.0), (-48.6, 23.0, 0.0), None, 9.0, "05"),
]
cams = [make_cam(*c) for c in CAMS]

# ============================================================
# 9 落盘
# ============================================================
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("SAVED:", OUT_BLEND)

# ============================================================
# 10 渲染：Workbench 结构底图；每机位两态（结构＝无人，调度＝比例柱）
#     俯视机位隐藏屋架（否则只能看见屋顶）
# ============================================================
for m in bpy.data.materials:
    if m.use_nodes:
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            m.diffuse_color = bsdf.inputs["Base Color"].default_value

scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
for k, v in [
    ("light", 'STUDIO'), ("color_type", 'MATERIAL'),
    ("show_cavity", True), ("cavity_type", 'BOTH'),
    ("cavity_ridge_factor", 1.6), ("cavity_valley_factor", 1.6),
    ("show_shadows", True), ("show_object_outline", True),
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
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 1344
scene.render.resolution_y = 756
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'

def set_people(show_tag):
    C_P05.hide_render = (show_tag != "05")
    C_P08.hide_render = (show_tag != "08")
    for ob in list(C_P05.objects) + list(C_P08.objects):
        ob.hide_render = (show_tag is None)

log = []
for cam in cams:
    scene.camera = cam
    tag = cam["ep_tag"]
    top = ("俯视" in cam.name)
    C_ROOF.hide_render = top
    for mode, t in (("结构", None), ("调度", tag)):
        set_people(t)
        C_MARK.hide_render = (t is None)
        fn = "T4_%s_%s.png" % (mode, cam.name)
        scene.render.filepath = os.path.join(OUT_DIR, fn)
        bpy.ops.render.render(write_still=True)
        log.append("%s %s ep_tag=%s roof=%s" % (mode, cam.name, tag, "hidden" if top else "shown"))
        print("RENDERED:", fn)

with open(os.path.join(OUT_DIR, "_render_log.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(log) + "\n")
print("T4v2_DONE cams=%d renders=%d" % (len(cams), len(log)))
