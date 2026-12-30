# -*- coding: utf-8 -*-
"""WorkBuddy 单次试点：用 Codex P1 精细资产跑 24fps 连续子帧采样白模动画（0 token/0 credit）。

用法：blender -b --python wh_trial_smooth.py -- S04-C18-P3
只写 _ledger/reviews/wh_trial_smooth_20261230/，不改任何资产/锚点/DATA。
"""
import bpy, sys, math, json, time, hashlib
from pathlib import Path
from mathutils import Vector
import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(r"D:\漫剧\03_西厢记\21集_工作流")
sys.path.insert(0, str(ROOT / "_ledger/_tools/c3_wm"))
import ep01_previs_data as D
import quat_proxy as Q

SID = sys.argv[-1] if len(sys.argv) > 1 and sys.argv[-1] in {s["id"] for s in D.SEGMENTS} else "S04-C18-P3"
OUT = ROOT / "_ledger/reviews/wh_trial_smooth_20261230"
FRAMES = OUT / "frames"
FRAMES.mkdir(parents=True, exist_ok=True)
ASSETS = ROOT / "_ledger/reviews/codex_routeA_p1_20261230/out"
OUT_FPS = 24
SEG = next(s for s in D.SEGMENTS if s["id"] == SID)
DATA_SHA = hashlib.sha256(Path(D.__file__).read_bytes()).hexdigest()
assert DATA_SHA == "00b64faef7d65f98346bb8a87a728390627319fbeb2d97299eb9100263f2011d"
assert len(D.SEGMENTS) == 87 and sum(s["dur"] for s in D.SEGMENTS) == 552

t0 = time.perf_counter()
asset = ASSETS / ("pujuesi_interiors_P3.blend" if SEG["scene"] == "S01" else "pujuesi_master_P3.blend")
bpy.ops.wm.open_mainfile(filepath=str(asset), load_ui=False, use_scripts=False)
load_s = time.perf_counter() - t0
sc = bpy.context.scene
for c in bpy.data.collections:
    if c.name.startswith("STATE_EP"):
        c.hide_render = c.hide_viewport = not c.name.endswith("01")
    if c.name.startswith(("EP15", "EP06")):
        c.hide_render = c.hide_viewport = True

# 建立相机
cam = bpy.data.objects.new(SID, bpy.data.cameras.new(SID))
sc.collection.objects.link(cam)
sc.camera = cam
cam.location = SEG["cam"]
direction = Vector(SEG["tgt"]) - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
cam.data.sensor_width = 36
cam.data.lens = SEG["lens"]
cam.data.clip_start = 0.025
cam.data.clip_end = 750
bpy.context.view_layer.update()

# 视锥单元裁剪：按单元世界包围盒 8 角投影判断
proj = cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),
                              x=D.W, y=D.H, scale_x=1, scale_y=1)
view = proj @ cam.matrix_world.inverted()
units_before = [c.name for c in sc.collection.children if not c.hide_render]
kept = []
for c in sc.collection.children:
    if c.hide_render:
        continue
    pts = []
    for o in c.all_objects:
        if o.type != "MESH":
            continue
        for corner in o.bound_box:
            pts.append(o.matrix_world @ Vector(corner))
    if not pts:
        kept.append(c.name)
        continue
    inside = False
    cam_inv = cam.matrix_world.inverted()
    for p in pts:
        cv = cam_inv @ p
        if cv.z >= -0.01:  # 相机后方，保守保留
            inside = True
            break
        x, y, _ = proj @ cv  # 4x4 @ 3D 向量在 Blender 中已做透视除法
        if -0.25 <= x <= 1.25 and -0.25 <= y <= 1.25:
            inside = True
            break
    if inside:
        kept.append(c.name)
    else:
        c.hide_render = c.hide_viewport = True
bpy.context.view_layer.update()

r = sc.render
r.engine = "BLENDER_WORKBENCH"
r.use_compositing = False
r.use_sequencer = False
r.resolution_x, r.resolution_y, r.resolution_percentage = D.W, D.H, 100
r.pixel_aspect_x = r.pixel_aspect_y = 1
r.use_stamp = r.use_border = r.film_transparent = False
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
r.image_settings.compression = 12
sh = sc.display.shading
sh.light = "STUDIO"
sh.color_type = "MATERIAL"
sh.show_cavity = False
sh.show_specular_highlight = False
sc.display.render_aa = "FXAA"
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = 0
sc.view_settings.gamma = 1
sc.world = bpy.data.worlds.new("晨")
sc.world.color = (0.62, 0.69, 0.74)
mats = list(bpy.data.materials)
if len(set(tuple(m.diffuse_color) for m in mats)) <= 2:
    for m in mats:
        bs = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
        if bs:
            m.diffuse_color = (*bs.inputs["Base Color"].default_value[:3], 1)

sc.timeline_markers.clear()
cast = []
for a in SEG["actors"]:
    q = Q.QuatActor(a["char"], SID + a["char"], action=a["action"], yaw_deg=a["yaw0"])
    if not q.action.get("looped"):
        for layer in q.action.layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves:
                        fc.modifiers.new("CYCLES")
        q.action["looped"] = True
    cast.append((q, a))
sc.render.fps = OUT_FPS

n = int(round(SEG["dur"] * OUT_FPS))
meta = dict(approved_by=None, trial="WorkBuddy single-shot smoothness trial", id=SID,
            source=asset.name, data_sha256=DATA_SHA, out_fps=OUT_FPS, frames=n,
            units_before=len(units_before), units_kept=kept,
            src_fps=D.FPS, continuous_subframe=True, actions={a["char"]: a["action"] for a in SEG["actors"]},
            frame_t=[])
prev_head = {}
max_head_delta = {}
for i in range(n):
    t = time.perf_counter()
    u = i / max(n - 1, 1)
    # 连续子帧采样 30fps 动作源：f = 1 + 30 * t
    f = 1.0 + 30.0 * (i / OUT_FPS)
    for q, a in cast:
        q.arm.location = (*Vector(a["p0"]).lerp(Vector(a["p1"]), u), a["z"])
        q.arm.rotation_euler.z = math.radians(a["yaw0"] + (a["yaw1"] - a["yaw0"]) * u)
    sc.frame_set(int(f), subframe=f % 1)
    dg = bpy.context.evaluated_depsgraph_get()
    for q, a in cast:
        h = q.arm.pose.bones["Head"] if "Head" in q.arm.pose.bones else next(b for b in q.arm.pose.bones if b.name.lower() == "head")
        p = q.arm.matrix_world @ ((h.head + h.tail) * 0.5)
        if a["char"] in prev_head:
            d = (Vector(p) - prev_head[a["char"]]).length
            max_head_delta[a["char"]] = max(max_head_delta.get(a["char"], 0), d)
        prev_head[a["char"]] = Vector(p)
    path = FRAMES / f"{i+1:04}.png"
    r.filepath = str(path)
    assert "FINISHED" in bpy.ops.render.render(write_still=True)
    meta["frame_t"].append(round(time.perf_counter() - t, 4))
meta["wall_s"] = round(time.perf_counter() - t0, 2)
meta["max_head_step_m"] = {k: round(v, 5) for k, v in max_head_delta.items()}
(OUT / "trial_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print("TRIAL_DONE", SID, "frames", n, "kept", len(kept), "/", len(units_before),
      "wall", meta["wall_s"], "max_head_step", meta["max_head_step_m"], flush=True)
