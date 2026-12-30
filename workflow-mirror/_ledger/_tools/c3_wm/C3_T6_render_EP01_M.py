# -*- coding: utf-8 -*-
"""EP01 S04/S05 逐镜白模（T6 山门至廊下灰盒）渲染脚本（零积分）
用法: blender -b C3_T6_....blend --python 本脚本 -- [关键词...]
输出: 00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/
每条 still 渲完打印人偶头顶/脚底的归一化屏幕坐标 (u,v)，用于核对取景。
"""
import bpy, math, os, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import wm_lib

BASE = r"D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具"
OUT_DIR = os.path.join(BASE, "renders_T6_EP01_山门至廊下")
os.makedirs(OUT_DIR, exist_ok=True)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = set(argv)

scene = bpy.context.scene
DOLLS = wm_lib.ensure_collection("WM_EP01_人偶")

F0 = 0.0   # 院落地坪
P1 = 1.5   # 佛殿台基面（廊下地面）

# dolls=[(char, x, y, z0, yaw, arms, tilt)], cam=(loc, target, lens)
STILLS = {
    # ---- 空场（机位静帧，供登记与核对） ----
    "E-T6-M1_空场_山门内中轴仰视": dict(dolls=[], cam=((0.5, -32.0, 1.62), (0.0, -1.0, 7.2), 24)),
    "E-T6-M2_空场_前廊西望": dict(dolls=[], cam=((0.77, -1.52, 2.55), (-9.17, -2.22, 1.83), 50)),
    "E-T6-M4_空场_廊下沿柱列西望": dict(dolls=[], cam=((4.23, -2.18, 2.66), (-5.51, -4.41, 2.30), 30)),
    "E-T6-M4b_空场_廊角西段": dict(dolls=[], cam=((-0.16, -2.68, 2.42), (-10.09, -3.71, 1.86), 30)),
    # ---- S04 ----
    "WM-S04-01_山门下_全景": dict(
        dolls=[('法聪', 0.9, -36.2, F0, 10, 'down', 0), ('张生', -0.9, -34.0, F0, 160, 'down', 0)],
        cam=((1.2, -21.5, 1.70), (-0.2, -37.5, 2.6), 24)),
    "WM-S04-02_法聪中近景": dict(
        dolls=[('法聪', 0.9, -36.0, F0, 38, 'down', 0), ('张生', -0.9, -33.6, F0, 200, 'down', 0)],
        cam=((0.4, -32.2, 1.60), (0.9, -36.0, 1.55), 55)),
    "WM-S04-03_张生中近景": dict(
        dolls=[('张生', -0.6, -34.0, F0, -70, 'down', 0), ('法聪', 0.9, -36.4, F0, 330, 'down', 0)],
        cam=((1.0, -31.0, 1.62), (-0.6, -34.0, 1.60), 55)),
    "WM-S04-04_甬道二人跟": dict(
        dolls=[('法聪', 1.4, -27.0, F0, 0, 'down', 0), ('张生', -1.6, -24.2, F0, 0, 'down', 0)],
        cam=((2.06, -32.92, 1.54), (0.74, -23.10, 0.17), 32)),
    "WM-S04-05_前廊另一侧入画": dict(
        dolls=[('崔莺莺', -6.2, -2.1, P1, -60, 'down', 0), ('红娘', -7.4, -1.9, P1, -65, 'down', 0)],
        cam=((0.77, -1.52, 2.55), (-9.17, -2.22, 1.83), 50)),
    "WM-S04-06_莺莺中近景": dict(
        dolls=[('崔莺莺', -5.6, -2.15, P1, -55, 'down', 0), ('红娘', -6.9, -1.55, P1, -50, 'down', 0)],
        cam=((-3.4, -2.0, 2.95), (-5.6, -2.15, 2.68), 40)),
    "WM-S04-07_红娘中近景": dict(
        dolls=[('红娘', -4.4, -2.4, P1, -135, 'down', 0), ('崔莺莺', -5.6, -1.9, P1, -140, 'down', 0)],
        cam=((-2.6, -2.2, 2.95), (-4.4, -2.4, 2.62), 36)),
    "WM-S04-08_张生近景": dict(
        dolls=[('张生', -1.6, -12.5, F0, 15, 'down', 0)],
        cam=((0.1, -9.6, 1.66), (-1.6, -12.2, 1.62), 60)),
    "WM-S04-09_张生中近景": dict(
        dolls=[('张生', -1.6, -12.5, F0, 15, 'down', 0)],
        cam=((0.3, -8.6, 1.66), (-1.6, -12.2, 1.56), 45)),
    "WM-S04-10_莺莺临去回顾": dict(
        dolls=[('崔莺莺', -5.2, -2.2, P1, 55, 'down', 0)],
        cam=((-3.6, -2.1, 2.95), (-5.2, -2.15, 2.78), 40)),
    # S04-C12／C15 莺莺近景（表注④ 备选补渲：与 WM-S04-06 同机位同站位，只换 60mm 近景）
    "WM-S04-11_莺莺近景": dict(
        dolls=[('崔莺莺', -5.6, -2.15, P1, -55, 'down', 0), ('红娘', -6.9, -1.55, P1, -50, 'down', 0)],
        cam=((-3.4, -2.0, 2.95), (-5.6, -2.15, 2.97), 60)),
    # S04-C18-P3 转过廊角（2026-12-29 机位总调新增：原借 M4B 不满足配重，独立机位）
    "WM-S04-12_转过廊角": dict(
        dolls=[('崔莺莺', -5.6, -2.2, P1, 55, 'down', 0), ('红娘', -6.8, -2.3, P1, -60, 'down', 0)],
        cam=((-1.07, -2.24, 2.50), (-11.06, -2.18, 2.11), 30)),
    # ---- S05 ----
    "WM-S05-01_廊下双人中景": dict(
        dolls=[('张生', -1.0, -2.9, P1, 58, 'down', 0), ('法聪', 0.6, -3.2, P1, 205, 'down', 0)],
        cam=((4.23, -2.18, 2.66), (-5.51, -4.41, 2.30), 30)),
    "WM-S05-02_张生俯身_苔痕": dict(
        dolls=[('张生', 0.4, -2.3, P1, 230, 'fwd_one', 20), ('法聪', 1.6, -2.9, P1, 215, 'down', 0)],
        cam=((4.40, -1.15, 3.07), (-4.23, -5.95, 1.51), 28)),
    "WM-S05-03_张生中近景": dict(
        dolls=[('张生', 0.2, -2.4, P1, 265, 'down', 0)],
        cam=((2.1, -0.8, 3.0), (0.2, -2.4, 2.85), 34)),
    "WM-S05-04_法聪中近景": dict(
        dolls=[('法聪', 1.4, -2.9, P1, 58, 'down', 0), ('张生', -0.2, -1.9, P1, 230, 'down', 0)],
        cam=((0.5, -0.9, 3.0), (1.4, -2.9, 2.75), 40)),
    "WM-S05-05_廊角二人_空廊": dict(
        dolls=[('张生', -5.5, -2.8, P1, 220, 'down', 0), ('法聪', -4.2, -3.3, P1, 205, 'down', 0)],
        cam=((-0.16, -2.68, 2.42), (-10.09, -3.71, 1.86), 30)),
    # S05-C13 近景（表注④ 补渲 1 张；与 S05-03 同轴同位，只换 60mm 近景）
    "WM-S05-06_张生近景": dict(
        dolls=[('张生', 0.2, -2.4, P1, 265, 'down', 0)],
        cam=((1.52, -1.29, 3.10), (0.2, -2.4, 3.06), 60)),
}

log = []
for fn, spec in STILLS.items():
    if ONLY and not any(o in fn for o in ONLY):
        continue
    wm_lib.clear_collection(DOLLS)
    for (char, x, y, z0, yaw, arms, tilt) in spec["dolls"]:
        wm_lib.make_doll(char, "WM_人偶_" + char, x, y, z0, yaw, 'stand', 0.0, arms, collection=DOLLS, tilt_deg=tilt)
    loc, target, lens = spec["cam"]
    cd = bpy.data.cameras.new("CAM_" + fn)
    cam = bpy.data.objects.new("CAM_" + fn, cd)
    scene.collection.objects.link(cam)
    cam.location = loc
    d = (Vector(target) - Vector(loc)).normalized()
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.sensor_width = 36.0
    cam.data.clip_start = 0.1
    cam.data.clip_end = 500
    scene.camera = cam
    bpy.context.view_layer.update()
    notes = []
    for (char, x, y, z0, yaw, arms, tilt) in spec["dolls"]:
        H = wm_lib.HEIGHTS[char]
        top = world_to_camera_view(scene, cam, Vector((x, y, z0 + 1.02 * H)))
        foot = world_to_camera_view(scene, cam, Vector((x, y, z0)))
        notes.append("%s head(u=%.2f,v=%.2f) foot(u=%.2f,v=%.2f)" % (char, top.x, top.y, foot.x, foot.y))
    scene.render.filepath = os.path.join(OUT_DIR, fn + ".png")
    bpy.ops.render.render(write_still=True)
    line = "%s | cam %s -> %s %.0fmm | %s | %s" % (fn, loc, target, lens, "; ".join(notes) or "-",
                                                   "; ".join("%s@(%.1f,%.1f) yaw%d tilt%d %s" % (c[0], c[1], c[2], c[4], c[6], c[5]) for c in spec["dolls"]) or "-")
    log.append(line)
    print("RENDERED:", line)

if not ONLY:
    with open(os.path.join(OUT_DIR, "_render_log.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(log) + "\n")
else:
    # 局部重渲：把本次渲出的行写到分件，便于按镜合并回 _render_log.txt
    with open(os.path.join(OUT_DIR, "_render_log_partial.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(log) + "\n")
print("T6_WM_DONE")

# 2026-12-30 渲染后自动跑构图闸门（B3 第 7 项 / B0 §8 G1–G4；只算不渲）
# 09:3x 起硬拦截：白模有告警 -> SystemExit(3)；放行 `-- --allow-gate-fail` 或 env COMPOSITION_GATE_ALLOW_FAIL=1
_ALLOW_GATE_FAIL = ("--allow-gate-fail" in argv)
try:
    from composition_gate_autorun import run_after_render
    run_after_render("T6", os.path.join(OUT_DIR, "_composition_gate"), allow_fail=_ALLOW_GATE_FAIL)
except SystemExit:
    raise
except Exception as _e:  # noqa: BLE001
    print("COMPOSITION_GATE_SKIP", "T6", repr(_e))
