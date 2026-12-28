# -*- coding: utf-8 -*-
"""C3-T6 · EP01 S04/S05 外景灰盒（山门—甬道—回廊—佛殿前廊—庭院）v1
- 账本内首份「山门至廊下」体量：补 A3 判档里缺的 M1／M2／M4 机位所在的几何（T3 只有殿内）
- 尺度沿用 C3_场景锚点_佛殿_v3（殿身 40×24、台基 47×34、台基面 z=1.5、脊 25、踏跺 3 级 7m）；
  山门／甬道间距沿用 T0 沙盘（山门内面 y≈-36、甬道 6m 宽、寺墙内 104m 宽）
- 坐标：X 东(+)/西(-)，Y 北(+)/南(-)，Z 上；y=0 为佛殿南墙，y=-4 为前檐柱列（前廊 4m 深）
- 只建体块，不做斗拱/重檐/雕花；材质只给灰盒色（不追求母版材质）
- 输出：C3_T6_普救寺山门至廊下_EP01灰盒_v1.blend（存盘）
用法: blender -b -P C3_T6_build_EP01_山门至廊下灰盒.py
"""
import bpy, bmesh, math, os
from mathutils import Matrix, Vector

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
OUT_BLEND = os.path.join(BASE, "C3_T6_普救寺山门至廊下_EP01灰盒_v2.blend")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

MAT_COL = {
    '台基': (0.76, 0.75, 0.72),
    '地面': (0.66, 0.67, 0.66),
    '墙体': (0.80, 0.76, 0.68),
    '朱红柱': (0.55, 0.20, 0.14),
    '朱红门窗': (0.48, 0.17, 0.12),
    '屋顶': (0.36, 0.35, 0.33),
    '梁架木': (0.45, 0.33, 0.22),
    '红墙': (0.55, 0.16, 0.12),
    '石作': (0.72, 0.72, 0.70),
    '铜器': (0.35, 0.30, 0.20),
    '柏树': (0.20, 0.30, 0.18),
    '梨树花': (0.96, 0.92, 0.90),
    '树干': (0.30, 0.24, 0.18),
    '灰砖塔': (0.62, 0.62, 0.60),
    '窗洞示意': (0.55, 0.72, 0.85),
    '垂柳': (0.56, 0.62, 0.30),
}
_mats = {}


def mat(name):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new('T6_' + name)
    m.use_nodes = True
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            n.inputs['Base Color'].default_value = (*MAT_COL[name], 1)
            n.inputs['Roughness'].default_value = 0.85
    m.diffuse_color = (*MAT_COL[name], 1)
    _mats[name] = m
    return m


COLL = {}


def coll(name):
    if name not in COLL:
        c = bpy.data.collections.new(name)
        scene.collection.children.link(c)
        COLL[name] = c
    return COLL[name]


def new_obj(name, bm, matname, cname):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    me.materials.append(mat(matname))
    coll(cname).objects.link(ob)
    return ob


def box(name, x0, x1, y0, y1, z0, z1, matname, cname):
    bm = bmesh.new()
    M = Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    return new_obj(name, bm, matname, cname)


def cyl(name, cx, cy, r0, r1, z0, z1, matname, cname, segs=18):
    bm = bmesh.new()
    M = Matrix.Translation((cx, cy, (z0 + z1) / 2))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r0, radius2=r1, depth=(z1 - z0), matrix=M)
    return new_obj(name, bm, matname, cname)


def ball(name, cx, cy, cz, rx, ry, rz, matname, cname):
    bm = bmesh.new()
    M = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((rx, ry, rz, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0, matrix=M)
    return new_obj(name, bm, matname, cname)


def hip_roof(name, x0, x1, y0, y1, ze, zr, ry0, ry1, matname, cname):
    """庑殿：底矩形 + 脊线（沿 Y）"""
    vs = [(x0, y0, ze), (x1, y0, ze), (x1, y1, ze), (x0, y1, ze), (0, ry0, zr), (0, ry1, zr)]
    fs = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (0, 1, 2, 3)]
    bm = bmesh.new()
    vsb = [bm.verts.new(v) for v in vs]
    for f in fs:
        bm.faces.new([vsb[i] for i in f])
    bm.normal_update()
    return new_obj(name, bm, matname, cname)


def gable_roof(name, x0, x1, y0, y1, ze, zr, matname, cname):
    """双坡：脊线沿 Y、在中线"""
    xc = (x0 + x1) / 2
    vs = [(x0, y0, ze), (x1, y0, ze), (x1, y1, ze), (x0, y1, ze), (xc, y0, zr), (xc, y1, zr)]
    fs = [(0, 1, 4), (2, 3, 5), (0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 2, 3)]
    bm = bmesh.new()
    vsb = [bm.verts.new(v) for v in vs]
    for f in fs:
        bm.faces.new([vsb[i] for i in f])
    bm.normal_update()
    return new_obj(name, bm, matname, cname)


# ============ 1 地面与围墙 ============
C = 'T6_地面'
box("T6_大地面", -70, 70, -52, 36, -0.15, 0.0, '地面', C)
box("T6_甬道石板", -3.0, 3.0, -36.5, -8.0, 0.0, 0.08, '台基', C)
box("T6_院落石板", -23.5, 23.5, -36.5, -8.0, 0.0, 0.04, '台基', C)

C = 'T6_寺墙'
box("T6_寺墙_南西", -52, -10, -38.4, -37.8, 0, 3.2, '红墙', C)
box("T6_寺墙_南东", 10, 52, -38.4, -37.8, 0, 3.2, '红墙', C)
box("T6_寺墙_东", 52, 52.6, -38.4, 33, 0, 3.2, '红墙', C)
box("T6_寺墙_西", -52.6, -52, -38.4, 33, 0, 3.2, '红墙', C)
box("T6_寺墙_北", -52.6, 52.6, 33, 33.6, 0, 3.2, '红墙', C)

# ============ 2 山门（重檐感不做，单檐体块） ============
C = 'T6_山门'
box("T6_山门_台基", -10.5, 10.5, -43.8, -35.0, 0, 0.6, '台基', C)
box("T6_山门_身_西", -8.0, -2.4, -42.0, -36.5, 0.6, 6.6, '墙体', C)
box("T6_山门_身_东", 2.4, 8.0, -42.0, -36.5, 0.6, 6.6, '墙体', C)
box("T6_山门_门楣", -2.4, 2.4, -42.0, -36.5, 5.4, 6.6, '墙体', C)
box("T6_山门_柱_西", -2.8, -2.3, -42.1, -36.4, 0.6, 5.4, '朱红柱', C)
box("T6_山门_柱_东", 2.3, 2.8, -42.1, -36.4, 0.6, 5.4, '朱红柱', C)
box("T6_山门_额枋", -2.9, 2.9, -42.1, -36.4, 5.3, 5.75, '梁架木', C)
box("T6_山门_门槛", -2.3, 2.3, -39.5, -39.2, 0.6, 0.85, '石作', C)
box("T6_山门_檐枋", -8.6, 8.6, -42.4, -36.1, 6.2, 6.8, '梁架木', C)
hip_roof("T6_山门_顶", -10.8, 10.8, -44.0, -34.6, 6.8, 10.8, -41.6, -37.0, '屋顶', C)

# ============ 3 两侧回廊（x=±11.5..±16.5，y=-35..-5） ============
C = 'T6_回廊'
for sgn, tag in ((-1, '西'), (1, '东')):
    xin, xout = sgn * 11.6, sgn * 16.4
    xa, xb = min(xin, xout), max(xin, xout)
    box("T6_回廊%s_台基" % tag, xa, xb, -35.0, -5.0, 0, 0.45, '台基', C)
    # 内柱列（朝 甬道 一侧）
    n = 9
    for i in range(n):
        y = -34.0 + i * 3.6
        cyl("T6_回廊%s_内柱_%02d" % (tag, i), xin, y, 0.26, 0.24, 0.45, 3.9, '朱红柱', C, segs=14)
    # 外柱列（朝 寺墙 一侧）
    for i in range(n):
        y = -34.0 + i * 3.6
        cyl("T6_回廊%s_外柱_%02d" % (tag, i), xout, y, 0.26, 0.24, 0.45, 3.9, '朱红柱', C, segs=14)
    # 檐枋
    box("T6_回廊%s_檐枋_内" % tag, xin - 0.16, xin + 0.16, -35.0, -5.0, 3.7, 4.1, '梁架木', C)
    box("T6_回廊%s_檐枋_外" % tag, xout - 0.16, xout + 0.16, -35.0, -5.0, 3.7, 4.1, '梁架木', C)
    # 双坡顶（脊沿 y，在廊中线）
    gable_roof("T6_回廊%s_顶" % tag, xa - 0.9, xb + 0.9, -35.6, -4.4, 4.0, 5.2, '屋顶', C)
    # 外檐矮墙（红墙下段示意，便于分辨内外）
    box("T6_回廊%s_外栏墙" % tag, xout - sgn * 0.0 - 0.12, xout + sgn * 0.0 + 0.12, -35.0, -5.0, 0.45, 1.25, '墙体', C)

# ============ 4 佛殿外部体量（T3 同尺度） ============
C = 'T6_佛殿'
box("T6_殿_台基", -23.5, 23.5, -4.0, 30.0, 0, 1.5, '台基', C)
# 踏跺 3 级（x ±3.5，y -8..-4）
box("T6_殿_踏跺_1", -3.5, 3.5, -6.7, -4.0, 0, 0.5, '台基', C)
box("T6_殿_踏跺_2", -3.5, 3.5, -6.7, -4.0, 0, 1.0, '台基', C)
box("T6_殿_踏跺_3", -3.5, 3.5, -5.4, -4.0, 0, 1.5, '台基', C)
# 殿身墙（外皮 x±20, y0..28；墙高到檐下 14）
box("T6_殿_南墙_西", -20.0, -2.2, 0.0, 0.5, 1.5, 14.0, '墙体', C)
box("T6_殿_南墙_东", 2.2, 20.0, 0.0, 0.5, 1.5, 14.0, '墙体', C)
box("T6_殿_南墙_门楣", -2.2, 2.2, 0.0, 0.5, 7.0, 14.0, '墙体', C)
box("T6_殿_北墙", -20.0, 20.0, 27.5, 28.0, 1.5, 14.0, '墙体', C)
box("T6_殿_西墙", -20.5, -20.0, 0.0, 28.0, 1.5, 14.0, '墙体', C)
box("T6_殿_东墙", 20.0, 20.5, 0.0, 28.0, 1.5, 14.0, '墙体', C)
# 南立面 格子门窗示意（朱红，落于南墙外皮）
box("T6_殿_槛窗_西", -19.0, -3.2, -0.10, 0.0, 1.5, 7.0, '朱红门窗', C)
box("T6_殿_槛窗_东", 3.2, 19.0, -0.10, 0.0, 1.5, 7.0, '朱红门窗', C)
box("T6_殿_槛窗_西上", -19.0, -3.2, -0.10, 0.0, 9.0, 12.6, '朱红门窗', C)
box("T6_殿_槛窗_东上", 3.2, 19.0, -0.10, 0.0, 9.0, 12.6, '朱红门窗', C)
# 前檐柱列（x -20..20 每 4m，y=-4.0，z 1.5..14）
for i in range(11):
    x = -20.0 + i * 4.0
    cyl("T6_殿_檐柱_%02d" % i, x, -4.0, 0.36, 0.32, 1.5, 14.0, '朱红柱', C, segs=16)
# 柱础
for i in range(11):
    x = -20.0 + i * 4.0
    cyl("T6_殿_柱础_%02d" % i, x, -4.0, 0.55, 0.50, 1.5, 1.85, '石作', C, segs=16)
# 檐枋 + 斗拱带（简化成两道横带）
box("T6_殿_檐枋", -23.2, 23.2, -4.45, -3.55, 12.8, 14.0, '梁架木', C)
box("T6_殿_斗拱带", -23.6, 23.6, -4.7, -3.3, 13.2, 14.2, '梁架木', C)
# 屋顶（庑殿，底 x±25.5 y -7..32，z 14.2，脊 z 25）
hip_roof("T6_殿_顶", -25.5, 25.5, -7.0, 32.0, 14.2, 25.0, 6.0, 25.0, '屋顶', C)

# ============ 5 庭院陈设：香炉／石灯／古柏／石栏／梨树 ============
C = 'T6_庭院'
# 铜香炉（中轴 y=-17）
cyl("T6_香炉_座", 0, -17.0, 1.05, 1.0, 0.04, 0.30, '石作', C, segs=20)
cyl("T6_香炉_腹", 0, -17.0, 0.80, 0.86, 0.30, 1.20, '铜器', C, segs=20)
cyl("T6_香炉_口", 0, -17.0, 0.90, 0.92, 1.20, 1.42, '铜器', C, segs=20)
# 石灯 4 座
for i, (sx, sy) in enumerate([(-5.4, -11.5), (5.4, -11.5), (-5.8, -22.5), (5.8, -22.5)]):
    box("T6_石灯%d_座" % i, sx - 0.4, sx + 0.4, sy - 0.4, sy + 0.4, 0.04, 0.5, '石作', C)
    cyl("T6_石灯%d_柱" % i, sx, sy, 0.15, 0.14, 0.5, 1.7, '石作', C, segs=12)
    box("T6_石灯%d_龛" % i, sx - 0.32, sx + 0.32, sy - 0.32, sy + 0.32, 1.7, 2.15, '石作', C)
    cyl("T6_石灯%d_顶" % i, sx, sy, 0.45, 0.05, 2.15, 2.5, '石作', C, segs=8)
# 古柏（树干 + 三层锥形冠）
for i, (sx, sy, h) in enumerate([(-9.6, -10.6, 9.5), (9.4, -11.2, 10.5), (-11.5, -27.0, 9.0), (11.2, -26.2, 9.5), (-16.5, -20.0, 8.5), (17.2, -22.0, 9.0)]):
    cyl("T6_柏%d_干" % i, sx, sy, 0.38, 0.28, 0.04, h * 0.45, '树干', C, segs=12)
    for k, (rz, rr) in enumerate([(h * 0.40, 2.6), (h * 0.62, 2.1), (h * 0.85, 1.35)]):
        cyl("T6_柏%d_冠%d" % (i, k), sx, sy, rr, 0.25, rz, rz + h * 0.30, '柏树', C, segs=12)
# 石栏（踏跺两侧，沿 y=-8）
for sgn in (-1, 1):
    x0, x1 = (4.2, 22.0) if sgn > 0 else (-22.0, -4.2)
    box("T6_石栏_栏杆%d" % sgn, min(x0, x1), max(x0, x1), -8.08, -7.92, 0.62, 0.84, '石作', C)
    n = 8
    for i in range(n + 1):
        px = x0 + (x1 - x0) * i / n
        box("T6_石栏_望柱%d_%02d" % (sgn, i), px - 0.11, px + 0.11, -8.1, -7.9, 0.04, 0.98, '石作', C)
# 梨树（S05 廊下望庭院，西南方位）
LX, LY = -13.5, -12.5
cyl("T6_梨树_干", LX, LY, 0.34, 0.22, 0.04, 3.1, '树干', C, segs=12)
ball("T6_梨树_冠1", LX, LY, 4.6, 2.7, 2.7, 1.9, '梨树花', C)
ball("T6_梨树_冠2", LX - 1.4, LY + 0.9, 5.2, 1.9, 1.9, 1.4, '梨树花', C)
ball("T6_梨树_冠3", LX + 1.5, LY - 0.8, 5.0, 1.8, 1.8, 1.3, '梨树花', C)

# ============ 6 钟楼（东侧）＋ 舍利塔（西北远） ============
C = 'T6_钟楼'
box("T6_钟楼_座", 22.0, 30.0, -17.0, -9.0, 0, 5.2, '台基', C)
box("T6_钟楼_身", 23.0, 29.0, -16.0, -10.0, 5.2, 6.0, '墙体', C)
for i, (px, py) in enumerate([(23.2, -15.8), (28.8, -15.8), (28.8, -10.2), (23.2, -10.2)]):
    cyl("T6_钟楼_柱%d" % i, px, py, 0.24, 0.22, 6.0, 10.2, '朱红柱', C, segs=12)
box("T6_钟楼_檐枋", 22.8, 29.2, -16.2, -9.8, 9.8, 10.4, '梁架木', C)
hip_roof("T6_钟楼_顶", 21.6, 30.4, -17.6, -8.4, 10.4, 13.6, -14.5, -11.5, '屋顶', C)

C = 'T6_舍利塔'
tx, ty = -33.0, 14.0
box("T6_塔_座", tx - 5.0, tx + 5.0, ty - 5.0, ty + 5.0, 0, 2.0, '灰砖塔', C)
z = 2.0
w = 4.4
h = 3.2
for i in range(7):
    box("T6_塔_身%d" % i, tx - w, tx + w, ty - w, ty + w, z, z + h, '灰砖塔', C)
    box("T6_塔_檐%d" % i, tx - w - 0.6, tx + w + 0.6, ty - w - 0.6, ty + w + 0.6, z + h, z + h + 0.35, '屋顶', C)
    z += h + 0.35
    w *= 0.82
    h *= 0.90
cyl("T6_塔_刹", tx, ty, 0.5, 0.06, z, z + 4.5, '灰盒塔' if False else '灰砖塔', C, segs=8)

# ============ 6b 垂杨 ×2（2026-12-25 00:1x v2 增；S05-C12／S04 廊下各镜背景）============
# 位置：西寺墙（x −52.6..−52，高 3.2）外两株（x −56），树冠高 11.5，垂条越墙顶
# 依据：D3 第二批 S05-C12「a weeping willow whose branches hang over the court wall / the willow beyond the wall in full light」
C = 'T6_垂杨'


def willow(x, y, h, tag):
    cyl("T6_垂杨%s_干" % tag, x, y, 0.50, 0.28, 0.04, h * 0.42, '树干', C, segs=12)
    ball("T6_垂杨%s_冠1" % tag, x, y, h * 0.80, 3.0, 3.0, 1.5, '垂柳', C)
    for k, (dx, dy, dz) in enumerate([(1.9, 0.6, 0.86), (-1.8, 0.9, 0.86), (0.5, -1.9, 0.85), (-1.2, -1.5, 0.87)]):
        ball("T6_垂杨%s_冠%d" % (tag, k + 2), x + dx, y + dy, h * dz, 1.7, 1.7, 1.15, '垂柳', C)
    # 垂条 30 条：自冠沿垂下，外圈越过墙顶（墙顶 3.2）
    for k in range(30):
        a = 2 * math.pi * k / 30 + 0.11 * (k % 3)
        r = 2.1 + 1.3 * ((k * 7) % 5) / 4.0
        zb = 3.45 + 0.85 * abs(math.sin(k * 1.31))
        cyl("T6_垂杨%s_条%02d" % (tag, k), x + r * math.cos(a), y + r * math.sin(a),
            0.30, 0.035, zb, h * (0.74 + 0.04 * (k % 3)), '垂柳', C, segs=7)


willow(-56.0, -2.5, 11.5, 'A')
willow(-56.0, -9.0, 11.0, 'B')

# ============ 6c 塔影投影体（2026-12-25 00:1x v2 增；只投影、对相机不可见）============
# 用途：S05-C16／M4b 等廊下西望各镜的「塔影横在廊下远段」——塔体自身不进任何画框（母版舍利塔仍在西北），
# 仅以 proxy 投影体给出与 B5 日光（az150°/alt35°）一致的落地影；相机不可见、只投阴影。
C = 'T6_塔影'
PX, PY = -7.26, -15.0
H_TIP = 21.5
box("T6_塔影_座", PX - 4.2, PX + 4.2, PY - 4.2, PY + 4.2, 0, 1.4, '灰砖塔', C)
z = 1.4
w = 3.4
hh = 2.5
for i in range(7):
    box("T6_塔影_身%d" % i, PX - w, PX + w, PY - w, PY + w, z, z + hh, '灰砖塔', C)
    z += hh
    w *= 0.82
    hh *= 0.9
cyl("T6_塔影_刹", PX, PY, 0.4, 0.06, z, z + (H_TIP - z), '灰砖塔', C, segs=8)
_shadow_only = []
for o in bpy.data.objects:
    if o.name.startswith("T6_塔影"):
        o.visible_camera = False
        o.visible_shadow = True
        _shadow_only.append(o)
print("T6_V2_SHADOW_ONLY", len(_shadow_only), "objects")

# ============ 7 日光与世界（EP01 上午：az 150°, alt 35°，与 T4 同口径） ============
sun_data = bpy.data.lights.new("太阳_日光", 'SUN')
sun = bpy.data.objects.new("太阳_日光", sun_data)
scene.collection.objects.link(sun)
az, alt = 150.0, 35.0
a, e = math.radians(az), math.radians(alt)
s = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
sun.rotation_euler = (-s).normalized().to_track_quat('-Z', 'Y').to_euler()
sun_data.energy = 5.0
sun_data.angle = math.radians(2.0)

world = bpy.data.worlds.new("T6_World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.62, 0.74, 0.92, 1.0)
bg.inputs[1].default_value = 0.55

scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as ex:
    print("LOOK_SKIP:", ex)
scene.view_settings.exposure = -0.55
scene.render.engine = 'BLENDER_EEVEE'
try:
    scene.eevee.taa_render_samples = 64
except Exception:
    pass
scene.render.resolution_x = 1344
scene.render.resolution_y = 756
scene.render.image_settings.file_format = 'PNG'

# 默认机位（渲染脚本会按 WM 清单重建；这里先存一组便于手工打开）
cd = bpy.data.cameras.new("CAM_T6_M1_山门内中轴仰视")
cam = bpy.data.objects.new("CAM_T6_M1_山门内中轴仰视", cd)
scene.collection.objects.link(cam)
cam.location = (0.5, -32.0, 1.62)
d = (Vector((0.0, -1.0, 7.2)) - Vector(cam.location)).normalized()
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 24.0
cam.data.sensor_width = 36.0
scene.camera = cam

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("T6_SAVED", OUT_BLEND, len(bpy.data.objects), "objs")
