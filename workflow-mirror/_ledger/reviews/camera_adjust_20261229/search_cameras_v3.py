# -*- coding: utf-8 -*-
"""构图闸门反解机位 v3（零渲染）：参数 = 机位(x,y,z) + 方位角az + 俯仰pitch（焦段固定）。
硬条件（全 PASS＋人物全在画内）后才按审美代价排序；随机采样＋局部细化。
"""
import sys, os, random, math
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.abspath(os.path.join(HERE, "..", "..", "_tools", "c3_wm"))
sys.path.insert(0, TOOLS)
import ep01_previs_data as PD
import b3_composition_check as G

SEG = {s["id"]: s for s in PD.SEGMENTS}
R_AIM = 10.0


def tgt_of(p, dolly_f=None):
    """p = [cx, cy, cz, az_deg, pitch_deg, push]  (push 仅 dolly 用)"""
    cx, cy, cz, az, pit = p[:5]
    a, e = math.radians(az), math.radians(pit)
    t = (cx + R_AIM * math.cos(a) * math.cos(e), cy + R_AIM * math.sin(a) * math.cos(e), cz + R_AIM * math.sin(e))
    return (cx, cy, cz), t


def evaluate(p, lens, ids, dolly=False):
    cam, tgt = tgt_of(p)
    ce = te = None
    if dolly:
        f = p[5]
        ce = tuple(cam[i] + f * (tgt[i] - cam[i]) for i in range(3))
        te = tuple(tgt)
    fails = []
    cost = 0.0
    for sid in ids:
        s = SEG[sid]
        for pk in ("start", "end"):
            if pk == "end" and not ((ce is not None) or any(a["p0"] != a["p1"] or a["yaw0"] != a["yaw1"] for a in s["actors"])):
                continue
            if not s["actors"]:
                continue
            cc, ct = (ce, te) if (pk == "end" and ce is not None) else (cam, tgt)
            r = G.checks_for_pose(dict(s, cam=cam, tgt=tgt, lens=lens, cam_end=ce, tgt_end=te), s["actors"], pk)
            if not r:
                fails.append((sid, pk, "noframe", "-"))
                continue
            for a in s["actors"]:
                xy = a["p1"] if pk == "end" else a["p0"]
                yq = a["yaw1"] if pk == "end" else a["yaw0"]
                bb = G.actor_bbox(cc, ct, lens, a, xy, yq)
                if bb is None or bb["u0"] < 0.03 or bb["u1"] > 0.97 or bb["v0"] < 0.03:
                    fails.append((sid, pk, "inframe", a["char"]))
            for k in ("c1", "c2", "c3", "c4"):
                v = r[k]["verdict"]
                if not (v.startswith("N/A") or v == "PASS"):
                    fails.append((sid, pk, k, v))
            bs = r["boxes"]
            cs = sorted([0.5 * (b["u0"] + b["u1"]) for b in bs if b["h"] >= 0.25])
            if len(bs) == 2 and len(cs) == 2:
                cost += max(0.0, 0.13 - abs(cs[0] - cs[1])) * 120.0
            if not r["c3"]["verdict"].startswith("N/A"):
                cost += max(0.0, abs(r["c3"]["left_share"] - 0.5) - 0.06) * 90.0
            hr = r["c4"]["headroom"]
            if not r["c4"]["verdict"].startswith("N/A"):
                cost += max(0.0, hr - 0.22) * 70.0 + max(0.0, 0.07 - hr) * 70.0
            prim = max(bs, key=lambda b: b["h"])
            h = prim["h"]
            cost += max(0.0, 0.42 - h) * 70.0 + max(0.0, h - 0.66) * 70.0
            for b in bs:
                cost += max(0.0, 0.14 - b["u0"]) * 200.0 + max(0.0, b["u1"] - 0.88) * 200.0
    return (len(fails) == 0), cost, fails


def run(name, ids, lens, lo, hi, n=6000, dolly=False, seed=23, keep=4, orig=None, refine=500):
    rng = random.Random(seed)
    dim = len(lo)
    good = []
    few = None
    for _ in range(n):
        p = [rng.uniform(a, b) for a, b in zip(lo, hi)]
        ok, cost, fails = evaluate(p, lens, ids, dolly=dolly)
        if ok:
            if orig is not None:
                cost += 12.0 * math.dist(p[:3], orig[:3]) + 0.6 * abs(p[3] - orig[3]) + 4.0 * abs(p[4] - orig[4])
            good.append((cost, p))
        elif few is None or len(fails) < len(few[1]):
            few = (p, fails)
    good.sort(key=lambda t: t[0])
    # 局部细化前 3
    refined = []
    for cost0, p0 in good[:3]:
        p = p0[:]
        best = cost0
        for it in range(refine):
            s = 0.35 * (0.995 ** it)
            q = [min(hi[i], max(lo[i], p[i] + rng.gauss(0, (hi[i] - lo[i]) * 0.04 * s))) for i in range(dim)]
            ok, cost, fails = evaluate(q, lens, ids, dolly=dolly)
            if ok and cost < best:
                p, best = q, cost
        refined.append((best, p))
    allg = sorted(good[:20] + refined, key=lambda t: t[0])
    print("== %s  可行 %d/%d  best cost=%.2f" % (name, len(good), n, allg[0][0] if allg else -1))
    if not good:
        print("   NO feasible; fewest fails:", few[1], [round(v, 2) for v in few[0]])
        return
    for cost, p in allg[:keep]:
        print("   cost=%.2f cam=(%.2f, %.2f, %.2f) az=%.1f pitch=%.1f%s" % (
            cost, p[0], p[1], p[2], p[3], p[4], (" push=%.3f" % p[5]) if dolly else ""))
    cost, p = allg[0]
    cam, tgt = tgt_of(p)
    ce = te = None
    if dolly:
        ce = tuple(cam[i] + p[5] * (tgt[i] - cam[i]) for i in range(3)); te = tgt
    print("   -> cam=(%.2f, %.2f, %.2f) tgt=(%.2f, %.2f, %.2f)%s" % (
        *cam, *tgt, ("  cam_end=(%.2f, %.2f, %.2f)" % ce) if dolly else ""))
    for sid in ids:
        s = SEG[sid]
        for pk in ("start", "end"):
            if pk == "end" and not (dolly or any(a["p0"] != a["p1"] or a["yaw0"] != a["yaw1"] for a in s["actors"])):
                continue
            if not s["actors"]:
                print("   %s  (空镜，无人物，构图六条不适用)" % sid)
                continue
            r = G.checks_for_pose(dict(s, cam=cam, tgt=tgt, lens=lens, cam_end=ce, tgt_end=te), s["actors"], pk)
            boxes = " ".join("%s[%.2f-%.2f]v[%.2f-%.2f]" % (b["char"], b["u0"], b["u1"], b["v0"], b["v1"]) for b in r["boxes"])
            print("   %s %-5s c1=%s(%s) c2=%s c3=%s(%s) c4=%s(%s) %s | %s" % (
                sid, pk, r["c1"]["verdict"][:4], r["c1"]["primary"], r["c2"]["verdict"][:4],
                r["c3"]["verdict"][:4], r["c3"]["left_share"], r["c4"]["verdict"][:4], r["c4"]["headroom"], r["c5"]["pitch"], boxes))


if __name__ == "__main__":
    which = sys.argv[1:] or ["M4", "M4B", "C18P3", "M2", "S0404", "S0502"]
    if "M4" in which:
        run("T6_M4", ["S05-C07-P1", "S05-C08-P1", "S05-C10-P1", "S05-C12-P1", "S05-C14-P1"], 30.0,
            [1.5, -3.0, 2.55, 150, -7, 0], [5.8, -1.2, 3.15, 195, 2, 0], n=6000, orig=[4.6, -1.9, 3.02, 185, -1.5])
    if "M4B" in which:
        run("T6_M4B", ["S05-C17-P1"], 30.0,
            [-1.5, -3.0, 2.4, 160, -8, 0], [2.5, -1.2, 3.15, 186, 1, 0], n=6000, orig=[1.0, -2.0, 3.05, 182.7, -1.5])
    if "C18P3" in which:
        run("T6_S04_18P3", ["S04-C18-P3"], 30.0,
            [-2.0, -3.0, 2.4, 155, -8, 0], [2.5, -1.2, 3.15, 200, 1, 0], n=6000, orig=[1.0, -2.0, 3.05, 182.7, -1.5])
    if "M2" in which:
        run("T6_M2", ["S04-C08-P1"], 50.0,
            [-1.0, -2.9, 2.4, 150, -10, 0], [2.4, -1.1, 3.15, 215, 3, 0], n=6000, orig=[1.5, -2.0, 3.02, 181.5, -2.1])
    if "S0404" in which:
        run("T6_S04_04", ["S04-C06-P1", "S04-C07-P1"], 32.0,
            [-2.2, -34.0, 1.4, 75, -10, 0], [2.2, -29.5, 2.3, 110, 2, 0], n=6000, orig=[0.6, -31.5, 1.65, 94, -2.9])
    if "S0502" in which:
        run("T6_S05_02", ["S05-C06-P1"], 28.0,
            [2.4, -2.6, 2.6, 185, -12, 0.07], [4.4, -0.6, 3.4, 250, 3, 0.13], n=6000, dolly=True,
            orig=[3.4, -1.2, 3.10, 201, -9])
