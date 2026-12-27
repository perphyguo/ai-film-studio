# -*- coding: utf-8 -*-
"""EP01 全片白模动态预演合成与验收（零额度，草稿留痕）

输入：EP01_全片白模动态预演/_frames/g_%04d.png（S01/S03/S04/S05 新渲，S02 复用 v3 868 帧）
输出：
  - PREVIZ-EP01_全片白模动态预演_552s.mp4（87 片段 / 4416 帧 @8fps / 640×360）
  - 5 条分场 MP4、87 条单镜 MP4（clips/）
  - _shots.json（87 条，含帧范围、机位/运镜/焦段/人物动作/调度说明）
  - 4 张全 87 镜首尾联系表
  - EP01_摄影运镜调度总表.md / .csv
用法：py -3 本脚本
"""
import os, sys, json, shutil, subprocess, hashlib, math
from PIL import Image, ImageDraw, ImageFont
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import ep01_previs_data as DATA

ROOT = r"D:/漫剧/03_西厢记/21集_工作流"
BASE = os.path.join(ROOT, "00_全剧/drafts/C3_场景与道具/previz_EP01")
OUT = os.path.join(BASE, "EP01_全片白模动态预演")
FRAMES = os.path.join(OUT, "_frames")
S02_V3 = os.path.join(BASE, "S02_十三镜横移_v3_QUAT动态白模")
FPS = DATA.FPS
FONT = ImageFont.truetype(r"C:/Windows/Fonts/msyh.ttc", 13)
os.makedirs(os.path.join(OUT, "clips"), exist_ok=True)

# 1) 复用 S02 v3 的 868 帧（全局帧 853..1720；S01=106.5s=852 帧）
s02_start = sum(int(round(s['dur'] * FPS)) for s in DATA.SEGMENTS if s['scene'] < 'S02')
copied = 0
for f in range(1, 869):
    src = os.path.join(S02_V3, "_frames", "g_%04d.png" % f)
    dst = os.path.join(FRAMES, "g_%04d.png" % (s02_start + f))
    if not os.path.exists(dst):
        shutil.copy2(src, dst)
        copied += 1
print("S02_FRAMES_COPIED", copied)

# 2) 全局帧映射与 _shots.json
offset = 0
shots = []
for s in DATA.SEGMENTS:
    n = int(round(s['dur'] * FPS))
    shots.append(dict(
        shot=s['id'], scene=s['scene'], start=offset + 1, end=offset + n,
        dur=s['dur'], frames=n, lens=s['lens'], scale=s['scale'], move=s['move'],
        cam_start=s['cam'], tgt_start=s['tgt'], cam_end=s['cam_end'], tgt_end=s['tgt_end'],
        actors=[dict(char=a['char'], p0=a['p0'], p1=a['p1'], yaw0=round(a['yaw0'], 1),
                     yaw1=round(a['yaw1'], 1), action=a['action'],
                     alt_action=a.get('alt_action'), phase=a.get('phase'),
                     yaw_keys=a.get('yaw_keys'), note=a.get('note', ''))
                for a in s['actors']],
        note=s['note'], light=s['light'],
    ))
    offset += n
TOTAL = offset
assert TOTAL == 4416, "总帧数应为 4416，实得 %d" % TOTAL
missing = [i for i in range(1, TOTAL + 1)
           if not os.path.exists(os.path.join(FRAMES, "g_%04d.png" % i))]
assert not missing, "缺帧 %d 个，首 10 个：%s" % (len(missing), missing[:10])
with open(os.path.join(OUT, "_shots.json"), "w", encoding="utf-8") as fp:
    json.dump(shots, fp, ensure_ascii=False, indent=2)
print("FRAMES_VERIFIED", TOTAL, "s", TOTAL / FPS)


def run_ffmpeg(args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + args, check=True)


def clip_args(start, n, out_mp4):
    return ["-framerate", str(FPS), "-start_number", str(start),
            "-i", os.path.join(FRAMES, "g_%04d.png"),
            "-frames:v", str(n), "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "20", "-movflags", "+faststart", out_mp4]


# 3) 总片、5 条分场片、87 条单镜
run_ffmpeg(["-framerate", str(FPS), "-i", os.path.join(FRAMES, "g_%04d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
            "-movflags", "+faststart",
            os.path.join(OUT, "PREVIZ-EP01_全片白模动态预演_552s.mp4")])
for sc in ("S01", "S02", "S03", "S04", "S05"):
    sub = [s for s in shots if s['scene'] == sc]
    run_ffmpeg(clip_args(sub[0]['start'], sum(s['frames'] for s in sub),
                         os.path.join(OUT, "PREVIZ-EP01_%s_分场白模预演.mp4" % sc)))
for s in shots:
    run_ffmpeg(clip_args(s['start'], s['frames'],
                         os.path.join(OUT, "clips", s['shot'] + ".mp4")))
print("MP4_DONE master + 5 scenes +", len(shots), "clips")

# 4) 4 张 87 镜首尾联系表（每镜 首帧+尾帧 并排缩略，4 列 × 6 行）
MOVE_CN = {'fixed': '固定', 'drift_y': '横移0.15m/s', 'dolly_eye': '缓推0.18m', 'dolly_push': '缓推0.25m'}
TW, TH = 240, 135
per_sheet = 24
for si in range(0, len(shots), per_sheet):
    batch = shots[si:si + per_sheet]
    cols, rows = 4, 6
    cw, ch = TW * 2 + 18, TH + 42
    sheet = Image.new("RGB", (cols * cw + 12, rows * ch + 12), (242, 242, 242))
    dr = ImageDraw.Draw(sheet)
    for k, s in enumerate(batch):
        r, c = k // cols, k % cols
        x, y = 6 + c * cw, 6 + r * ch
        im0 = Image.open(os.path.join(FRAMES, "g_%04d.png" % s['start'])).convert("RGB").resize((TW, TH))
        im1 = Image.open(os.path.join(FRAMES, "g_%04d.png" % s['end'])).convert("RGB").resize((TW, TH))
        sheet.paste(im0, (x, y + 20))
        sheet.paste(im1, (x + TW + 6, y + 20))
        label = "%s %s/%s %s" % (s['shot'], s['lens'], MOVE_CN.get(s['move'], s['move']), s['dur'])
        dr.text((x + 2, y + 2), label[:44], fill="black", font=FONT)
    p = os.path.join(OUT, "PREVIZ-EP01_全87镜首尾联系表_%d.jpg" % (si // per_sheet + 1))
    sheet.save(p, quality=90)
    print("SHEET", os.path.basename(p), hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16])

# 5) 摄影/运镜/调度总表（MD + CSV）
def fmt_pt(p):
    return "(%.2f,%.2f,%.2f)" % tuple(p) if p else "—"


def fmt_actors(s):
    if not s['actors']:
        return "空镜/无人物"
    out = []
    for a in s['actors']:
        mv = ""
        if a['p0'] != a['p1']:
            mv = " 走位(%.1f,%.1f)→(%.1f,%.1f)" % (a['p0'][0], a['p0'][1], a['p1'][0], a['p1'][1])
        if a['yaw0'] != a['yaw1']:
            mv += " 转身%.0f°→%.0f°" % (a['yaw0'], a['yaw1'])
        out.append("%s:%s%s" % (a['char'], a['action'], mv))
    return "；".join(out)


md = ["# EP01 全 87 片段白模动态预演 · 摄影／运镜／场面调度总表", "",
      "> 零额度本地 Blender Workbench＋Quaternius UAL1/UAL2 CC0 动态假人；总长 552 s／4416 帧 @8fps／640×360。",
      "> 运镜严格承 B4：S01/S03/S04/S05 固定不推（S04-C18-P2 缓推 0.18 m、S05-C06 缓推 0.25 m 为 D3 景别渐变已验例外），S02 统一 0.15 m/s 横移随人。",
      "> 状态：草稿 `approved_by: null`，只作结构层运动/调度参考，不进首帧/尾帧。", "",
      "| 片段 | 秒 | 景别 | 焦段 | 运镜 | 机位起 | 机位止 | 视线起 | 人物与动作／调度 | 摄影与调度说明 |",
      "|---|---|---|---|---|---|---|---|---|---|"]
csv_lines = ["片段,场,秒,帧起,帧止,景别,焦段mm,运镜,机位起,机位止,视线起,视线止,人物与动作,调度说明,光线"]
for s in shots:
    mv = MOVE_CN.get(s['move'], s['move'])
    cam_end = fmt_pt(s['cam_end']) if s['cam_end'] else "同机位(固定)"
    tgt_end = fmt_pt(s['tgt_end']) if s['tgt_end'] else "同视线(固定)"
    md.append("| %s | %.1f | %s | %dmm | %s | %s | %s | %s | %s | %s |" % (
        s['shot'], s['dur'], s['scale'], s['lens'], mv,
        fmt_pt(s['cam_start']), cam_end, fmt_pt(s['tgt_start']),
        fmt_actors(s), s['note']))
    csv_lines.append("%s,%s,%.1f,%d,%d,%s,%d,%s,%s,%s,%s,%s,\"%s\",\"%s\",\"%s\"" % (
        s['shot'], s['scene'], s['dur'], s['start'], s['end'], s['scale'], s['lens'], mv,
        fmt_pt(s['cam_start']), cam_end, fmt_pt(s['tgt_start']), tgt_end,
        fmt_actors(s).replace('"', "'"), s['note'].replace('"', "'"), s['light'].replace('"', "'")))
with open(os.path.join(OUT, "EP01_摄影运镜调度总表.md"), "w", encoding="utf-8") as fp:
    fp.write("\n".join(md) + "\n")
with open(os.path.join(OUT, "EP01_摄影运镜调度总表.csv"), "w", encoding="utf-8-sig") as fp:
    fp.write("\n".join(csv_lines) + "\n")

# 6) 量化验收：相邻镜首帧 MAE + 焦段/运镜覆盖
maes = []
for a, b in zip(shots[:-1], shots[1:]):
    ia = np.asarray(Image.open(os.path.join(FRAMES, "g_%04d.png" % a['start'])).convert("RGB"), dtype=np.float32)
    ib = np.asarray(Image.open(os.path.join(FRAMES, "g_%04d.png" % b['start'])).convert("RGB"), dtype=np.float32)
    maes.append((float(np.mean(np.abs(ia - ib))), a['shot'], b['shot']))
maes.sort()
print("CLOSEST_10_CUTS", [(round(m, 2), x, y) for m, x, y in maes[:10]])
print("LENSES", sorted(set(s['lens'] for s in shots)))
print("MOVES", {k: sum(1 for s in shots if s['move'] == k) for k in set(s['move'] for s in shots)})
print("EP01_PREVIS_ALL_DONE", len(shots), "shots", TOTAL, "frames", TOTAL / FPS, "s")
