# -*- coding: utf-8 -*-
"""EP01 白模动作轨迹回炉（D2 v2 权威）· 4 处冲突镜 · 零额度本地 Blender

依据：EP01/drafts/D2_冲突裁定与映射统一_清障_v1.md §2（D2 裁定 > D3 措辞 > 白模预演）
回炉镜次：S04-C16-P1 / S04-C18-P2 / S05-C10-P1 / S05-C14-P1
输出：00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_白模回炉_D2v2四镜_v1/
      probe_<sid>_<f>.png（每镜首/中/尾三帧）＋ d2v2_four_clip_rebake.json
不修改 ep01_previs_data.py、既有 _frames、_shots_S04/S05.json、T6 .blend 与任何锁定层。

用法：
  "D:/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 \
      -P C3_PREVIZ_EP01_白模回炉_D2v2四镜.py
"""
import bpy, math, os, sys, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import quat_proxy
import ep01_previs_data as DATA

ROOT = r"D:/漫剧/03_西厢记/21集_工作流"
BASE = os.path.join(ROOT, "00_全剧/drafts/C3_场景与道具")
BLEND_T6 = os.path.join(BASE, "C3_T6_普救寺山门至廊下_EP01灰盒_v2.blend")
OUT = os.path.join(BASE, "previz_EP01/EP01_白模回炉_D2v2四镜_v1")
os.makedirs(OUT, exist_ok=True)

P1 = DATA.P1  # 1.5 m 廊下地面高度
FPS, W, H = DATA.FPS, DATA.W, DATA.H

# ---------- D2 权威回炉规格 ----------
# p1 = 目标位置；step_end_p = 位移完成进度（之后站定）；
# look = (目标 xy, Head/Neck/Spine03 局部度数, 起止 progress, 是否保持到片尾)
SPECS = [
    dict(id='S04-C16-P1', dur=4.0, cam=DATA.T6_S04_07, cam_end=None,
         note='D2：红娘向莺莺前侧半步（趋近、非远离），落脚站定后微偏头向她；莺莺不动',
         actors=[
             dict(char='红娘', p0=(-4.4, -2.4), p1=(-4.68, -2.28), wm_yaw=-135,
                  action='Idle_Loop', z=P1, step_end_p=0.55,
                  look=dict(target=(-5.6, -1.9), deg=(12.0, 3.0, 0.0), p0=0.62, p1=0.90, hold=True)),
             dict(char='崔莺莺', p0=(-5.6, -1.9), p1=(-5.6, -1.9), wm_yaw=-140,
                  action='Idle_Loop', z=P1),
         ],
         b3_checks=dict(approach=True, max_root_move_m=0.35, max_head_deg=15.0,
                        gaze_to_partner_tol_deg=30.0,
                        gaze_conflict_note='B3 已验 base wm_yaw=-135 面向机位/廊下人，莺莺在其背后左约 158°；仅靠微偏头无法达成 D2「微偏头向她」的视线目标，须另裁 D2/B3 朝向权威')),
    dict(id='S04-C18-P2', dur=4.5, cam=DATA.T6_S04_10, cam_end=None,
         note='D2：背3/4 临去、仅头颈局部回顾望向机位侧画外（张生位）；肩身骨盆朝廊角不变；固定机位；P2 止于回望落点，收回交 P3',
         actors=[
             dict(char='崔莺莺', p0=(-5.2, -2.2), p1=(-5.2, -2.2), wm_yaw=55,
                  action='Idle_Loop', z=P1,
                  look=dict(target=(-1.2, -2.025), deg=(60.0, 20.0, 0.0), p0=0.10, p1=0.70, hold=True)),
         ],
         b3_checks=dict(root_lock=True, camera_lock=True, max_body_yaw_deg=0.1,
                        gaze_proxy=(-1.2, -2.025), gaze_tol_deg=28.0)),
    dict(id='S05-C10-P1', dur=5.0, cam=DATA.T6_M4, cam_end=None,
         note='D2：法聪侧身抬手已在 P-A 首帧完成，全段 unchanged；唯一变化＝书卷中段起折痕（由首尾帧像素锁，白模不动画道具）',
         actors=[
             dict(char='法聪', p0=(0.6, -3.2), p1=(0.6, -3.2), wm_yaw=205,
                  action='Idle_Loop', z=P1),
             dict(char='张生', p0=(-1.0, -2.9), p1=(-1.0, -2.9), wm_yaw=230,
                  action='Idle_Loop', z=P1),
         ],
         b3_checks=dict(all_root_lock=True, max_root_move_m=0.001)),
    dict(id='S05-C14-P1', dur=4.0, cam=DATA.T6_M4, cam_end=None,
         note='D2：张生头肩同步转向法聪、手中书卷位置保持；骨盆/双脚/书卷不动，禁整身大幅转身',
         actors=[
             dict(char='张生', p0=(-1.0, -2.9), p1=(-1.0, -2.9), wm_yaw=230,
                  action='Idle_Loop', z=P1,
                  look=dict(target=(1.4, -3.4), deg=(10.0, 4.0, 4.0), p0=0.10, p1=0.75, hold=True)),
             dict(char='法聪', p0=(1.4, -3.4), p1=(1.4, -3.4), wm_yaw=205,
                  action='Idle_Loop', z=P1),
         ],
         b3_checks=dict(root_lock=True, max_root_move_m=0.001,
                        gaze_target=(1.4, -3.4), gaze_tol_deg=18.0)),
]

# ---------- 场景与渲染 ----------
bpy.ops.wm.open_mainfile(filepath=BLEND_T6)
assert bpy.data.collections.get("T6_佛殿"), "须加载 T6 灰盒"
sc = bpy.context.scene

cam_d = bpy.data.cameras.new("REBAKE_CAM")
cam = bpy.data.objects.new("REBAKE_CAM", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
tgt = bpy.data.objects.new("REBAKE_TGT", None)
sc.collection.objects.link(tgt)
c_track = cam.constraints.new('TRACK_TO')
c_track.target = tgt
c_track.track_axis = 'TRACK_NEGATIVE_Z'
c_track.up_axis = 'UP_Y'
sc.render.engine = 'BLENDER_WORKBENCH'
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100
sh = sc.display.shading
sh.light = 'STUDIO'
sh.color_type = 'MATERIAL'
sh.background_type = 'VIEWPORT'
sh.background_color = (0.74, 0.80, 0.84)

DOLLS = bpy.data.collections.new("REBAKE_D2V2_ACTORS")
sc.collection.children.link(DOLLS)


def lerp3(a, b, p):
    return tuple(a[i] + (b[i] - a[i]) * p for i in range(3))


def smooth(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3.0 - 2.0 * p)


def ramp(p, a, b):
    if p <= a:
        return 0.0
    if p >= b:
        return 1.0
    return smooth((p - a) / (b - a))


def spawn(spec_actor, si):
    return quat_proxy.QuatActor(
        spec_actor['char'], "RB_%s_%s" % (spec['id'], spec_actor['char']),
        loc=(spec_actor['p0'][0], spec_actor['p0'][1], spec_actor['z']),
        yaw_deg=DATA.qyaw(spec_actor['wm_yaw']), action=spec_actor['action'],
        collection=DOLLS)


def head_world_fwd(actor):
    """Head 骨骼相对 rest 的 pose 增量作用到 armature 前方 (-Y) 后的世界朝向。"""
    pb = actor.arm.pose.bones.get('Head')
    bpy.context.view_layer.update()
    delta = pb.matrix @ pb.bone.matrix_local.inverted()
    v = (actor.arm.matrix_world.to_3x3() @ delta.to_3x3() @ Vector((0.0, -1.0, 0.0))).normalized()
    return Vector((v.x, v.y, 0.0)).normalized()


def angle_to(actor, target_xy):
    hp = actor.arm.matrix_world.translation
    d = Vector((target_xy[0] - hp.x, target_xy[1] - hp.y, 0.0))
    if d.length < 1e-6:
        return 0.0
    f = head_world_fwd(actor)
    return math.degrees(math.acos(max(-1.0, min(1.0, f.normalized().dot(d.normalized())))))


def apply_local_turn(actor, degs, sign):
    for bn, val in (('Head', degs[0]), ('neck_01', degs[1]), ('spine_03', degs[2])):
        if not val:
            continue
        pb = actor.arm.pose.bones.get(bn)
        if pb is None:
            continue
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler.y += math.radians(sign * val)


def calibrate_sign(actor, look, t_mid):
    """在 t_mid 比较 ± 偏转，选 gaze 误差更小的符号（避免骨骼轴向猜测）。"""
    actor.set_time(t_mid, fps=FPS, speed=1.0, offset=0.0)
    bpy.context.view_layer.update()
    best, best_err = 1.0, angle_to(actor, look['target'])
    for s in (-1.0, 1.0):
        apply_local_turn(actor, look['deg'], s)
        bpy.context.view_layer.update()
        e = angle_to(actor, look['target'])
        apply_local_turn(actor, look['deg'], -s)  # 撤销，仅试探
        if e < best_err:
            best, best_err = s, e
    return best, best_err


results = []
for si, spec in enumerate(SPECS, 1):
    sid = spec['id']
    n = int(round(spec['dur'] * FPS))
    pairs = [(a, spawn(a, si)) for a in spec['actors']]
    bpy.context.view_layer.update()
    signs = {}
    for a, actor in pairs:
        if a.get('look'):
            s, err0 = calibrate_sign(actor, a['look'], spec['dur'] * 0.5)
            signs[a['char']] = s
            print("SIGN_CAL", sid, a['char'], s, "unturned_err", round(err0, 1))
    frames_out = []
    for f in (1, n // 2, n):
        p = (f - 1) / max(n - 1, 1)
        t = (f - 1) / FPS
        c0, c1 = spec['cam'], spec['cam_end'] or spec['cam']
        cam.location = lerp3(c0[0], c1[0], p)
        tgt.location = lerp3(c0[1], c1[1], p)
        cam.data.lens = spec['cam'][2]
        for a, actor in pairs:
            step_p = smooth(p / a['step_end_p']) if a.get('step_end_p') else p
            x = a['p0'][0] + (a['p1'][0] - a['p0'][0]) * step_p
            y = a['p0'][1] + (a['p1'][1] - a['p0'][1]) * step_p
            actor.arm.location = (x, y, a['z'])
            actor.arm.rotation_euler.z = math.radians(DATA.qyaw(a['wm_yaw']))  # 全身 yaw 恒定
            actor.set_time(t, fps=FPS, speed=1.0, offset=float(si) * 3.0)
            bpy.context.view_layer.update()
            if a.get('look'):
                w = ramp(p, a['look']['p0'], a['look']['p1'])
                apply_local_turn(actor, tuple(v * w for v in a['look']['deg']), signs[a['char']])
                bpy.context.view_layer.update()
        path = os.path.join(OUT, "probe_%s_%02d.png" % (sid, f))
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        frames_out.append(f)
        # 逐帧指标
        for a, actor in pairs:
            if a.get('look'):
                print("GAZE", sid, f, a['char'], "err_deg", round(angle_to(actor, a['look']['target']), 1))

    # 终帧 B3 指标
    metrics = dict(shot=sid, dur=spec['dur'], frames=n, note=spec['note'],
                   camera_translation_m=0.0 if not spec['cam_end'] else
                   round(math.dist(spec['cam'][0], spec['cam_end'][0]), 4),
                   probe_frames=frames_out, head_signs=signs, actors=[])
    for a, actor in pairs:
        hp = actor.arm.matrix_world.translation
        d = math.dist(a['p0'], (hp.x, hp.y))
        rec = dict(char=a['char'], root_move_m=round(d, 4),
                   body_yaw_delta_deg=round(math.degrees(actor.arm.rotation_euler.z) -
                                            DATA.qyaw(a['wm_yaw']), 3))
        if a.get('look'):
            rec['head_local_deg'] = list(a['look']['deg'])
            rec['gaze_target'] = list(a['look']['target'])
            rec['gaze_err_deg_end'] = round(angle_to(actor, a['look']['target']), 2)
            rec['hold_to_end'] = bool(a['look']['hold'])
        metrics['actors'].append(rec)
    if len(pairs) == 2:
        p0 = math.dist(pairs[0][0]['p0'], pairs[1][0]['p0'])
        pa, pb = pairs[0][1].arm.matrix_world.translation, pairs[1][1].arm.matrix_world.translation
        p1 = math.dist((pa.x, pa.y), (pb.x, pb.y))
        metrics['inter_actor_dist_m'] = [round(p0, 4), round(p1, 4)]
        metrics['inter_actor_delta_m'] = round(p1 - p0, 4)
    metrics['b3_checks'] = spec['b3_checks']
    results.append(metrics)
    print("SHOT_REBAKED", sid, "actors", len(pairs), "cam_move", metrics['camera_translation_m'])
    for a, actor in pairs:
        bpy.data.objects.remove(actor.mesh, do_unlink=True)
        bpy.data.objects.remove(actor.arm, do_unlink=True)

with open(os.path.join(OUT, "d2v2_four_clip_rebake.json"), "w", encoding="utf-8") as fp:
    json.dump(dict(basis="D2_冲突裁定与映射统一_清障_v1.md §2",
                   parent_data="ep01_previs_data.py（87 片段 v1 原档，未改）",
                   note="白模只锁空间站位/机位/朝向/有限头颈局部相位；书卷折痕等道具细节由首尾帧像素锁",
                   shots=results), fp, ensure_ascii=False, indent=2)
print("D2V2_FOUR_CLIP_REBAKE_DONE", len(results))
