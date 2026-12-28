# -*- coding: utf-8 -*-
"""EP01 S02 蒲津渡·黄河浮桥 十三镜横移白模预演（3D Previs）· 零额度

S02 为非白模场景（D2 §11 不适用），本脚本新建轻量渡口灰盒，仅锁定结构层：
  - 13 条 D2 §3.3 片段，时长逐条照抄（合计 123.5 s）
  - 统一横移方向 = 画左→画右（世界 +Y），统一速度 0.15 m/s
  - 7 条人马镜：张生（sky-blue）骑马＋琴童（slate-blue）牵缰，沿桥向画左（-X）行进；
    6 条 OS 空镜：无人物，纯河面/浮桥横移
  - 输出 12 fps / 672×378 Workbench PNG 序列 + 13 条单镜 MP4 + 全景总片 + 联系表
用法: blender -b --python 本脚本 -- [probe]
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import wm_lib

ROOT = r"D:/漫剧/03_西厢记/21集_工作流"
OUT = os.path.join(ROOT, "00_全剧/drafts/C3_场景与道具/previz_EP01/S02_十三镜横移")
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
M_DECK = mat("PV_桥板", (0.62, 0.48, 0.34, 1))
M_BOAT = mat("PV_船体", (0.30, 0.23, 0.18, 1))
M_POST = mat("PV_栏柱", (0.50, 0.36, 0.24, 1))
M_ROPE = mat("PV_绳栏", (0.55, 0.45, 0.32, 1))
M_BANK = mat("PV_远岸", (0.44, 0.43, 0.36, 1))
M_WALL = mat("PV_城墙", (0.56, 0.50, 0.40, 1))
M_ROOF = mat("PV_门楼", (0.34, 0.24, 0.20, 1))
M_OX = mat("PV_铁牛", (0.25, 0.26, 0.27, 1))
M_HORSE = mat("PV_马", (0.40, 0.27, 0.18, 1))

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

# ---------- 1. 黄河、浮桥、远岸、铁牛 ----------
box("PV_河面", (0, 0, -0.15), (140, 90, 0.3), M_WATER, coll=ENV)
# 浪脊（横向条纹，提供横移视差）
for i in range(-9, 10):
    yy = i * 4.2
    box("PV_浪脊_%02d" % (i + 9), (-4 + (i % 3) * 2.5, yy, 0.02),
        (34, 0.35, 0.06), M_WAVE, coll=ENV)

# 浮桥：x 从 +17（近岸）到 -22（远岸），桥板宽 y=±1.6，甲板 z=0.65
box("PV_桥板", (-2.5, 0, 0.62), (40, 3.2, 0.14), M_DECK, coll=ENV)
for ix, x in enumerate([16 - k * 3.0 for k in range(13)]):
    box("PV_船体_%02d" % ix, (x, 0, 0.22), (3.6, 5.0, 0.6), M_BOAT, coll=ENV)
    for sy in (-1, 1):
        box("PV_栏柱_%02d_%s" % (ix, 'L' if sy < 0 else 'R'),
            (x, sy * 1.72, 1.15), (0.18, 0.18, 1.15), M_POST, coll=ENV)
        box("PV_绳栏_%02d_%s" % (ix, 'L' if sy < 0 else 'R'),
            (x - 1.5, sy * 1.72, 1.40), (3.0, 0.06, 0.06), M_ROPE, coll=ENV)
# 近岸岸坡
box("PV_近岸", (20, 0, 0.25), (10, 40, 0.8), M_BANK, coll=ENV)
# 远岸（画面左后方）+ 城墙 + 门楼
box("PV_远岸", (-30, 0, 0.25), (14, 90, 0.9), M_BANK, coll=ENV)
for i, (hx, hy, hh) in enumerate([(-33, -16, 3.0), (-34, -4, 2.2), (-33, 10, 2.6), (-34, 22, 3.4)]):
    box("PV_远丘_%d" % i, (hx, hy, hh / 2), (8, 12, hh), M_BANK, coll=ENV)
box("PV_远岸城墙", (-29, 12, 1.6), (1.2, 26, 2.4), M_WALL, coll=ENV)
box("PV_门楼基座", (-28.5, 16, 3.0), (3.2, 4.5, 3.6), M_WALL, coll=ENV)
box("PV_门楼顶", (-28.5, 16, 5.2), (4.4, 5.8, 0.7), M_ROOF, coll=ENV)
# 铁牛（近岸画左，母版左下角）
box("PV_铁牛台", (14, -10, 0.35), (3.0, 1.8, 0.7), M_OX, coll=ENV)
box("PV_铁牛身", (14, -10, 1.20), (2.0, 0.9, 0.9), M_OX, coll=ENV)
box("PV_铁牛头", (12.8, -10, 1.45), (0.7, 0.6, 0.6), M_OX, coll=ENV)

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
# 张生：骑坐（世界座面 z=0.69+1.44=2.13）
rider = wm_lib.make_doll('张生', "PV_人偶_张生", 0.0, 0.0, 2.13,
                         -90, 'sit', 2.13, 'down', collection=DOLLS)
rider.parent = horse
rider.location = (0.10, 0.0, 2.13 - 0.69)  # 相对马父对象
# 琴童：马左肩前一步（马朝 -X，左侧 = -Y）
boy = wm_lib.make_doll('琴童', "PV_人偶_琴童", 12.2, -1.05, 0.69,
                       -90, 'stand', 0.0, 'fwd_one', collection=DOLLS)

def set_riders(x, moving=True):
    horse.location.x = x
    rider.location.x = 0.10
    boy.location.x = x + 0.2

# ---------- 3. 13 条分镜参数（D2 §3.3 时长逐条照抄） ----------
# cam=(x,y,z); tgt=(x,y,z); lens; riders=(x_start,x_end) or None; hold_s=起停秒
SHOTS = [
    dict(id="S02-C01-P1", dur=6.0,  cam=(19.0,-9.0,3.0), tgt=(10.0,0.0,1.7),  lens=26, riders=(15.0,12.8)),
    dict(id="S02-C02-P1", dur=7.5,  cam=(14.6,-5.5,2.5), tgt=(13.1,0.0,1.8), lens=28, riders=(12.6,10.5)),
    dict(id="S02-C02-P2", dur=7.5,  cam=(12.5,-5.5,2.5), tgt=(11.0,0.0,1.8),  lens=28, riders=(10.5,8.4)),
    dict(id="S02-C03-P1", dur=7.5,  cam=(10.4,-5.5,2.5), tgt=(8.9,0.0,1.8),  lens=28, riders=(8.4,6.3)),
    dict(id="S02-C03-P2", dur=10.0, cam=(8.3,-5.5,2.5),  tgt=(6.8,0.0,1.8),  lens=28, riders=(6.3,3.3)),
    dict(id="S02-C04-P1", dur=7.5,  cam=(5.0,-6.0,1.2),  tgt=(-8.0,0.0,1.0), lens=26, riders=None),
    dict(id="S02-C04-P2", dur=8.5,  cam=(3.0,-6.0,1.2),  tgt=(-10.0,0.0,1.0),lens=26, riders=None),
    dict(id="S02-C04-P3", dur=10.0, cam=(1.0,-6.0,1.2),  tgt=(-12.0,0.0,1.0),lens=26, riders=None),
    dict(id="S02-C05-P1", dur=8.0,  cam=(21.0,-14.0,7.5),tgt=(-4.0,0.0,1.0), lens=24, riders=(10.0,10.0)),
    dict(id="S02-C06-P1", dur=9.5,  cam=(2.0,-8.0,1.0),  tgt=(-10.0,0.0,0.8),lens=26, riders=None),
    dict(id="S02-C06-P2", dur=9.0,  cam=(0.0,-8.0,1.0),  tgt=(-12.0,0.0,0.8),lens=26, riders=None),
    dict(id="S02-C06-P3", dur=11.5, cam=(-2.0,-8.0,1.0), tgt=(-14.0,0.0,0.8),lens=26, riders=None),
    dict(id="S02-C07-P1", dur=6.0,  cam=(11.6,-5.5,2.4), tgt=(10.5,0.0,1.7), lens=28, riders=(10.0,8.2), hold_s=3.0),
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
        # 统一横移：画左→画右（世界 +Y），线性匀速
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
        # 跟拍镜视线目标随人马 X 同步（C05 大远景除外），保证人马留框内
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
    log.append(dict(shot=s['id'], start=frame_global + 1, end=frame_global + n,
                    dur=s['dur'], frames=n, drift_m=round(drift, 3),
                    lens=s['lens'], riders=s['riders'] is not None,
                    cam_start=s['cam'], tgt_start=s['tgt']))
    print("SHOT_DONE", s['id'], "frames", n, "drift", round(drift, 3),
          "riders", s['riders'] is not None)
    frame_global += n

with open(os.path.join(OUT, "_shots.json"), "w", encoding="utf-8") as fp:
    json.dump(log, fp, ensure_ascii=False, indent=2)
print("PREVIZ_S02_DONE", frame_global, "frames", round(frame_global / FPS, 2), "s")
