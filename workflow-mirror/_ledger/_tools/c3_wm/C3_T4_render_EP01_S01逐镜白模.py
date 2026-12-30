# -*- coding: utf-8 -*-
"""EP01 S01 逐镜白模（T4 崔寓灰盒，零积分）
- 打开 C3_T4_崔寓灰盒_v3_人物白模光影.blend（只读，不保存）
- 隐藏旧人偶／比例柱／窗示意；追加 EP01 用色码人偶（wm_lib）＋四扇屏体块＋青瓷盏
- 机位组 WM_S01_A/B/C/D/D2（见 STILLS），各渲 1344×756 EEVEE 一张
- 输出 renders_T4_EP01_S01逐镜白模/
用法: blender -b <blend> --python C3_T4_render_EP01_S01逐镜白模.py -- [only]
"""
import bpy, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import wm_lib

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
OUT_DIR = os.path.join(BASE, "renders_T4_EP01_S01逐镜白模")
os.makedirs(OUT_DIR, exist_ok=True)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = set(argv)

scene = bpy.context.scene
sun = bpy.data.objects.get("太阳_日光")
world = scene.world
_bg = world.node_tree.nodes.get("Background")

az, alt = 150.0, 35.0
a, e = math.radians(az), math.radians(alt)
s = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
sun.rotation_euler = (-s).normalized().to_track_quat('-Z', 'Y').to_euler()
sun.data.energy = 11.0
_bg.inputs[0].default_value = (0.62, 0.74, 0.92, 1.0)
_bg.inputs[1].default_value = 0.38
scene.view_settings.exposure = 0.10
scene.render.engine = 'BLENDER_EEVEE'
try:
    scene.eevee.taa_render_samples = 64
except Exception as ex:
    print("EEVEE_SKIP:", ex)
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 1344
scene.render.resolution_y = 756
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as ex:
    print("LOOK_SKIP:", ex)

# 隐藏旧人偶 / 比例柱 / 窗示意 / 旧机位渲染无关的人偶集合
for ob in bpy.data.objects:
    if "窗示意" in ob.name:
        ob.hide_render = True
for c in bpy.data.collections:
    if c.name.startswith("人偶_") or c.name.startswith("T4_人物"):
        c.hide_render = True
        for ob in c.objects:
            ob.hide_render = True

# --- 追加 EP01 S01 体块：四扇屏 + 青瓷盏（只在本脚本内存里，不保存 blend）
props = wm_lib.ensure_collection("WM_EP01_道具")


def add_box(name, x0, x1, y0, y1, z0, z1, color, coll):
    import bmesh
    from mathutils import Matrix
    bm = bmesh.new()
    M = Matrix.Translation(Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    m = bpy.data.materials.get("WM_道具_" + name) or bpy.data.materials.new("WM_道具_" + name)
    m.use_nodes = True
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            n.inputs['Base Color'].default_value = (*color, 1)
            n.inputs['Roughness'].default_value = 0.8
    me.materials.append(m)
    coll.objects.link(ob)
    return ob


def add_cyl(name, r, h, cx, cy, z0, color, coll, segs=20):
    import bmesh
    from mathutils import Matrix
    bm = bmesh.new()
    M = Matrix.Translation(Vector((cx, cy, z0 + h / 2)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r * 0.92, depth=h, matrix=M)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    m = bpy.data.materials.get("WM_道具_" + name) or bpy.data.materials.new("WM_道具_" + name)
    m.use_nodes = True
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            n.inputs['Base Color'].default_value = (*color, 1)
            n.inputs['Roughness'].default_value = 0.75
    me.materials.append(m)
    coll.objects.link(ob)
    return ob


# 四扇屏体块（主位座之后，北墙前）
add_box("WM_四扇屏", -32.25, -29.75, 48.05, 48.15, 0.45, 2.25, (0.36, 0.26, 0.18), props)
# 屏风框柱（四扇分隔）
for i, sx in enumerate((-32.25, -31.0, -29.75)):
    add_box("WM_屏框_%d" % i, sx - 0.04, sx + 0.04, 48.03, 48.17, 0.45, 2.3, (0.22, 0.15, 0.10), props)
# 青瓷盏（案面正中）
CUP = (-31.0, 46.62, 0.80)
add_cyl("WM_青瓷盏", 0.05, 0.075, CUP[0], CUP[1], CUP[2], (0.55, 0.72, 0.62), props)
# 手部代理（特写用）：深紫掌指 + 前臂，落在盏沿
import bmesh as _bm
from mathutils import Matrix as _M
def add_ell(name, radii, center, color, coll):
    bm = _bm.new()
    _Mx = _M.Translation(Vector(center)) @ _M.Diagonal((radii[0], radii[1], radii[2], 1))
    _bm.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0, matrix=_Mx)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    m = bpy.data.materials.get("WM_道具_" + name) or bpy.data.materials.new("WM_道具_" + name)
    m.use_nodes = True
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            n.inputs['Base Color'].default_value = (*color, 1); n.inputs['Roughness'].default_value = 0.85
    me.materials.append(m); coll.objects.link(ob); return ob

add_ell("WM_手_掌指", (0.036, 0.05, 0.02), (CUP[0] - 0.03, CUP[1] - 0.052, CUP[2] + 0.088), (0.42, 0.20, 0.52), props)
add_ell("WM_手_前臂", (0.042, 0.15, 0.04), (CUP[0] - 0.135, CUP[1] - 0.19, CUP[2] + 0.09), (0.42, 0.20, 0.52), props)

DOLLS = wm_lib.ensure_collection("WM_EP01_人偶")


def mk_cam(name, loc, target, lens):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cd = bpy.data.cameras.new(name)
        cam = bpy.data.objects.new(name, cd)
        scene.collection.objects.link(cam)
    cam.location = loc
    d = (Vector(target) - Vector(loc)).normalized()
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.sensor_width = 36.0
    cam.data.clip_start = 0.05
    return cam


# 主位 coords
SEAT = (-31.0, 47.45, 0.25, 0.95)  # x,y,z0,seat_top
FLOOR = 0.25

# still: (file, dolls=[(char,x,y,z0,yaw,pose,seat_z,arms)], cam=(loc,target,lens))
STILLS = {
    "WM-S01-A_中景_老夫人案与盏": dict(
        dolls=[('老夫人', SEAT[0], SEAT[1], FLOOR, 180, 'sit', 0.95, 'fwd')],
        cam=((-30.85, 43.90, 1.25), (-30.98, 47.30, 1.30), 35)),
    "WM-S01-B_近景_老夫人胸口至上": dict(
        dolls=[('老夫人', SEAT[0], SEAT[1], FLOOR, 180, 'sit', 0.95, 'fwd')],
        cam=((-30.90, 44.78, 1.22), (-30.99, 47.25, 1.34), 40)),
    "WM-S01-C_特写_指尖与盏边": dict(
        dolls=[],  # 本镜无身体入画：只用 props 里的手部代理（掌指+前臂）+ 青瓷盏
        cam=((-30.97, 45.70, 0.94), (-31.0, 46.62, 0.872), 55)),
    "WM-S01-D_中景_门内红娘": dict(
        dolls=[('红娘', -31.10, 42.95, FLOOR, 0, 'stand', 0.0, 'down')],
        cam=((-31.12, 46.45, 1.42), (-31.10, 41.20, 1.20), 28)),
    "WM-S01-D2_中景_红娘转身行礼": dict(
        dolls=[('红娘', -31.10, 43.45, FLOOR, 0, 'stand', 0.0, 'down')],
        cam=((-31.12, 46.45, 1.42), (-31.10, 41.20, 1.20), 28)),
    # 第二批 S01 F2 四条用（C14／C15／C16-P1,P2／C17）：门内双人、让门迈步、莺莺近景
    "WM-S01-E_中景_门内莺莺红娘": dict(
        dolls=[('崔莺莺', -30.92, 43.40, FLOOR, 0, 'stand', 0.0, 'fwd'), ('红娘', -31.50, 42.50, FLOOR, 0, 'stand', 0.0, 'down')],
        cam=((-31.12, 46.45, 1.42), (-31.10, 41.20, 1.20), 28)),
    "WM-S01-F_中景_让门迈步": dict(
        dolls=[('崔莺莺', -30.92, 43.90, FLOOR, 0, 'stand', 0.0, 'fwd'), ('红娘', -31.72, 42.90, FLOOR, 70, 'stand', 0.0, 'down')],
        cam=((-31.12, 46.45, 1.42), (-31.10, 41.20, 1.20), 28)),
    "WM-S01-G_近景_莺莺执花枝立门边": dict(
        dolls=[('崔莺莺', -31.03, 43.15, FLOOR, 0, 'stand', 0.0, 'fwd')],
        cam=((-31.12, 45.60, 1.45), (-31.03, 43.15, 1.47), 45)),
}

log = []
for fn, spec in STILLS.items():
    if ONLY and not any(o in fn for o in ONLY):
        continue
    wm_lib.clear_collection(DOLLS)
    for (char, x, y, z0, yaw, pose, seat_z, arms) in spec["dolls"]:
        wm_lib.make_doll(char, "WM_人偶_" + char, x, y, z0, yaw, pose, seat_z, arms, collection=DOLLS)
    loc, target, lens = spec["cam"]
    cam = mk_cam("CAM_" + fn[:8], loc, target, lens)
    scene.camera = cam
    scene.render.filepath = os.path.join(OUT_DIR, fn + ".png")
    bpy.ops.render.render(write_still=True)
    log.append("%s | cam %s -> %s lens %.0fmm" % (fn, loc, target, lens))
    print("RENDERED:", fn)

if not ONLY:
    with open(os.path.join(OUT_DIR, "_render_log.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(log) + "\n")
print("S01_WM_DONE")

# 2026-12-30 渲染后自动跑构图闸门（B3 第 7 项 / B0 §8 G1–G4；只算不渲）
# 09:3x 起硬拦截：白模有告警 -> SystemExit(3)；放行 `-- --allow-gate-fail` 或 env COMPOSITION_GATE_ALLOW_FAIL=1
_ALLOW_GATE_FAIL = ("--allow-gate-fail" in argv)
try:
    from composition_gate_autorun import run_after_render
    run_after_render("T4", os.path.join(OUT_DIR, "_composition_gate"), allow_fail=_ALLOW_GATE_FAIL)
except SystemExit:
    raise
except Exception as _e:  # noqa: BLE001
    print("COMPOSITION_GATE_SKIP", "T4", repr(_e))
