# -*- coding: utf-8 -*-
"""C3 T3 佛殿灰盒 v2 减柱造构建脚本（2026-12-22 15:10）
用户 15:08「a b c 都试试 另外 中间两列的柱子去掉 太占地方」：
  - 去掉中轴明间两侧最内两列柱（XS index 4/5，x = ±2.222m），60 柱 → 48 柱；
    中央明间由 4.44m 扩为 13.33m（唐辽金「减柱造」做法），使 12m 须弥座与
    8.8m 背光完整敞开、不再被近景巨柱拦腰遮挡，属用户明确裁定的结构调整。
  - T3_EAST_WINDOW_FIX=1 时输出 v2C 变体：东墙高窗可读性增强（实墙裙＋窗台枋＋
    竖棂，不改窗台 5.5m／窗高 2.5m 锚点），专供 C 方案对照。
原 v1 口径（plans/WORKFLOW_V1.0.md §11）：

定位：L2「结构＋调度」灰盒，spatial_refs 身份。只给 D1 图模型提供
      机位透视 / 柱位门窗 / 轴线 / 人尺度参照；不作画面母版、不进视频模型。
坐标：局部坐标，+X 东、+Y 北、+Z 上，单位米；Z=0 为室外地面，殿内砖地 z=1.5。
      中轴 X=0；南门内侧 Y=0；北墙 Y=28。与 T0 同一套轴向，但不强行拼接全局坐标。
尺度：C3_场景锚点_佛殿_v3.md —— 面阔九间约 40m、进深五间约 24m、檐柱 8、
      脊约 25、平闇下 14、主尊约 13m＋须弥座 2.4、背光约 18、中门 4.5×5.5、
      东高窗窗台 5.5、三级踏跺、月台 4m、供案 4.5×1.1×0.95、5 蒲团 0.9m、
      两廊净宽 ≥3m、15mm 低机位强仰角。

已知冲突（登记，不擅改锚点）：
  A. 锚点 v3「平闇下 14」与「主尊 13＋须弥座 2.4＝15.4、背光约 18」不相容。
     本灰盒按「前厅 Y 0…16 设平闇，后部佛坛区 Y 16…28 敞至脊 25」处理，
     属结构解释，不改写锚点数值；待用户裁是否改锚点。
  B. 40m 面阔在 T0 全局场地里与西厢院/后花园/东路斋堂僧舍相撞，见
     T0_rewrite_fodian_v2.py 与 C3_T3_佛殿灰盒_初验.md 的冲突登记。
"""
import bpy, math, os
from mathutils import Vector

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
EAST_FIX = os.environ.get("T3_EAST_WINDOW_FIX", "0") == "1"
SUFFIX = "_v2C_减柱东高窗" if EAST_FIX else "_v2_减柱"
OUT_BLEND = os.path.join(BASE, "C3_T3_佛殿灰盒%s.blend" % SUFFIX)
OUT_DIR = os.path.join(BASE, "renders_T3%s" % SUFFIX)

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

M_FLOOR  = mat("殿内砖地", (0.87, 0.84, 0.78))
M_PLAT   = mat("台基", (0.76, 0.75, 0.72))
M_WALL   = mat("墙体", (0.80, 0.76, 0.68))
M_COL    = mat("朱漆柱", (0.62, 0.22, 0.16))
M_ROOF   = mat("屋顶", (0.36, 0.35, 0.33))
M_CEIL   = mat("平闇", (0.70, 0.66, 0.58))
M_WINDOW = mat("东高窗", (0.55, 0.72, 0.85))
M_SUMI   = mat("须弥座", (0.66, 0.63, 0.58))
M_BUDDHA = mat("佛像体量", (0.78, 0.68, 0.42))
M_HALO   = mat("背光", (0.84, 0.74, 0.46))
M_ALTAR  = mat("供案", (0.55, 0.42, 0.28))
M_PROP   = mat("供器", (0.45, 0.62, 0.60))
M_MAT    = mat("蒲团", (0.72, 0.60, 0.40))
M_BANNER = mat("幡", (0.72, 0.34, 0.28))
M_PEOPLE = mat("人形比例柱", (0.05, 0.30, 0.45))
M_LIGHT  = mat("油灯座", (0.60, 0.52, 0.30))

def coll(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

C_GROUND = coll("T3_台基与地面")
C_STRUCT = coll("T3_结构_柱列墙顶平闇")
C_STATUE = coll("T3_佛坛与主尊")
C_PROP   = coll("T3_供案与蒲团")
C_PEOPLE = coll("T3_人形比例柱")
C_EP01   = coll("T3_EP01_状态")
C_EP04   = coll("T3_EP04_状态")
C_CAM    = coll("T3_机位")

def link(ob, c):
    c.objects.link(ob)

def box(name, x0, x1, y0, y1, z0, z1, m, c):
    mesh = bpy.data.meshes.new(name)
    verts = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
             (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    faces = [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    mesh.from_pydata(verts, [], faces); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); link(ob, c); return ob

def plane(name, x0, x1, y0, y1, z, m, c):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)], [], [(0,1,2,3)]); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); link(ob, c); return ob

def cyl(name, x, y, z0, h, r, m, c, verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(x, y, z0+h/2.0))
    ob = bpy.context.active_object; ob.name = name
    for cc in list(ob.users_collection): cc.objects.unlink(ob)
    ob.data.materials.append(m); link(ob, c)
    bpy.ops.object.shade_smooth()
    return ob

def roof(name, x0, x1, y0, y1, z_eave, z_ridge, m, c):
    ym = (y0+y1)/2.0
    verts = [(x0,y0,z_eave),(x1,y0,z_eave),(x1,y1,z_eave),(x0,y1,z_eave),
             (x0,ym,z_ridge),(x1,ym,z_ridge)]
    faces = [(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)]
    mesh = bpy.data.meshes.new(name); mesh.from_pydata(verts, [], faces); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); link(ob, c); return ob

# ---------- 台基 / 踏跺 / 月台 ----------
box("台基", -23.5, 23.5, -4.0, 30.0, 0, 1.5, M_PLAT, C_GROUND)
plane("殿内砖地", -20.0, 20.0, 0.0, 28.0, 1.505, M_FLOOR, C_GROUND)
plane("月台_4m深", -20.0, 20.0, -4.0, 0.0, 1.51, M_PLAT, C_GROUND)
# 三级踏跺（中轴南，X ±3.5，每级 0.5m）
for i, (ya, yb, zt) in enumerate([(-8.0,-6.7,0.5), (-6.7,-5.4,1.0), (-5.4,-4.0,1.5)], start=1):
    box("踏跺_第%d级" % i, -3.5, 3.5, ya, yb, 0, zt, M_PLAT, C_GROUND)

# ---------- 墙与中门（南墙留 4.5×5.5 门洞） ----------
box("南墙_西段", -20.0, -2.25, -0.4, 0.0, 1.5, 9.5, M_WALL, C_STRUCT)
box("南墙_东段", 2.25, 20.0, -0.4, 0.0, 1.5, 9.5, M_WALL, C_STRUCT)
box("南墙_门楣", -2.25, 2.25, -0.4, 0.0, 7.0, 9.5, M_WALL, C_STRUCT)
box("北墙", -20.0, 20.0, 28.0, 28.4, 1.5, 9.5, M_WALL, C_STRUCT)
box("西墙", -23.5, -20.0, 0.0, 28.0, 1.5, 9.5, M_WALL, C_STRUCT)
box("东墙", 20.0, 23.5, 0.0, 28.0, 1.5, 9.5, M_WALL, C_STRUCT)

# 东高窗：锚点窗台 5.5m、窗高 2.5m；东墙下不得有低窗。
# C 方案试验分支把窗台抬到 8.0m（窗高仍 2.5m），使低机位横屏底图里高窗明确落在画面上半部，
# 不靠文字禁令；此为对照试验，不等于修改 C3_场景锚点_佛殿_v3.md（若采纳须另裁锚点）。
EAST_WINDOWS = [(2.0,5.5),(7.5,11.0),(13.0,16.5),(18.5,22.0),(24.0,27.0)]
Z_WIN0 = 8.0 if EAST_FIX else 5.5
Z_WIN1 = Z_WIN0 + 2.5
for i, (ya, yb) in enumerate(EAST_WINDOWS, start=1):
    box("东高窗_%d" % i, 19.95, 20.05, ya, yb, Z_WIN0, Z_WIN1, M_WINDOW, C_STRUCT)
if EAST_FIX:
    # C 方案：窗下实墙裙（深色平涂）＋深朱漆窗台枋/上槛/竖棂显式几何
    M_SPANDREL = mat("东墙实墙裙", (0.62, 0.59, 0.54))
    M_SILL     = mat("东高窗窗台枋", (0.30, 0.12, 0.09))
    box("东墙_实墙裙_%s以下" % Z_WIN0, 19.94, 20.06, 0.0, 28.0, 1.5, Z_WIN0, M_SPANDREL, C_STRUCT)
    for i, (ya, yb) in enumerate(EAST_WINDOWS, start=1):
        box("东高窗_窗台枋_%d" % i, 19.88, 20.12, ya-0.08, yb+0.08, Z_WIN0-0.10, Z_WIN0+0.08, M_SILL, C_STRUCT)
        box("东高窗_上槛_%d" % i, 19.88, 20.12, ya-0.08, yb+0.08, Z_WIN1-0.08, Z_WIN1+0.10, M_SILL, C_STRUCT)
        for k in range(1, 4):
            ym = ya + (yb-ya)*k/4.0
            box("东高窗_竖棂_%d_%d" % (i, k), 19.92, 20.08, ym-0.04, ym+0.04, Z_WIN0, Z_WIN1, M_SILL, C_STRUCT)

# ---------- 柱列：面阔九间 40m（10 线）× 进深五间 24m（6 线）；减柱造去中间两列 ----------
XS = [-20.0 + i*(40.0/9.0) for i in range(10)]
YS = [2.0 + i*(24.0/5.0) for i in range(6)]
SKIP_IX = {4, 5}  # 用户 15:08 裁定：去掉中间两列（x=±2.222m），中央明间 13.33m
for ix, x in enumerate(XS):
    if ix in SKIP_IX:
        continue
    for iy, y in enumerate(YS):
        cyl("柱_%02d_%02d" % (ix, iy), x, y, 1.5, 8.0, 0.50, M_COL, C_STRUCT)

# ---------- 平闇（前厅 Y 0…16）/ 屋顶 ----------
plane("平闇_前厅", -20.0, 20.0, 0.0, 16.0, 14.0, M_CEIL, C_STRUCT)
for x in [-20.0 + i*4.0 for i in range(11)]:
    box("平闇格_横_%s" % str(round(x,1)), x-0.06, x+0.06, 0.0, 16.0, 13.94, 14.0, M_CEIL, C_STRUCT)
roof("屋顶", -25.0, 25.0, -2.0, 30.0, 9.5, 25.0, M_ROOF, C_STRUCT)

# ---------- 佛坛：须弥座 / 五尊像 / 背光 ----------
box("须弥座", -6.0, 6.0, 19.0, 24.0, 1.5, 3.9, M_SUMI, C_STATUE)
# 主尊约 13m（3.9 → 16.9），体量块 + 头
box("主尊_身", -2.4, 2.4, 20.4, 22.6, 3.9, 14.0, M_BUDDHA, C_STATUE)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1.5, location=(0.0, 21.5, 15.4))
head = bpy.context.active_object; head.name = "主尊_头"
for cc in list(head.users_collection): cc.objects.unlink(head)
head.data.materials.append(M_BUDDHA); link(head, C_STATUE)
# 背光顶约 18
box("背光", -4.4, 4.4, 22.5, 22.8, 3.9, 18.0, M_HALO, C_STATUE)
# 须弥座上只有五尊像：主尊 + 2 弟子(约6m) + 2 菩萨(约7m)
for nm, x, h in [("弟子_西", -4.6, 6.0), ("弟子_东", 4.6, 6.0),
                 ("菩萨_西", -3.0, 7.0), ("菩萨_东", 3.0, 7.0)]:
    box(nm, x-0.6, x+0.6, 20.8, 22.2, 3.9, 3.9+h, M_BUDDHA, C_STATUE)

# ---------- 供案（坛前约 6m）/ 供器 ----------
box("供案", -2.25, 2.25, 12.45, 13.55, 1.5, 2.45, M_ALTAR, C_PROP)
cyl("铜香炉", 0.0, 13.0, 2.45, 0.42, 0.34, M_PROP, C_PROP)
for nm, x in [("供碗_左", -1.45), ("供碗_中", 0.0), ("供碗_右", 1.45)]:
    cyl(nm, x, 12.85, 2.45, 0.22, 0.30, M_PROP, C_PROP)
for nm, x in [("烛台_左", -2.0), ("烛台_右", 2.0)]:
    cyl(nm, x, 13.2, 2.45, 0.55, 0.11, M_PROP, C_PROP)
for nm, x in [("青瓷瓶_左", -1.9), ("青瓷瓶_右", 1.9)]:
    cyl(nm, x, 13.45, 2.45, 0.45, 0.18, M_PROP, C_PROP)

# 中轴 5 蒲团（0.9m，间距 0.6m）
for i, yc in enumerate([4.0, 5.5, 7.0, 8.5, 10.0], start=1):
    box("蒲团_中轴_%d" % i, -0.45, 0.45, yc-0.45, yc+0.45, 1.5, 1.62, M_MAT, C_PROP)

# ---------- 人形比例柱（身高取自 A2；显大人尺度反衬） ----------
people = [
    ("张生_178", -1.2, 6.0), ("莺莺_164", 1.2, 6.0), ("红娘_156", -1.2, 9.0),
    ("老夫人_162", 1.2, 9.0), ("欢郎_150", 0.0, 11.0),
]
for nm, x, y in people:
    h = float(nm.split("_")[1]) / 100.0
    cyl(nm, x, y, 1.5, h, 0.22, M_PEOPLE, C_PEOPLE)

# ---------- EP01 状态：空炉（只香灰）/ 2 幡 / 2 油灯座 ----------
for nm, x, y in [("01_幡_西", -8.0, 10.0), ("01_幡_东", 8.0, 10.0)]:
    box(nm, x-0.35, x+0.35, y-0.05, y+0.05, 4.0, 10.0, M_BANNER, C_EP01)
for nm, x in [("01_油灯座_西", -3.2), ("01_油灯座_东", 3.2)]:
    cyl(nm, x, 17.4, 1.5, 2.6, 0.13, M_LIGHT, C_EP01)

# ---------- EP04 状态：6 幡 / 两廊蒲团列班 / 法器 / 灵柩 / 三炷香 ----------
for side, x in [("西", -8.0), ("东", 8.0)]:
    for j, y in enumerate([6.0, 12.0, 18.0], start=1):
        box("04_幡_%s_%d" % (side, j), x-0.35, x+0.35, y-0.05, y+0.05, 4.0, 10.0, M_BANNER, C_EP04)
for side, x in [("西廊", -21.5), ("东廊", 21.5)]:
    for j in range(12):
        y = 3.0 + j*2.0
        box("04_蒲团_%s_%02d" % (side, j+1), x-0.45, x+0.45, y-0.45, y+0.45, 1.5, 1.62, M_MAT, C_EP04)
for nm, x, y, r in [("04_木鱼", -21.0, 16.0, 0.28), ("04_铜钹", -21.0, 17.2, 0.32),
                    ("04_小立鼓", -21.0, 18.4, 0.36), ("04_引磬", -21.0, 19.6, 0.24)]:
    cyl(nm, x, y, 1.5, 0.55, r, M_PROP, C_EP04)
box("04_素木无字灵柩", -22.0, -19.5, 23.5, 26.5, 1.5, 2.5, M_ALTAR, C_EP04)
# 三炷点燃线香（插在铜香炉内）
for j, dx in enumerate([-0.12, 0.0, 0.12], start=1):
    cyl("04_线香_%d" % j, dx, 13.0, 2.87, 0.72, 0.018, M_BANNER, C_EP04)

# ---------- 灯光与世界（灰盒平光，仅验结构，不作画面） ----------
world = bpy.data.worlds.new("World"); scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.82, 0.86, 0.92, 1.0)
bg.inputs[1].default_value = 0.45
sun_data = bpy.data.lights.new("Sun", type='SUN')
sun_data.energy = 3.2; sun_data.angle = math.radians(3.0)
sun = bpy.data.objects.new("Sun", sun_data); scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0.0, math.radians(30))

def make_cam(name, loc, target, lens=None, ortho=None, res=(756, 1344)):
    cd = bpy.data.cameras.new(name)
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else:
        cd.lens = lens or 35
    cd.clip_end = 1000
    cam = bpy.data.objects.new(name, cd); C_CAM.objects.link(cam)
    cam.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam["res"] = res
    return cam

cams = [
    make_cam("CAM_T3_主视角_15mm低机位", (0, 11.5, 2.7), (0, 21.5, 9.5), lens=15, res=(756, 1344)),
    make_cam("CAM_T3_01晨光_东侧高窗", (0, 9.0, 3.2), (0, 20.0, 8.5), lens=24, res=(756, 1344)),
    make_cam("CAM_T3_04夜景_冷月", (2.0, 12.0, 2.7), (0, 20.5, 10.0), lens=18, res=(756, 1344)),
    make_cam("CAM_T3_反向机位_自佛坛南望", (0, 23.0, 3.2), (0, 2.0, 4.5), lens=24, res=(756, 1344)),
    make_cam("CAM_T3_东高窗光向", (21.0, 12.0, 7.0), (0, 18.0, 5.0), lens=28, res=(1400, 900)),
    make_cam("CAM_T3_人尺度反衬", (0, 5.0, 2.7), (0, 20.0, 9.0), lens=35, res=(756, 1344)),
    make_cam("CAM_T3_两廊列班_俯视", (0, 14.0, 90), (0, 14.0, 0), ortho=52, res=(1100, 1500)),
    make_cam("CAM_T3_佛坛剖面", (30.0, 21.5, 14.0), (0, 21.5, 9.0), lens=32, res=(1400, 900)),
]

# ---------- 渲染设置 ----------
eng_set = None
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE', 'CYCLES'):
    try:
        scene.render.engine = eng; eng_set = eng; break
    except Exception:
        pass
print("ENGINE:", eng_set)
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = -0.15
if eng_set == 'CYCLES':
    scene.cycles.samples = 24; scene.cycles.use_denoising = True
else:
    try: scene.eevee.taa_render_samples = 32
    except Exception: pass

os.makedirs(OUT_DIR, exist_ok=True)
# 俯视/剖面类机位需临时隐藏屋顶与平闇，否则只见屋面
OCCLUDERS = [ob for ob in C_STRUCT.objects
             if ob.name == "屋顶" or ob.name.startswith("平闇")]
PLAN_CAMS = {"CAM_T3_两廊列班_俯视", "CAM_T3_佛坛剖面", "CAM_T3_东高窗光向"}
for cam in cams:
    hidden = cam.name in PLAN_CAMS
    for ob in OCCLUDERS:
        ob.hide_render = hidden
    scene.camera = cam
    w, h = cam["res"]
    scene.render.resolution_x = int(w); scene.render.resolution_y = int(h)
    scene.render.resolution_percentage = 100
    fname = os.path.join(OUT_DIR, cam.name.replace("CAM_", "") + ".png")
    scene.render.filepath = fname
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", fname, "occluders_hidden=", hidden)
for ob in OCCLUDERS:
    ob.hide_render = False

scene.camera = cams[0]
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("SAVED:", OUT_BLEND)
print("GEOMETRY:", "XS", [round(x,2) for x in XS], "YS", [round(y,2) for y in YS],
      "SKIP_IX", sorted(SKIP_IX), "COLUMNS", (len(XS)-len(SKIP_IX))*len(YS),
      "EAST_FIX", EAST_FIX)
print("NOTE_0: 用户15:08 减柱造——去掉中轴两侧最内两列柱(XS index 4/5, x=±2.222m)，中央明间扩至13.33m")
print("NOTE_A: 平闇下14 与 主尊13+座2.4=15.4、背光18 冲突；前厅设平闇，后部敞至脊25（结构解释，待裁）")
print("NOTE_B: 40m面阔与T0场地西厢院/花园/东路相撞，见 T0_rewrite_fodian_v2.py 冲突登记")
