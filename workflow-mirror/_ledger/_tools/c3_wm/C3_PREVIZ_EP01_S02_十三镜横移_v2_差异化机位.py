# -*- coding: utf-8 -*-
"""EP01 S02 蒲津渡·黄河浮桥 十三镜横移白模预演 v2（差异化机位）· 零额度

v1 留痕不删；本版针对「13 镜很多重复」返工，按 D3 二批 §13–20 逐条景别与画面内容
重新分配机位/高度/焦段/视线，使 6 条 OS 空镜与 C05/C07 各自成景；
C02/C03 四条 D3 明写「同机位续」，保留同一机位参数但相机随人马推进（35mm 中景侧后马背）。
另修正 v1 人马 X 在 C05/C07 重置到 10.0 的断裂：全片 7 条人马镜 X 单调递减 15.0→1.5。
统一横移方向/速度不变：画左→画右（世界 +Y），0.15 m/s，13 条时长照抄 D2 §3.3（108.5 s）。
仅结构层示意，不像素复刻母版；0 生图／0 视频／0 API 额度。
用法: blender -b --python 本脚本 -- [probe]
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import wm_lib

ROOT = r"D:/漫剧/03_西厢记/21集_工作流"
OUT = os.path.join(ROOT, "00_全剧/drafts/C3_场景与道具/previz_EP01/S02_十三镜横移_v2_差异化机位")
FRAMES = os.path.join(OUT, "_frames")
os.makedirs(FRAMES, exist_ok=True)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PROBE = "probe" in argv

FPS = 8
W, H = 640, 360
DRIFT_SPEED = 0.15  # m/s，统一横移速度，画左→画右（世界 +Y）

# ---------- 0. 空场景 ----------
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

def box(name, loc, size, material, rot=None, coll=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(material)
    o.location = loc
    if rot:
        o.rotation_euler = rot
    (coll or scene.collection).objects.link(o)
    return o

ENV = bpy.data.collections.new("PV_S02_渡口灰盒")
scene.collection.children.link(ENV)

# ---------- 1. 黄河、光路、浮桥、远岸、铁牛、飞鸟 ----------
box("PV_河面", (0, 0, -0.15), (140, 90, 0.3), M_WATER, coll=ENV)
for i in range(-9, 10):
    yy = i * 4.2
    box("PV_浪脊_%02d" % (i + 9), (-4 + (i % 3) * 2.5, yy, 0.02),
        (34, 0.35, 0.06), M_WAVE, coll=ENV)
# 低晨光在水面的长光路（v2 新增：使「光路起/横移中」与「空桥」镜头可辨）
for i in range(-6, 8):
    xx = i * 4.0
    box("PV_光路_%02d" % (i + 6), (xx, -6.5 + (i % 3) * 0.9, 0.035),
        (2.6, 0.22, 0.03), M_GLINT, coll=ENV)

box("PV_桥板", (-2.5, 0, 0.62), (40, 3.2, 0.14), M_DECK, coll=ENV)
for ix, x in enumerate([16 - k * 3.0 for k in range(13)]):
    box("PV_船体_%02d" % ix, (x, 0, 0.22), (3.6, 5.0, 0.6), M_BOAT, coll=ENV)
    for sy in (-1, 1):
        box("PV_栏柱_%02d_%s" % (ix, 'L' if sy < 0 else 'R'),
            (x, sy * 1.72, 1.15), (0.18, 0.18, 1.15), M_POST, coll=ENV)
        box("PV_绳栏_%02d_%s" % (ix, 'L' if sy < 0 else 'R'),
            (x - 1.5, sy * 1.72, 1.40), (3.0, 0.06, 0.06), M_ROPE, coll=ENV)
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

# ---------- 2. 人马（色码人偶＋马替身） ----------
DOLLS = bpy.data.collections.new("PV_S02_人马")
scene.collection.children.link(DOLLS)

def make_horse(name, x, y, z0):
    g = bpy.data.objects.new(name, None)
    DOLLS.objects.link(g)
    parts = [
        ("身", (0, 0, 1.05), (2.2, 0.72, 0.78)),
        ("颈", (-0.95, 0, 1.45), (0.55, 0.42, 0.75)),
        ("头", (-1.25, 0, 1.72), (0.65, 0.35, 0.38)),
    ]
    for sx in (-0.75, 0.75):
        for sy in (-0.25, 0.25):
            parts.append(("腿", (sx, sy, 0.48), (0.16, 0.16, 0.78)))
    for i, (tag, loc, sz) in enumerate(parts):
        o = box("%s_%s%d" % (name, tag, i), loc, sz, M_HORSE, coll=DOLLS)
        o.parent = g
    g.location = (x, y, z0)
    return g

horse = make_horse("PV_马_棕", 12.0, 0.0, 0.69)
rider = wm_lib.make_doll('张生', "PV_人偶_张生", 0.0, 0.0, 2.13,
                         -90, 'sit', 2.13, 'down', collection=DOLLS)
rider.parent = horse
rider.location = (0.10, 0.0, 2.13 - 0.69)
boy = wm_lib.make_doll('琴童', "PV_人偶_琴童", 12.2, -1.05, 0.69,
                       -90, 'stand', 0.0, 'fwd_one', collection=DOLLS)

def set_riders(x, moving=True):
    horse.location.x = x
    rider.location.x = 0.10
    boy.location.x = x + 0.2

# ---------- 3. 13 条分镜参数（D2 §3.3 时长 / D3 二批景别逐条对应） ----------
# cam=(x,y,z); tgt=(x,y,z); lens; riders=(x_start,x_end) or None; hold_s=起停秒
SHOTS = [
    # 01 远景→中景（侧后·人马入画），24mm 带铁牛与桥头
    dict(id="S02-C01-P1", dur=6.0,  cam=(20.0,-10.5,3.5), tgt=(15.0,0.0,1.7), lens=24, riders=(15.0,12.8), scale="远景→中景(侧后)"),
    # 02–05 D3 明写「中景（侧后·马背）同机位续」：35mm 收紧，相机随人马推进
    dict(id="S02-C02-P1", dur=7.5,  cam=(14.6,-5.2,2.55), tgt=(12.6,0.0,1.8), lens=35, riders=(12.6,10.5), scale="中景(侧后·马背)"),
    dict(id="S02-C02-P2", dur=7.5,  cam=(12.5,-5.2,2.55), tgt=(10.5,0.0,1.8), lens=35, riders=(10.5,8.4),  scale="中景(同机位续)"),
    dict(id="S02-C03-P1", dur=7.5,  cam=(10.4,-5.2,2.55), tgt=(8.4,0.0,1.8),  lens=35, riders=(8.4,6.3),   scale="中景(同机位续)"),
    dict(id="S02-C03-P2", dur=10.0, cam=(8.3,-5.2,2.55),  tgt=(6.3,0.0,1.8),  lens=35, riders=(6.3,3.3),   scale="中景(同机位续)"),
    # 06–08 空镜：贴水铁牛＋光路 / 空桥船体 / 近船＋远岸门楼（三种不同机位与焦段）
    dict(id="S02-C04-P1", dur=7.5,  cam=(14.0,-6.0,0.55), tgt=(5.8,12.2,0.35),  lens=24, riders=None, scale="中景→远景(铁牛+光路)"),
    dict(id="S02-C04-P2", dur=8.5,  cam=(8.0,-8.5,1.30),  tgt=(-3.0,0.0,0.80),  lens=28, riders=None, scale="中景→远景(空桥船体)"),
    dict(id="S02-C04-P3", dur=10.0, cam=(1.5,-6.0,0.85),  tgt=(-19.0,6.0,1.30), lens=30, riders=None, scale="中景→远景(近船+门楼)"),
    # 09 大远景：高机位俯瞰整段河与桥，人马承 C03-P2 尾 X=3.3 驻足不动
    dict(id="S02-C05-P1", dur=8.0,  cam=(24.0,-20.0,9.5), tgt=(0.0,0.0,0.9),   lens=20, riders=(3.3,3.3), scale="大远景(桥头驻足)"),
    # 10–12 空镜：水面光路＋铁牛 / 桥柱右缘入画 / 船体＋门楼（与 C04 三组不重合）
    dict(id="S02-C06-P1", dur=9.5,  cam=(16.0,-9.0,0.40), tgt=(-10.0,-12.0,0.25), lens=22, riders=None, scale="远景(河面光路起)"),
    dict(id="S02-C06-P2", dur=9.0,  cam=(6.0,-12.0,0.70), tgt=(-10.0,-3.0,0.60),  lens=26, riders=None, scale="远景(桥柱右缘入画)"),
    dict(id="S02-C06-P3", dur=11.5, cam=(-1.0,-7.0,1.65), tgt=(-20.0,2.0,1.20),  lens=24, riders=None, scale="远景(船体+门楼)"),
    # 13 远景→中景：桥前勒马，马背齐平的侧后低机位，前 3s 停、后 3s 起步
    dict(id="S02-C07-P1", dur=6.0,  cam=(6.5,-3.2,2.05), tgt=(3.3,0.0,1.7), lens=28, riders=(3.3,1.5), hold_s=3.0, scale="远景→中景(桥前勒马)"),
]

TARGET = bpy.data.objects.new("PV_视线目标", None)
scene.collection.objects.link(TARGET)
cd = bpy.data.cameras.new("CAM_PREVIZ_S02")
cam = bpy.data.objects.new("CAM_PREVIZ_S02", cd)
scene.collection.objects.link(cam)
cam.data.sensor_width = 36.0
cam.data.clip_start = 0.1
cam.data.clip_end = 300.0
cons = cam.constraints.new('TRACK_TO')
cons.target = TARGET
cons.track_axis = 'TRACK_NEGATIVE_Z'
cons.up_axis = 'UP_Y'
scene.camera = cam

scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x = W
scene.render.resolution_y = H
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.color_type = 'MATERIAL'
sh.show_shadows = False
sh.show_cavity = False
sh.cavity_type = 'BOTH'
sh.background_type = 'VIEWPORT'
sh.background_color = (0.74, 0.80, 0.84)
try:
    sh.studio_light = 'paint.sl'
except Exception:
    pass

# ---------- 4. 逐镜渲染 ----------
frame_global = 0
log = []
probe_done = False
for si, s in enumerate(SHOTS, 1):
    n = int(round(s['dur'] * FPS))
    drift = DRIFT_SPEED * s['dur']
    hold = s.get('hold_s', 0.0)
    x0, x1 = s['riders'] if s['riders'] else (None, None)
    cam.data.lens = s['lens']
    for f in range(1, n + 1):
        if PROBE and probe_done:
            break
        t = (f - 1) / FPS
        p = t / max(s['dur'] - 1 / FPS, 1e-4)
        if x0 is not None:
            if hold > 0:
                rp = max(0.0, min(1.0, (t - hold) / max(s['dur'] - hold, 1e-4)))
            else:
                rp = p
            rx = x0 + (x1 - x0) * rp
            set_riders(rx)
            horse.hide_render = False; rider.hide_render = False; boy.hide_render = False
        else:
            rx = None
            horse.hide_render = True; rider.hide_render = True; boy.hide_render = True
        cam.location = (s['cam'][0], s['cam'][1] + DRIFT_SPEED * t, s['cam'][2])
        tx = rx if (rx is not None and s['id'] != 'S02-C05-P1') else s['tgt'][0]
        TARGET.location = (tx, s['tgt'][1] + DRIFT_SPEED * t, s['tgt'][2])
        scene.frame_set(frame_global + f)
        scene.render.filepath = os.path.join(FRAMES, "g_%04d.png" % (frame_global + f))
        bpy.ops.render.render(write_still=True)
        if PROBE and f == 20:
            probe_done = True
            print("PROBE_ONE_SHOT_5F_DONE")
            break
    if PROBE:
        break
    log.append(dict(shot=s['id'], scale=s['scale'], start=frame_global + 1, end=frame_global + n,
                    dur=s['dur'], frames=n, drift_m=round(drift, 3),
                    lens=s['lens'], riders=s['riders'] is not None,
                    cam_start=s['cam'], tgt_start=s['tgt']))
    print("SHOT_DONE", s['id'], "frames", n, "drift", round(drift, 3),
          "riders", s['riders'] is not None)
    frame_global += n

with open(os.path.join(OUT, "_shots.json"), "w", encoding="utf-8") as fp:
    json.dump(log, fp, ensure_ascii=False, indent=2)
print("PREVIZ_S02_V2_DONE", frame_global, "frames", round(frame_global / FPS, 2), "s")
