# -*- coding: utf-8 -*-
"""Compute exact pixel overlap ROI f62-f71 (960x540 masks) vs projected joints (1920x1080)."""
import json
from pathlib import Path
from PIL import Image, ImageChops

M = Path(__file__).resolve().parent / "out" / "a14" / "masks"
P = Path(__file__).resolve().parent
audit = json.loads((P / "out" / "a14" / "p0_geometry_audit_a14.json").read_text(encoding="utf-8"))
joints = {r["f"]: r for r in audit["roi_joints"]}

rows = []
for f in range(62, 72):
    a = Image.open(M / f"mask_sil_A_{f:04d}.png").getchannel("A").point(lambda p: 255 if p > 127 else 0)
    b = Image.open(M / f"mask_sil_B_{f:04d}.png").getchannel("A").point(lambda p: 255 if p > 127 else 0)
    ov = ImageChops.multiply(a, b)
    box = ov.getbbox()
    n = sum(1 for p in ov.get_flattened_data() if p > 0)
    ca = sum(1 for p in a.get_flattened_data() if p > 0)
    cb = sum(1 for p in b.get_flattened_data() if p > 0)
    # convert half-res box to full-res 1920x1080
    fb = [box[0]*2, box[1]*2, box[2]*2, box[3]*2] if box else None
    d = dict(f=f, overlap_px_half=n, overlap_pct_A=round(100*n/ca, 2),
             overlap_pct_B=round(100*n/cb, 2), box_half=list(box) if box else None,
             box_full=fb)
    # distance from overlap box to B head/eye window and B hands, in full res px
    if fb:
        def rect_pt_dist(pt):
            x, y = pt
            dx = max(fb[0]-x, 0, x-fb[2]); dy = max(fb[1]-y, 0, y-fb[3])
            return round((dx*dx + dy*dy) ** 0.5, 1)
        jb = joints[f]["B"]
        # eye window: between head head and tail (upper-middle of skull), B is 3/4 back turned
        hh, ht = jb["head"]["head"], jb["head"]["tail"]
        eye = [hh[0] + 0.55*(ht[0]-hh[0]), hh[1] + 0.55*(ht[1]-hh[1])]
        d["B_head_head_px"] = hh; d["B_head_tail_px"] = ht
        d["B_eye_approx_px"] = [round(eye[0],1), round(eye[1],1)]
        d["dist_eye_to_ov_px"] = rect_pt_dist(eye)
        d["dist_head_tail_to_ov_px"] = rect_pt_dist(ht)
        d["B_handL_px"] = jb["hand.L"]["tail"]
        d["B_handR_px"] = jb["hand.R"]["tail"]
        d["dist_handL_to_ov_px"] = rect_pt_dist(jb["hand.L"]["tail"])
        d["dist_handR_to_ov_px"] = rect_pt_dist(jb["hand.R"]["tail"])
        # nearest among A forearm/hand and B shin/knee to overlap centre
        cx, cy = (fb[0]+fb[2])/2, (fb[1]+fb[3])/2
        near = []
        for who in ("A", "B"):
            for jn, v in joints[f][who].items():
                for tag in ("head", "mid", "tail"):
                    pt = v[tag]
                    near.append((round(((pt[0]-cx)**2 + (pt[1]-cy)**2)**0.5, 1), who, jn, tag, pt))
        near.sort()
        d["nearest_joints"] = [list(x) for x in near[:5]]
    rows.append(d)

out = P / "out" / "a14" / "p0_roi_audit_a14.json"
out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
for r in rows:
    print("f%d ov=%dpx(%.2f%%A/%.2f%%B) box_full=%s eye_dist=%s handL=%s handR=%s near=%s" % (
        r["f"], r["overlap_px_half"], r["overlap_pct_A"], r["overlap_pct_B"], r["box_full"],
        r.get("dist_eye_to_ov_px"), r.get("dist_handL_to_ov_px"), r.get("dist_handR_to_ov_px"),
        [(x[1], x[2], x[0]) for x in r.get("nearest_joints", [])[:3]]))
