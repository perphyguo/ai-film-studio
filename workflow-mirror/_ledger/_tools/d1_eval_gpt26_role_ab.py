# -*- coding: utf-8 -*-
"""Metrics + overlays + contact sheet for G2/G3/G4 (GPT-2.6 role experiments).

Same metric functions as the 16-image matrix and the P0 F_lock retest, plus the two supplementary
structure metrics (blurred-edge NCC, gradient-orientation agreement) used for F_lock.
Reference rows: F1/F2 (CLAY 2904) and F_lock_a/b (LOCK 4298), all same base + same anchor + same model.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from d1_eval_temple_clay_ab import load_gray, edge_corr, lp_corr, phase, tone, grads  # noqa: E402

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
AB = W / "_ledger/reviews/raw_research_20261228_temple_clay_ab"
DED = W / "_ledger/reviews/raw_research_20261228_clay_dedup"
BASE = W / "_ledger/reviews/raw_research_20261228_gpt26_role_ab"
OUT = BASE / "outputs"
CMP = BASE / "cmp"
CMP.mkdir(exist_ok=True)
SIZE = (1344, 756)


def _blur(a, s):
    return gaussian_filter(a, s)


def _emag(a):
    gx, gy = grads(a)
    return np.sqrt(gx * gx + gy * gy)


def _ncc(a, b):
    a = (a - a.mean()) / (a.std() + 1e-6)
    b = (b - b.mean()) / (b.std() + 1e-6)
    return float((a * b).mean())


def orient_agree(a, b):
    ax, ay = grads(a)
    bx, by = grads(b)
    a_xx, a_yy, a_xy = _blur(ax * ax, 2.0), _blur(ay * ay, 2.0), _blur(ax * ay, 2.0)
    b_xx, b_yy, b_xy = _blur(bx * bx, 2.0), _blur(by * by, 2.0), _blur(bx * by, 2.0)
    ta = 0.5 * np.arctan2(2 * a_xy, a_xx - a_yy)
    tb = 0.5 * np.arctan2(2 * b_xy, b_xx - b_yy)
    wa = np.sqrt((a_xx - a_yy) ** 2 + 4 * a_xy ** 2)
    wb = np.sqrt((b_xx - b_yy) ** 2 + 4 * b_xy ** 2)
    w = np.minimum(wa, wb)
    return float((np.cos(2 * (ta - tb)) * w).sum() / (w.sum() + 1e-6))


def edge_ncc(a, b):
    return _ncc(_blur(_emag(a), 2.0), _blur(_emag(b), 2.0))


def overlays(name, img_path, ref_path):
    a = Image.open(ref_path).convert("RGB").resize((2304, 1296), Image.LANCZOS)
    b = Image.open(img_path).convert("RGB").resize((2304, 1296), Image.LANCZOS)
    Image.blend(a, b, 0.5).resize((1344, 756), Image.LANCZOS).save(OUT / f"{name}_overlay50.jpg", quality=92)
    ga = np.asarray(a.convert("L"), dtype=np.float32)
    gb = np.asarray(b.convert("L"), dtype=np.float32)
    diff = np.clip(np.abs(ga - gb) * 4, 0, 255).astype(np.uint8)
    Image.fromarray(diff).resize((1344, 756), Image.LANCZOS).save(OUT / f"{name}_diffx4.jpg", quality=90)


def grid(items, cols, path, cell=(896, 504), pad=10):
    rows = (len(items) + cols - 1) // cols
    Wd = cols * cell[0] + (cols + 1) * pad
    Hd = rows * (cell[1] + 26) + (rows + 1) * pad
    cv = Image.new("RGB", (Wd, Hd), (18, 18, 18))
    d = ImageDraw.Draw(cv)
    for i, (lbl, p) in enumerate(items):
        r, c = divmod(i, cols)
        im = Image.open(p).convert("RGB").resize(cell, Image.LANCZOS)
        x = pad + c * (cell[0] + pad)
        y = pad + r * (cell[1] + 26 + pad)
        d.text((x + 4, y + 4), lbl, fill=(235, 235, 235))
        cv.paste(im, (x, y + 24))
    cv.save(path, quality=88)


def main():
    ref_clay = AB / "bases/clay_daylight_middle.png"
    _, g_ref = load_gray(ref_clay)
    em_ref = _blur(_emag(g_ref), 2.0)
    rows = []

    def add(name, group, model, path, note=""):
        im, g = load_gray(path)
        m = dict(name=name, group=group, model=model, res="1K", note=note,
                 size=list(Image.open(path).size),
                 edge_corr=round(edge_corr(g_ref, g), 3), lp_corr=round(lp_corr(g_ref, g), 4),
                 shift=list(phase(g_ref, g)), orient=round(orient_agree(g_ref, g), 4),
                 edge_ncc=round(_ncc(em_ref, _blur(_emag(g), 2.0)), 4), **tone(im))
        rows.append(m)
        return m

    old16 = {m["name"]: m for m in json.loads((AB / "metrics.json").read_text(encoding="utf-8"))}
    for nm in ("F1_gpt26_clay_anchor_a", "F2_gpt26_clay_anchor_b"):
        add(nm, "F_ref", "gpt-image-2-6-sunburst", AB / "outputs" / (nm + ".png"), "CLAY 2904")
    for nm in ("F_lock_a", "F_lock_b"):
        add(nm, "F_lock_ref", "gpt-image-2-6-sunburst", DED / "outputs" / (nm + ".png"), "LOCK 4298")

    log = json.loads((BASE / "openart_run_log.json").read_text(encoding="utf-8"))
    new = [r for r in log if r.get("local_file")]
    for r in new:
        m = add(r["name"], r["group"], r["model"], r["local_file"])
        overlays(r["name"], r["local_file"], ref_clay)
        print(f"{m['name']:18s} lp={m['lp_corr']:.4f} edge={m['edge_corr']:.3f} shift={m['shift']} "
              f"orient={m['orient']:.3f} encc={m['edge_ncc']:.3f} sat={m['sat_mean']:.3f} "
              f"shadow={m['shadow_frac']:.3f} p99={m['p99']:.3f} hi={m['hi_clip']:.4f} lc={m['local_contrast']:.4f}")
    (BASE / "metrics_role_ab.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nrefs:")
    for m in rows:
        if m["group"].endswith("ref"):
            print(f"{m['name']:24s} lp={m['lp_corr']:.4f} edge={m['edge_corr']:.3f} shift={m['shift']} "
                  f"orient={m['orient']:.3f} encc={m['edge_ncc']:.3f} sat={m['sat_mean']:.3f} "
                  f"shadow={m['shadow_frac']:.3f} p99={m['p99']:.3f} hi={m['hi_clip']:.4f} lc={m['local_contrast']:.4f}")

    if new:
        items = [("F1 CLAY 2904 lp .780", str(AB / "outputs/F1_gpt26_clay_anchor_a.png")),
                 ("F_lock_a LOCK 4298 lp .751", str(DED / "outputs/F_lock_a.png"))]
        for r in new:
            m = next(x for x in rows if x["name"] == r["name"])
            items.append((f"{r['name']} lp {m['lp_corr']:.3f}", r["local_file"]))
        grid(items, 2, BASE / "CONTACT_role_ab.jpg")


if __name__ == "__main__":
    main()
