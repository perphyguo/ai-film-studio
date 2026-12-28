# -*- coding: utf-8 -*-
"""Temple scene -> neutral CLAY bases for image-model i2i exploration.

Run inside Blender (not standalone):
  blender -b temple_scene.blend -P temple_clay_bases.py -- <MODE> <OUTDIR> [W H SAMPLES]

MODE:
  DAYLIGHT  single sun (keeps original 斜阳 direction) + physical sky, all other lights deleted
  OVERCAST  very soft sun + bright hazy sky, no hard shadows
  PARTITION same light as DAYLIGHT, low-saturation material-partition colours instead of one gray
"""
import bpy, math, sys, json, time
from pathlib import Path

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(argv) < 2:
    raise SystemExit('usage: -- MODE OUTDIR [W H SAMPLES]')
MODE = argv[0].upper()
OUTDIR = Path(argv[1]); OUTDIR.mkdir(parents=True, exist_ok=True)
W = int(argv[2]) if len(argv) > 2 else 2304
H = int(argv[3]) if len(argv) > 3 else 1296
SAMPLES = int(argv[4]) if len(argv) > 4 else 40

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
# GPU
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
# 风中散叶 / smoke may live elsewhere
for o in list(bpy.data.objects):
    if o.type != 'MESH':
        continue
    mats = [ms.material.name if ms.material else '' for ms in o.material_slots]
    if any(m in ('炉烟', '烟岚', '烟岚.001', '烟岚.002', '烟岚.003', '山岚') for m in mats):
        bpy.data.objects.remove(o, do_unlink=True); removed['fx'] = removed.get('fx', 0) + 1
print('REMOVED', removed, flush=True)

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

swapped = 0
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    for slot in o.material_slots:
        if slot.material is None:
            continue
        cat = category(slot.material.name)
        slot.material = mats[cat]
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

# film / colour management
s.view_settings.view_transform = 'AgX'
for look in ('AgX - Medium High Contrast', 'AgX - Base Contrast', 'None'):
    try:
        s.view_settings.look = look
        print('LOOK', look, flush=True)
        break
    except Exception as e:
        print('look fail', look, e)
s.view_settings.exposure = 0.0

# camera
cam = bpy.data.objects.get('middle')
s.camera = cam

name = {'DAYLIGHT': 'clay_daylight_middle', 'OVERCAST': 'clay_overcast_middle', 'PARTITION': 'clay_partition_middle'}[MODE]
s.render.filepath = str(OUTDIR / (name + '.png'))
t0 = time.perf_counter()
bpy.ops.render.render(write_still=True)
dt = round(time.perf_counter() - t0, 2)
print('RENDERED', name, W, H, SAMPLES, dt, 's', flush=True)

# quick stats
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
