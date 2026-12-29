# -*- coding: utf-8 -*-
"""Zero-rig capsule blocking test (GMR research follow-up E2 step 1).

Standalone blank stage: floor grid + wall with a single-leaf doorway + two capsule
proxies with facing wedges.  4.0 s @ 24 fps = 96 frames, 1920x1080, fixed camera.

Story (4 beats): doorway encounter -> maid yields sideways -> closest pass -> pass & leave.
Only object location + Z rotation are keyframed (no rig, no mesh deformation).

Usage:
  blender -b -P build_capsule_blocking.py -- [frames] [samples]
    frames: "all" (default) or comma list like "1,36,46,96" or "test"
"""
import sys, os, json, math, time
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view

ROOT = r"D:\漫剧\03_西厢记\21集_工作流\_ledger\reviews\raw_research_20261229_capsule_blocking"
OUT = os.path.join(ROOT, "out")
FRAMES_DIR = os.path.join(OUT, "renders", "frames")
os.makedirs(FRAMES_DIR, exist_ok=True)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sel = argv[0] if argv else "all"
samples = int(argv[1]) if len(argv) > 1 else 24

FPS = 24
NFRAMES = 96          # 4.0 s @ 24 fps
RES_X, RES_Y = 1920, 1080
FONT_PATH = r"C:\Windows\Fonts\simhei.ttf"


def s2l(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexlin(h):
    h = h.lstrip("#")
    return tuple(s2l(int(h[i:i + 2], 16)) for i in (0, 2, 4))


# ---------------------------------------------------------------- scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "CAPSULE_BLOCKING"
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = NFRAMES
scene.unit_settings.system = "METRIC"
scene.frame_set(1)


def new_coll(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


c_set = new_coll("SET")
c_char = new_coll("CHARS")
c_cam = new_coll("CAMERA_LIGHT")
c_stamp = new_coll("STAMP")


def mat(name, hexcol, rough=0.85, emit=None, emit_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*hexlin(hexcol), 1.0)
    b.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.25
    if emit:
        b.inputs["Emission Color"].default_value = (*hexlin(emit), 1.0)
        b.inputs["Emission Strength"].default_value = emit_strength
    return m


M_FLOOR = mat("floor", "#918D86", 0.9)
M_WALL = mat("wall", "#C4C0B8", 0.92)
M_FRAME = mat("doorframe", "#473C33", 0.7)
M_LEAF = mat("doorleaf", "#5C4F44", 0.75)
M_GRID = mat("grid", "#6F6C66", 0.9)
M_A = mat("cap_A_yingying", "#B02C45", 0.62)
M_B = mat("cap_B_hongniang", "#14688A", 0.62)
M_WEDGE = mat("facing_wedge", "#F7EFDD", 0.55, emit="#F7EFDD", emit_strength=0.25)
M_STAMP_TXT = mat("stamp_txt", "#FFFFFF", 0.5, emit="#FFFFFF", emit_strength=2.2)
M_STAMP_BG = mat("stamp_bg", "#000000", 0.9, emit="#0B0C0E", emit_strength=1.0)


# ---------------------------------------------------------------- geometry helpers
def add_box(coll, name, mn, mx, m, rot_z_deg=0.0, pivot=None):
    """Axis aligned box between mn/mx; optional Z rotation about pivot (plane point)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    cx, cy, cz = [(mn[i] + mx[i]) / 2 for i in range(3)]
    sx, sy, sz = [(mx[i] - mn[i]) for i in range(3)]
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * sx + cx
        v.co.y = v.co.y * sy + cy
        v.co.z = v.co.z * sz + cz
    if rot_z_deg:
        p = Vector((pivot[0], pivot[1], 0.0))
        R = Matrix.Rotation(math.radians(rot_z_deg), 4, "Z")
        for v in bm.verts:
            v.co = p + (R @ (v.co - p))
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


# floor
add_box(c_set, "floor", (-7.0, -7.0, -0.10), (7.0, 5.0, 0.0), M_FLOOR)

# wall with doorway (clear opening 0.90 w x 2.05 h, wall thickness 0.24)
DOOR_HW = 0.45
DOOR_H = 2.05
WALL_T = 0.24
WALL_H = 2.90
WALL_W = 4.20
add_box(c_set, "wall_L", (-WALL_W, -WALL_T / 2, 0.0), (-DOOR_HW, WALL_T / 2, WALL_H), M_WALL)
add_box(c_set, "wall_R", (DOOR_HW, -WALL_T / 2, 0.0), (WALL_W, WALL_T / 2, WALL_H), M_WALL)
add_box(c_set, "wall_T", (-DOOR_HW, -WALL_T / 2, DOOR_H), (DOOR_HW, WALL_T / 2, WALL_H), M_WALL)
# door frame (jambs + lintel), protrudes 3 cm each wall face
add_box(c_set, "jamb_L", (-DOOR_HW - 0.08, -0.15, 0.0), (-DOOR_HW, 0.15, DOOR_H + 0.10), M_FRAME)
add_box(c_set, "jamb_R", (DOOR_HW, -0.15, 0.0), (DOOR_HW + 0.08, 0.15, DOOR_H + 0.10), M_FRAME)
add_box(c_set, "lintel", (-DOOR_HW - 0.08, -0.15, DOOR_H), (DOOR_HW + 0.08, 0.15, DOOR_H + 0.10), M_FRAME)

# door leaf swung open into the room (hinged at left jamb, 102 deg)
LEAF_ANG = 150.0
hinge = Matrix.Translation(Vector((-DOOR_HW, 0.14, 0.0)))
Rz = Matrix.Rotation(math.radians(LEAF_ANG), 4, "Z")
leaf_c = hinge @ Rz @ Vector((0.90 / 2, 0.0, 2.04 / 2))
leaf = add_box(c_set, "door_leaf", (0, 0, 0), (0.90, 0.045, 2.04), M_LEAF)
for v in leaf.data.vertices:
    v.co = hinge @ Rz @ v.co
leaf.data.update()

# floor grid (0.5 m), thin strips slightly above floor
gme = bpy.data.meshes.new("grid")
gbm = bmesh.new()
LW = 0.012
LX0, LX1 = -3.5, 3.5
LY0, LY1 = -5.5, 3.0
for i in range(int((LX1 - LX0) / 0.5) + 1):
    x = LX0 + i * 0.5
    g = bmesh.ops.create_cube(gbm, size=1.0)["verts"]
    for v in g:
        v.co = Vector((x + v.co.x * LW, (LY0 + LY1) / 2 + v.co.y * (LY1 - LY0), 0.003 + v.co.z * 0.002))
for j in range(int((LY1 - LY0) / 0.5) + 1):
    y = LY0 + j * 0.5
    g = bmesh.ops.create_cube(gbm, size=1.0)["verts"]
    for v in g:
        v.co = Vector(((LX0 + LX1) / 2 + v.co.x * (LX1 - LX0), y + v.co.y * LW, 0.003 + v.co.z * 0.002))
gbm.to_mesh(gme)
gbm.free()
gme.materials.append(M_GRID)
grid = bpy.data.objects.new("grid_floor", gme)
c_set.objects.link(grid)

# ---------------------------------------------------------------- capsule proxy
def make_capsule(name, H, r, coll, body_mat, wedge_mat):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    try:
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r)
    except TypeError:
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, diameter=r)
    cyl_half = H / 2.0 - r
    for v in bm.verts:
        if v.co.z > 0:
            v.co.z += cyl_half
        elif v.co.z < 0:
            v.co.z -= cyl_half
        v.co.z += H / 2.0
    for f in bm.faces:
        f.material_index = 0
        f.smooth = True
    # facing wedge (points to local -Y = forward)
    zc = 0.80 * H
    hw, hh = 0.075, 0.070
    y0 = -r + 0.05
    y1 = -r - 0.21
    vb = [
        bm.verts.new((-hw, y0, zc - hh)),
        bm.verts.new((hw, y0, zc - hh)),
        bm.verts.new((hw, y0, zc + hh)),
        bm.verts.new((-hw, y0, zc + hh)),
    ]
    va = bm.verts.new((0.0, y1, zc))
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        f = bm.faces.new((vb[a], vb[b], va))
        f.material_index = 1
        f.smooth = False
    f = bm.faces.new((vb[3], vb[2], vb[1], vb[0]))
    f.material_index = 1
    f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.materials.append(body_mat)
    me.materials.append(wedge_mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob["height_m"] = H
    ob["radius_m"] = r
    return ob


# A = 崔莺莺 164 cm, r 0.21 ; B = 红娘 156 cm, r 0.20
capA = make_capsule("CHR_A_Yingying", 1.64, 0.21, c_char, M_A, M_WEDGE)
capB = make_capsule("CHR_B_Hongniang", 1.56, 0.20, c_char, M_B, M_WEDGE)

# ---------------------------------------------------------------- keyframes (t s, x, y, heading deg)
# heading 0 = facing -Y (towards camera); +90 = facing +X (screen right)
KEYS_A = [
    (-0.550, 0.125, 2.28, -4.0),   # pre-roll (curve continuity, outside shot)
    (0.000, 0.12, 1.70, -4.0),
    (0.750, 0.13, 1.00, -2.0),
    (1.375, 0.11, 0.35, -6.0),
    (1.875, 0.04, -0.26, 4.0),     # B3 closest pass
    (2.375, 0.26, -0.80, 20.0),
    (3.250, 0.72, -1.58, 28.0),
    (4.000, 1.05, -2.36, 24.0),    # B4 leave
    (4.550, 1.27, -2.88, 24.0),    # post-roll (still walking at cut)
]
KEYS_B = [
    (-0.450, -1.57, -2.56, 158.0), # pre-roll (already walking at cut)
    (0.000, -1.35, -2.05, 158.0),  # B1 start
    (0.600, -1.08, -1.40, 155.0),
    (1.200, -0.72, -0.82, 140.0),
    (1.458, -0.56, -0.56, 82.0),   # B2 yield: side-on, stopped
    (1.875, -0.56, -0.48, 84.0),   # B3 closest pass
    (2.250, -0.56, -0.48, 80.0),
    (2.550, -0.30, -0.34, 128.0),
    (3.050, -0.02, 0.20, 168.0),
    (3.500, 0.10, 0.62, 180.0),
    (4.000, 0.12, 1.05, 184.0),    # B4 leave (inside room)
    (4.650, 0.06, 1.66, 186.0),    # post-roll (still walking at cut)
]

# make default keyframe interpolation comfort (auto-clamped bezier)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"
try:
    bpy.context.preferences.edit.keyframe_new_handle_type = "AUTO_CLAMPED"
except Exception:
    pass


def key_char(ob, keys):
    for (t, x, y, hdg) in keys:
        f = 1 + t * FPS
        ob.location = (x, y, 0.0)
        ob.rotation_euler = Euler((0.0, 0.0, math.radians(hdg)), "XYZ")
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_euler", frame=f)


key_char(capA, KEYS_A)
key_char(capB, KEYS_B)

# linear-ish hold: make sure B's hold segment (1.458-2.25) is not overshooting -> auto-clamped covers it

# ---------------------------------------------------------------- camera
cam_data = bpy.data.cameras.new("CAM_blocking")
cam_data.lens = 35.0
cam_data.sensor_width = 36.0
cam_data.sensor_fit = "HORIZONTAL"
cam_data.clip_start = 0.05
cam_data.clip_end = 100.0
cam = bpy.data.objects.new("CAM_blocking", cam_data)
c_cam.objects.link(cam)
cam_loc = Vector((0.62, -6.30, 1.82))
cam_tgt = Vector((0.00, -0.40, 0.66))
cam.location = cam_loc
cam.rotation_euler = (cam_tgt - cam_loc).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

# ---------------------------------------------------------------- lights + world
def add_area(name, loc, tgt, power, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = power
    ld.shape = "DISK"
    ld.size = size
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    c_cam.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


add_area("key", (2.8, -4.8, 4.8), (0.0, -0.5, 0.8), 760, 4.0, (1.0, 0.97, 0.93))
add_area("fill", (-3.4, -2.0, 3.2), (0.0, -0.6, 0.8), 230, 4.0, (0.93, 0.96, 1.0))
add_area("room_top", (0.4, 2.2, 3.6), (0.1, 1.0, 0.6), 420, 3.5, (1.0, 0.98, 0.95))
add_area("door_front_fill", (0.0, 0.9, 2.7), (0.0, 0.2, 0.9), 90, 1.5, (1.0, 1.0, 1.0))

world = bpy.data.worlds.new("W")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.28, 0.31, 0.36, 1.0)
bg.inputs[1].default_value = 0.50
scene.world = world

# ---------------------------------------------------------------- stamp (camera-parented, 1 m in front)
font = bpy.data.fonts.load(FONT_PATH)


def make_text(name, body, x, y, size, align="LEFT"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = font
    cu.size = size
    cu.align_x = align
    cu.align_y = "BOTTOM"
    cu.materials.append(M_STAMP_TXT)
    ob = bpy.data.objects.new(name, cu)
    c_stamp.objects.link(ob)
    ob.parent = cam
    ob.location = (x, y, -1.0)
    return ob


def make_plane(name, x0, x1, y0, y1, m):
    me = bpy.data.meshes.new(name)
    vs = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    c_stamp.objects.link(ob)
    ob.parent = cam
    ob.location = (0, 0, -1.004)
    return ob


make_plane("stamp_bg_title", -0.505, -0.012, 0.250, 0.288, M_STAMP_BG)
make_plane("stamp_bg_time", -0.505, -0.055, -0.288, -0.250, M_STAMP_BG)
txt_title = make_text("stamp_title", "零绑定胶囊体走位小样 v1 · 门口错身 · 4.0s/96f", -0.495, 0.257, 0.0195)
txt_time = make_text("stamp_time", "t=0.00s f001", -0.495, -0.280, 0.0215)

# ---------------------------------------------------------------- render settings
scene.render.engine = "BLENDER_EEVEE"
dev = "EEVEE"
try:
    scene.eevee.taa_render_samples = samples
except Exception as e:
    print("EEVEE samples err", e, flush=True)
scene.render.resolution_x = RES_X
scene.render.resolution_y = RES_Y
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.compression = 30
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scene.view_settings.exposure = 0.10
scene.view_settings.gamma = 1.0

print("BUILD ok | device", dev, "| lens", cam_data.lens, "| frames", NFRAMES, flush=True)

# save blend before rendering
blend_path = os.path.join(OUT, "capsule_blocking_v1.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print("SAVED", blend_path, flush=True)

# ---------------------------------------------------------------- which frames
if sel == "all":
    frames = list(range(1, NFRAMES + 1))
elif sel == "test":
    frames = [1, 18, 36, 46, 62, 96]
else:
    frames = [int(x) for x in sel.split(",")]

# ---------------------------------------------------------------- metrics (evaluated from the real fcurves)
CHARS = [("A", capA, 0.21, 1.64), ("B", capB, 0.20, 1.56)]


def capsule_sample_points(ob, r, H):
    """world-space surface sample points of the capsule (for silhouette projections)."""
    M = ob.matrix_world
    pts = []
    for zi in range(0, 13):
        z = H * zi / 12.0
        if z < r:
            rr = math.sqrt(max(r * r - (r - z) ** 2, 0.0))
        elif z > H - r:
            rr = math.sqrt(max(r * r - (z - (H - r)) ** 2, 0.0))
        else:
            rr = r
        for ai in range(0, 24):
            a = 2 * math.pi * ai / 24
            pts.append(M @ Vector((rr * math.cos(a), rr * math.sin(a), z)))
    return pts


def sd_rect(px, py, x0, x1, y0, y1):
    dx = max(x0 - px, 0.0, px - x1)
    dy = max(y0 - py, 0.0, py - y1)
    if dx == 0 and dy == 0:
        return -min(px - x0, x1 - px, py - y0, y1 - py)  # inside: negative
    return math.hypot(dx, dy)


SOLIDS = [
    ("wall_L", -WALL_W, -DOOR_HW, -WALL_T / 2, WALL_T / 2),
    ("wall_R", DOOR_HW, WALL_W, -WALL_T / 2, WALL_T / 2),
    ("jamb_L", -DOOR_HW - 0.08, -DOOR_HW, -0.15, 0.15),
    ("jamb_R", DOOR_HW, DOOR_HW + 0.08, -0.15, 0.15),
]

frames_data = []
for f in range(1, NFRAMES + 1):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    d = {"f": f, "t": round((f - 1) / FPS, 4)}
    for (tag, ob, r, H) in CHARS:
        pos = ob.matrix_world.translation
        hdg = math.degrees(ob.rotation_euler.z)
        fwd = (math.sin(math.radians(hdg)), -math.cos(math.radians(hdg)))
        # silhouette projection
        us, vs = [], []
        for p in capsule_sample_points(ob, r, H):
            co = world_to_camera_view(scene, cam, p)
            us.append(co.x)
            vs.append(co.y)
        c3 = world_to_camera_view(scene, cam, Vector((pos.x, pos.y, H / 2)))
        # wall clearance
        minc = 1e9
        for (nm, x0, x1, y0, y1) in SOLIDS:
            minc = min(minc, sd_rect(pos.x, pos.y, x0, x1, y0, y1) - r)
        d[tag] = {
            "x": round(pos.x, 4), "y": round(pos.y, 4), "hdg": round((hdg + 180) % 360 - 180, 2),
            "fwd": [round(fwd[0], 3), round(fwd[1], 3)],
            "u": round(c3.x, 4), "v": round(c3.y, 4), "depth": round(c3.z, 3),
            "umin": round(min(us), 4), "umax": round(max(us), 4),
            "vmin": round(min(vs), 4), "vmax": round(max(vs), 4),
            "wall_clear": round(minc, 4),
        }
    # derived between-char
    dx = d["B"]["x"] - d["A"]["x"]; dy = d["B"]["y"] - d["A"]["y"]
    d["dist"] = round(math.hypot(dx, dy), 4)
    d["clear"] = round(d["dist"] - 0.41, 4)
    d["A_left_of_B"] = d["A"]["u"] < d["B"]["u"]
    # conservative occlusion test: bbox overlap in screen space
    ov_u = min(d["A"]["umax"], d["B"]["umax"]) - max(d["A"]["umin"], d["B"]["umin"])
    ov_v = min(d["A"]["vmax"], d["B"]["vmax"]) - max(d["A"]["vmin"], d["B"]["vmin"])
    d["occl_bbox"] = bool(ov_u > 0 and ov_v > 0)
    d["ov_u_px"] = round(max(ov_u, 0) * RES_X, 1)
    d["ov_v_px"] = round(max(ov_v, 0) * RES_Y, 1)
    frames_data.append(d)

# speeds & heading-vs-velocity (central difference)
for i, d in enumerate(frames_data):
    i0 = max(i - 1, 0); i1 = min(i + 1, len(frames_data) - 1)
    dt = (i1 - i0) / FPS
    for tag in ("A", "B"):
        vx = (frames_data[i1][tag]["x"] - frames_data[i0][tag]["x"]) / dt
        vy = (frames_data[i1][tag]["y"] - frames_data[i0][tag]["y"]) / dt
        sp = math.hypot(vx, vy)
        d[tag]["speed"] = round(sp, 3)
        if sp > 0.08:
            hdg = math.radians(d[tag]["hdg"])
            fx, fy = math.sin(hdg), -math.cos(hdg)
            cosang = max(-1.0, min(1.0, (fx * vx + fy * vy) / sp))
            d[tag]["mismatch"] = round(math.degrees(math.acos(cosang)), 1)
        else:
            d[tag]["mismatch"] = None
        d[tag]["vel_hdg"] = round(math.degrees(math.atan2(vx, -vy)), 1) if sp > 0.08 else None

metrics = {
    "meta": {
        "fps": FPS, "frames": NFRAMES, "duration_s": NFRAMES / FPS, "res": [RES_X, RES_Y],
        "lens_mm": cam_data.lens, "sensor_mm": 36.0,
        "cam_loc": [round(v, 3) for v in cam_loc], "cam_tgt": [round(v, 3) for v in cam_tgt],
        "door_clear_w": 0.90, "door_clear_h": DOOR_H, "wall_t": WALL_T,
        "A": {"name": "崔莺莺", "height": 1.64, "r": 0.21},
        "B": {"name": "红娘", "height": 1.56, "r": 0.20},
    },
    "keys": {"A": KEYS_A, "B": KEYS_B},
    "frames": frames_data,
}
with open(os.path.join(OUT, "metrics.json"), "w", encoding="utf-8") as fh:
    json.dump(metrics, fh, ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- render
t_all = time.time()
for f in frames:
    scene.frame_set(f)
    t = (f - 1) / FPS
    txt_time.data.body = "t=%.2fs  f%03d   A 崔莺莺(164) · B 红娘(156)" % (t, f)
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(FRAMES_DIR, "f_%04d.png" % f)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("RENDER f%03d %.2fs (%.2f s)" % (f, t, time.time() - t0), flush=True)
print("RENDER_DONE", len(frames), "frames in", round(time.time() - t_all, 1), "s", flush=True)

# ---------------------------------------------------------------- quick summary print
minclear = min(frames_data, key=lambda d: d["clear"])
occl = [d["f"] for d in frames_data if d["occl_bbox"]]
minov = min(frames_data, key=lambda d: d["ov_u_px"]) if occl == [] else None
print("SUMMARY min_clear %.3f m at f%d t=%.2f (A %.2f,%.2f  B %.2f,%.2f)" % (
    minclear["clear"], minclear["f"], minclear["t"], minclear["A"]["x"], minclear["A"]["y"], minclear["B"]["x"], minclear["B"]["y"]), flush=True)
print("SUMMARY occl_bbox_frames", occl, flush=True)
print("SUMMARY min_wall_clear A %.3f B %.3f" % (
    min(d["A"]["wall_clear"] for d in frames_data), min(d["B"]["wall_clear"] for d in frames_data)), flush=True)
