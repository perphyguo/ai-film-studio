# -*- coding: utf-8 -*-
"""C3 T0 总平面沙盘 v2 · 佛殿尺度回写（2026-12-22）
用户 12:48「改这个规则 并且 补 t3 佛殿灰盒」；配套 WORKFLOW §11 的 L2 调度校验。

做法：读 T0 v1 .blend → 删旧佛殿 4 件 → 按 v3 锚点「可落地部分」重建 →
      东路斋堂/僧舍东移避让 → save_as 落 v2（v1 保留不动）→ 重渲染 3 机位。
坐标不变：+X 东、+Y 北、+Z 上，单位米。

【部分回写，非完整回写】v3 锚点要 40m 面阔 / 25m 脊；本 v2 取 36m 台基 / 32m 殿身 / 22m 脊。
原因：40m 面阔（X ±20 以上）在 T0 场地内与下列既有几何相撞，不能静默改动：
  - 西厢院 X -44…-14, Y 18…50（T2 灰盒，03/09/12 三集共用，含隔墙 2.3m / 蹬石）
  - 后花园 X -44…-14, Y 50…72（T2 灰盒，香案/太湖石/角门）
  - 东路斋堂 X 19.6…34.4, Y 43.6…56.4；僧舍 X 19.6…36.4, Y 59.6…72.4
即便本 v2 的 X -18…18 台基，仍与西厢院/花园在 X -18…-14 有 4m 重叠（登记为待裁冲突）。
东路已东移 +8m 至 X 27.6…44.4，避开佛殿且在寺墙 X ±48.6 内。
待用户裁：① 西路整体西移并重跑 T2（保 40m 面阔）；② 认 v3 为画面尺度、场地维持较小体量；
          ③ 缩小 v3 目标。详见 _ledger/reviews/C3_T3_佛殿灰盒_初验.md 冲突登记。
"""
import bpy, os
from mathutils import Vector

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
SRC = os.path.join(BASE, "C3_T0_普救寺总平面沙盘_v1.blend")
OUT_BLEND = os.path.join(BASE, "C3_T0_普救寺总平面沙盘_v2.blend")
OUT_DIR = os.path.join(BASE, "renders_T0_v2")

bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene

M_PLAT = bpy.data.materials.get("台基")
M_BODY = bpy.data.materials.get("建筑体")
M_ROOF = bpy.data.materials.get("屋顶")
COLL_AXIS = bpy.data.collections.get("T0_中轴")

def link(ob, c):
    c.objects.link(ob)

def box(name, x0, x1, y0, y1, z0, z1, m, c):
    mesh = bpy.data.meshes.new(name)
    verts = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
             (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    faces = [(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    mesh.from_pydata(verts, [], faces); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); link(ob, c); return ob

def roof(name, x0, x1, y0, y1, z_eave, z_ridge, m, c):
    ym = (y0+y1)/2.0
    verts = [(x0,y0,z_eave),(x1,y0,z_eave),(x1,y1,z_eave),(x0,y1,z_eave),
             (x0,ym,z_ridge),(x1,ym,z_ridge)]
    faces = [(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)]
    mesh = bpy.data.meshes.new(name); mesh.from_pydata(verts, [], faces); mesh.update()
    ob = bpy.data.objects.new(name, mesh); ob.data.materials.append(m); link(ob, c); return ob

# ---------- 删旧佛殿 4 件 ----------
for nm in ["佛殿_台基", "佛殿_踏跺", "佛殿_身", "佛殿_顶"]:
    ob = bpy.data.objects.get(nm)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)
        print("REMOVED:", nm)

# ---------- 按 v3 可落地部分重建（台基 36m / 殿身 32×22 / 檐柱 8 / 脊 22） ----------
box("佛殿_台基", -18.0, 18.0, 41.0, 69.0, 0, 1.5, M_PLAT, COLL_AXIS)
box("佛殿_踏跺", -3.5, 3.5, 37.0, 41.0, 0, 1.5, M_PLAT, COLL_AXIS)
box("佛殿_身", -16.0, 16.0, 45.0, 67.0, 1.5, 9.5, M_BODY, COLL_AXIS)
roof("佛殿_顶", -18.6, 18.6, 43.6, 68.4, 9.5, 22.0, M_ROOF, COLL_AXIS)
print("REBUILT: 佛殿 台基X±18 Y41..69 / 殿身32x22 / 檐柱8 / 脊22")

# ---------- 东路东移 +8m ----------
moved = 0
for ob in list(bpy.data.objects):
    if ob.name.startswith("斋堂_") or ob.name.startswith("僧舍_"):
        ob.location.x += 8.0
        moved += 1
print("EAST_SHIFTED:", moved, "objects +8m on X")

# ---------- 新机位：佛殿放大俯视 ----------
cd = bpy.data.cameras.new("CAM_T0v2_佛殿放大_俯视")
cd.type = 'ORTHO'; cd.ortho_scale = 76; cd.clip_end = 1000
cam_new = bpy.data.objects.new("CAM_T0v2_佛殿放大_俯视", cd)
bpy.data.collections.get("T0_机位").objects.link(cam_new)
cam_new.location = Vector((0, 55, 150))
d = Vector((0, 55, 0)) - Vector((0, 55, 150))
cam_new.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam_new["res"] = (1200, 1400)

render_cams = [
    ("CAM_T0_总平面_俯视", (1200, 1600)),
    ("CAM_T0_中轴", (1200, 1500)),
    ("CAM_T0v2_佛殿放大_俯视", (1200, 1400)),
]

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
print("CONFLICT: 佛殿台基X-18..18 与 西厢院/花园 X-44..-14 在 X-18..-14 重叠4m；T2 未动，待用户裁")
print("CONFLICT: v3 40m面阔/25m脊 未在场地兑现；本v2为36m台基/32m殿身/22m脊（部分回写）")
