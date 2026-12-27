# -*- coding: utf-8 -*-
"""EP01 S02-C02-P1 动态白模：Quaternius UAL1 CC0 假人＋动作库 · 缩马修正 · 零额度

承 v2 / MPFB A/B 同机位（cam=(14.6,-5.2,2.55), 35mm, Track To 跟人, 0.15 m/s 横移,
7.5 s / 60 帧 @8fps / 640×360），仅替换人物层为 quat_proxy.QuatActor 并修正马匹尺寸：
  - 旧马：体长 2.2 m、鞍顶 2.13 m、马头顶 2.60 m（且四蹄悬空 0.09 m）
  - 新马：体长 1.35 m、鞍顶 1.52 m（世界）、马头顶 1.94 m，四蹄贴桥板
  - 张生：Driving_Loop（坐姿握缰＋上身微动），琴童：Walk_Formal_Loop（步行随行）
  - 马四肢以对角步态摆动 12°，与琴童步频同步
v1/v2/MPFB 版全部留痕不删；0 生图／0 视频／0 API。
用法: blender -b --python 本脚本 -- [probe]
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import quat_proxy

ROOT = r"D:/漫剧/03_西厢记/21集_工作流"
OUT = os.path.join(ROOT, "00_全剧/drafts/C3_场景与道具/previz_EP01/QUAT_动态白模_AB")
FRAMES = os.path.join(OUT, "_frames")
os.makedirs(FRAMES, exist_ok=True)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PROBE = "probe" in argv

FPS, W, H = 8, 640, 360
DRIFT_SPEED = 0.15
DUR, LENS = 7.5, 35
CAM0 = (14.6, -5.2, 2.55)
RIDERS = (12.6, 10.5)
DECK_Z = 0.69

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mat(name, rgba, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            n.inputs['Base Color'].default_value = rgba
            n.inputs['Roughness'].default_value = rough
            break
    m.diffuse_color = rgba
    return m


M_WATER = mat("PV_河水", (0.42, 0.33, 0.25, 1))
M_WAVE = mat("PV_浪脊", (0.66, 0.58, 0.48, 1))
M_GLINT = mat("PV_日光光路", (0.90, 0.82, 0.62, 1))
M_DECK = mat("PV_桥板", (0.62, 0.48, 0.34, 1))
M_BOAT = mat("PV_船体", (0.30, 0.23, 0.18, 1))
M_POST = mat("PV_栏柱", (0.50, 0.36, 0.24, 1))
M_ROPE = mat("PV_绳栏", (0.55, 0.45, 0.32, 1))
M_BANK = mat("PV_远岸", (0.44, 0.43, 0.36, 1))
M_WALL = mat("PV_城墙", (0.56, 0.50, 0.40, 1))
M_ROOF = mat("PV_门楼", (0.34, 0.24, 0.20, 1))
M_OX = mat("PV_铁牛", (0.25, 0.26, 0.27, 1))
M_HORSE = mat("PV_马", (0.40, 0.27, 0.18, 1))
M_BIRD = mat("PV_飞鸟", (0.18, 0.17, 0.16, 1))


def box(name, loc, size, material, coll=None, parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(material)
    o.location = loc
    (coll or scene.collection).objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


ENV = bpy.data.collections.new("PV_S02_渡口灰盒")
scene.collection.children.link(ENV)
box("PV_河面", (0, 0, -0.15), (140, 90, 0.3), M_WATER, coll=ENV)
for i in range(-9, 10):
    box("PV_浪脊_%02d" % (i + 9), (-4 + (i % 3) * 2.5, i * 4.2, 0.02), (34, 0.35, 0.06), M_WAVE, coll=ENV)
for i in range(-6, 8):
    box("PV_光路_%02d" % (i + 6), (i * 4.0, -6.5 + (i % 3) * 0.9, 0.035), (2.6, 0.22, 0.03), M_GLINT, coll=ENV)
box("PV_桥板", (-2.5, 0, 0.62), (40, 3.2, 0.14), M_DECK, coll=ENV)
for ix, x in enumerate([16 - k * 3.0 for k in range(13)]):
    box("PV_船体_%02d" % ix, (x, 0, 0.22), (3.6, 5.0, 0.6), M_BOAT, coll=ENV)
    for sy in (-1, 1):
        box("PV_栏柱_%02d_%s" % (ix, 'L' if sy < 0 else 'R'), (x, sy * 1.72, 1.15), (0.18, 0.18, 1.15), M_POST, coll=ENV)
        box("PV_绳栏_%02d_%s" % (ix, 'L' if sy < 0 else 'R'), (x - 1.5, sy * 1.72, 1.40), (3.0, 0.06, 0.06), M_ROPE, coll=ENV)
box("PV_近岸", (22.5, 0, 0.25), (10, 40, 0.8), M_BANK, coll=ENV)
box("PV_远岸", (-30, 0, 0.25), (14, 90, 0.9), M_BANK, coll=ENV)
for i, (hx, hy, hh) in enumerate([(-33, -16, 3.0), (-34, -4, 2.2), (-33, 10, 2.6), (-34, 22, 3.4)]):
    box("PV_远丘_%d" % i, (hx, hy, hh / 2), (8, 12, hh), M_BANK, coll=ENV)
box("PV_远岸城墙", (-29, 12, 1.6), (1.2, 26, 2.4), M_WALL, coll=ENV)
box("PV_门楼基座", (-28.5, 16, 3.0), (3.2, 4.5, 3.6), M_WALL, coll=ENV)
box("PV_门楼顶", (-28.5, 16, 5.2), (4.4, 5.8, 0.7), M_ROOF, coll=ENV)
box("PV_铁牛台", (14, -10, 0.35), (3.0, 1.8, 0.7), M_OX, coll=ENV)
box("PV_铁牛身", (14, -10, 1.20), (2.0, 0.9, 0.9), M_OX, coll=ENV)
box("PV_铁牛头", (12.8, -10, 1.45), (0.7, 0.6, 0.6), M_OX, coll=ENV)
for i, (bx, by, bz) in enumerate([(4, -14, 7.5), (-2, -11, 8.2), (-8, -7, 9.0), (9, -17, 8.0)]):
    box("PV_飞鸟_%d" % i, (bx, by, bz), (0.5, 0.14, 0.1), M_BIRD, coll=ENV)

DOLLS = bpy.data.collections.new("PV_S02_QUAT动态人马")
scene.collection.children.link(DOLLS)

# 马：地面=桥板顶 DECK_Z；体长 1.35 m、鬐甲/鞍顶 0.83 m(local)、头顶 1.25 m(local)
horse = bpy.data.objects.new("PV_马_棕", None)
DOLLS.objects.link(horse)
horse.location = (12.0, 0.0, DECK_Z)
box("PV_马_身", (0, 0, 0.62), (1.35, 0.42, 0.42), M_HORSE, coll=DOLLS, parent=horse)
box("PV_马_颈", (-0.62, 0, 0.95), (0.34, 0.26, 0.44), M_HORSE, coll=DOLLS, parent=horse)
box("PV_马_头", (-0.84, 0, 1.12), (0.42, 0.22, 0.26), M_HORSE, coll=DOLLS, parent=horse)
leg_pivots = []
for tag, lx, ly in [("左前", -0.48, -0.16), ("右前", -0.48, 0.16),
                    ("左后", 0.48, -0.16), ("右后", 0.48, 0.16)]:
    piv = bpy.data.objects.new("PV_马腿枢_%s" % tag, None)
    piv.location = (lx, ly, 0.52)
    piv.parent = horse
    DOLLS.objects.link(piv)
    box("PV_马_腿_%s" % tag, (0, 0, -0.26), (0.12, 0.12, 0.52), M_HORSE, coll=DOLLS, parent=piv)
    leg_pivots.append((piv, tag))

# 张生：Quaternius Driving_Loop（坐姿握缰），骨盆 0.539×scale 对齐鞍顶 0.83
rider = quat_proxy.QuatActor('张生', "PV_QUAT_张生", (0.08, 0.0, 0.0),
                             yaw_deg=-90.0, action='Driving_Loop', collection=DOLLS)
rider.arm.parent = horse
rider.arm.location = (0.08, 0.0, 0.83 - 0.539 * (quat_proxy.HEIGHTS['张生'] / quat_proxy.BASE_H))
# 琴童：立于马头左侧，Walk_Formal_Loop 随行
boy = quat_proxy.QuatActor('琴童', "PV_QUAT_琴童", (10.95, -0.78, DECK_Z),
                           yaw_deg=-90.0, action='Walk_Formal_Loop', collection=DOLLS)


def set_riders(x, t):
    horse.location.x = x
    boy.arm.location.x = x - 0.88
    # 马对角步态摆动（±12°），步频与 Walk_Formal_Loop 大致同步
    phase = t * 2.0 * math.pi * 1.05
    for piv, tag in leg_pivots:
        sgn = 1.0 if tag in ("左前", "右后") else -1.0
        piv.rotation_euler.y = math.radians(12.0) * sgn * math.sin(phase)


TARGET = bpy.data.objects.new("PV_视线目标", None)
scene.collection.objects.link(TARGET)
cd = bpy.data.cameras.new("CAM_PREVIZ_S02")
cam = bpy.data.objects.new("CAM_PREVIZ_S02", cd)
scene.collection.objects.link(cam)
cam.data.sensor_width = 36.0
cam.data.lens = LENS
cons = cam.constraints.new('TRACK_TO')
cons.target = TARGET
cons.track_axis = 'TRACK_NEGATIVE_Z'
cons.up_axis = 'UP_Y'
scene.camera = cam
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
sh = scene.display.shading
sh.light, sh.color_type = 'STUDIO', 'MATERIAL'
sh.show_shadows, sh.show_cavity = False, False
sh.background_type = 'VIEWPORT'
sh.background_color = (0.74, 0.80, 0.84)
try:
    sh.studio_light = 'paint.sl'
except Exception:
    pass

n = int(round(DUR * FPS))
for f in range(1, n + 1):
    if PROBE and f > 1:
        break
    t = (f - 1) / FPS
    p = t / max(DUR - 1 / FPS, 1e-4)
    rx = RIDERS[0] + (RIDERS[1] - RIDERS[0]) * p
    set_riders(rx, t)
    cam.location = (CAM0[0], CAM0[1] + DRIFT_SPEED * t, CAM0[2])
    TARGET.location = (rx, DRIFT_SPEED * t, 1.55)
    # 动作源为 30fps，统一设一次场景帧（避免多次 frame_set 互相覆盖姿态），再叠加骨骼微调
    scene.frame_set(int(round(t * 30.0)) + 1)
    # 直接使用 UAL1 原生动作（不叠加手调骨骼偏角，避免局部关节僵硬）
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(FRAMES, "q_%04d.png" % f)
    bpy.ops.render.render(write_still=True)
print("QUAT_AB_DONE", f, "frames", "probe" if PROBE else "full")
