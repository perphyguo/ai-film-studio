# -*- coding: utf-8 -*-
"""Step 0: exhaustive film-grain sweep (Codex G0-G4 + Gemini L1/L2/Redline) on E1 baseline.

0 generation quota, read-only on source image, deterministic seed.
Outputs lossless PNG variants, contact sheets and a measured MAD report.
"""
import json
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
SRC = W / "00_全剧/drafts/D1_EP01/E1E2_SimpleWM_Detail/E1_Dbase_detail.jpg"
OUT = W / "_ledger/reviews/raw_research_20261228_grain_and_furnished/grain_variants"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 20261228


def hp_mad(img_rgb, mask=None):
    g = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    hp = g - cv2.GaussianBlur(g, (0, 0), 1.0)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    if mask is None:
        mask = (g > 60) & (g < 200) & (mag < 12)
    v = hp[mask]
    mad = float(np.median(np.abs(v - np.median(v))) * 1.4826)
    return round(mad, 3), int(mask.sum())


def organic_noise(h, w, rng, cluster=0.70, sigma_blur=0.60):
    """Low-res Gaussian -> bicubic upsample -> mild blur -> unit-std organic cluster field."""
    sh, sw = max(8, int(h * cluster)), max(8, int(w * cluster))
    n = rng.standard_normal((sh, sw)).astype(np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    if sigma_blur > 0:
        n = cv2.GaussianBlur(n, (0, 0), sigma_blur)
    n -= n.mean()
    s = n.std()
    return n / s if s > 1e-6 else n


def luma_envelope(y, kind):
    """Signal-dependent film grain weighting (0..1)."""
    y = y.astype(np.float32)
    if kind == "codex":
        # gentle highlight roll-off, mild shadow attenuation
        w = np.ones_like(y)
        w = np.where(y > 185, 1.0 - 0.55 * np.clip((y - 185) / 70.0, 0, 1), w)
        w = np.where(y < 40, 0.55 + 0.45 * np.clip(y / 40.0, 0, 1), w)
    else:  # gemini bell envelope
        w = np.ones_like(y)
        w = np.where(y > 210, 0.40 + 0.60 * np.clip((245.0 - y) / 35.0, 0, 1), w)
        w = np.where(y < 35, 0.55 + 0.45 * np.clip(y / 35.0, 0, 1), w)
    return np.clip(w, 0.25, 1.0)


def apply_grain(base, amp, kind, chroma_ratio=0.0, seed_offset=0, cluster=0.70, blur=0.60):
    rng = np.random.default_rng(SEED + seed_offset)
    y = cv2.cvtColor(base, cv2.COLOR_RGB2GRAY).astype(np.float32)
    env = luma_envelope(y, kind)
    n_l = organic_noise(base.shape[0], base.shape[1], rng, cluster, blur) * amp * env
    out = base.astype(np.float32)
    out[..., 0] += n_l
    out[..., 1] += n_l
    out[..., 2] += n_l
    if chroma_ratio > 0:
        amp_c = amp * chroma_ratio
        n_r = organic_noise(base.shape[0], base.shape[1], rng, cluster, blur) * amp_c * env
        n_b = organic_noise(base.shape[0], base.shape[1], rng, cluster, blur) * amp_c * env
        out[..., 0] += n_r - n_b * 0.4
        out[..., 2] += n_b - n_r * 0.4
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def main():
    base = np.array(Image.open(SRC).convert("RGB"))
    h, w = base.shape[:2]
    g = cv2.cvtColor(base, cv2.COLOR_RGB2GRAY)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    edge = np.hypot(gx, gy)
    mid_mask = (g > 60) & (g < 185) & (edge < 12)
    hi_mask = (g > 210) & (edge < 12)
    lo_mask = (g < 35) & (edge < 12)

    variants = [("G0_Raw", base.copy(), "原始基线（0 新增颗粒）")]
    # Codex G1-G4: additive monochrome fine grain sigma 1.2/2.0/3.0/4.0, sigma_blur 0.45
    for idx, sigma in enumerate([1.2, 2.0, 3.0, 4.0], start=1):
        v = apply_grain(base, sigma, "codex", 0.0, idx * 17, cluster=0.85, blur=0.45)
        variants.append((f"G{idx}_sigma{sigma:.1f}", v, f"Codex 新增 σ={sigma:.1f}/255 单色细颗粒"))
    # Gemini L1/L2/Redline: calibrate amplitude to target midtone MAD 3.8 / 5.2 / 7.2
    for name, target, idx in [("L1", 3.8, 100), ("L2", 5.2, 200), ("L3_Redline", 7.2, 300)]:
        lo, hi = 1.0, 20.0
        best_v, best_err = None, 1e9
        for _ in range(9):
            mid = (lo + hi) / 2
            v = apply_grain(base, mid, "gemini", 0.27, idx, cluster=0.70, blur=0.60)
            m, _ = hp_mad(v, mid_mask)
            err = abs(m - target)
            if err < best_err:
                best_err, best_v = err, v
            if m < target:
                lo = mid
            else:
                hi = mid
        variants.append((f"{name}_midMAD{target:.1f}", best_v,
                         f"Gemini 有机簇状颗粒（中灰目标 MAD≈{target:.1f}，高光/暗部钟形衰减，色度 27%）"))

    rows = []
    for name, arr, desc in variants:
        p = OUT / f"{name}.png"
        Image.fromarray(arr).save(p)
        mid, _ = hp_mad(arr, mid_mask)
        hi, _ = hp_mad(arr, hi_mask)
        lo, _ = hp_mad(arr, lo_mask)
        allm, npix = hp_mad(arr)
        rows.append({"name": name, "desc": desc, "file": p.name,
                     "mid_MAD": mid, "hi_MAD": hi, "lo_MAD": lo, "global_MAD": allm, "flat_px": npix})
        print(f"{name:22s} mid={mid:5.2f} hi={hi:5.2f} lo={lo:5.2f} all={allm:5.2f}")

    (OUT / "measurements.json").write_text(
        json.dumps({"source": str(SRC), "seed": SEED, "size": [w, h], "variants": rows},
                   ensure_ascii=False, indent=2), encoding="utf-8")

    # Contact sheet 1: full-frame grid 2 cols
    cols, cw, ch = 2, 672, 378
    label_h = 30
    sheet = Image.new("RGB", (cols * cw, math.ceil(len(variants) / cols) * (ch + label_h)), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for i, (name, arr, desc) in enumerate(variants):
        r, c = divmod(i, cols)
        x, y = c * cw, r * (ch + label_h)
        im = Image.fromarray(arr).resize((cw, ch), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y + label_h))
        d.text((x + 8, y + 8), f"{name}  |  mid MAD {rows[i]['mid_MAD']:.2f}", fill=(240, 240, 240))
    sheet.save(OUT / "CONTACT_all_variants.jpg", quality=94)

    # Contact sheet 2: 100% crops of white wall / face / stool + 320x180 thumb
    # Regions confirmed on E1 frame (1344x756)
    regions = {"白墙": (15, 120, 105, 320), "人物": (830, 110, 1110, 390), "木凳与方砖": (930, 430, 1250, 690)}
    thumbs = []
    for name, arr, _ in variants:
        im = Image.fromarray(arr)
        line = Image.new("RGB", (240 + 3 * 240 + 320 + 40, 260), (24, 24, 24))
        dd = ImageDraw.Draw(line)
        dd.text((8, 8), name, fill=(240, 240, 240))
        x = 8
        for rname, box in regions.items():
            crop = im.crop(box).resize((232, 232), Image.Resampling.LANCZOS)
            line.paste(crop, (x, 24))
            dd.text((x + 4, 4), rname, fill=(190, 220, 255))
            x += 240
        th = im.resize((320, 180), Image.Resampling.LANCZOS)
        line.paste(th, (x + 8, 48))
        dd.text((x + 8, 24), "320x180 静音缩略", fill=(190, 220, 255))
        thumbs.append(line)
    strip = Image.new("RGB", (thumbs[0].width, len(thumbs) * thumbs[0].height), (24, 24, 24))
    for i, t in enumerate(thumbs):
        strip.paste(t, (0, i * t.height))
    strip.save(OUT / "CONTACT_crops_and_thumbs.jpg", quality=94)
    print("WROTE", OUT / "CONTACT_all_variants.jpg", OUT / "CONTACT_crops_and_thumbs.jpg")


if __name__ == "__main__":
    main()
