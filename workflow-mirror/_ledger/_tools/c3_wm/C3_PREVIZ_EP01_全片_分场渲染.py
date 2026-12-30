# -*- coding: utf-8 -*-
"""EP01 全 87 片段白模动态预演 · 分场渲染器（零额度，草稿留痕）

承 ep01_previs_data.py 统一清单，按场加载已验灰盒：
  S01 → C3_T4_崔寓灰盒_v3_人物白模光影.blend（隐藏旧人偶；补四扇屏/青瓷盏/手部代理）
  S02 → 复用 S02_十三镜横移_v3_QUAT动态白模 的 868 帧（本脚本不渲）
  S03 → 新建状元店门前轻量灰盒＋缩马
  S04/S05 → C3_T6_普救寺山门至廊下_EP01灰盒_v2.blend
人物层统一 quat_proxy.QuatActor（UAL1/UAL2 CC0，86 段动作，A2 身高、D3 七色），
每段独立实例、段末删除，规避 Blender 5 反复切换 slotted action 崩溃。

用法：
  blender -b --python 本脚本 -- S01 [probe]
  blender -b "T4.blend" --python 本脚本 -- S01 [probe]
  ...
输出：00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_全片白模动态预演/_frames/g_%04d.png
     同目录 _shots_<SCENE>.json
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import quat_proxy
import ep01_previs_data as DATA

ROOT = r"D:/漫剧/03_西厢记/21集_工作流"
BASE = os.path.join(ROOT, "00_全剧/drafts/C3_场景与道具")
BLEND_T4 = os.path.join(BASE, "C3_T4_崔寓灰盒_v3_人物白模光影.blend")
BLEND_T6 = os.path.join(BASE, "C3_T6_普救寺山门至廊下_EP01灰盒_v2.blend")
OUT = os.path.join(BASE, "previz_EP01/EP01_全片白模动态预演")
FRAMES = os.path.join(OUT, "_frames")
os.makedirs(FRAMES, exist_ok=True)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SCENE = argv[0] if argv else "S01"
PROBE = "probe" in argv
ONLY = set()
for a in argv:
    if a.startswith("only="):
        ONLY = set(a.split("=", 1)[1].split(","))
assert SCENE in ("S01", "S03", "S04", "S05"), "S02 复用 v3 帧，不需渲染"

FPS, W, H = DATA.FPS, DATA.W, DATA.H
SEGS = [s for s in DATA.SEGMENTS if s['scene'] == SCENE and (not ONLY or s['id'] in ONLY)]
# 逐段真实全局起始帧（按 D2 全 87 段顺序），确保 only= 局部重渲仍落到正确帧号
START_MAP = {}
_acc = 0
for _s in DATA.SEGMENTS:
    START_MAP[_s['id']] = _acc
    _acc += int(round(_s['dur'] * FPS))
SCENE_FLOOR = {'S01': DATA.S01_FLOOR, 'S03': 0.0, 'S04': 0.0, 'S05': DATA.P1}[SCENE]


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
    (coll or bpy.context.scene.collection).objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


def cyl(name, r, h, cx, cy, z0, material, coll=None, segs=20):
    bm = bmesh.new()
    M = Matrix.Translation(Vector((cx, cy, z0 + h / 2)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=r, radius2=r * 0.92, depth=h, matrix=M)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(material)
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def add_s01_props():
    """与 C3_T4_render_EP01_S01逐镜白模.py 同源：四扇屏、青瓷盏、手部代理。"""
    for ob in bpy.data.objects:
        if "窗示意" in ob.name:
            ob.hide_render = True
    for c in bpy.data.collections:
        if c.name.startswith("人偶_") or c.name.startswith("T4_人物"):
            c.hide_render = True
            for ob in c.objects:
                ob.hide_render = True
    props = bpy.data.collections.new("PV_S01_道具")
    bpy.context.scene.collection.children.link(props)
    m_screen = mat("PV_屏风", (0.36, 0.26, 0.18, 1))
    m_frame = mat("PV_屏框", (0.22, 0.15, 0.10, 1))
    m_cup = mat("PV_青瓷盏", (0.55, 0.72, 0.62, 1))
    m_hand = mat("PV_老夫人手", (0.42, 0.20, 0.52, 1))
    box("PV_四扇屏", (-31.0, 48.10, 1.35), (2.50, 0.10, 1.80), m_screen, coll=props)
    for i, sx in enumerate((-32.25, -31.0, -29.75)):
        box("PV_屏框_%d" % i, (sx, 48.10, 1.375), (0.08, 0.14, 1.85), m_frame, coll=props)
    cx, cy, cz = DATA.S01_CUP
    cyl("PV_青瓷盏", 0.05, 0.075, cx, cy, cz, m_cup, coll=props)
    bm = bmesh.new()
    M = Matrix.Translation(Vector((cx - 0.03, cy - 0.052, cz + 0.088))) @ Matrix.Diagonal((0.036, 0.05, 0.02, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0, matrix=M)
    me = bpy.data.meshes.new("PV_手_掌指"); bm.to_mesh(me); bm.free()
    hand = bpy.data.objects.new("PV_手_掌指", me); hand.data.materials.append(m_hand)
    props.objects.link(hand)
    bm = bmesh.new()
    M = Matrix.Translation(Vector((cx - 0.135, cy - 0.19, cz + 0.09))) @ Matrix.Diagonal((0.042, 0.15, 0.04, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1.0, matrix=M)
    me = bpy.data.meshes.new("PV_手_前臂"); bm.to_mesh(me); bm.free()
    arm = bpy.data.objects.new("PV_手_前臂", me); arm.data.materials.append(m_hand)
    props.objects.link(arm)
    return [hand, arm]


def build_s03():
    """状元店门前轻量灰盒：街面沿 X、铺面 y=0 朝 -Y，35/50mm 机位。"""
    env = bpy.data.collections.new("PV_S03_状元店灰盒")
    bpy.context.scene.collection.children.link(env)
    m_ground = mat("PV_街石", (0.62, 0.60, 0.56, 1))
    m_wall = mat("PV_店墙", (0.80, 0.75, 0.66, 1))
    m_wood = mat("PV_木构", (0.42, 0.28, 0.18, 1))
    m_roof = mat("PV_瓦顶", (0.34, 0.32, 0.30, 1))
    m_banner = mat("PV_幌子", (0.86, 0.82, 0.70, 1))
    m_horse = mat("PV_马", (0.40, 0.27, 0.18, 1))
    box("PV_街面", (0, -4, -0.05), (36, 20, 0.10), m_ground, coll=env)
    # 店面（门洞 x=0.2..2.0）
    box("PV_店墙左", (-2.4, 0, 1.7), (5.2, 0.35, 3.4), m_wall, coll=env)
    box("PV_店墙右", (3.5, 0, 1.7), (3.0, 0.35, 3.4), m_wall, coll=env)
    box("PV_门楣", (1.1, 0, 2.75), (1.8, 0.35, 1.3), m_wall, coll=env)
    box("PV_门内暗", (1.1, 0.28, 1.05), (1.8, 0.10, 2.10), m_wood, coll=env)
    for i, x in enumerate((-5.0, -2.4, 0.18, 2.02, 5.0)):
        box("PV_檐柱_%d" % i, (x, -0.35, 1.75), (0.22, 0.22, 3.5), m_wood, coll=env)
    box("PV_店檐", (0, -0.75, 3.62), (11.2, 1.8, 0.28), m_roof, coll=env)
    box("PV_店顶", (0, 0.4, 4.05), (10.8, 2.4, 0.55), m_roof, coll=env)
    box("PV_空白幌子", (3.2, -0.55, 2.10), (0.42, 0.06, 1.05), m_banner, coll=env)
    box("PV_幌杆", (3.2, -0.55, 2.72), (1.0, 0.08, 0.08), m_wood, coll=env)
    box("PV_拴马桩", (-1.0, -3.6, 0.55), (0.18, 0.18, 1.10), m_wood, coll=env)
    box("PV_长凳", (2.8, -1.5, 0.22), (1.8, 0.42, 0.44), m_wood, coll=env)
    # 缩马（承 §77 定版尺寸）
    horse = bpy.data.objects.new("PV_马_棕", None)
    env.objects.link(horse)
    horse.location = (-0.2, -3.4, 0.0)
    parts = [horse, box("PV_马身", (0, 0, 0.62), (1.35, 0.42, 0.42), m_horse, coll=env, parent=horse),
             box("PV_马颈", (-0.62, 0, 0.95), (0.34, 0.26, 0.44), m_horse, coll=env, parent=horse),
             box("PV_马头", (-0.84, 0, 1.12), (0.42, 0.22, 0.26), m_horse, coll=env, parent=horse)]
    pivots = []
    for tag, lx, ly in [("左前", -0.48, -0.16), ("右前", -0.48, 0.16),
                        ("左后", 0.48, -0.16), ("右后", 0.48, 0.16)]:
        piv = bpy.data.objects.new("PV_马腿枢_%s" % tag, None)
        piv.location = (lx, ly, 0.52); piv.parent = horse; env.objects.link(piv)
        parts.append(piv)
        parts.append(box("PV_马腿_%s" % tag, (0, 0, -0.26), (0.12, 0.12, 0.52),
                         m_horse, coll=env, parent=piv))
        pivots.append((piv, tag))
    return env, parts, pivots


def setup_render():
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("CAM_PREVIZ_EP01")
    cam = bpy.data.objects.new("CAM_PREVIZ_EP01", cd)
    sc.collection.objects.link(cam)
    cam.data.sensor_width = 36.0
    cam.data.clip_start = 0.05
    cam.data.clip_end = 500.0
    tgt = bpy.data.objects.new("PV_视线目标", None)
    sc.collection.objects.link(tgt)
    cons = cam.constraints.new('TRACK_TO')
    cons.target = tgt
    cons.track_axis = 'TRACK_NEGATIVE_Z'
    cons.up_axis = 'UP_Y'
    sc.camera = cam
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sh = sc.display.shading
    sh.light, sh.color_type = 'STUDIO', 'MATERIAL'
    sh.show_shadows, sh.show_cavity = False, False
    sh.background_type = 'VIEWPORT'
    sh.background_color = (0.74, 0.80, 0.84)
    try:
        sh.studio_light = 'paint.sl'
    except Exception:
        pass
    return cam, tgt


# ---------- 场景准备 ----------
if SCENE == 'S01':
    assert bpy.data.collections.get("T4_正厅"), "须在命令行显式加载 T4 灰盒 blend"
    hand_objs = add_s01_props()
    s03_env = s03_parts = s03_pivots = None
elif SCENE in ('S04', 'S05'):
    assert bpy.data.collections.get("T6_佛殿"), "须在命令行显式加载 T6 灰盒 blend"
    hand_objs = []
    s03_env = s03_parts = s03_pivots = None
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    hand_objs = []
    s03_env, s03_parts, s03_pivots = build_s03()

DOLLS = bpy.data.collections.new("PV_EP01_QUAT动态人物_%s" % SCENE)
bpy.context.scene.collection.children.link(DOLLS)
cam, tgt = setup_render()


def shortest_yaw(y0, y1, p):
    d = ((y1 - y0 + 180.0) % 360.0) - 180.0
    return y0 + d * p


def spawn_actors(seg, sid):
    out = []
    for i, a in enumerate(seg['actors']):
        act_name = a['action']
        if a.get('alt_action') and a.get('phase') is not None:
            pass
        actor = quat_proxy.QuatActor(a['char'], "PV_%s_%s_%d" % (sid, a['char'], i),
                                     loc=(a['p0'][0], a['p0'][1], a['z'] if a['z'] is not None else SCENE_FLOOR),
                                     yaw_deg=a['yaw0'], action=act_name, collection=DOLLS)
        out.append((a, actor))
    return out


def remove_actors(pairs):
    for a, actor in pairs:
        me = actor.mesh.data
        bpy.data.objects.remove(actor.mesh, do_unlink=True)
        bpy.data.objects.remove(actor.arm, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)


def lerp3(a, b, p):
    return tuple(a[i] + (b[i] - a[i]) * p for i in range(3))


frame_global = 0
log = []
probe_done = False
for si, seg in enumerate(SEGS, 1):
    sid = seg['id']
    n = int(round(seg['dur'] * FPS))
    frame_global = START_MAP[sid]
    cam.data.lens = seg['lens']
    pairs = spawn_actors(seg, sid)
    for f in range(1, n + 1):
        if PROBE and probe_done:
            break
        t = (f - 1) / FPS
        p = t / max(seg['dur'] - 1 / FPS, 1e-4)
        c0, c1 = seg['cam'], seg['cam_end'] or seg['cam']
        t0, t1 = seg['tgt'], seg['tgt_end'] or seg['tgt']
        cam.location = lerp3(c0, c1, p)
        tgt.location = lerp3(t0, t1, p)
        for a, actor in pairs:
            x = a['p0'][0] + (a['p1'][0] - a['p0'][0]) * p
            y = a['p0'][1] + (a['p1'][1] - a['p0'][1]) * p
            z = a['z'] if a['z'] is not None else SCENE_FLOOR
            actor.arm.location = (x, y, z)
            if a.get('yaw_keys'):
                kv = [(k[0], DATA.qyaw(k[1])) for k in a['yaw_keys']]
                yaw = kv[-1][1]
                for (p0, y0), (p1, y1) in zip(kv[:-1], kv[1:]):
                    if p <= p1 + 1e-6:
                        yaw = shortest_yaw(y0, y1, (p - p0) / max(p1 - p0, 1e-6))
                        break
            else:
                yaw = shortest_yaw(a['yaw0'], a['yaw1'], p)
            actor.arm.rotation_euler.z = math.radians(yaw)
            if a.get('yaw_keys') and f in (1, n // 2, n):
                from mathutils import Vector as _V
                print("YAW_KEY_DEBUG", sid, f, round(p, 2), round(yaw, 1),
                      "arm_z", round(math.degrees(actor.arm.rotation_euler.z), 1),
                      "fwd", tuple(round(x, 2) for x in (actor.arm.matrix_world.to_3x3() @ _V((0, -1, 0)))))
            act_name = a['action']
            if a.get('alt_action') and a.get('phase') is not None and t >= a['phase']:
                act_name = a['alt_action']
            if actor.action is None or actor.action.name != act_name:
                actor.set_action(act_name)
            actor.set_time(t, fps=FPS, speed=1.0, offset=float(si) * 3.0)
        if SCENE == 'S01':
            # C08 指尖离开盏边
            dx = 0.0 if sid != 'S01-C08-P1' else 0.045 * p
            hand_objs[0].location.x = dx
            hand_objs[1].location.x = dx * 0.6
        if SCENE == 'S03':
            show_horse = sid in ('S03-C01-P1', 'S03-C07-P1')
            for o in s03_parts:
                o.hide_render = not show_horse
            if show_horse:
                gait = 12.0 if sid == 'S03-C01-P1' else 10.0
                ph = t * 2.0 * math.pi * 1.05
                for piv, tag in s03_pivots:
                    sgn = 1.0 if tag in ("左前", "右后") else -1.0
                    piv.rotation_euler.y = math.radians(gait) * sgn * math.sin(ph)
                if sid == 'S03-C01-P1':
                    s03_parts[0].location.x = -1.7 + 1.5 * p
                elif sid == 'S03-C07-P1':
                    s03_parts[0].location.x = -0.2 + 1.4 * p
        frame_global += 1
        bpy.context.scene.render.filepath = os.path.join(FRAMES, "g_%04d.png" % frame_global)
        bpy.ops.render.render(write_still=True)
        if PROBE and f in (1, n // 2, n):
            bpy.context.scene.render.filepath = os.path.join(OUT, "_probe_%s_%s_%02d.png" % (SCENE, sid, f))
            bpy.ops.render.render(write_still=True)
    remove_actors(pairs)
    acts = "; ".join("%s@%s" % (a['char'], actor.action.name) for a, actor in pairs)
    log.append(dict(shot=sid, scene=SCENE, start=frame_global - n + 1, end=frame_global,
                    dur=seg['dur'], frames=n, lens=seg['lens'], scale=seg['scale'],
                    move=seg['move'], cam_start=seg['cam'], tgt_start=seg['tgt'],
                    cam_end=seg['cam_end'], tgt_end=seg['tgt_end'],
                    actors=acts, note=seg['note'], light=seg['light'],
                    yaw_keys={a['char']: a['yaw_keys'] for a in seg['actors'] if a.get('yaw_keys')}))
    print("SHOT_DONE", sid, "frames", n, "lens", seg['lens'], "actors", acts)
    if PROBE:
        break

with open(os.path.join(OUT, "_shots_%s.json" % SCENE), "w", encoding="utf-8") as fp:
    json.dump(log, fp, ensure_ascii=False, indent=2)
print("PREVIZ_EP01_%s_DONE" % SCENE, len(log), "shots", sum(x['frames'] for x in log), "frames")

# 2026-12-30 渲染后自动跑构图闸门（B3 第 7 项 / B0 §8 G1–G4；只算不渲）
# 09:3x 起硬拦截：白模有告警 -> SystemExit(3)；放行 `-- <场> --allow-gate-fail` 或 env COMPOSITION_GATE_ALLOW_FAIL=1
_ALLOW_GATE_FAIL = ("--allow-gate-fail" in argv)
try:
    from composition_gate_autorun import run_after_render
    run_after_render("PREVIZ_%s" % SCENE, os.path.join(OUT, "_composition_gate"), allow_fail=_ALLOW_GATE_FAIL)
except SystemExit:
    raise
except Exception as _e:  # noqa: BLE001
    print("COMPOSITION_GATE_SKIP", "PREVIZ_%s" % SCENE, repr(_e))
