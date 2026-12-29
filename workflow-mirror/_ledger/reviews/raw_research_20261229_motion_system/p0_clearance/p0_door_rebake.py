# -*- coding: utf-8 -*-
"""E2 step 2: same camera / same 4 frames A-B comparison.
A = zero-rig capsule blocking (already rendered, reused as-is)
B = same two characters on a generic 19-bone biped rig, walk baked by distance/time driven
    stepping automaton + analytic 2-bone leg IK + FK arm swing, same root keys as capsules.

Opens the capsule blend (identical set / camera / lights / stamps), hides the capsules,
builds rigs, bakes 96 frames, renders, then computes mesh-vertex metrics for A/B compare.

Usage: blender -b -P build_rig_ab.py -- [frames|all|none] [samples]
"""
import sys, os, json, math, time
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

TOOLS = r"D:\漫剧\03_西厢记\21集_工作流\_ledger\_tools"
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import generic_biped_rig as gb

ROOT = r"D:\漫剧\03_西厢记\21集_工作流\_ledger\reviews\raw_research_20261229_motion_system\p0_clearance"
CAP_ROOT = r"D:\漫剧\03_西厢记\21集_工作流\_ledger\reviews\raw_research_20261229_capsule_blocking\out"

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAG = argv[5] if len(argv) > 5 else "v40"
OUT = os.path.join(ROOT, "out", TAG)
FRAMES_DIR = os.path.join(OUT, "renders")
os.makedirs(FRAMES_DIR, exist_ok=True)
sel = argv[0] if argv else "none"
samples = int(argv[1]) if len(argv) > 1 else 24
DX_B = float(argv[2]) if len(argv) > 2 else 0.040
BUMP = [float(v)/1000.0 for v in argv[6].split(",")] if len(argv) > 6 and argv[6] else None
SW_B = float(argv[3]) if len(argv) > 3 else 23.0
ABD_B = float(argv[7]) if len(argv) > 7 else 7.0
SIDE_B = float(argv[4]) if len(argv) > 4 else 0.040

FPS = 24
NFRAMES = 96
RES_X, RES_Y = 1920, 1080
T0 = time.time()


def log(*a):
    print("[%6.1fs]" % (time.time() - T0), *a, flush=True)


# ============================================================ open capsule blend
bpy.ops.wm.open_mainfile(filepath=os.path.join(CAP_ROOT, "capsule_blocking_v1.blend"))
scene = bpy.context.scene
cam = scene.camera
log("opened", bpy.data.filepath)

cap_objs = [bpy.data.objects["CHR_A_Yingying"], bpy.data.objects["CHR_B_Hongniang"]]
for o in cap_objs:
    o.hide_render = True
    o.hide_viewport = True

matA = bpy.data.materials["cap_A_yingying"]
matB = bpy.data.materials["cap_B_hongniang"]
matW = bpy.data.materials["facing_wedge"]
st_title = bpy.data.objects["stamp_title"]
st_time = bpy.data.objects["stamp_time"]

cap_metrics = json.load(open(os.path.join(CAP_ROOT, "metrics.json"), encoding="utf-8"))
KEYS = cap_metrics["keys"]
if BUMP:
    # localized lateral sidestep around the left jamb, then recenter before the right wall
    knots = [(0.0, 0.0), (1.458, 0.0), (2.25, BUMP[0]), (2.55, BUMP[1]), (3.05, BUMP[2]), (4.65, 0.0)]
    def local_dx(t):
        if t <= knots[0][0]: return knots[0][1]
        if t >= knots[-1][0]: return knots[-1][1]
        for (t0,v0),(t1,v1) in zip(knots, knots[1:]):
            if t0 <= t <= t1:
                return v0 + (v1-v0) * (t-t0)/(t1-t0)
        return 0.0
    KEYS["B"] = [(t, x + local_dx(t), y, hdg) for (t, x, y, hdg) in KEYS["B"]]
    log("P0 variant %s: B localized bump mm @t2.25/2.55/3.05 = %s" % (TAG, [round(v*1000,1) for v in BUMP]))
else:
    KEYS["B"] = [(t, x + DX_B, y, hdg) for (t, x, y, hdg) in KEYS["B"]]
log("P0 variant %s: swing_amp %.1f deg, side %.3f m" % (TAG, SW_B, SIDE_B))

bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"
try:
    bpy.context.preferences.edit.keyframe_new_handle_type = "AUTO_CLAMPED"
except Exception:
    pass


def key_root(ob, keys):
    from mathutils import Euler
    for (t, x, y, hdg) in keys:
        f = 1 + t * FPS
        ob.location = (x, y, 0.0)
        ob.rotation_euler = Euler((0.0, 0.0, math.radians(hdg)), "XYZ")
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_euler", frame=f)


# ============================================================ build rigs
coll = bpy.data.collections.new("RIG_AB")
scene.collection.children.link(coll)
rigA = gb.create_generic_biped(coll, "RIG_A_Yingying", 1.64, matA, matW)
rigB = gb.create_generic_biped(coll, "RIG_B_Hongniang", 1.56, matB, matW)
key_root(rigA["arm"], KEYS["A"])
key_root(rigB["arm"], KEYS["B"])
log("rigs built: A verts", len(rigA["mesh"].data.vertices), "bones", len(rigA["arm"].data.bones),
    "| Lt %.3f Ls %.3f Lu %.3f Lf %.3f" % (rigA["Lt"], rigA["Ls"], rigA["Lu"], rigA["Lf"]),
    "| B Lt %.3f Ls %.3f" % (rigB["Lt"], rigB["Ls"]))

WALKERS = {
    "A": dict(rig=rigA, L=0.62, side=0.042, lift=0.080, pitch=10.0, yaw_thresh=38.0, heel_deg=45.0,
              swing_amp=18.0, beta0=13.0, beta1=7.0, twist_h=7.0, twist_c=9.0, v_ref=1.15),
    "B": dict(rig=rigB, L=0.56, side=SIDE_B, lift=0.070, pitch=11.0, yaw_thresh=36.0, heel_deg=46.0,
              swing_amp=SW_B, beta0=20.0, beta1=10.0, twist_h=9.0, twist_c=12.0, v_ref=1.25),
}


def ang_diff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


def lerp_angle(a, b, p):
    return a + ang_diff(b, a) * p


SOLIDS = [
    ("wall_L", -4.20, -0.45, -0.12, 0.12),
    ("wall_R", 0.45, 4.20, -0.12, 0.12),
    ("jamb_L", -0.53, -0.45, -0.15, 0.15),
    ("jamb_R", 0.45, 0.53, -0.15, 0.15),
]


def sd_rect(px, py, x0, x1, y0, y1):
    dx = max(x0 - px, 0.0, px - x1)
    dy = max(y0 - py, 0.0, py - y1)
    if dx == 0 and dy == 0:
        return -min(px - x0, x1 - px, py - y0, y1 - py)
    return math.hypot(dx, dy)


def obstacle_clear(x, y):
    return min(sd_rect(x, y, *s[1:]) for s in SOLIDS)


class Gait:
    def __init__(self, name, L, side, lift, pitch_amp, yaw_thresh, z_base, H, heel_deg,
                 lead_frac=0.34, swing_k=0.88):
        self.name = name; self.L = L; self.side = side; self.lift = lift; self.pitch_amp = pitch_amp
        self.yaw_thresh = yaw_thresh; self.z_base = z_base; self.H = H; self.heel_deg = heel_deg
        self.lead_frac = lead_frac; self.swing_k = swing_k
        self.feet = {k: dict(mode="stance", x=0.0, y=0.0, px=0.0, py=0.0, yaw=0.0,
                             z=z_base, pitch=0.0, p0=0.0, z0e=0.0, t_land=-9.0) for k in ("L", "R")}
        self.lift_at = {"L": None, "R": None}
        self.prev_speed = 0.0
        self.events = []
        self.n_steps = 0

    def init(self, root, hdg, dirv):
        h = math.radians(hdg); left = (math.cos(h), math.sin(h))
        for k, s in (("L", 1.0), ("R", -1.0)):
            ft = self.feet[k]
            x = root[0] + dirv[0] * 0.42 * self.L * s + left[0] * self.side * s
            y = root[1] + dirv[1] * 0.42 * self.L * s + left[1] * self.side * s
            ft.update(x=x, y=y, px=x, py=y, yaw=hdg)

    def _start(self, k, t, f, tx, ty, tyaw, T, lift, pitch_amp, tag):
        ft = self.feet[k]
        ft.update(mode="swing", t0=t, T=T, fx=ft["x"], fy=ft["y"], fyaw=ft["yaw"],
                  p0=ft["pitch"], z0e=max(0.0, ft["z"] - self.z_base),
                  tx=tx, ty=ty, tyaw=tyaw, lift=lift, pitch_amp=pitch_amp)
        self.lift_at[k] = None
        self.events.append(dict(f=f, foot=k, tag=tag, T=round(T, 3),
                                fx=round(ft["fx"], 3), fy=round(ft["fy"], 3),
                                tx=round(tx, 3), ty=round(ty, 3), tyaw=round(tyaw, 1)))

    def step(self, f, t, root, hdg, vx, vy):
        h = math.radians(hdg); left = (math.cos(h), math.sin(h)); fwd = (math.sin(h), -math.cos(h))
        speed = math.hypot(vx, vy)
        if speed > 1e-4:
            dirv = (vx / speed, vy / speed)
        else:
            dirv = fwd
        thdg = math.degrees(math.atan2(dirv[0], -dirv[1])) if speed > 1e-4 else hdg
        prev_speed = self.prev_speed
        self.prev_speed = speed

        # 1) progress the swinging foot (if any)
        for k in ("L", "R"):
            ft = self.feet[k]
            if ft["mode"] != "swing":
                continue
            p = (t - ft["t0"]) / ft["T"]
            if p >= 1.0:
                ft.update(mode="stance", x=ft["tx"], y=ft["ty"], px=ft["tx"], py=ft["ty"],
                          yaw=ft["tyaw"], pitch=0.0, z=self.z_base, p0=0.0, z0e=0.0, t_land=t)
                self.n_steps += 1
                other = "R" if k == "L" else "L"
                if self.feet[other]["mode"] == "stance" and speed > 0.25:
                    T_step = self.L / max(speed, 0.3)
                    self.lift_at[other] = t + max(0.04, 0.12 * T_step)
            else:
                ps = p * p * (3 - 2 * p)
                ft["x"] = ft["fx"] + (ft["tx"] - ft["fx"]) * ps
                ft["y"] = ft["fy"] + (ft["ty"] - ft["fy"]) * ps
                ft["z"] = self.z_base + ft["z0e"] * (1 - p) + ft["lift"] * (math.sin(math.pi * p) ** 0.85)
                ft["pitch"] = ft["p0"] * (1 - ps) + math.radians(ft["pitch_amp"]) * math.sin(2 * math.pi * p)
                ft["yaw"] = lerp_angle(ft["fyaw"], ft["tyaw"], ps)

        # 2) stance pose: flat plant + heel-off roll about the toe (late stance)
        for k in ("L", "R"):
            ft = self.feet[k]
            if ft["mode"] != "stance":
                continue
            ft["x"] = ft["px"]; ft["y"] = ft["py"]; ft["z"] = self.z_base; ft["pitch"] = 0.0
            behind = -((ft["px"] - root[0]) * dirv[0] + (ft["py"] - root[1]) * dirv[1])
            x = (behind / self.L - 0.26) / 0.50
            if speed > 0.25 and x > 0.0:
                u = min(1.0, x); u = u * u * (3 - 2 * u)
                th = math.radians(self.heel_deg) * u
                fyaw = math.radians(ft["yaw"]); fdir = (math.sin(fyaw), -math.cos(fyaw))
                dx = 0.132 * self.H * (1 - math.cos(th)) + 0.075 * self.H * math.sin(th)
                ft["x"] = ft["px"] + fdir[0] * dx; ft["y"] = ft["py"] + fdir[1] * dx
                ft["z"] = 0.132 * self.H * math.sin(th) + 0.075 * self.H * math.cos(th)
                ft["pitch"] = th

        # 3) triggers
        swinging = [k for k in ("L", "R") if self.feet[k]["mode"] == "swing"]

        def drop_need(ft, k):
            dxw = ft["px"] - root[0]; dyw = ft["py"] - root[1]
            c, s_ = math.cos(-h), math.sin(-h)
            lx = dxw * c - dyw * s_; ly = dxw * s_ + dyw * c
            hx = (1.0 if k == "L" else -1.0) * 0.052 * self.H
            dxy = math.hypot(lx - hx, ly)
            zmax = ft["z"] + math.sqrt(max(0.992 * 0.992 * (0.245 + 0.21) ** 2 * self.H * self.H - dxy * dxy, 0.0))
            return 0.53 * self.H - zmax

        def lead_target(k, T, lead_ahead):
            ft = self.feet[k]
            lead = speed * T + lead_ahead
            s = 1.0 if k == "L" else -1.0
            tx = root[0] + dirv[0] * lead + left[0] * self.side * s
            ty = root[1] + dirv[1] * lead + left[1] * self.side * s
            return tx, ty

        if swinging:
            # allow the trailing stance foot to leave early (brief flight) if the leg is over-extended
            sw = self.feet[swinging[0]]
            p_sw = (t - sw["t0"]) / sw["T"]
            accel_ok = speed >= 0.94 * prev_speed     # never release early while braking hard
            if not (speed > 0.80 and p_sw >= 0.45 and accel_ok):
                return
            for k in ("L", "R"):
                if self.feet[k]["mode"] != "stance":
                    continue
                ft = self.feet[k]
                if drop_need(ft, k) > 0.090:
                    T = min(max(self.swing_k * self.L / max(speed, 0.45), 0.26), 0.46)
                    tx, ty = lead_target(k, T, self.lead_frac * self.L)
                    if obstacle_clear(tx, ty) < 0.16:
                        continue       # never release into wall / door frame; keep trailing foot planted
                    self._start(k, t, f, tx, ty, thdg, T, self.lift, self.pitch_amp, "early")
            return

        st = [k for k in ("L", "R") if self.feet[k]["mode"] == "stance"]
        if speed > 0.75:
            for k in st:
                ft = self.feet[k]
                behind = -((ft["px"] - root[0]) * dirv[0] + (ft["py"] - root[1]) * dirv[1])
                due = (self.lift_at[k] is not None and t >= self.lift_at[k] - 1e-6)
                Tstep_now = self.L / max(speed, 0.3)
                cooled = (t - ft["t_land"]) > 0.45 * Tstep_now
                over = cooled and drop_need(ft, k) > 0.085
                if (due and cooled) or over or (self.lift_at[k] is None and behind > 0.42 * self.L and cooled):
                    T = min(max(self.swing_k * self.L / max(speed, 0.45), 0.26), 0.46)
                    tx, ty = lead_target(k, T, self.lead_frac * self.L)
                    # obstacle guard: never plant a travel step inside wall / door frame
                    if obstacle_clear(tx, ty) < 0.16:
                        s = 1.0 if k == "L" else -1.0
                        tx = root[0] + dirv[0] * 0.12 + left[0] * self.side * s
                        ty = root[1] + dirv[1] * 0.12 + left[1] * self.side * s
                        T = 0.32
                        self._start(k, t, f, tx, ty, hdg, T, 0.06, 0.0, "guard")
                    else:
                        self._start(k, t, f, tx, ty, thdg, T, self.lift, self.pitch_amp, "travel")
                    break
        else:
            for k in st:
                s = 1.0 if k == "L" else -1.0
                dx = root[0] + left[0] * self.side * s
                dy = root[1] + left[1] * self.side * s
                ft = self.feet[k]
                dpos = math.hypot(ft["px"] - dx, ft["py"] - dy)
                dyaw = abs(ang_diff(ft["yaw"], hdg))
                if dyaw > self.yaw_thresh or dpos > 0.16:
                    T_adj = min(max(dpos / 1.5, 0.26), 0.46)
                    self._start(k, t, f, dx, dy, hdg, T_adj, 0.05, 0.0, "adjust")
                    break


# ============================================================ sample root tables
def sample_root(arm):
    tab = []
    for f in range(1, NFRAMES + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        t = arm.matrix_world.translation
        tab.append(dict(x=t.x, y=t.y, hdg=math.degrees(arm.rotation_euler.z)))
    return tab


ROOT_TAB = {k: sample_root(w["rig"]["arm"]) for k, w in WALKERS.items()}
for k, w in WALKERS.items():
    g = Gait(k, w["L"], w["side"], w["lift"], w["pitch"], w["yaw_thresh"], w["rig"]["z_ankle"], w["rig"]["H"], w["heel_deg"])
    w["gait"] = g
    r0 = ROOT_TAB[k][0]; r3 = ROOT_TAB[k][3]
    dx = r3["x"] - r0["x"]; dy = r3["y"] - r0["y"]
    dn = math.hypot(dx, dy)
    g.init((r0["x"], r0["y"]), r0["hdg"], (dx / dn, dy / dn) if dn > 1e-6 else (0, -1))

# ============================================================ pose helpers
def Rx(a): return Matrix.Rotation(a, 4, "X")
def Ry(a): return Matrix.Rotation(a, 4, "Y")
def Rz(a): return Matrix.Rotation(a, 4, "Z")


def upd():
    bpy.context.view_layer.update()


def bone_mat(rest_q, new_dir, head):
    y0 = rest_q @ Vector((0.0, 1.0, 0.0))
    q = y0.rotation_difference(new_dir.normalized())
    M = (q @ rest_q).to_matrix().to_4x4()
    M.translation = head
    return M


KEY_BONES = ["hips", "spine", "chest", "neck", "head"] + \
            [b + "." + s for s in ("L", "R") for b in ("upper_arm", "forearm", "hand", "thigh", "shin", "foot")]
PREV_Q = {}


def apply_pose(rig, frame, st):
    arm = rig["arm"]; pb = arm.pose.bones; RR = rig["rest_rot"]; H = rig["H"]
    Ai = arm.matrix_world.inverted()
    deg = math.radians

    def hips_M(bob, sway):
        M = Rz(deg(st["hip_yaw"])) @ Rx(deg(st["lean_hip"])) @ RR["hips"].to_matrix().to_4x4()
        M.translation = Vector((sway, 0.0, 0.530 * H + bob))
        return M

    pb["hips"].matrix = hips_M(0.0, st["sway"]); upd()
    Rreach = (rig["Lt"] + rig["Ls"]) * 0.992
    zmin = None
    zdbg = {}
    for k in ("L", "R"):
        ft = st["feet"][k]
        tgt = Ai @ Vector((ft["x"], ft["y"], ft["z"]))
        hj = pb["thigh." + k].head
        dx = tgt.x - hj.x; dy = tgt.y - hj.y
        za = tgt.z + math.sqrt(max(Rreach * Rreach - dx * dx - dy * dy, 0.0))
        zdbg[k] = (round(za, 4), round(math.hypot(dx, dy), 4), round(tgt.z, 3))
        zmin = za if zmin is None else min(zmin, za)
    st["zdbg"] = zdbg
    bob = 0.0
    if zmin is not None:
        cur = pb["thigh.L"].head.z
        bob = max(min(0.0, (zmin - 0.003) - cur), -0.12)
    pb["hips"].matrix = hips_M(bob, st["sway"]); upd()
    st["bob"] = bob

    for bn, yaw, lean in (("spine", st["spine_yaw"], st["spine_lean"]),
                          ("chest", st["chest_yaw"], st["chest_lean"]),
                          ("neck", st["neck_yaw"], st["neck_lean"]),
                          ("head", st["head_yaw"], st["head_lean"])):
        M = Rz(deg(yaw)) @ Rx(deg(lean)) @ RR[bn].to_matrix().to_4x4()
        M.translation = pb[bn].head.copy()
        pb[bn].matrix = M; upd()

    for k in ("L", "R"):
        ft = st["feet"][k]
        hip = pb["thigh." + k].head.copy()
        tgt = Ai @ Vector((ft["x"], ft["y"], ft["z"]))
        d = tgt - hip; dist = d.length
        Lt = rig["Lt"]; Ls = rig["Ls"]
        maxd = (Lt + Ls) * 0.995; mind = abs(Lt - Ls) + 0.05
        dc = min(max(dist, mind), maxd)
        u = d.normalized() if dist > 1e-7 else Vector((0, 0, -1))
        a = (Lt * Lt - Ls * Ls + dc * dc) / (2 * dc)
        hh = math.sqrt(max(Lt * Lt - a * a, 0.0))
        knee_dir = Vector((st["pole"][0], st["pole"][1], 0.0))
        kk = knee_dir - u * knee_dir.dot(u)
        if kk.length < 1e-4:
            kk = Vector((0, -1, 0))
        kk.normalize()
        knee = hip + u * a + kk * hh
        ankle = hip + u * dc
        pb["thigh." + k].matrix = bone_mat(RR["thigh." + k], knee - hip, hip); upd()
        pb["shin." + k].matrix = bone_mat(RR["shin." + k], ankle - knee, knee); upd()
        Mf = Rz(deg(ft["yaw"] - st["hdg"])) @ Rx(ft["pitch"]) @ RR["foot." + k].to_matrix().to_4x4()
        Mf.translation = ankle
        pb["foot." + k].matrix = Mf; upd()

    for k in ("L", "R"):
        sx = 1.0 if k == "L" else -1.0
        phi, beta, gamma, abd = st["arms"][k]
        S = pb["upper_arm." + k].head.copy()
        du = Ry(-sx * abd) @ (Rx(-phi) @ (RR["upper_arm." + k] @ Vector((0, 1, 0))))
        elbow = S + du.normalized() * rig["Lu"]
        df = Ry(-sx * abd) @ (Rx(-(phi + beta)) @ (RR["forearm." + k] @ Vector((0, 1, 0))))
        wrist = elbow + df.normalized() * rig["Lf"]
        dh = Ry(-sx * abd) @ (Rx(-(phi + beta + gamma)) @ (RR["hand." + k] @ Vector((0, 1, 0))))
        pb["upper_arm." + k].matrix = bone_mat(RR["upper_arm." + k], du, S); upd()
        pb["forearm." + k].matrix = bone_mat(RR["forearm." + k], df, elbow); upd()
        pb["hand." + k].matrix = bone_mat(RR["hand." + k], dh, wrist); upd()


def insert_keys(rig, frame):
    pb = rig["arm"].pose.bones
    an = rig["arm"].name
    for bn in KEY_BONES:
        p = pb[bn]
        q = p.rotation_quaternion.copy()
        kq = (an, bn)
        pq = PREV_Q.get(kq)
        if pq is not None and q.dot(pq) < 0.0:
            q = -q
            p.rotation_quaternion = q
        PREV_Q[kq] = q.copy()
        p.keyframe_insert("rotation_quaternion", frame=frame)
    pb["hips"].keyframe_insert("location", frame=frame)


# ============================================================ simulate + bake
TELE = {"A": [], "B": []}
for i in range(NFRAMES):
    f = i + 1
    t = i / FPS
    scene.frame_set(f)
    bpy.context.view_layer.update()
    for key in ("A", "B"):
        w = WALKERS[key]; rig = w["rig"]; g = w["gait"]; tab = ROOT_TAB[key]
        i0 = max(i - 1, 0); i1 = min(i + 1, NFRAMES - 1)
        dt = (i1 - i0) / FPS
        root = (tab[i]["x"], tab[i]["y"]); hdg = tab[i]["hdg"]
        vx = (tab[i1]["x"] - tab[i0]["x"]) / dt
        vy = (tab[i1]["y"] - tab[i0]["y"]) / dt
        speed = math.hypot(vx, vy)
        g.step(f, t, root, hdg, vx, vy)
        feet = {}
        for k in ("L", "R"):
            ft = g.feet[k]
            feet[k] = dict(x=ft["x"], y=ft["y"], z=ft["z"], yaw=ft["yaw"], pitch=ft["pitch"],
                           stance=(ft["mode"] == "stance"))
        h = math.radians(hdg); fwd = (math.sin(h), -math.cos(h))
        offL = (feet["L"]["x"] - root[0]) * fwd[0] + (feet["L"]["y"] - root[1]) * fwd[1]
        offR = (feet["R"]["x"] - root[0]) * fwd[0] + (feet["R"]["y"] - root[1]) * fwd[1]
        sw_n = max(-1.0, min(1.0, (offL - offR) / (0.9 * w["L"])))
        spd_f = max(0.0, min(1.35, speed / w["v_ref"]))
        phi = math.radians(w["swing_amp"]) * sw_n
        beta = math.radians(w["beta0"] + w["beta1"] * spd_f)
        gamma = 0.18 * beta
        abd = math.radians(7.0 if key == "A" else ABD_B)
        arms = {"L": (-phi, beta, gamma, abd), "R": (phi, beta, gamma, abd)}
        th = w["twist_h"]; tc = w["twist_c"]
        lh = 2.2 * spd_f; sl = 2.0 * spd_f; cl = 2.2 * spd_f
        # lateral weight shift toward the single stance leg
        stL = feet["L"]["stance"]; stR = feet["R"]["stance"]
        sway = 0.0
        if stL and not stR:
            sway = 0.016 * min(1.0, speed)
        elif stR and not stL:
            sway = -0.016 * min(1.0, speed)
        if speed > 0.25:
            c, s_ = math.cos(math.radians(-hdg)), math.sin(math.radians(-hdg))
            pole = (vx / speed * c - vy / speed * s_, vx / speed * s_ + vy / speed * c)
            pn = math.hypot(*pole)
            pole = (pole[0] / pn, pole[1] / pn)
        else:
            pole = (0.0, -1.0)
        st = dict(
            hdg=hdg, feet=feet, sway=sway, pole=pole,
            hip_yaw=-th * sw_n, lean_hip=lh,
            spine_yaw=(-0.3 * th + 0.3 * tc) * sw_n, spine_lean=lh + sl,
            chest_yaw=tc * sw_n, chest_lean=lh + sl + cl,
            neck_yaw=0.15 * tc * sw_n, neck_lean=(lh + sl + cl) * 0.55,
            head_yaw=0.0, head_lean=0.0,
            arms=arms,
        )
        apply_pose(rig, f, st)
        insert_keys(rig, f)
        TELE[key].append(dict(
            f=f, root=[round(root[0], 4), round(root[1], 4)], hdg=round(hdg, 2),
            speed=round(speed, 3), sw_n=round(sw_n, 3), bob=round(st["bob"], 4),
            footL=[round(feet["L"]["x"], 4), round(feet["L"]["y"], 4), round(feet["L"]["z"], 4), "stance" if stL else "swing"],
            footR=[round(feet["R"]["x"], 4), round(feet["R"]["y"], 4), round(feet["R"]["z"], 4), "stance" if stR else "swing"],
            arm_swing_deg=round(math.degrees(phi), 1), elbow_deg=round(math.degrees(beta), 1),
            lean_chest_deg=round(lh + sl + cl, 1), zdbg=st.get("zdbg"),
        ))
log("bake done. steps A=%d B=%d | min bob A %.3f B %.3f" % (
    WALKERS["A"]["gait"].n_steps, WALKERS["B"]["gait"].n_steps,
    min(x["bob"] for x in TELE["A"]), min(x["bob"] for x in TELE["B"])))

# save blend with baked animation
blend_out = os.path.join(OUT, ("rig_ab_blocking_%s.blend" % TAG))
bpy.ops.wm.save_as_mainfile(filepath=blend_out)
log("saved", blend_out)

# ============================================================ render
if sel == "none":
    frames = []
elif sel == "all":
    frames = list(range(1, NFRAMES + 1))
elif sel == "test":
    frames = [1, 42, 48, 96]
else:
    frames = [int(x) for x in sel.split(",")]

st_title.data.body = "P0 %s B+X%.0fmm SW%.0f · 双足骨架" % (TAG, DX_B*1000.0, SW_B)
scene.eevee.taa_render_samples = samples
scene.frame_start = 1
scene.frame_end = NFRAMES
t_all = time.time()
for f in frames:
    scene.frame_set(f)
    t = (f - 1) / FPS
    st_time.data.body = "t=%.2fs  f%03d    B 组骨架 · A 莺莺 / B 红娘" % (t, f)
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(FRAMES_DIR, "f_%04d.png" % f)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    log("RENDER f%03d %.2fs (%.2f s)" % (f, t, time.time() - t0))
if frames:
    log("RENDER_DONE %d frames in %.1f s" % (len(frames), time.time() - t_all))

# ============================================================ metrics (mesh vertices, evaluated)
def mesh_stats(rig):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = rig["mesh"].evaluated_get(dg)
    me = ev.to_mesh()
    M = ev.matrix_world
    us = []; vs = []; us_all = []; vs_all = []
    minz = 1e9; maxz = -1e9; wall = 1e9; wall_at = None
    for v in me.vertices:
        w = M @ v.co
        co = world_to_camera_view(scene, cam, w)
        us.append(co.x); vs.append(co.y)
        minz = min(minz, w.z); maxz = max(maxz, w.z)
        if w.z < 2.9:
            c = min(sd_rect(w.x, w.y, *s[1:]) for s in SOLIDS)
            if c < wall:
                wall = c; wall_at = (round(w.x, 3), round(w.y, 3), round(w.z, 3))
    ev.to_mesh_clear()
    arm_ev = rig["arm"].evaluated_get(dg)
    foot = {}
    for k in ("L", "R"):
        pb = arm_ev.pose.bones["foot." + k]
        hw = arm_ev.matrix_world @ pb.head
        tw = arm_ev.matrix_world @ pb.tail
        foot[k] = dict(head=[round(hw.x, 4), round(hw.y, 4), round(hw.z, 4)],
                       ball=[round(tw.x, 4), round(tw.y, 4), round(tw.z, 4)])
    return dict(umin=round(min(us), 4), umax=round(max(us), 4),
                vmin=round(min(vs), 4), vmax=round(max(vs), 4),
                minz=round(minz, 4), maxz=round(maxz, 4), wall_clear=round(wall, 4), wall_at=wall_at, foot=foot)


frames_data = []
for i in range(NFRAMES):
    f = i + 1
    scene.frame_set(f)
    bpy.context.view_layer.update()
    d = {"f": f, "t": round(i / FPS, 4)}
    for key in ("A", "B"):
        rig = WALKERS[key]["rig"]
        ms = mesh_stats(rig)
        root = TELE[key][i]["root"]; hdg = TELE[key][i]["hdg"]
        c3 = world_to_camera_view(scene, cam, Vector((root[0], root[1], 0.55 * rig["H"])))
        d[key] = dict(x=root[0], y=root[1], hdg=round(hdg, 2),
                      u=round(c3.x, 4), v=round(c3.y, 4), depth=round(c3.z, 3), **ms)
    A = d["A"]; B = d["B"]
    dx = B["x"] - A["x"]; dy = B["y"] - A["y"]
    d["dist"] = round(math.hypot(dx, dy), 4)
    ov_u = min(A["umax"], B["umax"]) - max(A["umin"], B["umin"])
    ov_v = min(A["vmax"], B["vmax"]) - max(A["vmin"], B["vmin"])
    d["ov_u_px"] = round(max(ov_u, 0.0) * RES_X, 1)
    d["ov_v_px"] = round(max(ov_v, 0.0) * RES_Y, 1)
    d["occl_bbox"] = bool(ov_u > 0 and ov_v > 0)
    if A["umax"] <= B["umin"]:
        gap = B["umin"] - A["umax"]
    elif B["umax"] <= A["umin"]:
        gap = A["umin"] - B["umax"]
    else:
        gap = 0.0
    d["gap_px"] = round(gap * RES_X, 1)
    d["A_left_of_B"] = A["u"] < B["u"]
    frames_data.append(d)

slip_ankle = {"A": 0.0, "B": 0.0}
for i in range(NFRAMES):
    d = frames_data[i]
    for key in ("A", "B"):
        for k in ("L", "R"):
            tgt = TELE[key][i]["footL" if k == "L" else "footR"]
            hx, hy, hz = d[key]["foot"][k]["head"]
            e = math.hypot(hx - tgt[0], hy - tgt[1])
            d[key]["foot"][k]["tgt_err_mm"] = round(e * 1000.0, 2)
            if e > slip_ankle[key]:
                slip_ankle[key] = e
log("foot-plant drift (ankle vs planted target): A %.3f mm  B %.3f mm" % (slip_ankle["A"] * 1000, slip_ankle["B"] * 1000))

meta = dict(
    fps=FPS, n_frames=NFRAMES, duration_s=NFRAMES / FPS, res=[RES_X, RES_Y],
    cam_loc=cap_metrics["meta"]["cam_loc"], cam_tgt=cap_metrics["meta"]["cam_tgt"],
    lens_mm=cap_metrics["meta"]["lens_mm"],
    note="P0 variant %s: B +X %.1f mm, swing %.1f deg, side %.3f m" % (TAG, DX_B*1000.0, SW_B, SIDE_B),
    rig=dict(bones=len(rigA["arm"].data.bones), bone_names=rigA["bones"] if "bones" in rigA else [],
             verts_A=len(rigA["mesh"].data.vertices), verts_B=len(rigB["mesh"].data.vertices),
             A=dict(H=1.64, Lt=round(rigA["Lt"], 4), Ls=round(rigA["Ls"], 4), Lu=round(rigA["Lu"], 4), Lf=round(rigA["Lf"], 4),
                    gait=dict(L=WALKERS["A"]["L"], side=WALKERS["A"]["side"], lift=WALKERS["A"]["lift"], steps=WALKERS["A"]["gait"].n_steps)),
             B=dict(H=1.56, Lt=round(rigB["Lt"], 4), Ls=round(rigB["Ls"], 4), Lu=round(rigB["Lu"], 4), Lf=round(rigB["Lf"], 4),
                    gait=dict(L=WALKERS["B"]["L"], side=WALKERS["B"]["side"], lift=WALKERS["B"]["lift"], steps=WALKERS["B"]["gait"].n_steps))),
    foot_plant_drift_mm=dict(A=round(slip_ankle["A"] * 1000, 2), B=round(slip_ankle["B"] * 1000, 2)),
    step_events=dict(A=WALKERS["A"]["gait"].events, B=WALKERS["B"]["gait"].events),
    frames=frames_data,
)
with open(os.path.join(OUT, "metrics_rig.json"), "w", encoding="utf-8") as fh:
    json.dump(meta, fh, ensure_ascii=False, indent=1)
with open(os.path.join(OUT, "telemetry.json"), "w", encoding="utf-8") as fh:
    json.dump(TELE, fh, ensure_ascii=False, indent=1)

occl = [d["f"] for d in frames_data if d["occl_bbox"]]
mg = min(frames_data, key=lambda d: d["gap_px"])
print("SUMMARY_RIG occl_frames", occl, "min_gap_px %.1f at f%d" % (mg["gap_px"], mg["f"]), flush=True)
for k in ("A", "B"):
    mw = min(frames_data, key=lambda d: d[k]["wall_clear"])
    mz = min(frames_data, key=lambda d: d[k]["minz"])
    print("SUMMARY_RIG %s min_wall %.3f at f%d | min_z %.4f at f%d | maxz %.3f at f%d" % (
        k, mw[k]["wall_clear"], mw["f"], mz[k]["minz"], mz["f"],
        max(d[k]["maxz"] for d in frames_data), max(frames_data, key=lambda d: d[k]["maxz"])["f"]), flush=True)
print("SUMMARY_RIG total_time %.1f s" % (time.time() - T0), flush=True)
