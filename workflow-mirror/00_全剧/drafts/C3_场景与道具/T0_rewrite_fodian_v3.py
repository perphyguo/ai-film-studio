# -*- coding: utf-8 -*-
"""C3 T0 总平面沙盘 v3 · 方案 1 落地（2026-12-22 13:22 用户裁「用1方案」）

背景：`_ledger/reviews/C3_T3_佛殿灰盒_初验.md` §5-B 登记「40 m 面阔与 T0 场地相撞」，
      三选项：① 西路整体西移并重跑 T2（保 40 m）；② 认 v3 为画面尺度两套并存；③ 下调 v3 目标。
      用户选 ①。本脚本即选项 ① 的 T0 场地侧落地；T2 侧由 `T2_build_xixiang_court_v2.py` 同批完成。

做法：读 T0 v2 .blend →
  1) 删 v2 的佛殿 4 件，按锚点 v3 **全量**重建（面阔 40 m / 进深 24 m / 檐柱 8 / 脊 25）；
  2) 西路（`T0_西路` 集合）全体沿 X 平移 -10 m 至 -54.4…-23.6；
     同时把 2 根西路人形比例柱一并西移（其余中轴柱不动）；
  3) 寺墙西 / 寺内地面 / 寺墙北 / 寺墙南西 向西扩至 -56.6，把西移后的西路重新围进寺内；
  4) 东路沿用 v2 已东移 +8 m 的 6 件（X 27.6…44.4），不再改动；
  5) 新增 1 个间距校验机位，重渲染 5 机位 → save_as 落 v3（v1/v2 保留不动）。

坐标：+X 东、+Y 北、+Z 上，单位米。
关键间距：西路东缘 -23.6 ↔ 佛殿台基西缘 -21.0＝2.6 m 夹道（屋顶西缘 -21.2 → 2.4 m）；
          佛殿屋顶东缘 21.2 ↔ 东路斋堂/僧舍 27.6＝6.4 m；寺墙东 48.0 ↔ 东路 44.4＝3.6 m。
"""
import bpy, os
from mathutils import Vector

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
SRC = os.path.join(BASE, "C3_T0_普救寺总平面沙盘_v2.blend")
OUT_BLEND = os.path.join(BASE, "C3_T0_普救寺总平面沙盘_v3.blend")
OUT_DIR = os.path.join(BASE, "renders_T0_v3")

WEST_SHIFT = -10.0
W_OUT, W_IN = -56.6, -56.0   # 寺墙西 外/内缘；寺内地面西缘

bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene

M_GROUND = bpy.data.materials.get("地面")
M_SITE = bpy.data.materials.get("寺内地面")
M_WALL = bpy.data.materials.get("院墙")
M_BODY = bpy.data.materials.get("建筑体")
M_ROOF = bpy.data.materials.get("屋顶")
M_PLAT = bpy.data.materials.get("台基")

COLL_GROUND = bpy.data.collections.get("T0_地面")
COLL_AXIS = bpy.data.collections.get("T0_中轴")
COLL_WEST = bpy.data.collections.get("T0_西路")
COLL_EAST = bpy.data.collections.get("T0_东路")
COLL_PEOPLE = bpy.data.collections.get("T0_人物比例柱")
COLL_CAM = bpy.data.collections.get("T0_机位")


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


def roof(name, x0, x1, y0, y1, z_eave, z_ridge, m, c):
    ym = (y0+y1)/2.0
    verts = [(x0,y0,z_eave),(x1,y0,z_eave),(x1,y1,z_eave),(x0,y1,z_eave),
             (x0,ym,z_ridge),(x1,ym,z_ridge)]
    faces = [(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)]
    mesh = bpy.data.meshes.new(name); mesh.from_pydata(verts, [], faces); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); link(ob, c); return ob


def remove(nm):
    ob = bpy.data.objects.get(nm)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)
        print("REMOVED:", nm)


# ---------- 1) 佛殿按 v3 全量重建 ----------
for nm in ["佛殿_台基", "佛殿_踏跺", "佛殿_身", "佛殿_顶"]:
    remove(nm)

# 三级踏跺 Y 33..37（与中轴甬道相接）／月台 Y 37..41（4 m 深，随台基）
box("佛殿_踏跺", -3.5, 3.5, 33.0, 37.0, 0, 1.5, M_PLAT, COLL_AXIS)
box("佛殿_台基", -21.0, 21.0, 37.0, 67.0, 0, 1.5, M_PLAT, COLL_AXIS)
# 殿身：面阔九间 40 m（X ±20）／进深 24 m（Y 41..65）／檐柱 8（1.5→9.5）
box("佛殿_身", -20.0, 20.0, 41.0, 65.0, 1.5, 9.5, M_BODY, COLL_AXIS)
# 屋顶出际 1.2 m；脊 25（v3 全量，v2 只到 22）
roof("佛殿_顶", -21.2, 21.2, 39.4, 66.6, 9.5, 25.0, M_ROOF, COLL_AXIS)
print("REBUILT: 佛殿 v3 全量 面阔40m / 进深24m / 檐柱8 / 脊25 / 台基X±21 Y37..67")

# ---------- 2) 西路整体西移 -10 m ----------
west_moved = 0
for ob in list(COLL_WEST.objects):
    ob.location.x += WEST_SHIFT
    west_moved += 1
print("WEST_SHIFTED:", west_moved, "objects in T0_西路 by", WEST_SHIFT, "m")

people_moved = 0
for nm in ["张生_墙外_178", "莺莺_墙内_164"]:
    ob = bpy.data.objects.get(nm)
    if ob:
        ob.location.x += WEST_SHIFT
        people_moved += 1
print("WEST_SHIFTED_PEOPLE:", people_moved, "（中轴其余比例柱不动）")

# ---------- 3) 寺墙向西扩，把西移后的西路围进寺内 ----------
for nm in ["寺墙_西", "寺内地面", "寺墙_北", "寺墙_南西"]:
    remove(nm)

plane("寺内地面", W_IN, 48.0, -6, 112, 0.02, M_SITE, COLL_GROUND)
box("寺墙_西", W_OUT, W_IN, -6, 112, 0, 3.0, M_WALL, COLL_GROUND)
box("寺墙_北", W_OUT, 48.6, 111.4, 112.0, 0, 3.0, M_WALL, COLL_GROUND)
box("寺墙_南西", W_OUT, -8.0, -6.3, -5.7, 0, 3.0, M_WALL, COLL_GROUND)
print("SITE_EXTENDED: 寺墙西/寺内地面/寺墙北/寺墙南西 西扩至", W_OUT)

# ---------- 4) 东路不动（v2 已东移 +8m） ----------
east = [ob.name for ob in COLL_EAST.objects]
print("EAST_UNTOUCHED:", len(east), "objects; X 27.6..44.4")

# ---------- 5) 新机位：西路与佛殿间距校验 ----------
cd = bpy.data.cameras.new("CAM_T0v3_西路与佛殿间距_俯视")
cd.type = 'ORTHO'; cd.ortho_scale = 96; cd.clip_end = 1000
cam_new = bpy.data.objects.new("CAM_T0v3_西路与佛殿间距_俯视", cd)
COLL_CAM.objects.link(cam_new)
cam_new.location = Vector((-38, 55, 150))
d = Vector((-38, 55, 0)) - Vector((-38, 55, 150))
cam_new.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam_new["res"] = (1400, 1000)

render_cams = [
    ("CAM_T0_总平面_俯视", (1200, 1600)),
    ("CAM_T0_中轴", (1200, 1500)),
    ("CAM_T0_西路鸟瞰", (1500, 1000)),
    ("CAM_T0v2_佛殿放大_俯视", (1200, 1400)),
    ("CAM_T0v3_西路与佛殿间距_俯视", (1400, 1000)),
]

bpy.context.view_layer.update()
os.makedirs(OUT_DIR, exist_ok=True)
for nm, (w, h) in render_cams:
    cam = bpy.data.objects.get(nm)
    if not cam:
        print("SKIP missing camera:", nm); continue
    scene.camera = cam
    scene.render.resolution_x = w; scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    fname = os.path.join(OUT_DIR, nm.replace("CAM_", "") + ".png")
    scene.render.filepath = fname
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", fname)

scene.camera = bpy.data.objects.get("CAM_T0_总平面_俯视")
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("SAVED:", OUT_BLEND)

# ---------- 6) 冲突自检 ----------
def bounds_of(coll):
    xs = []
    for ob in coll.objects:
        if ob.type != 'MESH':
            continue
        for corner in ob.bound_box:
            xs.append((ob.matrix_world @ Vector(corner)).x)
    return (min(xs), max(xs)) if xs else (None, None)

wx0, wx1 = bounds_of(COLL_WEST)
ax0, ax1 = bounds_of(COLL_AXIS)
ex0, ex1 = bounds_of(COLL_EAST)
print("BOUNDS 西路 X %.2f..%.2f | 中轴 X %.2f..%.2f | 东路 X %.2f..%.2f" % (wx0, wx1, ax0, ax1, ex0, ex1))
print("GAP 西路东缘→佛殿台基西缘: %.2f m (expect 2.60)" % (-21.0 - wx1))
print("GAP 西路东缘→佛殿屋顶西缘: %.2f m (expect 2.40)" % (-21.2 - wx1))
print("GAP 佛殿屋顶东缘→东路西缘: %.2f m (expect 6.40)" % (ex0 - 21.2))
