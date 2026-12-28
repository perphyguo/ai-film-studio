# -*- coding: utf-8 -*-
"""Objective metrics for the 16 temple clay A/B outputs + blind set builder."""
import json
import pathlib
import shutil
import numpy as np
from PIL import Image, ImageFilter

BASE = pathlib.Path(__file__).resolve().parents[1] / "reviews/raw_research_20261228_temple_clay_ab"
OUT = BASE / "outputs"
SIZE = (1344, 756)


def load_gray(p, size=SIZE):
    im = Image.open(p).convert("RGB").resize(size, Image.LANCZOS)
    return im, np.asarray(im.convert("L"), dtype=np.float32)


def grads(a):
    gx = np.zeros_like(a); gy = np.zeros_like(a)
    gx[:, 1:-1] = a[:, 2:] - a[:, :-2]
    gy[1:-1, :] = a[2:, :] - a[:-2, :]
    return gx, gy


def edge_corr(a, b):
    ea = np.sqrt(grads(a)[0] ** 2 + grads(a)[1] ** 2)
    eb = np.sqrt(grads(b)[0] ** 2 + grads(b)[1] ** 2)
    ea = (ea - ea.mean()) / (ea.std() + 1e-6)
    eb = (eb - eb.mean()) / (eb.std() + 1e-6)
    return float((ea * eb).mean())


def lp_corr(a, b):
    A = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), dtype=np.float32)
    B = np.asarray(Image.fromarray(b.astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), dtype=np.float32)
    A = (A - A.mean()) / (A.std() + 1e-6)
    B = (B - B.mean()) / (B.std() + 1e-6)
    return float((A * B).mean())


def phase(a, b, size=SIZE):
    H, W = size[1], size[0]
    ea = np.sqrt(sum(g ** 2 for g in grads(a)))
    eb = np.sqrt(sum(g ** 2 for g in grads(b)))
    win = np.outer(np.hanning(H), np.hanning(W)).astype(np.float32)
    F = np.fft.fft2(ea * win) * np.conj(np.fft.fft2(eb * win))
    F /= (np.abs(F) + 1e-8)
    cc = np.fft.ifft2(F).real
    y, x = np.unravel_index(np.argmax(cc), cc.shape)
    if y > H // 2: y -= H
    if x > W // 2: x -= W
    return int(x), int(y)


def tone(im):
    a = np.asarray(im, dtype=np.float32) / 255.0
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    mx = a.max(2); mn = a.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    lp = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(3)), dtype=np.float32) / 255
    p = np.percentile(lum, [1, 5, 50, 95, 99])
    return dict(sat_mean=round(float(sat.mean()), 3), shadow_frac=round(float((lum < 0.08).mean()), 3),
                hi_clip=round(float((lum > 0.95).mean()), 4),
                p1=round(float(p[0]), 3), p5=round(float(p[1]), 3), p50=round(float(p[2]), 3),
                p95=round(float(p[3]), 3), p99=round(float(p[4]), 3),
                local_contrast=round(float((lum - lp).std()), 4))


def main():
    recs = json.loads((BASE / "openart_run_log.json").read_text(encoding="utf-8"))
    ref_clay = BASE / "bases/clay_daylight_middle.png"
    ref_anchor = BASE / "inputs/anchor_nanchan_16x9.jpg"
    _, g_clay = load_gray(ref_clay)
    _, g_anchor = load_gray(ref_anchor)
    rows = []
    for r in recs:
        if "local_file" not in r:
            continue
        im, g = load_gray(r["local_file"])
        ref = g_anchor if r["group"] == "E" else g_clay
        m = dict(name=r["name"], group=r["group"], model=r["model"], res=r["res"],
                 size=list(Image.open(r["local_file"]).size),
                 edge_corr=round(edge_corr(ref, g), 3), lp_corr=round(lp_corr(ref, g), 4),
                 shift=list(phase(ref, g)), **tone(im))
        rows.append(m)
        print(f"{m['name']:31s} edge={m['edge_corr']:.3f} lp={m['lp_corr']:.3f} shift={m['shift']} "
              f"sat={m['sat_mean']:.3f} shadow={m['shadow_frac']:.3f} p99={m['p99']:.3f} hi={m['hi_clip']:.4f} lc={m['local_contrast']}")
    (BASE / "metrics.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    # blind set: shuffle deterministically
    rng = np.random.RandomState(20261228)
    idx = list(range(len(rows)))
    rng.shuffle(idx)
    blind = BASE / "blind"
    if blind.exists():
        shutil.rmtree(blind)
    blind.mkdir()
    key = {}
    for n, i in enumerate(idx, 1):
        r = rows[i]
        src = pathlib.Path(recs[[x["name"] for x in recs].index(r["name"])]["local_file"])
        im = Image.open(src).convert("RGB")
        im.save(blind / f"B{n:02d}.jpg", quality=93)
        key[f"B{n:02d}"] = r["name"]
    (BASE / "blind_key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    print("blind set:", len(key))


if __name__ == "__main__":
    main()
