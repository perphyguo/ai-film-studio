# -*- coding: utf-8 -*-
"""EP01 S04-C18-P2 白模动态预演（3D Previs / 灰盒试片）· 零额度

只读引用 T6 v2 .blend，不保存回 v2。按 D3 F1-⑥ / D2 §3.4 / D4 P-C-Z：
  - 相机：WM-S04-10 同机位、40mm 固定焦距，5 s（120 帧 @24fps）缓推 0.18 m，
    末 0.5 s 结束保持；Track To 空物体锁视线。
  - 场景调度：莺莺独角（P-A「Exactly one person in frame」），站位 (-5.2,-2.2,1.5)，
    身体 yaw 55° 面向廊角；头部自颈部枢轴关键帧回眸（0° → -150°，末 1 s 定住）。
  - 输出：1344×756 PNG 序列 + 3 帧抽帧对照 + MP4（由 ffmpeg 合成）。
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import wm_lib

ROOT = r"D:/漫剧/03_西厢记/21集_工作流"
OUT = os.path.join(ROOT, "00_全剧/drafts/C3_场景与道具/previz_EP01")
os.makedirs(OUT, exist_ok=True)
FRAMES = os.path.join(OUT, "_frames_S04C18P2")
os.makedirs(FRAMES, exist_ok=True)

scene = bpy.context.scene
CHAR = '崔莺莺'
H = wm_lib.HEIGHTS[CHAR]
P1 = 1.5
POS = (-5.2, -2.2, P1)
BODY_YAW = 55.0
CAM_START = (-3.6, -2.1, 2.95)
CAM_TARGET = (-5.2, -2.15, 2.78)
LENS = 40.0
DOLLY_M = 0.18          # 5 s 内缓推距离（起始机位到目标约 1.61 m，约 11%）
FPS = 24
N_FRAMES = 120          # 5.0 s（D2 估时 4.5 s，平台 5 s 档）
MOVE_END = 108          # 末 12 帧 = 0.5 s 结束保持
HEAD_START = 18         # 0.75 s 起转
HEAD_END = 102          # 4.25 s 到位，末 0.75 s 定住
HEAD_TURN_DEG = -150.0  # 局部绕颈转回，使头部世界朝向约 -95°（朝镜头一侧）

# ---------- 1. 色码人偶 + 头部枢轴拆分 ----------
DOLLS = wm_lib.ensure_collection("WM_EP01_人偶")
wm_lib.clear_collection(DOLLS)
doll = wm_lib.make_doll(CHAR, "PREVIZ_人偶_崔莺莺", POS[0], POS[1], POS[2],
                        BODY_YAW, 'stand', 0.0, 'down', collection=DOLLS)
neck_z = 0.855 * H

def split_mesh_by_z(src_mesh, cut_z, lower_name, upper_name, pivot_z):
    def _part(keep_upper):
        bm = bmesh.new()
        bm.from_mesh(src_mesh)
        drop = [f for f in bm.faces
                if (f.calc_center_median().z >= cut_z) != keep_upper]
        bmesh.ops.delete(bm, geom=drop, context='FACES')
        loose = [v for v in bm.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context='VERTS')
        if keep_upper:
            for v in bm.verts:
                v.co.z -= pivot_z
        me = bpy.data.meshes.new(upper_name if keep_upper else lower_name)
        bm.to_mesh(me)
        bm.free()
        return me
    return _part(False), _part(True)

body_me, head_me = split_mesh_by_z(doll.data, 0.83 * H, "PREVIZ_身_崔莺莺", "PREVIZ_头_崔莺莺", neck_z)
doll.data = body_me
head = bpy.data.objects.new("PREVIZ_头_崔莺莺", head_me)
DOLLS.objects.link(head)
head.parent = doll
head.location = (0.0, 0.0, neck_z)
head.data.materials.append(wm_lib.get_mat(CHAR))

# 头部回眸关键帧（缓慢起转 → 定住）
head.rotation_euler = (0.0, 0.0, 0.0)
head.keyframe_insert(data_path="rotation_euler", index=2, frame=1)
head.rotation_euler = (0.0, 0.0, math.radians(-6.0))
head.keyframe_insert(data_path="rotation_euler", index=2, frame=HEAD_START)
head.rotation_euler = (0.0, 0.0, math.radians(HEAD_TURN_DEG))
head.keyframe_insert(data_path="rotation_euler", index=2, frame=HEAD_END)
head.keyframe_insert(data_path="rotation_euler", index=2, frame=N_FRAMES)

# ---------- 2. 相机：Track To 空物体 + 缓推关键帧 ----------
target = bpy.data.objects.new("PREVIZ_视线目标_莺莺", None)
scene.collection.objects.link(target)
target.location = CAM_TARGET

cd = bpy.data.cameras.new("CAM_PREVIZ_S04C18P2")
cam = bpy.data.objects.new("CAM_PREVIZ_S04C18P2", cd)
scene.collection.objects.link(cam)
cam.data.lens = LENS
cam.data.sensor_width = 36.0
cam.data.clip_start = 0.1
cam.data.clip_end = 500.0
cam.location = CAM_START
cons = cam.constraints.new('TRACK_TO')
cons.target = target
cons.track_axis = 'TRACK_NEGATIVE_Z'
cons.up_axis = 'UP_Y'
scene.camera = cam

fwd = (Vector(CAM_TARGET) - Vector(CAM_START)).normalized()
CAM_END = tuple(Vector(CAM_START) + fwd * DOLLY_M)
cam.location = CAM_START
cam.keyframe_insert(data_path="location", frame=1)
cam.location = CAM_END
cam.keyframe_insert(data_path="location", frame=MOVE_END)
cam.keyframe_insert(data_path="location", frame=N_FRAMES)
# 缓推匀速（无加减速抖动）；Blender 5.x 分层 Action 需从 channelbags 取 fcurves
def _iter_fcurves(action):
    if hasattr(action, 'fcurves'):
        yield from action.fcurves
        return
    for layer in getattr(action, 'layers', []):
        for strip in getattr(layer, 'strips', []):
            for bag in getattr(strip, 'channelbags', []):
                yield from bag.fcurves

if cam.animation_data and cam.animation_data.action:
    for fc in _iter_fcurves(cam.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

# ---------- 3. 低质 Workbench 输出（结构参考，不含材质细节） ----------
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x = 1344
scene.render.resolution_y = 756
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = N_FRAMES
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.color_type = 'MATERIAL'
sh.show_shadows = True
sh.show_cavity = True
sh.cavity_type = 'BOTH'
sh.background_type = 'WORLD'
try:
    sh.studio_light = 'paint.sl'
except Exception:
    pass
scene.render.film_transparent = False

print("PREVIZ_SETUP:",
      "cam", CAM_START, "->", CAM_END, "%.0fmm" % LENS,
      "| target", CAM_TARGET,
      "| doll", POS, "yaw", BODY_YAW, "head", HEAD_TURN_DEG,
      "| frames", N_FRAMES, "@", FPS)

for f in range(1, N_FRAMES + 1):
    scene.frame_set(f)
    scene.render.filepath = os.path.join(FRAMES, "frame_%04d.png" % f)
    bpy.ops.render.render(write_still=True)
    if f in (1, 60, HEAD_END, N_FRAMES):
        print("PREVIZ_FRAME:", f, "cam", tuple(round(v, 4) for v in cam.location),
              "head_deg", round(math.degrees(head.rotation_euler.z), 1))

print("PREVIZ_DONE")
