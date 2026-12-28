# -*- coding: utf-8 -*-
"""P0 de-duplication pass on top of temple_clay_bases.py.

Same CLI as temple_clay_bases.py:
  blender -b temple_scene.blend -P temple_clay_dedup.py -- <MODE> <OUTDIR> [W H SAMPLES]

What is new vs temple_clay_bases.py (everything else is identical, so lighting / clay
materials / camera stay bit-for-bit the same recipe):
  1) repeated 3D assets (shared-mesh instances) get K geometry variants built by coherent
     perlin displacement along vertex normals (+ optional anisotropic squash) and are
     assigned at random; every instance also gets a small random rotation / scale / offset
     so the "array copy" rhythm disappears;
  2) merged meshes (roof, ridge, lattice door screen, frieze) get per-object coherent
     wear displacement; the lattice door screen is additionally warped bay by bay
     (5 bays: tiny yaw / tilt / width difference + hand-assembled offset);
  3) foliage clusters get per-instance rotation / scale / offset jitter.

All randomness is seeded (SEED=20261228).  A machine-readable report is written to
<OUTDIR>/dedup_report.json and the de-duplicated scene (original materials) is saved as
<OUTDIR>/temple_scene_dedup.blend for later re-renders.
"""
import bpy, math, sys, json, time, random
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils import noise as mnoise

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(argv) < 2:
    raise SystemExit('usage: -- MODE OUTDIR [W H SAMPLES]')
MODE = argv[0].upper()
OUTDIR = Path(argv[1]).resolve(); OUTDIR.mkdir(parents=True, exist_ok=True)
W = int(argv[2]) if len(argv) > 2 else 2304
H = int(argv[3]) if len(argv) > 3 else 1296
SAMPLES = int(argv[4]) if len(argv) > 4 else 40
SEED = 20261228
PREFIX = 'dedup_'

s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples = SAMPLES
s.cycles.adaptive_threshold = 0.02
s.cycles.adaptive_min_samples = 8
s.cycles.use_denoising = True
s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.cycles.max_bounces = 4
s.cycles.diffuse_bounces = 2
s.cycles.glossy_bounces = 2
s.cycles.transmission_bounces = 2
s.cycles.transparent_max_bounces = 8
s.cycles.use_light_tree = True
s.render.resolution_x, s.render.resolution_y = W, H
s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGB'
s.render.image_settings.color_depth = '8'
s.render.filepath = '//render_'
s.render.use_file_extension = True
s.render.use_overwrite = False
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'CUDA'
    prefs.refresh_devices()
    gpu = False
    for dev in prefs.devices:
        dev.use = dev.type == 'CUDA'
        if dev.use:
            gpu = True
    if gpu:
        s.cycles.device = 'GPU'
except Exception as e:
    print('GPU setup:', e)

# ---------------------------------------------------------------- 1. strip cartoon assets
def purge_collection(name):
    coll = bpy.data.collections.get(name)
    if not coll:
        print('no collection', name); return 0
    n = 0
    for o in list(coll.objects):
        bpy.data.objects.remove(o, do_unlink=True); n += 1
    bpy.data.collections.remove(coll)
    return n

removed = {}
removed['07'] = purge_collection('07 | 苔石 · 落叶')
removed['08'] = purge_collection('08 | 远岫')
for o in list(bpy.data.objects):
    if o.type != 'MESH':
        continue
    mats = [ms.material.name if ms.material else '' for ms in o.material_slots]
    if any(m in ('炉烟', '烟岚', '烟岚.001', '烟岚.002', '烟岚.003', '山岚') for m in mats):
        bpy.data.objects.remove(o, do_unlink=True); removed['fx'] = removed.get('fx', 0) + 1
print('REMOVED', removed, flush=True)

# ---------------------------------------------------------------- 1b. de-duplication / wear pass (P0)
REPORT = {'seed': SEED, 'asset_groups': [], 'merged_wear': [], 'foliage': [], 'removed': removed}

def _objs_of(me):
    return [o for o in bpy.data.objects if o.type == 'MESH' and o.data == me]

def _variants(me, k, amp, freq, seed, amp2=0.0, freq2=0.0, aniso=None, pivot='centroid'):
    """k variants including the original: coherent perlin displacement along vertex normals."""
    vs = [v.co.copy() for v in me.vertices]
    ns = [v.normal.copy() for v in me.vertices]
    ctr = Vector((0.0, 0.0, 0.0))
    for p in vs:
        ctr += p
    ctr /= max(1, len(vs))
    if pivot == 'base':
        ctr = Vector((ctr.x, ctr.y, 0.0))
    out = [me]
    for j in range(1, k):
        r = random.Random(seed * 131 + j * 7919)
        off = Vector((r.uniform(-60, 60), r.uniform(-60, 60), r.uniform(-60, 60)))
        sx = 1 + r.uniform(-aniso[0], aniso[0]) if aniso else 1.0
        sy = 1 + r.uniform(-aniso[1], aniso[1]) if aniso else 1.0
        sz = 1 + r.uniform(-aniso[2], aniso[2]) if aniso else 1.0
        m2 = me.copy()
        m2.name = '%s__v%d' % (me.name, j)
        for i, v in enumerate(m2.vertices):
            p = vs[i]
            d = amp * mnoise.noise(p * freq + off)
            if amp2:
                d += amp2 * mnoise.noise(p * freq2 + off * 1.7 + Vector((11.3, 5.1, 7.7)))
            q = p + ns[i] * d
            if aniso:
                q = Vector((ctr.x + (q.x - ctr.x) * sx,
                            ctr.y + (q.y - ctr.y) * sy,
                            ctr.z + (q.z - ctr.z) * sz))
            v.co = q
        m2.update()
        out.append(m2)
    return out

def _jitter(objs, seed, rot=0.0, yaw=0.0, sc=0.0, pos=0.0, posz=None, spin=0.0, spin_axis='Y'):
    r = random.Random(seed)
    pz = pos if posz is None else posz
    for o in objs:
        o.rotation_euler.x += math.radians(r.uniform(-rot, rot))
        o.rotation_euler.y += math.radians(r.uniform(-rot, rot))
        o.rotation_euler.z += math.radians(r.uniform(-yaw, yaw))
        if spin:
            # spin about the asset's own lathe axis: each stamped flower / rib seam sits
            # at its own angle instead of lining up with its neighbours
            ang = math.radians(r.uniform(-spin, spin))
            o.rotation_euler = (o.rotation_euler.to_matrix() @ Matrix.Rotation(ang, 3, spin_axis)).to_euler()
        f = 1 + r.uniform(-sc, sc)
        o.scale = (o.scale[0] * f, o.scale[1] * f, o.scale[2] * f)
        o.location.x += r.uniform(-pos, pos)
        o.location.y += r.uniform(-pos, pos)
        o.location.z += r.uniform(-pz, pz)

def dedup_asset(name, k, amp, freq, seed, jit, aniso=None, pivot='centroid', amp2=0.0, freq2=0.0):
    me = bpy.data.meshes.get(name)
    assert me is not None, name
    objs = _objs_of(me)
    vs = _variants(me, k, amp, freq, seed, amp2, freq2, aniso, pivot)
    r = random.Random(seed * 7 + 1)
    assign = {}
    for o in objs:
        idx = r.randrange(len(vs))
        o.data = vs[idx]
        assign[idx] = assign.get(idx, 0) + 1
    _jitter(objs, seed * 13 + 2, **jit)
    REPORT['asset_groups'].append(dict(mesh=name, objects=len(objs), variants=len(vs),
                                       variant_use=assign, noise_amp_m=amp, noise_freq=freq,
                                       aniso=list(aniso) if aniso else None, jitter=jit))
    print('DEDUP asset', name, len(objs), 'objs x', len(vs), 'variants', dict(sorted(assign.items())), flush=True)

def wear_merge(name, amp, freq, seed, amp2=0.0, freq2=0.0):
    """Per-object coherent wear displacement on a merged mesh (no topology change)."""
    me = bpy.data.meshes.get(name)
    assert me is not None, name
    objs = _objs_of(me)
    bv = [v.co.copy() for v in me.vertices]
    bn = [v.normal.copy() for v in me.vertices]
    for oi, o in enumerate(objs):
        if oi == 0:
            m2 = me
        else:
            m2 = me.copy()
            m2.name = '%s__o%d' % (me.name, oi)
            o.data = m2
        r = random.Random(seed * 97 + oi * 31 + 7)
        off = Vector((r.uniform(-60, 60), r.uniform(-60, 60), r.uniform(-60, 60)))
        for i, v in enumerate(m2.vertices):
            p = bv[i]
            d = amp * mnoise.noise(p * freq + off)
            if amp2:
                d += amp2 * mnoise.noise(p * freq2 + off * 1.7 + Vector((11.3, 5.1, 7.7)))
            v.co = p + bn[i] * d
        m2.update()
    REPORT['merged_wear'].append(dict(mesh=name, objects=len(objs), amp_m=amp, freq=freq,
                                      amp2=amp2, freq2=freq2))
    print('DEDUP wear', name, len(objs), 'objs', flush=True)

def dedup_geshan(name, seed):
    """Five bays of the lattice door screen: per-bay hand-assembled warp + fine wear."""
    me = bpy.data.meshes.get(name)
    assert me is not None, name
    cols = [-8.0, -4.8, -1.65, 1.65, 4.8, 8.0]
    nb = len(cols) - 1
    r = random.Random(seed)
    bp = []
    for _ in range(nb):
        bp.append(dict(thz=math.radians(r.uniform(-0.45, 0.45)),
                       thx=math.radians(r.uniform(-0.10, 0.10)),
                       sx=1 + r.uniform(-0.005, 0.005),
                       dy=r.uniform(-0.003, 0.003),
                       dz=r.uniform(-0.002, 0.002),
                       off=Vector((r.uniform(-40, 40), r.uniform(-40, 40), r.uniform(-40, 40)))))
    cxs = [(cols[i] + cols[i + 1]) / 2.0 for i in range(nb)]
    vs = [v.co.copy() for v in me.vertices]
    ns = [v.normal.copy() for v in me.vertices]

    def bay_of(x):
        for b in range(nb):
            if x < cols[b + 1]:
                return b
        return nb - 1

    for i, v in enumerate(me.vertices):
        p = vs[i]
        b = bay_of(p.x)
        q = bp[b]
        cx = cxs[b]; cy = 1.40; cz = 3.20
        qx, qy, qz = p.x - cx, p.y - cy, p.z - cz
        c, sn = math.cos(q['thx']), math.sin(q['thx'])
        qy, qz = qy * c - qz * sn, qy * sn + qz * c
        c, sn = math.cos(q['thz']), math.sin(q['thz'])
        qx, qy = qx * c - qy * sn, qx * sn + qy * c
        qx *= q['sx']
        loc = Vector((cx + qx, cy + qy + q['dy'], cz + qz + q['dz']))
        d = 0.0012 * mnoise.noise(p * 14.0 + q['off'])
        v.co = loc + ns[i] * d
    me.update()
    REPORT['merged_wear'].append(dict(mesh=name, objects=1, bays=nb, bays_params=str(bp),
                                      amp_m=0.0012, freq=14.0))
    print('DEDUP geshan', name, nb, 'bays', flush=True)

# --- A. repeated assets (shared mesh instances) -------------------------------------
dedup_asset('莲花纹瓦当', k=6, amp=0.0022, freq=9.0, seed=SEED + 1,
            aniso=(0.030, 0.070, 0.030), pivot='centroid',
            amp2=0.0007, freq2=26.0,
            jit=dict(rot=3.2, yaw=3.0, sc=0.050, pos=0.006, posz=0.004, spin=20.0, spin_axis='Y'))
dedup_asset('三跳斗栱 · 昂嘴', k=5, amp=0.0035, freq=4.0, seed=SEED + 2,
            aniso=(0.008, 0.012, 0.015), pivot='base',
            amp2=0.0010, freq2=14.0,
            jit=dict(rot=0.7, yaw=0.8, sc=0.018, pos=0.005, posz=0.003))
dedup_asset('莲苞望柱', k=5, amp=0.0022, freq=6.0, seed=SEED + 3,
            aniso=(0.015, 0.015, 0.020), pivot='base',
            amp2=0.0008, freq2=18.0,
            jit=dict(rot=0.9, yaw=3.0, sc=0.025, pos=0.004, posz=0.002, spin=10.0, spin_axis='Z'))
dedup_asset('绛纱灯', k=4, amp=0.0035, freq=5.0, seed=SEED + 4,
            aniso=(0.020, 0.020, 0.020), pivot='centroid',
            amp2=0.0010, freq2=20.0,
            jit=dict(rot=1.2, yaw=6.0, sc=0.022, pos=0.005, posz=0.010, spin=12.0, spin_axis='Z'))
dedup_asset('八角石灯', k=4, amp=0.0030, freq=5.0, seed=SEED + 5,
            aniso=(0.012, 0.012, 0.015), pivot='base',
            amp2=0.0010, freq2=18.0,
            jit=dict(rot=0.8, yaw=4.0, sc=0.025, pos=0.004, posz=0.002, spin=8.0, spin_axis='Z'))

# --- B. merged meshes: coherent wear --------------------------------------------------
wear_merge('合瓦 · 飞椽', amp=0.0060, freq=0.85, seed=SEED + 11, amp2=0.0020, freq2=3.6)
wear_merge('合瓦 · 飞椽.001', amp=0.0060, freq=0.85, seed=SEED + 12, amp2=0.0020, freq2=3.6)
wear_merge('回廊筒瓦', amp=0.0050, freq=0.90, seed=SEED + 13, amp2=0.0018, freq2=3.6)
wear_merge('墙瓦', amp=0.0045, freq=0.90, seed=SEED + 14, amp2=0.0015, freq2=3.6)
wear_merge('正脊 · 鸱吻 · 蹲兽及檐铃', amp=0.0045, freq=1.10, seed=SEED + 15, amp2=0.0015, freq2=4.0)
wear_merge('青绿旋花额枋', amp=0.0025, freq=2.20, seed=SEED + 16, amp2=0.0008, freq2=16.0)
wear_merge('青绿旋花额枋.001', amp=0.0025, freq=2.20, seed=SEED + 17, amp2=0.0008, freq2=16.0)
wear_merge('廊檩与金线', amp=0.0020, freq=2.50, seed=SEED + 18, amp2=0.0006, freq2=16.0)
wear_merge('雀替 · 如意云头', amp=0.0022, freq=2.20, seed=SEED + 19, amp2=0.0007, freq2=14.0)
dedup_geshan('五间 · 菱花槅扇', seed=SEED + 20)

# --- C. foliage clusters: per-instance rotation / scale / offset jitter ----------------
def jitter_foliage(prefix, seed, **kw):
    tot = 0
    for me in list(bpy.data.meshes):
        if me.name.startswith(prefix):
            objs = _objs_of(me)
            if len(objs) < 10:
                continue
            _jitter(objs, seed + len(me.name) * 7 + sum(ord(c) for c in me.name), **kw)
            REPORT['foliage'].append(dict(mesh=me.name, objects=len(objs), jitter=kw))
            tot += len(objs)
    print('DEDUP foliage', prefix, tot, 'objs', flush=True)

jitter_foliage('松簇', SEED + 31, rot=9.0, yaw=30.0, sc=0.12, pos=0.012)
jitter_foliage('杏叶簇', SEED + 32, rot=10.0, yaw=35.0, sc=0.14, pos=0.012)

(OUTDIR / 'dedup_report.json').write_text(json.dumps(REPORT, ensure_ascii=False, indent=2), encoding='utf-8')
try:
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTDIR / 'temple_scene_dedup.blend'), copy=True)
    print('SAVED dedup blend', flush=True)
except Exception as e:
    print('save blend failed', e, flush=True)

# ---------------------------------------------------------------- 2. colours / clay materials
def srgb(hexstr):
    hexstr = hexstr.lstrip('#')
    c = [int(hexstr[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)

CATS = {
    'tile': ('CLAY_tile', '#777976'),
    'wall': ('CLAY_wall', '#CBC6B8'),
    'wood': ('CLAY_wood', '#6E5F52'),
    'paint_green': ('CLAY_paint_green', '#68746B'),
    'paint_blue': ('CLAY_paint_blue', '#657078'),
    'red': ('CLAY_lacquer', '#6E5B52'),
    'gold': ('CLAY_gold', '#93886B'),
    'bronze': ('CLAY_bronze', '#6C6A5E'),
    'stone': ('CLAY_stone', '#9C988E'),
    'soil': ('CLAY_soil', '#8A8374'),
    'foliage': ('CLAY_foliage', '#7B7C6A'),
    'paper': ('CLAY_paper', '#B4AA9B'),
    'silk': ('CLAY_silk', '#7A665C'),
}

def make_clay(name, hexcol, rough=0.86):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = srgb(hexcol)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = 0.0
    for key in ('Specular IOR Level', 'Specular'):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = 0.25
            break
    return m

def category(mat_name):
    n = mat_name
    if '瓦' in n or '筒瓦' in n or '合瓦' in n:
        return 'tile'
    if '粉墙' in n or '夯土' in n:
        return 'wall'
    if '石绿' in n:
        return 'paint_green'
    if '花青' in n:
        return 'paint_blue'
    if '金' in n:
        return 'gold'
    if '朱' in n:
        return 'red'
    if '铜' in n or '铁' in n:
        return 'bronze'
    if any(k in n for k in ('石', '岩')) and '苔' not in n:
        return 'stone'
    if any(k in n for k in ('木', '槅扇', '椽', '丝绦')):
        return 'wood'
    if any(k in n for k in ('苔', '土')):
        return 'soil'
    if any(k in n for k in ('银杏', '松', '树皮', '草', '叶')):
        return 'foliage'
    if '窗纱' in n or '纸' in n:
        return 'paper'
    if '绢' in n or '灯笼' in n:
        return 'silk'
    if '香火' in n:
        return 'gold'
    if '火' in n or '灯' in n:
        return 'silk'
    return 'wall'

if MODE == 'PARTITION':
    mats = {k: make_clay(v[0], v[1]) for k, v in CATS.items()}
else:
    gray = make_clay('CLAY_gray', '#B8B8B8', 0.88)
    mats = {k: gray for k in CATS}

# NOTE: swap per MESH slot (not per object slot).  The old object-slot loop read back an
# already-swapped name ('CLAY_tile') whose Chinese category keywords no longer match, so
# every second user of a shared mesh silently fell back to 'wall' (2,752 / 2,787 objects
# affected in PARTITION mode).  DAYLIGHT was immune because all categories share one gray.
swapped = 0
for me in bpy.data.meshes:
    for i, mat in enumerate(me.materials):
        if mat is None:
            continue
        me.materials[i] = mats[category(mat.name)]
        swapped += 1
print('SWAPPED slots', swapped, flush=True)

# ---------------------------------------------------------------- 3. lighting: single sun + sky
for o in list(bpy.data.objects):
    if o.type == 'LIGHT':
        keep = (o.name == '斜阳' and MODE in ('DAYLIGHT', 'PARTITION'))
        if MODE == 'OVERCAST':
            keep = (o.name == '斜阳')
        if not keep:
            bpy.data.objects.remove(o, do_unlink=True)
sun = bpy.data.objects.get('斜阳')
if sun:
    sun.data.color = (1.0, 0.955, 0.90)
    if MODE == 'OVERCAST':
        sun.data.energy = 2.2
        sun.data.angle = math.radians(40)
    else:
        sun.data.energy = 9.0
        sun.data.angle = math.radians(1.2)

old_world = s.world
world = bpy.data.worlds.new('CLAY_SKY_' + MODE)
world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld')
bg = nt.nodes.new('ShaderNodeBackground')
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
mr = nt.nodes.new('ShaderNodeMapRange')
ramp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
mr.inputs['From Min'].default_value = -0.15
mr.inputs['From Max'].default_value = 0.75
if MODE == 'OVERCAST':
    stops = [(0.0, (0.80, 0.82, 0.85, 1)), (1.0, (0.58, 0.62, 0.68, 1))]
    bg.inputs['Strength'].default_value = 0.95
else:
    stops = [(0.0, (0.80, 0.82, 0.85, 1)), (1.0, (0.55, 0.63, 0.76, 1))]
    bg.inputs['Strength'].default_value = 0.75
ramp.color_ramp.elements[0].position = 0.0
ramp.color_ramp.elements[1].position = 1.0
ramp.color_ramp.elements[0].color = stops[0][1]
ramp.color_ramp.elements[1].color = stops[1][1]
nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
s.world = world

s.view_settings.view_transform = 'AgX'
for look in ('AgX - Medium High Contrast', 'AgX - Base Contrast', 'None'):
    try:
        s.view_settings.look = look
        print('LOOK', look, flush=True)
        break
    except Exception as e:
        print('look fail', look, e)
s.view_settings.exposure = 0.0

cam = bpy.data.objects.get('middle')
s.camera = cam

name = {'DAYLIGHT': PREFIX + 'daylight_middle', 'OVERCAST': PREFIX + 'overcast_middle',
        'PARTITION': PREFIX + 'partition_middle'}[MODE]
s.render.filepath = str(OUTDIR / (name + '.png'))
t0 = time.perf_counter()
bpy.ops.render.render(write_still=True)
dt = round(time.perf_counter() - t0, 2)
print('RENDERED', name, W, H, SAMPLES, dt, 's', flush=True)

im = bpy.data.images.load(s.render.filepath, check_existing=False)
import numpy as np
px = np.empty(W * H * 4, dtype=np.float32)
im.pixels.foreach_get(px)
px = px.reshape(H, W, 4)[:, :, :3]
lum = 0.2126 * px[:, :, 0] + 0.7152 * px[:, :, 1] + 0.0722 * px[:, :, 2]
mx = px.max(2); mn = px.min(2)
sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
stats = dict(mode=MODE, size=[W, H], samples=SAMPLES, render_seconds=dt,
             lum_mean=round(float(lum.mean()), 4),
             lum_p1=round(float(np.percentile(lum, 1)), 4), lum_p5=round(float(np.percentile(lum, 5)), 4),
             lum_p50=round(float(np.percentile(lum, 50)), 4), lum_p95=round(float(np.percentile(lum, 95)), 4),
             lum_p99=round(float(np.percentile(lum, 99)), 4),
             shadow_frac=round(float((lum < 0.08).mean()), 4), hi_clip_frac=round(float((lum > 0.95).mean()), 4),
             sat_mean=round(float(sat.mean()), 4),
             world_strength=float(bg.inputs['Strength'].default_value),
             sun_energy=float(sun.data.energy) if sun else 0.0)
(OUTDIR / (name + '.json')).write_text(json.dumps(stats, indent=2), encoding='utf-8')
print('STATS', json.dumps(stats), flush=True)
