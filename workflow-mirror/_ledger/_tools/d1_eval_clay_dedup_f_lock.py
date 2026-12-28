# -*- coding: utf-8 -*-
"""Metrics + visual comparison for the P0-2 structure-locked F retest (F_lock_a / F_lock_b).

Same metric functions as d1_eval_temple_clay_ab.py so numbers are directly comparable with
the 16-image matrix (F1/F2: gpt-2.6, same base/anchor, CLAY prompt -> lp 0.70-0.78).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from d1_eval_temple_clay_ab import load_gray, edge_corr, lp_corr, phase, tone  # noqa: E402

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
AB = W / "_ledger/reviews/raw_research_20261228_temple_clay_ab"
BASE = W / "_ledger/reviews/raw_research_20261228_clay_dedup"
OUT = BASE / "outputs"
CMP = BASE / "cmp"
CMP.mkdir(exist_ok=True)


def overlay_and_crops(name, img_path, ref_path, base_tag):
    """50% blend + red/cyan edge overlay + side-by-side panels for visual check."""
    a = Image.open(ref_path).convert("RGB").resize((2304, 1296), Image.LANCZOS)
    b = Image.open(img_path).convert("RGB").resize((2304, 1296), Image.LANCZOS)
    # 50% blend
    Image.blend(a, b, 0.5).resize((1344, 756), Image.LANCZOS).save(OUT / f"{name}_overlay50.jpg", quality=92)
    # difference map (absolute, x4)
    ga = np.asarray(a.convert("L"), dtype=np.float32)
    gb = np.asarray(b.convert("L"), dtype=np.float32)
    diff = np.clip(np.abs(ga - gb) * 4, 0, 255).astype(np.uint8)
    Image.fromarray(diff).resize((1344, 756), Image.LANCZOS).save(OUT / f"{name}_diffx4.jpg", quality=90)
    # crops: old F vs lock, same regions as clay-dedup compare
    regions = {
        "roof_eave": (900, 30, 1500, 250),
        "dougong": (820, 170, 1420, 330),
        "geshan": (520, 340, 1120, 620),
        "wangzhu": (240, 560, 840, 800),
        "ridge": (1700, 0, 2300, 180),
    }
    for k, box in regions.items():
        co = a.crop(box)
        cn = b.crop(box)
        w, h = co.size
        c = Image.new("RGB", (w, h * 2 + 12), (20, 20, 20))
        c.paste(co, (0, 0))
        c.paste(cn, (0, h + 12))
        c.save(CMP / f"{base_tag}_{k}_ref_top_{name}_bottom.jpg", quality=93)


def main():
    ref_clay = AB / "bases/clay_daylight_middle.png"
    _, g_ref = load_gray(ref_clay)
    old = {m["name"]: m for m in json.loads((AB / "metrics.json").read_text(encoding="utf-8"))}
    rows = []
    for nm, src in [("F1_gpt26_clay_anchor_a", AB / "outputs/F1_gpt26_clay_anchor_a.png"),
                    ("F2_gpt26_clay_anchor_b", AB / "outputs/F2_gpt26_clay_anchor_b.png")]:
        m = dict(old[nm]); m["prompt"] = "CLAY (2904)"
        rows.append(m)
    lock_log = json.loads((BASE / "openart_run_log_f_lock.json").read_text(encoding="utf-8"))
    for r in lock_log:
        if "local_file" not in r:
            continue
        name = r["name"]
        im, g = load_gray(r["local_file"])
        m = dict(name=name, group="P0-F_lock", model=r["model"], res="1K",
                 size=list(Image.open(r["local_file"]).size),
                 edge_corr=round(edge_corr(g_ref, g), 3), lp_corr=round(lp_corr(g_ref, g), 4),
                 shift=list(phase(g_ref, g)), **tone(im), prompt="LOCK (4298)")
        rows.append(m)
        overlay_and_crops(name, r["local_file"], ref_clay, "P0")
    (BASE / "metrics_f_lock.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    for m in rows:
        print(f"{m['name']:31s} edge={m['edge_corr']:.3f} lp={m['lp_corr']:.4f} shift={m['shift']} "
              f"sat={m['sat_mean']:.3f} shadow={m['shadow_frac']:.3f} p99={m['p99']:.3f} "
              f"hi={m['hi_clip']:.4f} lc={m['local_contrast']:.4f}")


if __name__ == "__main__":
    main()
