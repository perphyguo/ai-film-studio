# -*- coding: utf-8 -*-
"""C3 T3「结构可读」候选静帧渲染（2026-12-22）
用户 14:05「a」＝采纳 `C3_佛殿主视角v4_图生图首验.md` §5 选项 A：
  用 T3 同一 .blend 另出一张中等仰角、柱网/开间/高窗/三级踏跺/两廊都清楚的静帧，
  单图单传重跑 v5；Blender 本地渲染，零成本、不耗生图批次。

纪律：
 - 只读打开 `C3_T3_佛殿灰盒_v1.blend`，**不调用 save_as_mainfile**，原文件 sha256 不变。
 - 临时隐藏 EP01/EP04 状态集合（幡/蒲团列班/灵柩/法器，非建筑结构，避免干扰柱网阅读），
   仅在本次内存会话生效，不落盘。
 - 新增若干中等仰角候选机位，全部竖幅 756×1344（与 v5 成片同画幅，Gemini 结论 §二.6）。
 - 渲染到 `renders_T3_v2_结构可读候选/`，供总控目视挑一张。
"""
import bpy, os
from mathutils import Vector

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
BLEND = os.path.join(BASE, "C3_T3_佛殿灰盒_v1.blend")
OUT_DIR = os.path.join(BASE, "renders_T3_v2_结构可读候选")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
print("OPENED:", BLEND, "engine=", scene.render.engine)

# 临时隐藏非建筑结构集合（不落盘）
HIDE = {"T3_EP01_状态", "T3_EP04_状态"}
for c in bpy.data.collections:
    if c.name in HIDE:
        c.hide_render = True
        for ob in c.objects:
            ob.hide_render = True
print("HIDDEN_COLLS:", sorted(HIDE))

# 确保屋顶/平闇可见（俯视/剖面机位渲染时的临时隐藏已在保存前复位）
OCC = [ob for ob in bpy.data.collections["T3_结构_柱列墙顶平闇"].objects
       if ob.name == "屋顶" or ob.name.startswith("平闇")]
for ob in OCC:
    ob.hide_render = False

def make_cam(name, loc, target, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_end = 1000
    cam = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(cam)
    cam.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return cam

# 中等仰角设计：机位略抬高 + 略后退 + 中焦距（24–35mm），
# 让多排柱网纵深收束、开间节奏、平闇格、东高窗、三级踏跺、须弥座/主尊/人形比例柱同框可读。
# 与 v4 底图的 15mm 贴地强仰角形成对照。
CANDS = [
    ("A_中轴24mm_殿内南部",   (0.0, 2.0, 4.2), (0.0, 21.5, 8.0), 24),
    ("B_中轴28mm_门外月台",   (0.0, -3.0, 5.0), (0.0, 21.5, 7.5), 28),
    ("C_中轴24mm_中高处",     (0.0, 6.0, 5.0), (0.0, 21.5, 8.5), 24),
    ("D_略偏东28mm_看东高窗", (3.0, 2.0, 4.5), (0.0, 20.5, 8.0), 28),
    ("E_中轴35mm_平缓",       (0.0, 1.0, 3.0), (0.0, 21.5, 7.0), 35),
    ("F_中轴20mm_稍广",       (0.0, 3.0, 4.0), (0.0, 21.5, 8.0), 20),
]

scene.render.image_settings.file_format = 'PNG'
for nm, loc, tgt, lens in CANDS:
    cam = make_cam("CAM_" + nm, loc, tgt, lens)
    scene.camera = cam
    scene.render.resolution_x = 756
    scene.render.resolution_y = 1344
    scene.render.resolution_percentage = 100
    scene.render.filepath = os.path.join(OUT_DIR, nm + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", nm, "loc=", loc, "target=", tgt, "lens=", lens)

print("DONE — blend NOT saved, sha256 unchanged")
