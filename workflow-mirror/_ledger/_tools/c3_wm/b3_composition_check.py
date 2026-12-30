# -*- coding: utf-8 -*-
"""B3 构图闸门（第 7 项）· 零渲染解析测算法

目的：在零额度阶段（白模/预演数据层）对每个片段做「构图自检 6 条」里可量化的 4 条
（主体落位、视线留白、左右配重、头顶余量），另 2 条（仰俯动机、对角/三角）只出读数供人工判。
不打开 .blend、不渲染、不调用任何 API：只用 ep01_previs_data.py 里的机位/焦段/人物站位/朝向
做针孔相机投影，输出人物屏幕包围盒与判据。

依据：00_全剧/drafts/B0_视觉重点与电影感_补充口径_v1.md §8（构图自检 6 条）。
口径：`WM-S05-01` 实测（法聪 u 0.26–0.36、张生 u 0.40–0.46）与本脚本投影（0.262–0.367 / 0.393–0.469）
      差 ≤0.01 画宽，视为校准通过（见 REVIEW 留痕）。

用法：
    python b3_composition_check.py [--only S05] [--out DIR] [--quiet]
渲染后自动跑：由 composition_gate_autorun.py 在 T4／T6／动态预演渲染脚本收尾时调用（2026-12-30 起）。
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ep01_previs_data as PD  # noqa: E402

HEIGHTS = {"张生": 1.78, "崔莺莺": 1.64, "红娘": 1.56, "老夫人": 1.62,
           "法聪": 1.70, "琴童": 1.60, "店小二": 1.68}
DEFAULT_Z = {"S01": 0.25, "S02": 0.69, "S03": 0.0, "S04": 0.0, "S05": 0.0}
BODY_R = 0.26          # 半宽（肩宽 + 广袖余量），与白模人偶体块一致
SEAT_K = 0.72          # 坐姿高度折减
CROUCH_K = 0.62        # 俯身/蹲姿高度折减


def _cam_basis(cam, tgt):
    cam = np.asarray(cam, float)
    f = np.asarray(tgt, float) - cam
    f /= np.linalg.norm(f)
    r = np.cross(f, np.array([0.0, 0.0, 1.0]))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return cam, f, r, u


def project(cam, tgt, lens, pts, W=1344, H=756, sw=36.0):
    c, f, r, u = _cam_basis(cam, tgt)
    tan_h = (sw / 2.0) / lens
    out = []
    for p in pts:
        d = np.asarray(p, float) - c
        depth = float(d @ f)
        if depth <= 1e-6:
            out.append(None)
            continue
        out.append((0.5 + (float(d @ r) / depth) / (2 * tan_h),
                    0.5 - (float(d @ u) / depth) / (2 * tan_h * (H / W)),
                    depth))
    return out


def _eff_height(actor):
    h = HEIGHTS.get(actor["char"], 1.70)
    act = (actor.get("action") or "").lower()
    if "sitting" in act:
        return h * SEAT_K
    if "crouch" in act:
        return h * CROUCH_K
    return h


def actor_bbox(cam, tgt, lens, actor, xy, yaw_q):
    x, y = xy
    zb = actor.get("z")
    if zb is None:
        zb = 0.0
    h = _eff_height(actor)
    pts = []
    for dx, dy in ((BODY_R, 0), (-BODY_R, 0), (0, BODY_R), (0, -BODY_R)):
        for z in (zb, zb + h * 0.5, zb + h):
            pts.append((x + dx, y + dy, z))
    pr = [p for p in project(cam, tgt, lens, pts) if p]
    if not pr:
        return None
    us = [p[0] for p in pr]
    vs = [p[1] for p in pr]
    # 视线/朝向：yaw_q 为 QuatActor 朝向（面向 -Y 零位）
    # 2026-12-29 23:3x 修正：yaw_q 为「度」，原式直接喂弧度 → c2 朝向左右判反（见 camera_adjust 留痕）
    fx, fy = math.sin(math.radians(yaw_q)), -math.cos(math.radians(yaw_q))
    sp = project(cam, tgt, lens, [(x, y, zb + h * 0.5),
                                  (x + fx * 0.8, y + fy * 0.8, zb + h * 0.5)])
    dx_screen = None
    if sp[0] and sp[1]:
        dx_screen = sp[1][0] - sp[0][0]
    return dict(char=actor["char"], u0=min(us), u1=max(us), v0=min(vs), v1=max(vs),
                w=max(us) - min(us), h=max(vs) - min(vs), dx_screen=dx_screen,
                depth=float(np.mean([p[2] for p in pr])))


def _clipped_area(b):
    """包围盒按画面中线 u=0.5 切成左右面积（画面归一化面积）。"""
    h = max(0.0, min(b["v1"], 1.0) - max(b["v0"], 0.0))
    left = max(0.0, min(b["u1"], 0.5) - max(b["u0"], 0.0)) * h
    right = max(0.0, min(b["u1"], 1.0) - max(b["u0"], 0.5)) * h
    return left, right


def checks_for_pose(seg, actors, pose_key):
    cam, tgt, lens = seg["cam"], seg["tgt"], seg["lens"]
    if pose_key == "end" and seg.get("cam_end"):
        cam, tgt = seg["cam_end"], seg["tgt_end"]
    boxes_all = []
    for a in actors:
        xy = a["p1"] if pose_key == "end" else a["p0"]
        yq = a["yaw1"] if pose_key == "end" else a["yaw0"]
        b = actor_bbox(cam, tgt, lens, a, xy, yq)
        if b:
            boxes_all.append(b)
    # 只取与画面相交的人物（出画者不参与构图判）
    boxes = [b for b in boxes_all if b["u1"] > 0.0 and b["u0"] < 1.0 and b["v1"] > 0.0 and b["v0"] < 1.0]
    if not boxes:
        return None
    boxes.sort(key=lambda b: max(0.0, min(b["u1"], 1.0) - max(b["u0"], 0.0))
               * max(0.0, min(b["v1"], 1.0) - max(b["v0"], 0.0)), reverse=True)
    prim = boxes[0]
    cu = 0.5 * (prim["u0"] + prim["u1"])
    # C1 主体落位：主主体中心 u 距最近锚点（1/3、1/2、2/3）≤0.06 画宽
    #    仅对可见高度 ≥0.15 画高的主体生效（全景小人物按引导线判，不套三分）
    anchors = (1 / 3, 0.5, 2 / 3)
    d_anchor = min(abs(cu - a) for a in anchors)
    if prim["h"] < 0.15:
        c1 = "N/A(全景小主体，按引导线人工判)"
    else:
        # 中带 |cu-0.5|≤0.10 或三分线 ±0.06 皆可（中近景允许近中，不必死贴中心）
        ok1 = abs(cu - 0.5) <= 0.10 or min(abs(cu - 1 / 3), abs(cu - 2 / 3)) <= 0.06
        c1 = "PASS" if ok1 else "REVIEW"
    # C2 视线/朝向留白：非特写（高 <0.75 画高）且朝向有明显屏幕分量者
    c2_items = []
    for b in boxes:
        if b["h"] >= 0.75 or b["dx_screen"] is None or abs(b["dx_screen"]) < 0.02:
            c2_items.append((b["char"], None, "N/A(特写或正对/背对镜头)"))
            continue
        if b["dx_screen"] > 0:
            room = 1.0 - b["u1"]
            side = "画右"
        else:
            room = b["u0"]
            side = "画左"
        need = max(0.25, 0.8 * b["w"])
        ok = room >= need
        c2_items.append((b["char"], round(room, 3),
                         f"{side}留白 {room:.1%} / 需≥{need:.1%} → {'PASS' if ok else 'REVIEW'}"))
    c2_verdicts = [x[2] for x in c2_items if x[2] != "N/A(特写或正对/背对镜头)"]
    if not c2_verdicts:
        c2 = "N/A"
    else:
        c2 = "REVIEW" if any("REVIEW" in v for v in c2_verdicts) else "PASS"
    # C3 左右配重：≥2 名可见人物时生效（单人镜由 C1/C2 管，不按人物面积算配重）
    L = sum(_clipped_area(b)[0] for b in boxes)
    R = sum(_clipped_area(b)[1] for b in boxes)
    tot = L + R
    ratio_l = (L / tot) if tot > 0 else 0.5
    big = [b for b in boxes if b["h"] >= 0.25]
    if len(big) < 2 or prim["h"] > 0.90:
        c3 = "N/A(单人镜/特写或全景小人物)"
    elif 0.35 <= ratio_l <= 0.65:
        c3 = "PASS"
    elif 0.25 <= ratio_l < 0.35 or 0.65 < ratio_l <= 0.75:
        c3 = "REVIEW"
    else:
        c3 = "FAIL"
    # C4 头顶余量：仅对中景/中近景（主体高 0.35–0.85 画高）生效；特写允许切顶，全景不按头顶判
    head = prim["v0"]
    if prim["h"] < 0.35:
        c4 = "N/A(全景/远景)"
    elif prim["h"] > 0.85:
        c4 = "N/A(近景特写，允许切顶)"
    else:
        c4 = "PASS" if 0.02 <= head <= 0.33 else "REVIEW"
    # C5 仰俯（读数，供人工加动机）：机位高 vs 主体头高
    head_z = (actors[0].get("z") or 0.0) + _eff_height(actors[0])
    dz = float(cam[2]) - head_z
    pitch = "平视" if abs(dz) <= 0.15 else ("微俯" if dz > 0 else "微仰")
    # C6 对角/三角（读数）：双人连线屏幕斜率
    diag = None
    if len(boxes) >= 2:
        a, b = boxes[0], boxes[1]
        du = (0.5 * (b["u0"] + b["u1"])) - (0.5 * (a["u0"] + a["u1"]))
        dv = (0.5 * (b["v0"] + b["v1"])) - (0.5 * (a["v0"] + a["v1"]))
        diag = round(dv / du, 2) if abs(du) > 1e-3 else None
    return dict(
        boxes=[{k: (round(v, 3) if isinstance(v, float) else v) for k, v in b.items()} for b in boxes],
        c1=dict(verdict=c1, primary=f'{prim["char"]}({cu:.2f})', dist=round(d_anchor, 3)),
        c2=dict(verdict=c2, items=c2_items),
        c3=dict(verdict=c3, left_share=round(ratio_l, 3)),
        c4=dict(verdict=c4, headroom=round(head, 3)),
        c5=dict(pitch=pitch, cam_z=round(float(cam[2]), 2), head_z=round(head_z, 2)),
        c6=dict(two_shot_slope=diag),
    )


def run(only=None):
    rows = []
    for seg in PD.SEGMENTS:
        if only and not seg["id"].startswith(only):
            continue
        actors = seg.get("actors") or []
        if not actors:
            rows.append(dict(id=seg["id"], scale=seg["scale"], actors=0, note="无人物（空镜/代理），构图六条不适用"))
            continue
        start = checks_for_pose(seg, actors, "start")
        end = checks_for_pose(seg, actors, "end") if seg.get("cam_end") or any(a["p0"] != a["p1"] or a["yaw0"] != a["yaw1"] for a in actors) else None
        rows.append(dict(id=seg["id"], scene=seg["scene"], scale=seg["scale"], actors=len(actors),
                         start=start, end=end, note=seg.get("note", "")))
    return rows


def summarize(rows):
    from collections import Counter
    cnt = {k: Counter() for k in ("c1", "c2", "c3", "c4")}
    flagged = []
    for r in rows:
        if not r.get("start"):
            continue
        for pose_key in ("start", "end"):
            p = r.get(pose_key)
            if not p:
                continue
            for k in ("c1", "c2", "c3", "c4"):
                v = p[k]["verdict"]
                cnt[k][v] += 1
                if v in ("REVIEW", "FAIL"):
                    flagged.append((r["id"], pose_key, k, v,
                                    p[k].get("primary") or p[k].get("left_share") or p[k].get("headroom"),
                                    [x[2] for x in p["c2"]["items"]] if k == "c2" else p[k].get("left_share")))
    return cnt, flagged


def write_report(rows, cnt, flagged, out_dir):
    """把全量行＋汇总＋告警写入 out_dir/composition_gate_EP01_v1.json。"""
    out = os.path.abspath(out_dir)
    os.makedirs(out, exist_ok=True)
    fp = os.path.join(out, "composition_gate_EP01_v1.json")
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(dict(rows=rows, summary={k: dict(v) for k, v in cnt.items()},
                       flagged=[list(x) for x in flagged]), f, ensure_ascii=False, indent=1)
    return fp


def evaluate(out_dir=None):
    """全量算一遍并（可选）落盘；供 CLI 与渲染后自动调用共用。返回 (rows, cnt, flagged)。"""
    rows = run()
    cnt, flagged = summarize(rows)
    if out_dir:
        write_report(rows, cnt, flagged, out_dir)
    return rows, cnt, flagged


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None)
    ap.add_argument("--out", default=os.path.join(HERE, "..", "..", "reviews",
                                                  "composition_gate_20261229", "out"))
    ap.add_argument("--quiet", action="store_true", help="只落盘不逐条打印（供渲染后自动调用）")
    args = ap.parse_args(argv)
    rows = run(args.only)
    cnt, flagged = summarize(rows)
    fp = write_report(rows, cnt, flagged, args.out)
    if args.quiet:
        return 0
    print("segments", len(rows), "->", fp)
    for k in ("c1", "c2", "c3", "c4"):
        print(k, dict(cnt[k]))
    for f_ in flagged:
        print("FLAG", f_)
    return 0


if __name__ == "__main__":
    main()
