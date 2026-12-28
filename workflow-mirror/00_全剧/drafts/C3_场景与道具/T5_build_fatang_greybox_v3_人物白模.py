# -*- coding: utf-8 -*-
"""C3 T5 法堂灰盒 v3 人物白模版（2026-12-23，L3 样板二：人物动作/落位用）
定位：WORKFLOW §11.2 L2「结构＋调度」轻灰盒（§11.3 必用清单「法堂阶上阶下」），spatial_refs 身份。
      只给 D1 图模型提供机位透视／门窗柱位／轴线／人尺度参照；不作画面母版、不进视频模型、不进 approved/。
坐标：法堂局部坐标（与 T3 佛殿同法），+X 东、+Y 北、+Z 上，单位米；
      中轴 X=0；Y=0 为台基南缘，南门内侧 Y≈1.4，北墙内侧 Y=12.6；台基顶／室内地面 z=0.6。
      面阔 16（X -8…8）、进深 12（Y 1…13）、台基 18.4×14、脊高见 T0（不建屋顶，剖视）。
尺度依据：C3_全寺空间与调度需求总表_v2 §5（法堂 Y80…92、台基 0.6、主位台 0.45）。
v2 相对 v1：只加屋架层（阑额／梁／檩／椽／望板，彻上明造），使机位不再看到「墙顶即天空」；
      墙、柱、台基、席垫、机位、人物柱位置与 v1 完全一致。结构模式额外隐藏地面标记色块。
"""
import bpy, math, os
from mathutils import Vector

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
OUT_BLEND = os.path.join(BASE, "C3_T5_法堂灰盒_v3_人物白模.blend")
OUT_DIR = os.path.join(BASE, "renders_T5_v3_人物白模")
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
M_COL    = mat("内柱", (0.62, 0.22, 0.16))
M_WIN    = mat("高窗示意", (0.55, 0.72, 0.85))
M_MAT    = mat("僧班席垫", (0.72, 0.60, 0.40))
M_MARK   = mat("落点净空", (0.92, 0.86, 0.20))
M_PEOPLE = mat("人形比例柱", (0.05, 0.30, 0.45))

C_FLOOR = bpy.data.collections.new("T5_地面");   scene.collection.children.link(C_FLOOR)
C_WALL  = bpy.data.collections.new("T5_墙与洞口"); scene.collection.children.link(C_WALL)
C_TAI   = bpy.data.collections.new("T5_主位台");  scene.collection.children.link(C_TAI)
C_BAN   = bpy.data.collections.new("T5_僧班席垫"); scene.collection.children.link(C_BAN)
C_MARK  = bpy.data.collections.new("T5_标记");   scene.collection.children.link(C_MARK)
C_CAM   = bpy.data.collections.new("T5_机位");   scene.collection.children.link(C_CAM)
C_P05   = bpy.data.collections.new("T5_人物_05"); scene.collection.children.link(C_P05)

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

F, W, H = 0.6, 0.4, 5.8  # v2：墙顶抬至椽底（v1 为 5.2），封住墙顶与屋架之间的天光缝
# ---------- 台基与室内地面：台基 X±9.2, Y 0…14；内净 X±7.6, Y 1.4…12.6 ----------
box("法堂_台基", -9.2, 9.2, 0.0, 14.0, 0.0, F, M_PLAT, C_FLOOR)
plane("法堂_室内地面", -7.6, 7.6, 1.4, 12.6, F, M_FLOOR, C_FLOOR)
# ---------- 南墙：中门洞 X -1.3…1.3，高 2.4（z 0.6…3.0） ----------
box("法堂_南墙_西段", -8.0, -1.3, 1.0, 1.4, F, H, M_WALL, C_WALL)
box("法堂_南墙_门楣", -1.3, 1.3, 1.0, 1.4, 3.0, H, M_WALL, C_WALL)
box("法堂_南墙_东段", 1.3, 8.0, 1.0, 1.4, F, H, M_WALL, C_WALL)
# ---------- 北墙 ----------
box("法堂_北墙", -8.0, 8.0, 12.6, 13.0, F, H, M_WALL, C_WALL)
# ---------- 西墙：高窗 Y 4.0…9.0，z 2.6…4.2 ----------
box("法堂_西墙_南段", -8.0, -7.6, 1.4, 4.0, F, H, M_WALL, C_WALL)
box("法堂_西墙_窗下", -8.0, -7.6, 4.0, 9.0, F, 2.6, M_WALL, C_WALL)
box("法堂_西墙_窗上", -8.0, -7.6, 4.0, 9.0, 4.2, H, M_WALL, C_WALL)
box("法堂_西墙_北段", -8.0, -7.6, 9.0, 12.6, F, H, M_WALL, C_WALL)
box("法堂_西高窗示意", -7.97, -7.94, 4.0, 9.0, 2.6, 4.2, M_WIN, C_WALL)
# ---------- 东墙：高窗 Y 4.0…9.0，z 2.6…4.2 ----------
box("法堂_东墙_南段", 7.6, 8.0, 1.4, 4.0, F, H, M_WALL, C_WALL)
box("法堂_东墙_窗下", 7.6, 8.0, 4.0, 9.0, F, 2.6, M_WALL, C_WALL)
box("法堂_东墙_窗上", 7.6, 8.0, 4.0, 9.0, 4.2, H, M_WALL, C_WALL)
box("法堂_东墙_北段", 7.6, 8.0, 9.0, 12.6, F, H, M_WALL, C_WALL)
box("法堂_东高窗示意", 7.94, 7.97, 4.0, 9.0, 2.6, 4.2, M_WIN, C_WALL)
# ---------- 内柱（前后两对，供纵深参照，不遮主位） ----------
for i, (cx, cy) in enumerate([(-6.4, 4.6), (6.4, 4.6), (-6.4, 8.8), (6.4, 8.8)], 1):
    cyll("法堂_内柱_%d" % i, cx, cy, F, 4.4, 0.18, M_COL, C_WALL, 14)
# ---------- 主位台：X±3.0，Y 9.6…12.4，高 0.45（z 0.6…1.05）；前两级踏跺 ----------
box("法堂_主位台", -3.0, 3.0, 9.6, 12.4, F, 1.05, M_PLAT, C_TAI)
box("法堂_踏跺下", -1.2, 1.2, 9.0, 9.3, F, 0.75, M_PLAT, C_TAI)
box("法堂_踏跺上", -1.2, 1.2, 9.3, 9.6, F, 0.90, M_PLAT, C_TAI)
box("法堂_主位座", -0.7, 0.7, 10.9, 11.7, 1.05, 1.55, M_WOOD, C_TAI)
plane("法堂_踏跺口地面", -1.2, 1.2, 9.0, 9.6, F + 0.002, M_PLAT, C_TAI)
# ---------- 僧班席垫：三排两列（Y 4.4…8.2），班末在南（靠近中门） ----------
for i, (y0, y1) in enumerate([(4.4, 5.2), (5.8, 6.6), (7.2, 8.0)], 1):
    box("法堂_僧席_西%d" % i, -3.8, -1.4, y0, y1, F, F + 0.04, M_MAT, C_BAN)
    box("法堂_僧席_东%d" % i, 1.4, 3.8, y0, y1, F, F + 0.04, M_MAT, C_BAN)

# ============================================================
# v2 屋架层（封顶）：阑额／梁／檩／椽／望板 —— 只给母版提供天花依据
# ============================================================
C_ROOF = bpy.data.collections.new("T5_屋架"); scene.collection.children.link(C_ROOF)
M_BEAM = mat("梁架木", (0.50, 0.36, 0.24))
M_CEIL = mat("望板", (0.56, 0.45, 0.33))

# 阑额：柱头之间（z 4.55…5.0）
for y in (4.6, 8.8):
    box("法堂_阑额_%.1f" % y, -7.6, 7.6, y - 0.12, y + 0.12, 4.55, 5.0, M_BEAM, C_ROOF)
for x in (-6.4, 6.4):
    box("法堂_阑额纵_%.1f" % x, x - 0.12, x + 0.12, 1.4, 12.6, 4.55, 5.0, M_BEAM, C_ROOF)
# 梁架（进深向 4 榀，z 5.0…5.45）
for x in (-6.4, -2.2, 2.2, 6.4):
    box("法堂_梁_%.1f" % x, x - 0.18, x + 0.18, 1.4, 12.6, 5.0, 5.45, M_BEAM, C_ROOF)
# 柱头栌斗示意
for cx in (-6.4, 6.4):
    for cy in (4.6, 8.8):
        box("法堂_栌斗_%.1f_%.1f" % (cx, cy), cx - 0.30, cx + 0.30, cy - 0.30, cy + 0.30, 4.98, 5.22, M_BEAM, C_ROOF)
# 檩（面阔向，z 5.45…5.68）
for y in (1.4, 3.0, 4.6, 6.7, 8.8, 10.7, 12.6):
    box("法堂_檩_%.1f" % y, -7.6, 7.6, y - 0.11, y + 0.11, 5.45, 5.68, M_BEAM, C_ROOF)
# 椽（进深向，间距 0.42，z 5.68…5.80）
_n = 0
_x = -7.5
while _x < 7.51:
    box("法堂_椽_%02d" % _n, _x - 0.04, _x + 0.04, 1.4, 12.6, 5.68, 5.80, M_BEAM, C_ROOF)
    _x += 0.42; _n += 1
# 望板（封顶，挡天）
box("法堂_望板", -7.6, 7.6, 1.4, 12.6, 5.80, 5.92, M_CEIL, C_ROOF)

# ---------- 标记：班末落点（张生挺身起点）、中门轴点 ----------
plane("标记_班末_张生", -0.6, 0.6, 3.3, 4.1, F + 0.012, M_MARK, C_MARK)
plane("标记_中门轴点", -0.6, 0.6, 1.8, 2.6, F + 0.012, M_MARK, C_MARK)

# ============================================================
# 人物白模（v3）：可摆姿人偶（头／躯干／四肢为分件体块，分色编码）
# 局部坐标：原点＝脚下支撑面，+Y＝面朝方向，+X＝人物右手侧；Rz(a) 旋到世界（a=0 朝北）
# 落位依据：C3 场景锚点_法堂_v1 §3（莺莺/红娘/张生 x,y）＋ 僧众改落草席几何中心（见 L3-Q23）
# ============================================================
import bmesh
C_FIG = bpy.data.collections.new("T5_人物白模"); scene.collection.children.link(C_FIG)

M_FIG_PURPLE = mat("白模_老夫人紫", (0.42, 0.20, 0.52))
M_FIG_OCHRE  = mat("白模_法本赭", (0.85, 0.55, 0.16))
M_FIG_IVORY  = mat("白模_莺莺象牙", (0.93, 0.89, 0.74))
M_FIG_CORAL  = mat("白模_红娘珊瑚", (0.88, 0.30, 0.24))
M_FIG_CELADON = mat("白模_张生青", (0.32, 0.62, 0.62))
M_FIG_GREY   = mat("白模_僧灰", (0.50, 0.52, 0.56))

def _seg(name, p0, p1, r0, r1, m, coll, n=10):
    a = Vector(p0); b = Vector(p1); d = b - a; L = d.length
    if L < 1e-6:
        return None
    z = d.normalized()
    up = Vector((0, 0, 1)) if abs(z.z) < 0.95 else Vector((1, 0, 0))
    xa = z.cross(up).normalized(); ya = z.cross(xa).normalized()
    mesh = bpy.data.meshes.new(name); verts = []; faces = []
    for i in range(n):
        t = 2 * math.pi * i / n
        verts.append(tuple(a + xa * (r0 * math.cos(t)) + ya * (r0 * math.sin(t))))
    for i in range(n):
        t = 2 * math.pi * i / n
        verts.append(tuple(b + xa * (r1 * math.cos(t)) + ya * (r1 * math.sin(t))))
    for i in range(n):
        j = (i + 1) % n; faces.append((i, j, n + j, n + i))
    faces.append(tuple(range(n - 1, -1, -1))); faces.append(tuple(range(n, 2 * n)))
    mesh.from_pydata(verts, [], faces); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); coll.objects.link(ob); return ob

def _ell(name, c, rx, ry, rz, m, coll):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    try:
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
    except TypeError:
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, diameter=1.0)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.data.materials.append(m)
    ob.location = Vector(c); ob.scale = (rx, ry, rz); coll.objects.link(ob); return ob

def _mirror(sign, x, y, z):
    return (sign * x, y, z)

def pose_prims(pose, s, m):
    """返回 [(kind, ...)]，局部坐标；s=身高/1.72 缩放"""
    P = []
    def seg(p0, p1, r0, r1):
        P.append(("seg", (p0[0]*s, p0[1]*s, p0[2]*s), (p1[0]*s, p1[1]*s, p1[2]*s), r0*s, r1*s))
    def ell(c, rx, ry, rz):
        P.append(("ell", (c[0]*s, c[1]*s, c[2]*s), rx*s, ry*s, rz*s))
    if pose == "STAND":
        for sg in (1, -1):
            ell((sg*0.11, 0.05, 0.05), 0.06, 0.13, 0.05)
            seg((sg*0.11, 0.03, 0.09), (sg*0.105, 0.02, 0.50), 0.075, 0.060)
            seg((sg*0.105, 0.02, 0.50), (sg*0.095, 0.00, 0.92), 0.090, 0.080)
            ell((sg*0.21, 0.0, 1.40), 0.075, 0.075, 0.075)
            seg((sg*0.21, 0.0, 1.40), (sg*0.25, 0.02, 1.12), 0.060, 0.050)
            seg((sg*0.25, 0.02, 1.12), (sg*0.235, 0.10, 0.88), 0.050, 0.042)
            ell((sg*0.235, 0.12, 0.84), 0.040, 0.050, 0.060)
        ell((0, 0, 0.96), 0.18, 0.13, 0.13)
        seg((0, 0, 0.98), (0, 0, 1.42), 0.155, 0.185)
        seg((-0.20, 0, 1.40), (0.20, 0, 1.40), 0.075, 0.075)
        seg((0, 0, 1.42), (0, 0, 1.52), 0.055, 0.050)
        ell((0, 0, 1.60), 0.100, 0.115, 0.125)
    elif pose == "STAND_FOLDED":
        for sg in (1, -1):
            ell((sg*0.11, 0.05, 0.05), 0.06, 0.13, 0.05)
            seg((sg*0.11, 0.03, 0.09), (sg*0.105, 0.02, 0.50), 0.075, 0.060)
            seg((sg*0.105, 0.02, 0.50), (sg*0.095, 0.00, 0.92), 0.090, 0.080)
            ell((sg*0.21, 0.0, 1.40), 0.075, 0.075, 0.075)
            seg((sg*0.21, 0.0, 1.40), (sg*0.24, 0.06, 1.14), 0.060, 0.050)
            seg((sg*0.24, 0.06, 1.14), (sg*0.03, 0.19, 1.16), 0.050, 0.042)
            ell((sg*0.025, 0.20, 1.16), 0.040, 0.050, 0.050)
        ell((0, 0, 0.96), 0.18, 0.13, 0.13)
        seg((0, 0, 0.98), (0, 0, 1.42), 0.155, 0.185)
        seg((-0.20, 0, 1.40), (0.20, 0, 1.40), 0.075, 0.075)
        seg((0, 0, 1.42), (0, 0, 1.52), 0.055, 0.050)
        ell((0, 0, 1.60), 0.100, 0.115, 0.125)
    elif pose == "SIT_CROSS":
        # 原点＝圆垫顶面；盘坐，双膝外展，小腿交叉，双手落膝
        ell((0, 0, 0.14), 0.19, 0.15, 0.12)
        seg((0, 0, 0.16), (0, 0, 0.60), 0.160, 0.185)
        seg((-0.20, 0, 0.58), (0.20, 0, 0.58), 0.075, 0.075)
        seg((0, 0, 0.60), (0, 0, 0.69), 0.055, 0.050)
        ell((0, 0, 0.78), 0.100, 0.115, 0.125)
        for sg in (1, -1):
            ell((sg*0.21, 0.0, 0.58), 0.075, 0.075, 0.075)
            seg((sg*0.10, 0.02, 0.15), (sg*0.34, 0.36, 0.11), 0.095, 0.075)
            seg((sg*0.34, 0.36, 0.11), (-sg*0.06, 0.50, 0.08), 0.075, 0.060)
            ell((-sg*0.08, 0.52, 0.07), 0.070, 0.110, 0.050)
            seg((sg*0.21, 0.0, 0.58), (sg*0.29, 0.10, 0.36), 0.060, 0.050)
            seg((sg*0.29, 0.10, 0.36), (sg*0.26, 0.30, 0.20), 0.050, 0.045)
            ell((sg*0.25, 0.34, 0.18), 0.045, 0.060, 0.035)
    elif pose == "SIT_SEAT":
        # 原点＝台面（座面底下地面/台面）；坐姿，大腿前伸，小腿垂下
        ell((0, 0, 0.52), 0.19, 0.16, 0.12)
        seg((0, 0, 0.54), (0, 0, 1.00), 0.160, 0.185)
        seg((-0.20, 0, 0.98), (0.20, 0, 0.98), 0.075, 0.075)
        seg((0, 0, 1.00), (0, 0, 1.12), 0.055, 0.050)
        ell((0, 0, 1.21), 0.100, 0.115, 0.125)
        for sg in (1, -1):
            ell((sg*0.21, 0.0, 0.98), 0.075, 0.075, 0.075)
            seg((sg*0.10, 0.03, 0.52), (sg*0.12, 0.42, 0.50), 0.095, 0.080)
            seg((sg*0.12, 0.42, 0.50), (sg*0.12, 0.46, 0.08), 0.075, 0.060)
            ell((sg*0.12, 0.50, 0.05), 0.060, 0.110, 0.050)
            seg((sg*0.21, 0.0, 0.98), (sg*0.24, 0.08, 0.74), 0.060, 0.050)
            seg((sg*0.24, 0.08, 0.74), (sg*0.10, 0.30, 0.62), 0.050, 0.042)
            ell((sg*0.08, 0.32, 0.61), 0.045, 0.055, 0.035)
    return P

def face_to(x, y, tx, ty):
    return math.degrees(math.atan2(-(tx - x), (ty - y)))

def add_figure(name, x, y, z, ang, h, pose, m):
    root = bpy.data.objects.new("人偶_" + name, None)
    root.empty_display_size = 0.25
    C_FIG.objects.link(root)
    s = h / 1.72
    for i, pr in enumerate(pose_prims(pose, s, m)):
        nm = "人偶_%s_%02d" % (name, i)
        if pr[0] == "seg":
            ob = _seg(nm, pr[1], pr[2], pr[3], pr[4], m, C_FIG)
        else:
            ob = _ell(nm, pr[1], pr[2], pr[3], pr[4], m, C_FIG)
        if ob is not None:
            ob.parent = root
    root.location = Vector((x, y, z))
    root.rotation_euler = (0.0, 0.0, math.radians(ang))
    return root

# ---- 05-03 调度（zz=落地支撑面高度：台面 1.05、圆垫顶 ≈0.655、地面 0.60）----
# 阶上：老夫人坐主位案后（朝南）；法本立其东侧（面向阶下）
add_figure("05_老夫人_主位坐", 0.0, 11.45, 1.05, 180.0, 1.62, "SIT_SEAT", M_FIG_PURPLE)
add_figure("05_法本_阶上立", -1.75, 10.25, 1.05, face_to(-1.75, 10.25, 0.4, 5.0), 1.72, "STAND_FOLDED", M_FIG_OCHRE)
# 阶下：六僧各坐本席圆垫正中（席心 x=±2.6，y=4.8/6.2/7.6）
for _x, _side in ((-2.6, "西"), (2.6, "东")):
    for _i, _y in enumerate((4.8, 6.2, 7.6), 1):
        add_figure("05_僧众_%s%d" % (_side, _i), _x, _y, 0.655,
                   face_to(_x, _y, 0.0, 11.0), 1.70, "SIT_CROSS", M_FIG_GREY)
# 张生：班末（轴线南端），背对镜头朝北
add_figure("05_张生_班末立", 0.55, 4.15, 0.60, 0.0, 1.78, "STAND", M_FIG_CELADON)
# 莺莺／红娘：阶下西侧（C3 锚点 §3 坐标），面朝主位
add_figure("05_莺莺_过道西缘立", -1.00, 5.30, 0.60, face_to(-1.00, 5.30, 0.0, 11.2), 1.64, "STAND", M_FIG_IVORY)
add_figure("05_红娘_莺莺侧立", -1.30, 4.60, 0.60, face_to(-1.30, 4.60, 0.0, 11.2), 1.56, "STAND", M_FIG_CORAL)

# 旧比例柱集合不再建：C_P05 仅保留空集合占位，渲染时由 C_FIG 控制显隐
C_P05 = bpy.data.collections.new("T5_人物_05(停用)"); scene.collection.children.link(C_P05)
P05 = []

# ============================================================
# 机位
# ============================================================
def make_cam(name, loc, target, lens=None, ortho=None):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.lens = lens or 24
    cd.clip_end = 1000
    ob = bpy.data.objects.new(name, cd); C_CAM.objects.link(ob)
    ob.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob

CAMS = [
    ("CAM_05S03_南门入视", (1.9, 2.1, 1.62), (-0.5, 10.2, 1.45), 20, None),
    ("CAM_05S03_南门入视_白模18", (1.9, 2.1, 1.62), (-0.5, 10.2, 1.45), 18, None),
    ("CAM_05S03_主位反打", (0.0, 10.4, 2.05), (0.0, 3.4, 1.45), 24, None),
    ("CAM_05S03_西侧横轴", (-6.9, 5.0, 1.75), (3.2, 7.4, 1.45), 24, None),
    ("CAM_05S03_班末轴线", (0.9, 2.5, 1.60), (0.0, 9.4, 1.35), 24, None),
    ("CAM_T5_俯视", (0.0, 7.0, 60.0), (0.0, 7.0, 0.0), None, 19.0),
]
cams = [make_cam(*c) for c in CAMS]

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("SAVED:", OUT_BLEND)

# ============================================================
# 渲染：结构（无人）／调度（人物柱）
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

log = []
for cam in cams:
    scene.camera = cam
    C_ROOF.hide_render = ("俯视" in cam.name)
    for mode, show in (("空场", False), ("白模", True)):
        if mode == "空场" and "白模18" in cam.name:
            continue
        for ob in C_FIG.objects:
            ob.hide_render = not show
            if ob.type == 'MESH':
                ob.hide_render = not show
        for ob in C_MARK.objects:
            ob.hide_render = True
        fn = "T5v3_%s_%s.png" % (mode, cam.name)
        scene.render.filepath = os.path.join(OUT_DIR, fn)
        bpy.ops.render.render(write_still=True)
        log.append("%s %s" % (mode, cam.name))
        print("RENDERED:", fn)

with open(os.path.join(OUT_DIR, "_render_log.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(log) + "\n")
print("T5v3_DONE cams=%d renders=%d" % (len(cams), len(log)))
