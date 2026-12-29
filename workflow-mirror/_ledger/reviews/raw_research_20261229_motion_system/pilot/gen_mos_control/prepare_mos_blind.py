# -*- coding: utf-8 -*-
"""Sample 6 frames from each of the 4 generated clips, build anonymous A/B contact sheets,
compute simple motion-energy metrics, and seal the blind key/packet."""
from pathlib import Path
import subprocess, json, hashlib
from PIL import Image, ImageDraw

P = Path(__file__).resolve().parent
V = P / "videos_②"
OUT = P / "blind"
OUT.mkdir(exist_ok=True)
TIMES = [0.15, 0.90, 1.65, 2.40, 3.15, 3.90]
ASSIGN = {"S04-C16-P1": {"A": "BASE", "B": "MOS"},
          "S04-C18-P2": {"A": "MOS",  "B": "BASE"}}
FILES = {"S04-C16-P1": {"BASE": V/"C16_BASE.mp4", "MOS": V/"C16_MOS.mp4"},
         "S04-C18-P2": {"BASE": V/"C18_BASE.mp4", "MOS": V/"C18_MOS.mp4"}}

def frames(mp4, tag):
    d = OUT / tag
    d.mkdir(exist_ok=True)
    res = []
    for i, t in enumerate(TIMES):
        f = d / f"f{i}_{t:.2f}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(mp4),
                        "-frames:v", "1", str(f)], check=True)
        res.append(f)
    return res

def motion_metrics(mp4):
    # 24fps grayscale 160x90 frame diffs via ffmpeg rawvideo pipe
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf",
                          "scale=160:90,format=gray", "-f", "rawvideo", "-"],
                         check=True, capture_output=True).stdout
    sz = 160 * 90
    n = len(raw) // sz
    fs = [raw[i*sz:(i+1)*sz] for i in range(n)]
    diffs = [sum(abs(a-b) for a, b in zip(fs[i], fs[i-1])) / sz for i in range(1, n)]
    end = sum(abs(a-b) for a, b in zip(fs[-1], fs[0])) / sz
    return {"frames": n, "mean_frame_diff": round(sum(diffs)/len(diffs), 3),
            "max_frame_diff": round(max(diffs), 3), "first_last_diff": round(end, 3),
            "motion_energy": round(sum(diffs), 1)}

metrics, sheets = {}, {}
for shot, groups in FILES.items():
    metrics[shot] = {}
    for g, mp4 in groups.items():
        fs = frames(mp4, f"{shot}_{g}")
        metrics[shot][g] = motion_metrics(mp4)
        metrics[shot][g]["sha256"] = hashlib.sha256(mp4.read_bytes()).hexdigest()
    # anonymous contact sheet: two rows (甲 / 乙), 6 sampled frames each
    cw, ch = 320, 180
    sheet = Image.new("RGB", (cw*6, ch*2 + 48), (245, 245, 245))
    dr = ImageDraw.Draw(sheet)
    dr.text((6, 4), f"{shot}  |  frames sampled at {', '.join(str(t) for t in TIMES)} s", fill=(20,20,20))
    for r, lab in enumerate(("A", "B")):
        g = ASSIGN[shot][lab]
        dr.text((6, 26 + r*(ch+24) - 20), f"Variant {lab}", fill=(20,20,20))
        for c, f in enumerate(frames(FILES[shot][g], f"{shot}_{g}")):
            im = Image.open(f).convert("RGB").resize((cw, ch))
            sheet.paste(im, (c*cw, 48 + r*(ch+24)))
    sp = OUT / f"SHEET_{shot}_AB.jpg"
    sheet.save(sp, "JPEG", quality=90)
    sheets[shot] = str(sp)

key = {"assign": ASSIGN, "metrics": metrics, "sheets": sheets,
       "times": TIMES,
       "boundary": ("6 sampled frames per 4.46 s clip cannot resolve fine phase timing; "
                    "judges evaluate gross phase, endpoints, forbidden items and appearance only. "
                    "No seed parameter exposed; same model/res/first_frame/preamble, only P-C body differs.")}
(OUT / "KEY_MOS_GEN.json").write_text(json.dumps(key, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(metrics, ensure_ascii=False, indent=2))
for s, p in sheets.items():
    print(s, p)
