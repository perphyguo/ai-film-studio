# -*- coding: utf-8 -*-
"""C3 T4 崔寓灰盒 v3：人物白模 + 光位（在 v2 封顶基础上）
- 打开 v2 封顶 blend；补 7 镜人物白模（分色编码、可摆姿）；补两套日光：
  EP05 上午：方位 SSE 150°、高度角 35°（闺房西窗只吃天光；廊道斜阳入廊）
  EP08 下午：方位 SW 235°、高度角 27°（西窗斜阳入厅、南门光斜入、廊上柱影横地）
- 渲染 EEVEE：每镜「光影_空场／光影_白模」1344×756，入 renders_T4_v3_光影/
- 用途：D1 首帧的「光影白模」参考；不写任何 2D 母版、不进 approved/。
"""
import bpy, math, os, bmesh
from mathutils import Vector

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
IN_BLEND = os.path.join(BASE, "C3_T4_崔寓灰盒_v2_封顶.blend")
OUT_BLEND = os.path.join(BASE, "C3_T4_崔寓灰盒_v3_人物白模光影.blend")
OUT_DIR = os.path.join(BASE, "renders_T4_v3_光影")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=IN_BLEND)
scene = bpy.context.scene

def mat(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    return m

M_FIG_PURPLE = mat("白模_老夫人紫", (0.42, 0.20, 0.52))
M_FIG_OCHRE  = mat("白模_法本赭", (0.85, 0.55, 0.16))
M_FIG_IVORY  = mat("白模_莺莺象牙", (0.93, 0.89, 0.74))
M_FIG_CORAL  = mat("白模_红娘珊瑚", (0.88, 0.30, 0.24))
M_FIG_CELADON = mat("白模_张生青", (0.32, 0.62, 0.62))

ROOT = bpy.data.collections.new("T4_人物白模"); scene.collection.children.link(ROOT)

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

def _legs_stand(P, s):
    def seg(p0, p1, r0, r1): P.append(("seg", (p0[0]*s, p0[1]*s, p0[2]*s), (p1[0]*s, p1[1]*s, p1[2]*s), r0*s, r1*s))
    def ell(c, rx, ry, rz): P.append(("ell", (c[0]*s, c[1]*s, c[2]*s), rx*s, ry*s, rz*s))
    for sg in (1, -1):
        ell((sg*0.11, 0.05, 0.05), 0.06, 0.13, 0.05)
        seg((sg*0.11, 0.03, 0.09), (sg*0.105, 0.02, 0.50), 0.075, 0.060)
        seg((sg*0.105, 0.02, 0.50), (sg*0.095, 0.00, 0.92), 0.090, 0.080)
    ell((0, 0, 0.96), 0.18, 0.13, 0.13)
    seg((0, 0, 0.98), (0, 0, 1.42), 0.155, 0.185)
    seg((-0.20, 0, 1.40), (0.20, 0, 1.40), 0.075, 0.075)
    seg((0, 0, 1.42), (0, 0, 1.52), 0.055, 0.050)
    ell((0, 0, 1.60), 0.100, 0.115, 0.125)

def _arm(P, s, sg, elbow, hand):
    def seg(p0, p1, r0, r1): P.append(("seg", (p0[0]*s, p0[1]*s, p0[2]*s), (p1[0]*s, p1[1]*s, p1[2]*s), r0*s, r1*s))
    def ell(c, rx, ry, rz): P.append(("ell", (c[0]*s, c[1]*s, c[2]*s), rx*s, ry*s, rz*s))
    ell((sg*0.21, 0.0, 1.40), 0.075, 0.075, 0.075)
    seg((sg*0.21, 0.0, 1.40), elbow, 0.060, 0.050)
    seg(elbow, hand, 0.050, 0.042)
    ell((hand[0], hand[1] + 0.02, hand[2]), 0.040, 0.050, 0.045)

def pose_prims(pose, s, m):
    P = []
    if pose in ("STAND", "STAND_FOLDED", "STAND_ARM_R", "STAND_HOLD", "STAND_WINDOW", "STAND_OFFER"):
        _legs_stand(P, s)
        if pose == "STAND":
            for sg in (1, -1):
                _arm(P, s, sg, (sg*0.25, 0.02, 1.12), (sg*0.235, 0.10, 0.88))
        elif pose == "STAND_FOLDED":
            for sg in (1, -1):
                _arm(P, s, sg, (sg*0.24, 0.06, 1.14), (sg*0.03, 0.19, 1.16))
        elif pose == "STAND_ARM_R":
            _arm(P, s, 1, (0.26, 0.16, 1.34), (0.20, 0.38, 1.40))
            _arm(P, s, -1, (-0.25, 0.02, 1.12), (-0.235, 0.10, 0.88))
        elif pose == "STAND_HOLD":
            _arm(P, s, 1, (0.26, 0.14, 1.22), (0.14, 0.40, 1.06))
            _arm(P, s, -1, (-0.25, 0.02, 1.12), (-0.235, 0.10, 0.88))
        elif pose == "STAND_WINDOW":
            _arm(P, s, 1, (0.25, 0.10, 1.10), (0.22, 0.30, 0.95))
            _arm(P, s, -1, (-0.25, 0.02, 1.12), (-0.235, 0.10, 0.88))
        elif pose == "STAND_OFFER":
            for sg in (1, -1):
                _arm(P, s, sg, (sg*0.22, 0.14, 1.24), (sg*0.07, 0.36, 1.14))
    elif pose == "BOW_OFFER":
        # 站立前俯约 30°，双手捧盏递出（08-04 莺莺）
        _legs_stand(P, s)
        def seg(p0, p1, r0, r1): P.append(("seg", (p0[0]*s, p0[1]*s, p0[2]*s), (p1[0]*s, p1[1]*s, p1[2]*s), r0*s, r1*s))
        def ell(c, rx, ry, rz): P.append(("ell", (c[0]*s, c[1]*s, c[2]*s), rx*s, ry*s, rz*s))
        ell((0, 0.02, 0.96), 0.18, 0.14, 0.13)
        seg((0, 0.02, 0.98), (0, 0.28, 1.28), 0.160, 0.185)
        seg((-0.19, 0.27, 1.27), (0.19, 0.27, 1.27), 0.075, 0.075)
        seg((0, 0.29, 1.29), (0, 0.38, 1.31), 0.055, 0.050)
        ell((0, 0.44, 1.32), 0.100, 0.115, 0.125)
        for sg in (1, -1):
            ell((sg*0.19, 0.27, 1.27), 0.070, 0.070, 0.070)
            seg((sg*0.19, 0.27, 1.27), (sg*0.21, 0.44, 1.13), 0.060, 0.050)
            seg((sg*0.21, 0.44, 1.13), (sg*0.07, 0.58, 1.06), 0.050, 0.042)
            ell((sg*0.06, 0.60, 1.05), 0.045, 0.055, 0.040)
    elif pose == "SIT_CROSS":
        def seg(p0, p1, r0, r1): P.append(("seg", (p0[0]*s, p0[1]*s, p0[2]*s), (p1[0]*s, p1[1]*s, p1[2]*s), r0*s, r1*s))
        def ell(c, rx, ry, rz): P.append(("ell", (c[0]*s, c[1]*s, c[2]*s), rx*s, ry*s, rz*s))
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
        def seg(p0, p1, r0, r1): P.append(("seg", (p0[0]*s, p0[1]*s, p0[2]*s), (p1[0]*s, p1[1]*s, p1[2]*s), r0*s, r1*s))
        def ell(c, rx, ry, rz): P.append(("ell", (c[0]*s, c[1]*s, c[2]*s), rx*s, ry*s, rz*s))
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
    elif pose == "BEND":
        def seg(p0, p1, r0, r1): P.append(("seg", (p0[0]*s, p0[1]*s, p0[2]*s), (p1[0]*s, p1[1]*s, p1[2]*s), r0*s, r1*s))
        def ell(c, rx, ry, rz): P.append(("ell", (c[0]*s, c[1]*s, c[2]*s), rx*s, ry*s, rz*s))
        for sg in (1, -1):
            ell((sg*0.11, 0.05, 0.05), 0.06, 0.13, 0.05)
            seg((sg*0.11, 0.03, 0.09), (sg*0.105, 0.02, 0.50), 0.075, 0.060)
            seg((sg*0.105, 0.02, 0.50), (sg*0.10, 0.02, 0.90), 0.090, 0.080)
        ell((0, 0.03, 0.92), 0.19, 0.15, 0.13)
        seg((0, 0.05, 0.93), (0, 0.36, 1.14), 0.160, 0.185)
        seg((-0.19, 0.36, 1.13), (0.19, 0.36, 1.13), 0.070, 0.070)
        seg((0, 0.38, 1.15), (0, 0.44, 1.19), 0.055, 0.050)
        ell((0, 0.48, 1.20), 0.100, 0.115, 0.125)
        for sg in (1, -1):
            seg((sg*0.19, 0.36, 1.13), (sg*0.20, 0.52, 1.00), 0.060, 0.050)
            seg((sg*0.20, 0.52, 1.00), (sg*0.16, 0.68, 0.86), 0.050, 0.042)
            ell((sg*0.16, 0.70, 0.85), 0.045, 0.060, 0.035)
    elif pose == "KNEEL":
        def seg(p0, p1, r0, r1): P.append(("seg", (p0[0]*s, p0[1]*s, p0[2]*s), (p1[0]*s, p1[1]*s, p1[2]*s), r0*s, r1*s))
        def ell(c, rx, ry, rz): P.append(("ell", (c[0]*s, c[1]*s, c[2]*s), rx*s, ry*s, rz*s))
        for sg in (1, -1):
            seg((sg*0.11, 0.14, 0.09), (sg*0.11, -0.20, 0.07), 0.075, 0.060)
            ell((sg*0.11, -0.24, 0.06), 0.060, 0.100, 0.050)
            seg((sg*0.11, 0.12, 0.10), (sg*0.10, -0.05, 0.48), 0.090, 0.085)
            ell((sg*0.20, 0.0, 0.95), 0.075, 0.075, 0.075)
            seg((sg*0.20, 0.0, 0.95), (sg*0.24, 0.06, 0.72), 0.060, 0.050)
            seg((sg*0.24, 0.06, 0.72), (sg*0.20, 0.18, 0.55), 0.050, 0.042)
            ell((sg*0.20, 0.20, 0.53), 0.045, 0.055, 0.035)
        ell((0, -0.05, 0.50), 0.19, 0.14, 0.13)
        seg((0, -0.02, 0.52), (0, 0, 0.96), 0.160, 0.185)
        seg((-0.20, 0, 0.95), (0.20, 0, 0.95), 0.075, 0.075)
        seg((0, 0, 0.97), (0, 0, 1.07), 0.055, 0.050)
        ell((0, 0, 1.15), 0.100, 0.115, 0.125)
    return P

def face_to(x, y, tx, ty):
    return math.degrees(math.atan2(-(tx - x), (ty - y)))

def add_figure(shot_coll, name, x, y, z, ang, h, pose, m):
    root = bpy.data.objects.new("人偶_" + name, None)
    root.empty_display_size = 0.25
    shot_coll.objects.link(root)
    s = h / 1.72
    for i, pr in enumerate(pose_prims(pose, s, m)):
        nm = "人偶_%s_%02d" % (name, i)
        if pr[0] == "seg":
            ob = _seg(nm, pr[1], pr[2], pr[3], pr[4], m, shot_coll)
        else:
            ob = _ell(nm, pr[1], pr[2], pr[3], pr[4], m, shot_coll)
        if ob is not None:
            ob.parent = root
    root.location = Vector((x, y, z))
    root.rotation_euler = (0.0, 0.0, math.radians(ang))
    return root

# ============================================================
# 人物白模调度（7 镜；坐标＝C3 锚点 + v2 墙体/门位）
# ============================================================
FIG = {}
SHOTS = ["05-01", "05-02", "08-01", "08-02", "08-03", "08-04", "08-05"]
for sh in SHOTS:
    c = bpy.data.collections.new("人偶_" + sh)
    ROOT.children.link(c)
    FIG[sh] = c

# --- 05-01 闺房：莺莺立西窗（右手搭窗台），红娘俯身理被 ---
add_figure(FIG["05-01"], "0501_莺莺_窗前", -50.55, 23.95, 0.25, 80.0, 1.64, "STAND_WINDOW", M_FIG_IVORY)
add_figure(FIG["05-01"], "0501_红娘_理床", -49.55, 22.55, 0.25, 90.0, 1.56, "BEND", M_FIG_CORAL)
# --- 05-02 廊道：法本叩门、红娘门内半回身、老夫人扶门框 ---
add_figure(FIG["05-02"], "0502_法本_叩门", -45.25, 22.62, 0.05, 90.0, 1.72, "STAND_ARM_R", M_FIG_OCHRE)
add_figure(FIG["05-02"], "0502_红娘_门内", -45.45, 23.02, 0.05, 100.0, 1.56, "STAND", M_FIG_CORAL)
add_figure(FIG["05-02"], "0502_老夫人_扶框", -44.55, 23.35, 0.05, 92.0, 1.62, "STAND_HOLD", M_FIG_PURPLE)
# --- 08-01 正厅·南门入视：老夫人坐主位，红娘西席执壶，张生入厅立于中轴 ---
add_figure(FIG["08-01"], "0801_老夫人_主位", -31.0, 47.40, 0.45, 180.0, 1.62, "SIT_SEAT", M_FIG_PURPLE)
add_figure(FIG["08-01"], "0801_红娘_执壶", -32.55, 43.85, 0.25, 43.0, 1.56, "STAND_FOLDED", M_FIG_CORAL)
add_figure(FIG["08-01"], "0801_张生_入厅", -30.45, 42.55, 0.25, 2.0, 1.78, "STAND_FOLDED", M_FIG_CELADON)
# --- 08-02 主位反打：老夫人前景左，张生东席半起转向门，莺莺入门口、红娘伴侧 ---
add_figure(FIG["08-02"], "0802_老夫人_主位", -31.0, 47.40, 0.45, 180.0, 1.62, "SIT_SEAT", M_FIG_PURPLE)
add_figure(FIG["08-02"], "0802_张生_半起", -28.80, 43.70, 0.30, 143.5, 1.78, "KNEEL", M_FIG_CELADON)
add_figure(FIG["08-02"], "0802_莺莺_入门", -31.10, 41.05, 0.25, 0.0, 1.64, "STAND", M_FIG_IVORY)
add_figure(FIG["08-02"], "0802_红娘_伴侧", -30.52, 41.38, 0.25, 118.6, 1.56, "STAND", M_FIG_CORAL)
# --- 08-03 东南斜视：老夫人按盏，莺莺立厅心，张生席上半转背 ---
add_figure(FIG["08-03"], "0803_老夫人_主位", -31.0, 47.40, 0.45, 180.0, 1.62, "SIT_SEAT", M_FIG_PURPLE)
add_figure(FIG["08-03"], "0803_莺莺_立厅心", -31.0, 45.35, 0.25, 127.0, 1.64, "STAND", M_FIG_IVORY)
add_figure(FIG["08-03"], "0803_张生_席上", -28.80, 43.70, 0.30, 100.0, 1.78, "SIT_CROSS", M_FIG_CELADON)
# --- 08-04 席次对坐：莺莺捧盏递向张生，张生不接，老夫人后景 ---
add_figure(FIG["08-04"], "0804_莺莺_捧盏", -31.05, 43.80, 0.25, -90.0, 1.64, "BOW_OFFER", M_FIG_IVORY)
add_figure(FIG["08-04"], "0804_张生_不接", -28.80, 43.70, 0.30, 90.0, 1.78, "SIT_CROSS", M_FIG_CELADON)
add_figure(FIG["08-04"], "0804_老夫人_后景", -31.0, 47.40, 0.45, 180.0, 1.62, "SIT_SEAT", M_FIG_PURPLE)
# --- 08-05 廊下：红娘引张生往书房门（向西） ---
add_figure(FIG["08-05"], "0805_红娘_引路", -30.35, 38.90, 0.05, 90.0, 1.56, "STAND_HOLD", M_FIG_CORAL)
add_figure(FIG["08-05"], "0805_张生_随行", -29.75, 39.45, 0.05, 90.0, 1.78, "STAND", M_FIG_CELADON)

# ============================================================
# 光位：两套日光（方位角自北顺时针；高度角）
# ============================================================
sun_data = bpy.data.lights.new("太阳_日光", 'SUN')
sun_data.energy = 4.5
sun_data.angle = math.radians(1.0)
sun = bpy.data.objects.new("太阳_日光", sun_data)
bpy.data.collections["T4_机位"].objects.link(sun)
sun.location = (-31.0, 44.0, 14.0)

world = bpy.data.worlds.new("崔寓_天空")
scene.world = world
world.use_nodes = True
_bg = world.node_tree.nodes.get("Background")
_bg.inputs[0].default_value = (0.62, 0.74, 0.92, 1.0)

def set_light(ep):
    if ep == "05":
        az, alt = 150.0, 35.0
        sun_data.energy = 6.0
        _bg.inputs[1].default_value = 0.62
        scene.view_settings.exposure = -0.85
    else:
        az, alt = 235.0, 27.0
        sun_data.energy = 7.5
        _bg.inputs[1].default_value = 0.55
        scene.view_settings.exposure = -0.85
    a, e = math.radians(az), math.radians(alt)
    s = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    d = (-s).normalized()
    sun.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# 光影态隐藏窗示意板（让日光从窗洞进入）＋隐藏 v2 遗留的人物比例柱（只用 v3 可摆姿人偶）
for ob in bpy.data.objects:
    if "窗示意" in ob.name:
        ob.hide_render = True
for cname in ("T4_人物_05", "T4_人物_08"):
    c = bpy.data.collections.get(cname)
    if c:
        c.hide_render = True
        for ob in c.objects:
            ob.hide_render = True

# 渲染设置
scene.render.engine = 'BLENDER_EEVEE'
try:
    scene.eevee.taa_render_samples = 64
except Exception as e:
    print("EEVEE_SKIP:", e)
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 1344
scene.render.resolution_y = 756
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e:
    print("LOOK_SKIP:", e)

# 保存 v3（保存时把隐藏恢复）
for c in FIG.values():
    c.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("SAVED:", OUT_BLEND)

SHOT_CAMS = [
    ("05-01", "CAM_05S01_闺房_门内视", "05"),
    ("05-02", "CAM_05S02_廊道_望闺房门", "05"),
    ("08-01", "CAM_08S01_正厅_南门入视", "08"),
    ("08-02", "CAM_08S01_正厅_主位反打", "08"),
    ("08-03", "CAM_08S02_正厅_东南斜视", "08"),
    ("08-04", "CAM_08S03_正厅_席次对坐", "08"),
    ("08-05", "CAM_08S04_廊下_东向西", "08"),
]
log = []
for shot, camname, ep in SHOT_CAMS:
    cam = bpy.data.objects.get(camname)
    scene.camera = cam
    set_light(ep)
    for c in FIG.values():
        c.hide_render = (c.name != ("人偶_" + shot))
    for mode, show in (("空场", False), ("白模", True)):
        if not show:
            for ob in FIG[shot].objects:
                ob.hide_render = True
        else:
            for ob in FIG[shot].objects:
                ob.hide_render = False
        fn = "T4v3_光影_%s_%s_%s.png" % (mode, shot, camname)
        scene.render.filepath = os.path.join(OUT_DIR, fn)
        bpy.ops.render.render(write_still=True)
        log.append("%s %s %s ep=%s" % (mode, shot, camname, ep))
        print("RENDERED:", fn)

with open(os.path.join(OUT_DIR, "_render_log.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(log) + "\n")
print("T4v3_DONE renders=%d" % len(log))
