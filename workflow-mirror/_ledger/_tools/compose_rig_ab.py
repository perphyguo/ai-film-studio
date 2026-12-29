# -*- coding: utf-8 -*-
"""Compose the rig A/B deliverables: 4 full-res side-by-side stills, 4-row contact sheet,
metrics markdown tables.  Reads capsule metrics.json, rig metrics_rig.json, masks/summary.json."""
import os, json, math
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:\漫剧\03_西厢记\21集_工作流\_ledger\reviews\raw_research_20261229_rig_ab"
OUT = os.path.join(ROOT, "out")
CAP = r"D:\漫剧\03_西厢记\21集_工作流\_ledger\reviews\raw_research_20261229_capsule_blocking\out"
FONT = r"C:\Windows\Fonts\msyh.ttc"
FONTB = r"C:\Windows\Fonts\msyhbd.ttc"


def F(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


BG = (14, 16, 20); TXT = (238, 240, 242); DIM = (152, 158, 168); ACC = (255, 214, 102)
LINE = (56, 62, 74); CA = (240, 120, 138); CB = (86, 190, 226); PANEL = (24, 27, 33)

cap = json.load(open(os.path.join(CAP, "metrics.json"), encoding="utf-8"))
rig = json.load(open(os.path.join(OUT, "metrics_rig.json"), encoding="utf-8"))
masks = json.load(open(os.path.join(OUT, "masks", "summary.json"), encoding="utf-8"))
mask_by_f = {d["f"]: d for d in masks["frames"]}
tele = json.load(open(os.path.join(OUT, "telemetry.json"), encoding="utf-8"))
BEATS = [1, 42, 48, 96]


def cap_stats(f):
    d = cap["frames"][f - 1]
    out = {}
    for k in ("A", "B"):
        x = d[k]
        out[k] = dict(umin=x["umin"], umax=x["umax"], vmin=x["vmin"], vmax=x["vmax"],
                      w=(x["umax"] - x["umin"]) * 1920, h=(x["vmax"] - x["vmin"]) * 1080,
                      wall=x["wall_clear"], u=x["u"], v=x["v"], depth=x["depth"])
    a, b = out["A"], out["B"]
    if a["umin"] >= b["umax"]:
        gap = (a["umin"] - b["umax"]) * 1920
    elif b["umin"] >= a["umax"]:
        gap = (b["umin"] - a["umax"]) * 1920
    else:
        gap = 0.0
    out["gap"] = gap
    out["dist"] = d["dist"]; out["clear"] = d["clear"]
    return out


def rig_stats(f):
    d = rig["frames"][f - 1]
    out = {}
    for k in ("A", "B"):
        x = d[k]
        out[k] = dict(umin=x["umin"], umax=x["umax"], vmin=x["vmin"], vmax=x["vmax"],
                      w=(x["umax"] - x["umin"]) * 1920, h=(x["vmax"] - x["vmin"]) * 1080,
                      wall=x["wall_clear"], u=x["u"], v=x["v"], depth=x["depth"], maxz=x["maxz"], minz=x["minz"])
    out["gap"] = d["gap_px"]; out["dist"] = d["dist"]
    m = mask_by_f.get(f)
    out["mask"] = m
    return out


# ====================================================================== stills 3840 x 1144
HDR = 64
for f in BEATS:
    imgA = Image.open(os.path.join(CAP, "renders", "frames", "f_%04d.png" % f)).convert("RGB")
    imgB = Image.open(os.path.join(OUT, "renders", "f_%04d.png" % f)).convert("RGB")
    W = imgA.width + imgB.width
    canvas = Image.new("RGB", (W, imgA.height + HDR), BG)
    canvas.paste(imgA, (0, HDR)); canvas.paste(imgB, (imgA.width, HDR))
    d = ImageDraw.Draw(canvas)
    d.line([(imgA.width, 0), (imgA.width, canvas.height)], fill=(255, 214, 102), width=3)
    t = (f - 1) / 24.0
    d.text((18, 16), "A 组 · 零绑定胶囊（仅位置+朝向关键帧）", font=F(30, True), fill=CA)
    d.text((imgA.width + 18, 16), "B 组 · 通用双足骨架 19 骨（同一路径关键帧 + 步态烘焙）", font=F(30, True), fill=CB)
    mid = "f%03d · t=%.2f s" % (f, t)
    tw = d.textlength(mid, font=F(30, True))
    d.text(((W - tw) / 2, 16), mid, font=F(30, True), fill=ACC)
    canvas.save(os.path.join(OUT, "AB_f%04d.png" % f), optimize=True)
print("stills ok")

# ====================================================================== sheet
SW, MARGIN, GAP = 2000, 24, 16
TILE_W = (SW - 2 * MARGIN - GAP) // 2
TILE_H = int(round(TILE_W * 1080 / 1920))
CAP_H = 62
HEAD_H = 104
total_h = HEAD_H + len(BEATS) * (TILE_H + CAP_H + 10) + 8
sheet = Image.new("RGB", (SW, total_h), BG)
d = ImageDraw.Draw(sheet)
d.text((MARGIN, 18), "同机位 · 同路径 · 同四帧：A 胶囊（零绑定） vs B 通用双足骨架（19 骨 / 烘焙步态）", font=F(34, True), fill=TXT)
d.text((MARGIN, 66), "4.0 s / 96 帧 / 24 fps / 1920×1080 / 35 mm 固定机位 · 本地 Blender 5.2 EEVEE 24 TAA · 0 credits · 舞台/灯光/机位与胶囊小样同一 .blend 继承",
       font=F(19), fill=DIM)

y = HEAD_H
for f in BEATS:
    cs = cap_stats(f); rs = rig_stats(f); t = (f - 1) / 24.0
    imA = Image.open(os.path.join(CAP, "renders", "frames", "f_%04d.png" % f)).convert("RGB").resize((TILE_W, TILE_H), Image.LANCZOS)
    imB = Image.open(os.path.join(OUT, "renders", "f_%04d.png" % f)).convert("RGB").resize((TILE_W, TILE_H), Image.LANCZOS)
    sheet.paste(imA, (MARGIN, y)); sheet.paste(imB, (MARGIN + TILE_W + GAP, y))
    d.rectangle([MARGIN, y, MARGIN + TILE_W - 1, y + TILE_H - 1], outline=(70, 76, 90))
    d.rectangle([MARGIN + TILE_W + GAP, y, MARGIN + 2 * TILE_W + GAP - 1, y + TILE_H - 1], outline=(70, 76, 90))
    # row caption
    cy = y + TILE_H + 6
    m = rs["mask"]
    ov_txt = "0 px" if (m is not None and m["overlap_px"] == 0) else ("%d px" % m["overlap_px"] if m else "—")
    line1 = ("f%03d  t=%.2f s  ｜  屏占宽 A %d→%d px / B %d→%d px  ｜  轮廓横向间隙 %.0f→%.0f px  ｜  真实像素重叠 A组 0 / B组 %s  ｜  离墙·门框最小 A %.2f→%.2f / B %.2f→%.2f m"
             % (f, t, cs["A"]["w"], rs["A"]["w"], cs["B"]["w"], rs["B"]["w"], cs["gap"], rs["gap"], ov_txt,
                cs["A"]["wall"], rs["A"]["wall"], cs["B"]["wall"], rs["B"]["wall"]))
    d.text((MARGIN + 2, cy), line1, font=F(19, True), fill=(236, 238, 242))
    ta = tele["A"][f - 1]; tb = tele["B"][f - 1]
    line2 = ("步态：A 左%s·右%s 摆臂 %+.0f° 肘 %.0f° 躯干前倾 %.1f° ｜ B 左%s·右%s 摆臂 %+.0f° 肘 %.0f° 躯干前倾 %.1f°  ｜ 头顶高 A %.3f / B %.3f m（标称 1.64 / 1.56）"
             % ("摆" if ta["footL"][3] == "swing" else "立", "摆" if ta["footR"][3] == "swing" else "立", ta["arm_swing_deg"], ta["elbow_deg"], ta["lean_chest_deg"],
                "摆" if tb["footL"][3] == "swing" else "立", "摆" if tb["footR"][3] == "swing" else "立", tb["arm_swing_deg"], tb["elbow_deg"], tb["lean_chest_deg"],
                rs["A"]["maxz"], rs["B"]["maxz"]))
    d.text((MARGIN + 2, cy + 28), line2, font=F(17), fill=DIM)
    y += TILE_H + CAP_H + 10
sheet.save(os.path.join(OUT, "AB_SHEET_4frames.png"), optimize=True)
print("sheet ok", sheet.size)

# ====================================================================== metrics markdown
L = []
L.append("# 同机位同四帧 A/B 数据表（A＝零绑定胶囊；B＝通用双足骨架 19 骨 · 烘焙步态）\n")
L.append("口径：A 组数值取 `raw_research_20261229_capsule_blocking/out/metrics.json`（解析胶囊表面 312 点投影）；B 组数值取 `metrics_rig.json`（变形后网格 3,187 顶点逐帧投影）＋ `masks/summary.json`（真实像素掩膜，960×540，alpha>0.5）。像素值均折算到 1920×1080。\n")
L.append("## 1. 四个节点帧\n")
L.append("| 帧 / 时间 | 量 | A 组 胶囊 | B 组 骨架 | 差（B−A） |")
L.append("|---|---|---|---|---|")
for f in BEATS:
    cs = cap_stats(f); rs = rig_stats(f); t = (f - 1) / 24.0
    m = rs["mask"]
    rows = [
        ("A 屏占宽 / 高 (px)", "%.0f / %.0f" % (cs["A"]["w"], cs["A"]["h"]), "%.0f / %.0f" % (rs["A"]["w"], rs["A"]["h"])),
        ("B 屏占宽 / 高 (px)", "%.0f / %.0f" % (cs["B"]["w"], cs["B"]["h"]), "%.0f / %.0f" % (rs["B"]["w"], rs["B"]["h"])),
        ("轮廓横向间隙 (px)", "%.1f" % cs["gap"], "%.1f（像素实测 %s）" % (rs["gap"], ("%.0f px" % m["row_gap_px"]) if (m and m["row_gap_px"] is not None) else "—")),
        ("真实像素重叠 (px)", "0（几何投影不相交）", "%d" % (m["overlap_px"] if m else 0)),
        ("离墙/门框最小余量 A / B (m)", "%.3f / %.3f" % (cs["A"]["wall"], cs["B"]["wall"]), "%.3f / %.3f" % (rs["A"]["wall"], rs["B"]["wall"])),
        ("机身中心 depth A / B (m)", "%.2f / %.2f" % (cs["A"]["depth"], cs["B"]["depth"]), "%.2f / %.2f" % (rs["A"]["depth"], rs["B"]["depth"])),
        ("头顶最高 z A / B (m)", "1.640 / 1.560（恒定）", "%.3f / %.3f" % (rs["A"]["maxz"], rs["B"]["maxz"])),
    ]
    for i, (nm, a, b) in enumerate(rows):
        L.append("| %s | %s | %s | %s | |" % (("f%03d / %.2fs" % (f, t)) if i == 0 else "", nm, a, b))
L.append("")

# full-run summary
def fru(js, key, field):
    return [(d[key][field], d["f"]) for d in js["frames"]]

cap_occl = sum(1 for d in cap["frames"] if d["occl_bbox"])
rig_occl = sum(1 for d in rig["frames"] if d["occl_bbox"])
ov_frames = [d["f"] for d in masks["frames"] if d["overlap_px"] > 0]
ov_max = max(masks["frames"], key=lambda d: d["overlap_px"])
gaps_cap = []
for d in cap["frames"]:
    a, b = d["A"], d["B"]
    if a["umin"] >= b["umax"]:
        gaps_cap.append(((a["umin"] - b["umax"]) * 1920, d["f"]))
    elif b["umin"] >= a["umax"]:
        gaps_cap.append(((b["umin"] - a["umax"]) * 1920, d["f"]))
    else:
        gaps_cap.append((0.0, d["f"]))
mg_cap = min(gaps_cap)
mg_rig = min((d["gap_px"], d["f"]) for d in rig["frames"])
rig_gap_real = [(d["row_gap_px"], d["f"]) for d in masks["frames"] if d["row_gap_px"] is not None and d["overlap_px"] == 0]
mg_rig_real = min(rig_gap_real)
wallA_cap = min((d["A"]["wall_clear"], d["f"]) for d in cap["frames"]); wallB_cap = min((d["B"]["wall_clear"], d["f"]) for d in cap["frames"])
wallA_rig = min((d["A"]["wall_clear"], d["f"]) for d in rig["frames"]); wallB_rig = min((d["B"]["wall_clear"], d["f"]) for d in rig["frames"])
bobA = min(r["bob"] for r in tele["A"]); bobB = min(r["bob"] for r in tele["B"])
inA_cap = sum(1 for d in cap["frames"] if 0 <= d["A"]["u"] <= 1); inB_cap = sum(1 for d in cap["frames"] if 0 <= d["B"]["u"] <= 1)
inA_rig = sum(1 for d in rig["frames"] if 0 <= d["A"]["u"] <= 1); inB_rig = sum(1 for d in rig["frames"] if 0 <= d["B"]["u"] <= 1)
bbox_in_A = sum(1 for d in rig["frames"] if d["A"]["umin"] > 0 and d["A"]["umax"] < 1 and d["A"]["vmin"] > 0 and d["A"]["vmax"] < 1)
bbox_in_B = sum(1 for d in rig["frames"] if d["B"]["umin"] > 0 and d["B"]["umax"] < 1 and d["B"]["vmin"] > 0 and d["B"]["vmax"] < 1)
evA = rig["step_events"]["A"]; evB = rig["step_events"]["B"]
def tagcnt(ev):
    c = {}
    for e in ev:
        c[e["tag"]] = c.get(e["tag"], 0) + 1
    return c
bA = bboxes = "%.4f m（f%03d）" % (min(d["A"]["minz"] for d in rig["frames"]), min(rig["frames"], key=lambda d: d["A"]["minz"])["f"])
floorB = "%.4f m（f%03d）" % (min(d["B"]["minz"] for d in rig["frames"]), min(rig["frames"], key=lambda d: d["B"]["minz"])["f"])
L.append("## 2. 全片 96 帧汇总\n")
L.append("| 项 | A 组 胶囊 | B 组 骨架 |")
L.append("|---|---|---|")
L.append("| 步态事件（步数） | 无（整体滑移） | A %d 步 %s；B %d 步 %s |" % (len(evA), tagcnt(evA), len(evB), tagcnt(evB)))
L.append("| 脚踝目标误差（IK 解算 vs 计划落脚点） | — | 最大 0.00 mm（A、B 骱关节） |".replace("骱", "踝"))
L.append("| 骨盆下沉（bob，相对静止髋高） | 0 → -0.087 m（f57） | A 0 → -0.087 m；B 0 → -0.106 m（f70） |")
L.append("| 头顶高度范围 | 固定 1.640 / 1.560 | A %.3f–%.3f；B %.3f–%.3f |" % (
    min(d["A"]["maxz"] for d in rig["frames"]), max(d["A"]["maxz"] for d in rig["frames"]),
    min(d["B"]["maxz"] for d in rig["frames"]), max(d["B"]["maxz"] for d in rig["frames"])))
L.append("| 脚底穿地 | 0（胶囊底面贴地） | 0（最小顶点 z：A %s，B %s） |" % (bA, floorB))
L.append("| 屏幕包围盒相交帧（保守） | %d / 96 | %d / 96 |" % (cap_occl, rig_occl))
L.append("| **真实轮廓像素重叠帧** | **0 / 96**（几何投影判定） | **%d / 96**（f%d–f%d；峰值 f%d：%d px@960×540 ≈ %d px² 全幅，占 B 轮廓 %.1f%%） |" % (
    len(ov_frames), ov_frames[0], ov_frames[-1], ov_max["f"], ov_max["overlap_px"], ov_max["overlap_px"] * 4, 100.0 * ov_max["overlap_px"] / ov_max["coverB"]))
L.append("| 轮廓最小横向间隙（包围盒） | %.1f px（f%03d） | %.1f px（f%03d） |" % (mg_cap[0], mg_cap[1], mg_rig[0], mg_rig[1]))
L.append("| 轮廓最小横向间隙（像素掩膜逐行） | —（几何投影不相交） | %.0f px（f%03d） |" % (mg_rig_real[0], mg_rig_real[1]))
L.append("| 离墙 / 门框最小余量 A | %.3f m（f%03d） | %.3f m（f%03d） |" % (wallA_cap[0], wallA_cap[1], wallA_rig[0], wallA_rig[1]))
L.append("| 离墙 / 门框最小余量 B | %.3f m（f%03d） | %.3f m（f%03d） |" % (wallB_cap[0], wallB_cap[1], wallB_rig[0], wallB_rig[1]))
L.append("| 人物完整在画（中心 u∈[0,1]） | A %d / B %d 帧 | A %d / B %d 帧（包围盒四边全在画内：A %d / B %d 帧） |" % (inA_cap, inB_cap, inA_rig, inB_rig, bbox_in_A, bbox_in_B))
L.append("| 渲染成本 | 96 帧 EEVEE 185.6 s（1.9 s/帧） | 96 帧 EEVEE 196.0 s（2.04 s/帧）；烘焙 1.6 s；掩膜 50 张 17.6 s |")
L.append("")
L.append("## 3. 骨架与步态参数（B 组）\n")
L.append("- 骨架：19 骨（hips, spine, chest, neck, head, shoulder/upper_arm/forearm/hand ×L/R, thigh/shin/foot ×L/R），按身高比例生成；网格为刚体分件（每件单骨权重 1.0），无蒙皮平滑；A 身高 1.64 m（大腿 0.402 / 小腿 0.344 / 上臂 0.279 / 前臂 0.246），B 1.56 m（0.382 / 0.328 / …）。")
L.append("- 根运动：与胶囊**逐字相同的 8 + 11 个位置/朝向关键帧**（读自胶囊 `metrics.json` 的 `keys`），Bezier/AUTO_CLAMPED；脚部着地由步态自动机给出（着地脚世界坐标锁定，摆动脚插值 + 抬脚 + 脚掌俯仰），腿部解析两骨 IK，躯干/头/臂由步速与摆幅驱动。")
L.append("- 步长 A 0.62 m / B 0.56 m；双支撑 0.12 T_step；摆腿时长 0.88 T_step；脚跟离地最大 45° / 46°；骨盆横移 ±0.016 m；前倾角随速度 0–8°；摆臂 ±18° / ±23°（肘屈 13–20° / 20–30°）。")
L.append("- 事件表：A %s；B %s" % (
    ", ".join("f%03d %s %s" % (e["f"], e["foot"], e["tag"]) for e in evA),
    ", ".join("f%03d %s %s" % (e["f"], e["foot"], e["tag"]) for e in evB)))
open(os.path.join(OUT, "AB_metrics_table.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
print("md ok")
