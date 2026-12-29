# -*- coding: utf-8 -*-
"""构图闸门反解机位 v2（零渲染）：硬条件全 PASS 才入围，再按审美代价排序。
用法: python search_cameras.py [rig ...]
"""
import sys, os, random, math
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.abspath(os.path.join(HERE, "..", "..", "_tools", "c3_wm"))
sys.path.insert(0, TOOLS)
import ep01_previs_data as PD
import b3_composition_check as G

SEG = {s["id"]: s for s in PD.SEGMENTS}


def evaluate(cam, tgt, lens, ids, dolly=False, push_t=0.10, ce=None, te=None):
    """返回 (ok, cost, fails)"""
    if dolly:
        ce = tuple(cam[i] + push_t * (tgt[i] - cam[i]) for i in range(3))
        te = tuple(tgt)
    fails = []
    cost = 0.0
    for sid in ids:
        s = SEG[sid]
        for pk in ("start", "end"):
            if pk == "end" and not ((ce is not None) or any(a["p0"] != a["p1"] or a["yaw0"] != a["yaw1"] for a in s["actors"])):
                continue
            cc, ct = (ce, te) if (pk == "end" and ce is not None) else (tuple(cam), tuple(tgt))
            r = G.checks_for_pose(dict(s, cam=tuple(cam), tgt=tuple(tgt), lens=lens, cam_end=ce, tgt_end=te), s["actors"], pk)
            if not r:
                fails.append((sid, pk, "noframe", "-"))
                continue
            for a in s["actors"]:
                xy = a["p1"] if pk == "end" else a["p0"]
                yq = a["yaw1"] if pk == "end" else a["yaw0"]
                bb = G.actor_bbox(cc, ct, lens, a, xy, yq)
                if bb is None or bb["u0"] < 0.02 or bb["u1"] > 0.98 or bb["v0"] < 0.02:
                    fails.append((sid, pk, "inframe", a["char"]))
            for k in ("c1", "c2", "c3", "c4"):
                v = r[k]["verdict"]
                if not (v.startswith("N/A") or v == "PASS"):
                    fails.append((sid, pk, k, v))
            bs = r["boxes"]
            cs = sorted([0.5 * (b["u0"] + b["u1"]) for b in bs if b["h"] >= 0.25])
            if len(bs) == 2 and len(cs) == 2:
                sep = abs(cs[0] - cs[1])
                cost += max(0.0, 0.13 - sep) * 120.0
            if not r["c3"]["verdict"].startswith("N/A"):
                cost += max(0.0, abs(r["c3"]["left_share"] - 0.5) - 0.07) * 80.0
            hr = r["c4"]["headroom"]
            if not r["c4"]["verdict"].startswith("N/A"):
                cost += max(0.0, hr - 0.22) * 70.0 + max(0.0, 0.07 - hr) * 70.0
            prim = max(bs, key=lambda b: b["h"])
            h = prim["h"]
            cost += max(0.0, 0.42 - h) * 70.0 + max(0.0, h - 0.66) * 70.0
    return (len(fails) == 0), cost, fails


def run(name, ids, lens, lo, hi, n=6000, dolly=False, seed=11, keep=4, orig=None):
    rng = random.Random(seed)
    good = []
    few = None
    for _ in range(n):
        x = [rng.uniform(a, b) for a, b in zip(lo, hi)]
        ok, cost, fails = evaluate(x[:3], x[3:], lens, ids, dolly=dolly)
        if ok:
            if orig is not None:
                cost += 25.0 * math.dist(x[:3], orig[:3]) + 8.0 * math.dist(x[3:], orig[3:])
            good.append((cost, x))
        elif few is None or len(fails) < len(few[1]):
            few = (x, fails)
    good.sort(key=lambda t: t[0])
    print("== %s  可行样本 %d/%d" % (name, len(good), n))
    if not good:
        print("   NO feasible; fewest fails:", few[1], few[0])
        return
    for cost, x in good[:keep]:
        print("   cost=%.2f cam=(%.2f, %.2f, %.2f) tgt=(%.2f, %.2f, %.2f)" % (cost, *x))
    cost, x = good[0]
    ce = te = None
    if dolly:
        ce = tuple(x[i] + 0.10 * (x[3 + i] - x[i]) for i in range(3)); te = tuple(x[3:])
    for sid in ids:
        s = SEG[sid]
        for pk in ("start", "end"):
            if pk == "end" and not (dolly or any(a["p0"] != a["p1"] or a["yaw0"] != a["yaw1"] for a in s["actors"])):
                continue
            r = G.checks_for_pose(dict(s, cam=tuple(x[:3]), tgt=tuple(x[3:]), lens=lens, cam_end=ce, tgt_end=te), s["actors"], pk)
            boxes = " ".join("%s[%.2f-%.2f]v[%.2f-%.2f]" % (b["char"], b["u0"], b["u1"], b["v0"], b["v1"]) for b in r["boxes"])
            print("   %s %-5s c1=%s(%s) c2=%s c3=%s(%s) c4=%s(%s) %s | %s" % (
                sid, pk, r["c1"]["verdict"][:4], r["c1"]["primary"], r["c2"]["verdict"][:4],
                r["c3"]["verdict"][:4], r["c3"]["left_share"], r["c4"]["verdict"][:4], r["c4"]["headroom"], r["c5"]["pitch"], boxes))
    if dolly:
        print("   dolly: cam_end=(%.2f, %.2f, %.2f) tgt_end=(%.2f, %.2f, %.2f)" % (*ce, *te))


if __name__ == "__main__":
    which = sys.argv[1:] or ["M4", "M4B", "M2", "S0404", "S0502"]
    if "M4" in which:
        run("T6_M4", ["S05-C07-P1", "S05-C08-P1", "S05-C10-P1", "S05-C12-P1", "S05-C14-P1"], 30.0,
            [1.5, -3.0, 2.55, -9.5, -6.0, 1.9], [5.8, -1.2, 3.15, -3.0, -1.5, 3.0], n=9000,
            orig=[4.6, -1.9, 3.02, -6.0, -2.9, 2.70])
    if "M4B" in which:
        run("T6_M4B", ["S04-C18-P3", "S05-C16-P1", "S05-C17-P1"], 30.0,
            [-2.0, -3.0, 2.4, -28.0, -16.0, 0.4], [2.5, -1.2, 3.15, -10.0, -0.5, 3.0], n=14000,
            orig=[1.0, -2.0, 3.05, -20.0, -3.0, 2.5])
    if "M2" in which:
        run("T6_M2", ["S04-C08-P1"], 50.0,
            [-1.0, -2.9, 2.4, -12.0, -9.0, 1.8], [2.4, -1.1, 3.15, -1.5, 0.5, 3.2], n=9000,
            orig=[1.5, -2.0, 3.02, -6.0, -2.2, 2.75])
    if "S0404" in which:
        run("T6_S04_04", ["S04-C06-P1", "S04-C07-P1"], 32.0,
            [-2.2, -34.0, 1.4, -2.2, -27.0, 0.7], [2.2, -29.5, 2.3, 2.2, -22.0, 2.2], n=9000,
            orig=[0.6, -31.5, 1.65, 0.2, -25.6, 1.35])
    if "S0502" in which:
        run("T6_S05_02", ["S05-C06-P1"], 28.0,
            [2.4, -2.6, 2.6, 0.0, -3.2, 2.0], [4.4, -0.6, 3.4, 1.8, -1.4, 3.0], n=9000, dolly=True,
            orig=[3.4, -1.2, 3.10, 0.8, -2.2, 2.50])
