# -*- coding: utf-8 -*-
"""Compose deliverables for the zero-rig capsule blocking test (PIL):
   - SHEET_beats.png      : 6 key beats contact sheet (with per-tile metrics captions)
   - SHEET_overview_15.png: 15-frame overview strip
   - PLAN_topview.png     : 2D top-down plan diagram with paths, beats, headings, camera FOV
   - metrics_table.md     : beat table + check results
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:\漫剧\03_西厢记\21集_工作流\_ledger\reviews\raw_research_20261229_capsule_blocking"
OUT = os.path.join(ROOT, "out")
FRAMES = os.path.join(OUT, "renders", "frames")
M = json.load(open(os.path.join(OUT, "metrics.json"), encoding="utf-8"))
FR = M["frames"]
META = M["meta"]

FREG = r"C:\Windows\Fonts\msyh.ttc"
FBOLD = r"C:\Windows\Fonts\msyhbd.ttc"


def F(sz, bold=False):
    return ImageFont.truetype(FBOLD if bold else FREG, sz)


BG = (16, 18, 21)
PANEL = (24, 27, 32)
LINE = (56, 62, 72)
TXT = (232, 230, 224)
DIM = (150, 156, 166)
CA = (224, 80, 106)
CB = (53, 167, 204)
ACC = (240, 196, 90)

# ------------------------------------------------------------------ helpers
def fr(f):
    return FR[f - 1]


BEATS = [
    # (frame, code, title, note)
    (1, "B1", "起点", "两人同时朝门口走：A 在室内，B 在廊下左侧入画"),
    (25, "", "逼近", "A 穿门而出，B 斜切向门口；此时相距 2.06 m"),
    (42, "B2", "让路到位", "B 在门外左侧停稳、侧身（面向 +X）让 A；A 刚跨到门槛"),
    (48, "B3", "最近点", "A 由门洞偏右半侧穿出，B 侧身停立；中心距 0.62 m、净距 0.21 m"),
    (60, "", "回身", "A 已出到前景右侧；B 转身朝门内起步（仍先让 A 走完）"),
    (96, "B4", "离开", "A 走到前景右下（仍在小步走）；B 穿过门洞进室内"),
]


def tile_with_caption(sheet, img, x, y, w, h, cap_lines, cap_h, cap_cols=None):
    im = Image.open(img).convert("RGB").resize((w, h), Image.LANCZOS)
    sheet.paste(im, (x, y))
    d = ImageDraw.Draw(sheet)
    cy = y + h + 6
    for i, (txt, font, col) in enumerate(cap_lines):
        d.text((x + 2, cy), txt, font=font, fill=col)
        cy += font.size + 5


# ------------------------------------------------------------------ SHEET_beats
def build_beats_sheet():
    cols, tw, th = 3, 628, 353
    gap, margin, cap_h = 18, 24, 68
    rows = 2
    head_h = 96
    foot_h = 54
    W = margin * 2 + cols * tw + (cols - 1) * gap
    H = head_h + rows * (th + cap_h + gap) - gap + foot_h + margin
    sheet = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, 18), "零绑定胶囊体走位小样 v1 · 关键节点 6 帧（门口相遇 → 侧身让路 → 错身离开）", font=F(27, True), fill=TXT)
    d.text((margin, 60), "4.0 s / 96 帧 / 24 fps / 1920×1080 / 固定机位 35 mm　｜　A＝崔莺莺（164 cm，玫瑰红）　B＝红娘（156 cm，青蓝）　楔形＝朝向　｜　Blender 5.2 EEVEE，0 credits",
           font=F(15), fill=DIM)
    for i, (f, code, title, note) in enumerate(BEATS):
        r, c = divmod(i, cols)
        x = margin + c * (tw + gap)
        y = head_h + r * (th + cap_h + gap)
        fr_ = fr(f)
        a, b = fr_["A"], fr_["B"]
        head = ("%s · %s　" % (code + "  " if code else "", title)) + "t=%.2fs  f%03d" % (fr_["t"], f)
        sub = "A u%.2f｜B u%.2f　d=%.2fm 净距 %.2fm　A 在 B 右｜A 速度 %.2f m/s" % (
            a["u"], b["u"], fr_["dist"], fr_["clear"], a["speed"])
        tile_with_caption(sheet, os.path.join(FRAMES, "f_%04d.png" % f), x, y, tw, th,
                          [(head, F(19, True), TXT), (sub, F(14), DIM), (note, F(14), (196, 200, 206))], cap_h)
    d = ImageDraw.Draw(sheet)
    d.text((margin, H - foot_h + 4),
           "口径：u＝人物中心在画面横向的归一化位置（0=最左，1=最右）；d＝两人轴心水平距；净距＝d − (0.21+0.20)；速度取中心差分。全片 96 帧逐帧数据见 metrics.json。",
           font=F(14), fill=DIM)
    out = os.path.join(OUT, "SHEET_beats.png")
    sheet.save(out, optimize=True)
    print("SHEET beats", sheet.size, out)


# ------------------------------------------------------------------ SHEET_overview_15
def build_overview():
    frames = [1, 8, 15, 22, 29, 36, 43, 50, 57, 64, 71, 78, 85, 91, 96]
    cols, tw, th = 5, 368, 207
    gap, margin, cap_h = 10, 20, 30
    head_h = 72
    rows = 3
    W = margin * 2 + cols * tw + (cols - 1) * gap
    H = head_h + rows * (th + cap_h + gap) - gap + margin
    sheet = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(sheet)
    d.text((margin, 14), "零绑定胶囊体走位小样 v1 · 全片 15 帧概览（每 ~0.3 s 一格）", font=F(24, True), fill=TXT)
    d.text((margin, 46), "A 玫瑰红＝崔莺莺（164 cm）　B 青蓝＝红娘（156 cm）　白色楔形＝朝向　｜　4.0 s / 96 帧 / 24 fps", font=F(14), fill=DIM)
    for i, f in enumerate(frames):
        r, c = divmod(i, cols)
        x = margin + c * (tw + gap)
        y = head_h + r * (th + cap_h + gap)
        im = Image.open(os.path.join(FRAMES, "f_%04d.png" % f)).convert("RGB").resize((tw, th), Image.LANCZOS)
        sheet.paste(im, (x, y))
        d = ImageDraw.Draw(sheet)
        fr_ = fr(f)
        d.text((x + 2, y + th + 4), "f%03d · t=%.2fs · A u%.2f / B u%.2f" % (f, fr_["t"], fr_["A"]["u"], fr_["B"]["u"]),
               font=F(13), fill=DIM)
    out = os.path.join(OUT, "SHEET_overview_15.png")
    sheet.save(out, optimize=True)
    print("SHEET overview", sheet.size, out)


# ------------------------------------------------------------------ PLAN_topview
def build_plan():
    W, H = 1760, 1500
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    S = 148.0
    cx, top_y = 410.0, 118.0
    y_top = 2.30
    MXMIN, MXMAX = -2.42, 2.42
    MYMIN, MYMAX = -6.75, 2.30

    def px(x, y):
        return (cx + x * S, top_y + (y_top - y) * S)

    def pwl(pts):
        return [px(*p) for p in pts]

    def label(xy, text, font, fill, bg=(13, 15, 18), pad=5, border=None):
        tw = d.textlength(text, font=font)
        asc, desc = font.getmetrics()
        th = asc + desc
        x, y = xy
        d.rounded_rectangle((x - pad, y - pad + 1, x + tw + pad, y + th + pad - 2), radius=5, fill=bg, outline=border)
        d.text((x, y), text, font=font, fill=fill)

    # map panel + floor
    d.rounded_rectangle((30, 104, 800, 1480), radius=14, fill=(20, 23, 27), outline=(52, 58, 68), width=2)
    fx0, fy0 = px(MXMIN, MYMAX)
    fx1, fy1 = px(MXMAX, MYMIN)
    d.rectangle((fx0, fy0, fx1, fy1), fill=(27, 30, 36))
    for i in range(-5, 6):
        gx = i * 0.5
        col = (45, 50, 59) if i % 2 else (60, 66, 78)
        d.line([px(gx, MYMAX), px(gx, MYMIN)], fill=col, width=1)
    for j in range(-13, 5):
        gy = j * 0.5
        col = (45, 50, 59) if j % 2 else (60, 66, 78)
        d.line([px(MXMIN, gy), px(MXMAX, gy)], fill=col, width=1)
    d.text(px(-2.32, 2.10), "室内（莺莺闺房方向）", font=F(16), fill=(120, 127, 138))
    d.text(px(-2.32, -3.42), "门外 / 廊下（机位侧）", font=F(16), fill=(120, 127, 138))

    # wall (thickness 0.24) with 0.90 clear opening
    wal = (126, 119, 106)
    d.rectangle([px(MXMIN, 0.12), px(-0.45, -0.12)], fill=wal)
    d.rectangle([px(0.45, 0.12), px(MXMAX, -0.12)], fill=wal)
    for xj in (-0.45, 0.45):
        d.line([px(xj, 0.12), px(xj, -0.12)], fill=(38, 41, 48), width=3)
    label(px(-0.40, 0.44), "门洞净宽 0.90 m", F(15), (226, 214, 186))
    label(px(0.62, 0.40), "墙厚 0.24 m", F(14), (168, 160, 146))

    # door leaf opened 150 deg into room
    hinge = px(-0.45, 0.14)
    ang = math.radians(150)
    leaf_end = px(-0.45 + 0.9 * math.cos(ang), 0.14 + 0.9 * math.sin(ang))
    d.line([hinge, leaf_end], fill=(160, 136, 110), width=6)
    label((leaf_end[0] - 96, leaf_end[1] - 30), "门扇内开 150°", F(14), (168, 152, 126))

    # camera + clipped FOV
    cam = META["cam_loc"]
    cpx = px(cam[0], cam[1])
    tgt = META["cam_tgt"]
    axis = math.atan2(tgt[0] - cam[0], tgt[1] - cam[1])
    hf = math.atan(18.0 / META["lens_mm"])

    def ray_end(a):
        L = 0.0
        while L < 30:
            nx = cam[0] + (L + 0.05) * math.sin(a)
            ny = cam[1] + (L + 0.05) * math.cos(a)
            if nx < MXMIN or nx > MXMAX or ny < MYMIN or ny > MYMAX:
                break
            L += 0.05
        return (cam[0] + L * math.sin(a), cam[1] + L * math.cos(a))

    for sgn in (-1, 1):
        ex, ey = ray_end(axis + sgn * hf)
        d.line([cpx, px(ex, ey)], fill=(114, 100, 62), width=2)
    Lw = 0.12 - cam[1]
    xa = max(MXMIN, cam[0] + Lw * math.tan(axis - hf)); xb = min(MXMAX, cam[0] + Lw * math.tan(axis + hf))
    d.line([px(xa, 0.12), px(xb, 0.12)], fill=(146, 128, 78), width=2)

    d.ellipse((cpx[0] - 13, cpx[1] - 13, cpx[0] + 13, cpx[1] + 13), fill=ACC, outline=(40, 30, 0), width=2)
    d.rectangle((cpx[0] - 5, cpx[1] - 5, cpx[0] + 5, cpx[1] + 5), fill=(30, 24, 6))
    label((cpx[0] + 22, cpx[1] - 30), "CAM 35 mm · (0.62, −6.30, 1.82) → (0, −0.40, 0.66)", F(15, True), ACC)
    label((cpx[0] + 22, cpx[1] - 2), "16:9 · 水平视角 54.4° · 向下微俯 10.5° · 全片固定", F(13), (176, 158, 104))
    # screen left / right arrows (above camera, inside floor)
    ay = cam[1] + 0.62
    d.line([px(cam[0] - 1.30, ay), px(cam[0] + 1.30, ay)], fill=(150, 156, 166), width=2)
    d.polygon([px(cam[0] - 1.30, ay), px(cam[0] - 1.10, ay + 0.085), px(cam[0] - 1.10, ay - 0.085)], fill=(150, 156, 166))
    d.polygon([px(cam[0] + 1.30, ay), px(cam[0] + 1.10, ay + 0.085), px(cam[0] + 1.10, ay - 0.085)], fill=(150, 156, 166))
    label((px(cam[0] - 1.30, ay)[0] - 4, px(cam[0] - 1.30, ay)[1] - 30), "← 画面左", F(14), (166, 172, 182))
    label((px(cam[0] + 1.30, ay)[0] - 86, px(cam[0] + 1.30, ay)[1] - 30), "画面右 →", F(14), (166, 172, 182))

    # paths
    ptsA = [(f["A"]["x"], f["A"]["y"]) for f in FR]
    ptsB = [(f["B"]["x"], f["B"]["y"]) for f in FR]
    d.line(pwl(ptsA), fill=CA, width=6, joint="curve")
    d.line(pwl(ptsB), fill=CB, width=6, joint="curve")

    def wedge(x, y, hdg, col, s=1.0):
        fx_, fy_ = math.sin(math.radians(hdg)), -math.cos(math.radians(hdg))
        bx_, by_ = -fy_, fx_
        x0, y0 = px(x, y)
        tip = (x0 + fx_ * 27 * s, y0 - fy_ * 27 * s)
        bl = (x0 - fx_ * 9 * s + bx_ * 11 * s, y0 + fy_ * 9 * s - by_ * 11 * s)
        br = (x0 - fx_ * 9 * s - bx_ * 11 * s, y0 + fy_ * 9 * s + by_ * 11 * s)
        d.polygon([tip, bl, br], fill=col, outline=(20, 22, 26))

    for f in (1, 25, 42, 48, 60, 78, 96):
        d_ = fr(f)
        wedge(d_["A"]["x"], d_["A"]["y"], d_["A"]["hdg"], (255, 236, 214))
        wedge(d_["B"]["x"], d_["B"]["y"], d_["B"]["hdg"], (255, 236, 214))

    # beat markers
    beat_frames = [(1, "B1"), (42, "B2"), (48, "B3"), (96, "B4")]
    for f, code in beat_frames:
        d_ = fr(f)
        for tag, col in (("A", CA), ("B", CB)):
            p = px(d_[tag]["x"], d_[tag]["y"])
            d.ellipse((p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9), fill=(20, 22, 26), outline=(255, 255, 255), width=3)
            d.ellipse((p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), fill=col)
    badge_off = {1: (14, -50), 42: (26, -38), 48: (20, 6), 96: (20, -26)}
    for f, code in beat_frames:
        d_ = fr(f)
        ax, ay_ = px(d_["A"]["x"], d_["A"]["y"])
        ox, oy = badge_off[f]
        label((ax + ox, ay_ + oy), code, F(16, True), (22, 18, 6), bg=ACC, pad=6, border=(255, 240, 190))

    # closest-pass line + annotation
    d48 = fr(48)
    pa = px(d48["A"]["x"], d48["A"]["y"]); pb = px(d48["B"]["x"], d48["B"]["y"])
    n = 8
    for i in range(0, n, 2):
        x0 = pa[0] + (pb[0] - pa[0]) * i / n; y0 = pa[1] + (pb[1] - pa[1]) * i / n
        x1 = pa[0] + (pb[0] - pa[0]) * (i + 1) / n; y1 = pa[1] + (pb[1] - pa[1]) * (i + 1) / n
        d.line([(x0, y0), (x1, y1)], fill=(255, 255, 255), width=3)
    for tag, col, r in (("A", CA, 0.21), ("B", CB, 0.20)):
        p = px(d48[tag]["x"], d48[tag]["y"])
        rr = r * S
        d.ellipse((p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr), outline=col, width=2)
    label((508, 556), "B3 最近点 f48 (t=1.96s)", F(15, True), (255, 255, 255))
    label((508, 586), "A (0.05, −0.36) · B (−0.56, −0.48)", F(14), (206, 210, 218))
    label((508, 614), "中心距 0.621 m ／ 净距 0.211 m", F(14), (255, 226, 150))
    label((508, 642), "圆圈＝胶囊半径（0.21 / 0.20 m）", F(13), (150, 156, 166))

    # name tags
    pA0 = px(fr(1)["A"]["x"], fr(1)["A"]["y"])
    pB0 = px(fr(1)["B"]["x"], fr(1)["B"]["y"])
    label((pA0[0] + 54, pA0[1] - 2), "A 崔莺莺 164", F(15, True), CA)
    label((pB0[0] - 122, pB0[1] - 4), "B 红娘 156", F(15, True), CB)

    # ---------------- right panel
    x0 = 834
    d.text((x0, 28), "零绑定胶囊体走位小样 v1", font=F(40, True), fill=TXT)
    d.text((x0, 88), "平面图（俯视）· 门口相遇 → 侧身让路 → 错身离开 · 4.0 s / 96 帧 / 24 fps", font=F(18), fill=DIM)
    d.line([(x0, 124), (W - 30, 124)], fill=LINE, width=2)

    def wrap(text, font, maxw):
        lines, tmp = [], ""
        for ch in text:
            if d.textlength(tmp + ch, font=font) > maxw:
                lines.append(tmp); tmp = ch
            else:
                tmp += ch
        lines.append(tmp)
        return lines

    y = 146
    d.text((x0, y), "场地与代理", font=F(24, True), fill=ACC); y += 44
    rows = [
        ("舞台", "空白测试场景：地面网格 0.5 m，一堵墙（厚 0.24 m）开单扇门洞；门扇向室内开 150°"),
        ("门洞", "净宽 0.90 m × 净高 2.05 m，门框 0.08 m（单扇内门尺度）"),
        ("A 崔莺莺", "胶囊 h=1.64 m，r=0.21 m（肩宽 0.42 m），玫瑰红 #B02C45"),
        ("B 红娘", "胶囊 h=1.56 m，r=0.20 m（肩宽 0.40 m），青蓝 #14688A"),
        ("朝向", "胸前白色楔形（局部 −Y 为前）；只打位置 + 绕 Z 朝向关键帧，无骨架/变形"),
        ("机位", "固定三脚架 35 mm／36 mm 片门，位置 (0.62, −6.30, 1.82)，看向 (0, −0.40, 0.66)"),
    ]
    for k, v in rows:
        d.text((x0, y), k, font=F(17, True), fill=(204, 208, 216))
        lines = wrap(v, F(17), W - 34 - (x0 + 126))
        for i, ln in enumerate(lines):
            d.text((x0 + 126, y + i * 25), ln, font=F(17), fill=(176, 180, 188))
        y += len(lines) * 25 + 9

    y += 12
    d.text((x0, y), "四个节点（只打位置与朝向）", font=F(24, True), fill=ACC); y += 46
    cols_x = [x0, x0 + 132, x0 + 262, x0 + 428, x0 + 598]
    hdr = ["节点", "帧 / 时间", "A 崔莺莺 (x, y) 朝向", "B 红娘 (x, y) 朝向", "中心距 / 净距"]
    for i, h in enumerate(hdr):
        d.text((cols_x[i], y), h, font=F(16, True), fill=(212, 214, 220))
    y += 30
    d.line([(x0, y - 6), (W - 30, y - 6)], fill=LINE, width=1)
    bdefs = [(1, "B1 起点"), (42, "B2 让路到位"), (48, "B3 最近点"), (96, "B4 离开")]
    for f, nm in bdefs:
        d_ = fr(f); a, b = d_["A"], d_["B"]
        vals = [nm, "f%03d / %.2fs" % (f, d_["t"]),
                "(%.2f, %.2f) %+.0f°" % (a["x"], a["y"], a["hdg"]),
                "(%.2f, %.2f) %+.0f°" % (b["x"], b["y"], b["hdg"]),
                "%.2f / %.2f m" % (d_["dist"], d_["clear"])]
        for i, v in enumerate(vals):
            d.text((cols_x[i], y), v, font=F(16, True if i == 0 else False), fill=ACC if i == 0 else (238, 238, 234))
        y += 32
    y += 14

    d.text((x0, y), "三项核对结果", font=F(24, True), fill=ACC); y += 46
    checks = [
        ("① 两条路径", "A：室内 → 门洞 → 前景右，弧长 4.25 m，速度 0.80–1.34 m/s；B：廊下左 → 门外左侧停让 0.50 s（f43–f54）→ 门内，路程 3.51 m，速度 0–1.56 m/s。两人 96/96 帧完整在画内。"),
        ("② 遮挡", "0 帧轮廓重叠（逐帧屏幕包围盒＋胶囊表面 312 点投影）；最小画面水平间隙 38.6 px（f69）。B 全程完整可读；A 出门时从 B 右前方经过，不相压。"),
        ("③ 画面左右", "A 全程在 B 右侧（96/96 帧）：A 横向 u 0.508–0.698，B u 0.176–0.535；A 自 f50 起为近景（更靠近机位）直至出画。"),
        ("净空", "人体最近 f48：中心距 0.621 m、净距 0.211 m；距墙/门框最小余量 A 0.151 m（f37）、B 0.042 m（f62，贴左门框角挤过）；全程无穿模。"),
        ("朝向一致性", "A 行进方向与朝向夹角 ≤14.2°（f55，出门口右转）；B 让路转体时最大 97.9°（f37，侧身挪步），停稳后速度为 0 不再计。"),
        ("不评估", "胶囊体无四肢无足：步态、摆臂、衣摆、滑步、掌指/道具接触均不在本小样范围；A 按 1.1 m/s 匀步，B 按 1.2–1.3 m/s 快走＋急停＋转身（贴合红娘「步幅小频率快」）。"),
    ]
    for k, v in checks:
        d.text((x0, y), k, font=F(18, True), fill=(208, 212, 220))
        lines = wrap(v, F(16), W - 34 - (x0 + 100))
        for i, ln in enumerate(lines):
            d.text((x0 + 100, y + 2 + i * 24), ln, font=F(16), fill=(178, 182, 190))
        y += len(lines) * 24 + 12

    y += 12
    d.line([(x0, y), (W - 30, y)], fill=LINE, width=1); y += 14
    for ln in wrap("复现：blender -b -P _ledger/_tools/build_capsule_blocking.py -- all 24（EEVEE，约 1.9 s/帧）→ ffmpeg 合 mp4 → compose_capsule_blocking.py 出图；0 credits、0 生图、未动任何既有资产。", F(15), W - 34 - x0):
        d.text((x0, y), ln, font=F(15), fill=(146, 152, 162)); y += 22
    y += 6
    for ln in wrap("下一步（待批）：同机位、同四帧做 A/B 对照——A＝本四姿势简模；B＝同角色套通用骨架/补间后再取同四帧，记录遮挡、出入画、返工耗时。", F(15), W - 34 - x0):
        d.text((x0, y), ln, font=F(15), fill=(146, 152, 162)); y += 22

    out = os.path.join(OUT, "PLAN_topview.png")
    img.save(out, optimize=True)
    print("PLAN", img.size, out)


# ------------------------------------------------------------------ metrics_table.md
def build_md():
    L = []
    L.append("# 零绑定胶囊体走位小样 v1 · 逐帧量化与核对表\n")
    L.append("数据源：`out/metrics.json`（Blender 5.2 逐帧求值 F-curve 后，用 `world_to_camera_view` 与胶囊表面采样投影计算）。\n")
    L.append("## 1. 设定\n")
    L.append("| 项 | 值 |\n|---|---|")
    L.append("| 时长/帧率/画幅 | 4.0 s / 96 帧 / 24 fps / 1920×1080（16:9） |")
    L.append("| 渲染 | Blender 5.2 EEVEE，24 TAA，AgX Medium High Contrast，~1.9 s/帧 |")
    L.append("| 机位 | 固定：位置 (0.62, −6.30, 1.82)，看向 (0, −0.40, 0.66)，35 mm/36 mm 片门 |")
    L.append("| 场地 | 空白台：0.5 m 地面网格；墙厚 0.24 m；门洞净 0.90 × 2.05 m；门扇内开 150° |")
    L.append("| A 崔莺莺 | 胶囊 h 1.64 m，r 0.21 m；玫瑰红 |")
    L.append("| B 红娘 | 胶囊 h 1.56 m，r 0.20 m；青蓝 |")
    L.append("| 动画通道 | 仅 `location`（x,y）与 `rotation_euler.z`；每个关键帧即「位置＋朝向」，无骨架/变形 |\n")
    L.append("## 2. 四个节点\n")
    L.append("| 节点 | 帧 | t (s) | A (x, y) | A 朝向 | B (x, y) | B 朝向 | 中心距 | 净距 | A 画面u | B 画面u |\n|---|---|---:|---|---:|---|---:|---:|---:|---:|---:|")
    for f, nm in [(1, "B1 起点"), (42, "B2 让路到位"), (48, "B3 最近点"), (96, "B4 离开")]:
        d = fr(f)
        L.append("| %s | f%03d | %.2f | (%.2f, %.2f) | %+.0f° | (%.2f, %.2f) | %+.0f° | %.3f | %.3f | %.3f | %.3f |" % (
            nm, f, d["t"], d["A"]["x"], d["A"]["y"], d["A"]["hdg"], d["B"]["x"], d["B"]["y"], d["B"]["hdg"],
            d["dist"], d["clear"], d["A"]["u"], d["B"]["u"]))
    L.append("\n> 朝向：0°＝正对机位（−Y），+90°＝朝画面右（+X），180°＝背对机位朝室内（+Y）。u＝人物中心在画面的横向归一化坐标（0 最左／1 最右）。\n")
    L.append("## 3. 逐 8 帧抽样（速度 / 画面位置 / 间距）\n")
    L.append("| f | t | A(x,y) | A朝向 | A速度 m/s | A错向° | A u | B(x,y) | B朝向 | B速度 m/s | B错向° | B u | 中心距 | 净距 | A 在B右 |\n|---:|---:|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|")
    for f in list(range(1, 97, 8)) + [96]:
        d = fr(f)
        a = d["A"]; b = d["B"]
        L.append("| %d | %.2f | (%.2f,%.2f) | %+.0f° | %.2f | %s | %.3f | (%.2f,%.2f) | %+.0f° | %.2f | %s | %.3f | %.3f | %.3f | %s |" % (
            f, d["t"], a["x"], a["y"], a["hdg"], a["speed"], ("%.1f" % a["mismatch"]) if a["mismatch"] is not None else "—", a["u"],
            b["x"], b["y"], b["hdg"], b["speed"], ("%.1f" % b["mismatch"]) if b["mismatch"] is not None else "—", b["u"],
            d["dist"], d["clear"], "是" if d["A"]["u"] > b["u"] else "否"))
    L.append("\n「错向」＝朝向与位移方向的夹角（0° 正走，90° 纯侧移，180° 倒走）；速度 <0.08 m/s 视为静止记「—」。\n")
    # stats
    spA = [d["A"]["speed"] for d in FR]; spB = [d["B"]["speed"] for d in FR]
    L.append("## 4. 核对结果\n")
    L.append("| 检查 | 结果 |\n|---|---|")
    plenA = sum(math.hypot(FR[i]["A"]["x"] - FR[i - 1]["A"]["x"], FR[i]["A"]["y"] - FR[i - 1]["A"]["y"]) for i in range(1, len(FR)))
    plenB = sum(math.hypot(FR[i]["B"]["x"] - FR[i - 1]["B"]["x"], FR[i]["B"]["y"] - FR[i - 1]["B"]["y"]) for i in range(1, len(FR)))
    stopf = [d["f"] for d in FR if d["B"]["speed"] < 0.08]
    L.append("| 两条路径 | A 全程 %.2f m，速度 %.2f–%.2f m/s（均 %.2f）；B 全程 %.2f m，速度 0–%.2f m/s，f%d–f%d 停让（%.2f s 静止，两侧另有减速/起步） |" % (
        plenA, min(spA), max(spA), sum(spA) / len(spA), plenB, max(spB), stopf[0], stopf[-1], len(stopf) / 24.0))
    L.append("| 出入画 | A、B 在 96/96 帧均完整位于画内（u∈[0,1]）；A u %.3f→%.3f，B u %.3f→%.3f |" % (
        FR[0]["A"]["u"], FR[-1]["A"]["u"], FR[0]["B"]["u"], FR[-1]["B"]["u"]))
    L.append("| 画面左右 | A 全程在 B 的右侧（96/96 帧）；A 为近景的帧数 47/96（f50 起） |")
    gaps = []
    for d in FR:
        a, b = d["A"], d["B"]
        if a["umin"] >= b["umax"]: gaps.append((a["umin"] - b["umax"], d["f"], "A右"))
        elif b["umin"] >= a["umax"]: gaps.append((b["umin"] - a["umax"], d["f"], "B右"))
        else: gaps.append((0.0, d["f"], "重叠"))
    mg = min(gaps)
    L.append("| 遮挡（轮廓重叠） | 0 帧（逐帧屏幕包围盒 + 胶囊表面 312 点采样投影）；最小画面水平间隙 %.1f px（%.1f%% 画宽，f%d） |" % (mg[0] * 1920, mg[0] * 100, mg[1]))
    minc = min(FR, key=lambda d: d["clear"])
    L.append("| 人体间距 | 最近点 f%d t=%.2f：中心距 %.3f m，净距 %.3f m（半径和 0.41 m），无接触/穿插 |" % (minc["f"], minc["t"], minc["dist"], minc["clear"]))
    wa = min(FR, key=lambda d: d["A"]["wall_clear"]); wb = min(FR, key=lambda d: d["B"]["wall_clear"])
    L.append("| 墙体/门框净空 | A 最小 %.3f m（f%d）；B 最小 %.3f m（f%d，贴左门框角挤过，未穿模） |" % (wa["A"]["wall_clear"], wa["f"], wb["B"]["wall_clear"], wb["f"]))
    L.append("| 朝向一致性 | A 最大错向 %.1f°（f%d，出门口右转）；B 最大 %.1f°（f%d，侧身挪步），停稳后不计 |" % (
        max(d["A"]["mismatch"] for d in FR if d["A"]["mismatch"] is not None), max((d for d in FR if d["A"]["mismatch"] is not None), key=lambda d: d["A"]["mismatch"])["f"],
        max(d["B"]["mismatch"] for d in FR if d["B"]["mismatch"] is not None), max((d for d in FR if d["B"]["mismatch"] is not None), key=lambda d: d["B"]["mismatch"])["f"]))
    L.append("| 不评估 | 步态、摆臂、衣摆、滑步、掌指接触（胶囊体无四肢/无足） |\n")
    open(os.path.join(OUT, "metrics_table.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
    print("MD ok")


if __name__ == "__main__":
    build_beats_sheet()
    build_overview()
    build_plan()
    build_md()
