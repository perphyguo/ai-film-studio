# -*- coding: utf-8 -*-
"""Post: L1 film grain (calibrated mid-MAD 3.8, seed 20261228) + contact sheets for temple Banana batch."""
import json
import math
import sys
import importlib.util
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger/reviews/raw_research_20261228_temple_banana"
OUT = BASE / "outputs"
GB = OUT / "grain_L1"
GB.mkdir(exist_ok=True)

spec = importlib.util.spec_from_file_location("grainstep", str(W / "_ledger/_tools/d1_grain_sweep_step0.py"))
gs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gs)

LABELS = {
    "01_wide_day_control": "01 wide - day control (keep original light, realism only)",
    "02_wide_day_unlit": "02 wide - day unlit",
    "03_wide_dusk_blue": "03 wide - blue hour dusk, lanterns lit",
    "04_wide_night": "04 wide - autumn night, moonlight + lanterns",
    "05_wide_spring_sakura": "05 wide - spring sakura + drifting petals",
    "06_wide_rain_cool": "06 wide - after rain, cool overcast",
    "07_middle_day_unlit": "07 middle - day unlit",
    "08_middle_day_monk": "08 middle - day unlit + monk",
    "09_detail_day_unlit": "09 detail - day unlit close-up",
    "10_eaves_spring_sakura": "10 eaves - spring sakura close-up",
}


def find(name):
    for ext in (".jpg", ".png"):
        p = OUT / (name + ext)
        if p.exists():
            return p
    raise FileNotFoundError(name)


def apply_L1(base_arr, seed_offset=100):
    h, w = base_arr.shape[:2]
    g = gs.cv2.cvtColor(base_arr, gs.cv2.COLOR_RGB2GRAY)
    gx = gs.cv2.Sobel(g, gs.cv2.CV_32F, 1, 0, ksize=3)
    gy = gs.cv2.Sobel(g, gs.cv2.CV_32F, 0, 1, ksize=3)
    edge = np.hypot(gx, gy)
    mid_mask = (g > 60) & (g < 185) & (edge < 12)
    lo, hi = 1.0, 20.0
    best, berr = None, 1e9
    for _ in range(9):
        mid = (lo + hi) / 2
        v = gs.apply_grain(base_arr, mid, "gemini", 0.27, seed_offset, cluster=0.70, blur=0.60)
        m, _ = gs.hp_mad(v, mid_mask)
        err = abs(m - 3.8)
        if err < berr:
            berr, best = err, v
        if m < 3.8:
            lo = mid
        else:
            hi = mid
    m, n = gs.hp_mad(best, mid_mask)
    return best, m


def contact(files, out_path, cols=2, tw=672, label_h=30, pre=""):
    th = int(round(tw * 756 / 1344))
    rows = math.ceil(len(files) / cols)
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 8, rows * (th + label_h) + 8), (22, 22, 22))
    d = ImageDraw.Draw(sheet)
    for i, (name, path) in enumerate(files):
        r, c = divmod(i, cols)
        x = 8 + c * (tw + 8)
        y = 8 + r * (th + label_h)
        d.text((x + 4, y + 7), pre + LABELS.get(name, name), fill=(235, 235, 235))
        im = Image.open(path).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y + label_h))
    sheet.save(out_path, quality=93)
    print("WROTE", out_path, sheet.size)


def main():
    names = sorted(LABELS)
    raw = [(n, find(n)) for n in names]
    contact(raw, OUT / "CONTACT_temple_banana_10.jpg")
    grained = []
    meas = []
    for i, (n, p) in enumerate(raw):
        arr = np.array(Image.open(p).convert("RGB"))
        v, m = apply_L1(arr, 100 + i * 7)
        gp = GB / (n + "_L1grain.png")
        Image.fromarray(v).save(gp)
        grained.append((n, gp))
        meas.append({"name": n, "mid_MAD_L1": m, "file": gp.name})
        print(n, "L1 mid MAD", m)
    contact(grained, OUT / "CONTACT_temple_banana_10_L1grain.jpg", pre="L1 grain - ")
    (GB / "measurements.json").write_text(json.dumps(meas, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
