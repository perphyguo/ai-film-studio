# -*- coding: utf-8 -*-
"""UAL2 常用动作样张（含女性假人示例，Blender 渲染 + PIL 中文标签表，零额度）"""
import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import quat_proxy

OUT = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/previz_EP01/QUAT_动态白模_AB"
TMP = os.path.join(HERE, "_qal2_catalog")
os.makedirs(TMP, exist_ok=True)

ACTIONS = [
    ("Idle_FoldArms_Loop", "抱臂待机", '张生', 'M'),
    ("Idle_No_Loop", "摇头否认", '张生', 'M'),
    ("Yes", "点头应允", '张生', 'M'),
    ("Walk_Carry_Loop", "携物缓行", '琴童', 'M'),
    ("Idle_Lantern_Loop", "持灯待机", '琴童', 'M'),
    ("Idle_FoldArms_Loop", "女性假人·抱臂（崔莺莺）", '崔莺莺', 'F'),
]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.render.resolution_x, sc.render.resolution_y = 260, 320
sh = sc.display.shading
sh.light, sh.color_type = 'STUDIO', 'MATERIAL'
sh.background_type, sh.background_color = 'VIEWPORT', (0.82, 0.84, 0.86)
cd = bpy.data.cameras.new("C"); cam = bpy.data.objects.new("C", cd)
sc.collection.objects.link(cam); cam.data.lens = 50; sc.camera = cam
tgt = bpy.data.objects.new("T", None); sc.collection.objects.link(tgt)
tgt.location = (0, 0, 0.9)
c = cam.constraints.new('TRACK_TO'); c.target = tgt
c.track_axis, c.up_axis = 'TRACK_NEGATIVE_Z', 'UP_Y'
cam.location = (-2.8, -1.8, 1.25)

actors = []
for i, (name, cn, char, gender) in enumerate(ACTIONS):
    a = quat_proxy.QuatActor(char, "CAT2_%02d" % i, (0, 0, 0), yaw_deg=-90.0,
                             action=name, library='UAL2', gender=gender)
    a.arm.hide_render = True
    a.mesh.hide_render = True
    actors.append(a)
for i, (name, cn, char, gender) in enumerate(ACTIONS):
    actors[i].arm.hide_render = False
    actors[i].mesh.hide_render = False
    sc.frame_set(12)
    sc.render.filepath = os.path.join(TMP, "cat2_%02d.png" % i)
    bpy.ops.render.render(write_still=True)
    actors[i].arm.hide_render = True
    actors[i].mesh.hide_render = True
print("QAL2_CATALOG_RENDER_DONE", len(ACTIONS))
