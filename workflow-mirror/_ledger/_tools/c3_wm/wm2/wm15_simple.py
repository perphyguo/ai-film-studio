"""Blender 5.2 -b --factory-startup --disable-autoexec --python-exit-code 1 -P wm15_simple.py
Options follow -- . Rebuilds only the WM1.5 derivative. No plate, external imports or temp passes.
"""
import argparse
import ast
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import bpy
import bmesh
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

here = Path(__file__).resolve().parent
root = here.parents[3]
out = root / '00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1'
src = out / 'WM2_C03b_P1_matchanchor.blend'
stem = 'WM1_5_C03b_P1_simple_bg_matchanchor'
png, blend = (out / (stem + ext) for ext in ('.png', '.blend'))
report = root / '_ledger/reviews/raw_research_20261228_e1e2_pilot/WM15_codex_report.md'
W, H = 1344, 756
Z = V((0, 0, 1))
LIGHT = V((math.sin(math.radians(285))*math.cos(math.radians(35)),
           math.cos(math.radians(285))*math.cos(math.radians(35)), math.sin(math.radians(35))))
parser = argparse.ArgumentParser()
parser.add_argument('--rgb', type=float, nargs=3, default=(.73, .715, .69))
parser.add_argument('--roughness', type=float, default=.96)
parser.add_argument('--samples', type=int, default=128)
parser.add_argument('--verify', action='store_true', help='Read-only verification against source')
parser.add_argument('--replace', action='store_true', help='Rebuild only the three WM1.5 outputs')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
assert .75 >= args.rgb[0] >= args.rgb[1] >= args.rgb[2] >= .68
assert .85 <= args.roughness <= 1 and args.samples > 0
for path in (blend, png, report):
    assert not path.is_symlink() and path.resolve() != src.resolve()
    if not args.verify and not args.replace and path.exists():
        raise FileExistsError(str(path))
    if path.exists():
        assert path.stat().st_nlink == 1

# Reuse only pure definitions. The legacy entry points create files on import.
def reuse(module, name):
    path = here / (module+'.py')
    tree = ast.parse(path.read_text(encoding='utf-8-sig'))
    tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == name]
    assert len(tree.body) == 1
    exec(compile(tree, str(path), 'exec'), globals())

reuse('cast', 'bvh')
reuse('check_contact', 'checks')
reuse('matchanchor', 'project_px')

def load(path):
    global S, R, cam, sun, hall, props, p1, poses, contacts, O
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    S = bpy.context.scene
    O = S.objects
    R, cam = S.render, S.camera
    sun, = [o for o in O if o.type == 'LIGHT']
    groups = {c.name[:2]: c for c in S.collection.children}
    hall, props, p1 = (groups[k] for k in ('01', '02', '11'))
    poses = {1: p1}
    contacts = json.loads(S['contacts'])
    bpy.context.view_layer.update()
    assert (R.resolution_x, R.resolution_y, R.resolution_percentage) == (W, H, 100)
    assert R.engine == 'BLENDER_EEVEE' and not R.film_transparent
    assert S.eevee.use_raytracing and S.eevee.use_fast_gi and S.eevee.use_shadows
    assert S.eevee.fast_gi_method == 'AMBIENT_OCCLUSION_ONLY'
    assert sun.data.type == 'SUN' and sun.data.use_shadow
    assert (sun.matrix_world.to_3x3() @ Z - LIGHT).length < 1e-5
    assert (cam.location - V((-.912, -3.03, 1.16))).length < 1e-5 and cam.data.lens == 28
    assert all(not c.hide_render for c in (hall, props, p1))
    assert all(o.matrix_world.is_identity for c in (p1, props, hall) for o in c.objects)

def meshes():
    return [o for o in O if o.type == 'MESH']

def stats():
    fg = list(p1.objects) + list(props.objects)
    return (len(meshes()), len(hall.objects), len(p1.objects), len(props.objects),
            sum(len(o.data.polygons) for o in fg))

def proxy_labels():
    """Cast pixel-centre rays against evaluated foreground. Compare first hits, including occlusions."""
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    vertices, faces, labels = [], [], []
    for c in (p1, props):
        for ob in c.objects:
            label = (1 if ob.name.startswith('红娘') else 2) if c == p1 else (
                3 if ob.name in bench_names else 4)
            me = ob.evaluated_get(deps).data
            start = len(vertices)
            vertices.extend(v.co[:] for v in me.vertices)
            faces.extend(tuple(i+start for i in f.vertices) for f in me.polygons)
            labels.extend([label]*len(me.polygons))
    tree = BVHTree.FromPolygons(vertices, faces)
    origin = cam.matrix_world.translation
    right_top, right_bottom, left_bottom, left_top = cam.data.view_frame(scene=S)
    rotation = cam.matrix_world.to_3x3()
    dx, dy = rotation @ (right_top-left_top) / W, rotation @ (left_bottom-left_top) / H
    start = rotation @ left_top + .5*(dx+dy)
    frame = np.zeros((H, W), np.uint8)
    for row in range(H):
        d = start + row*dy
        for col in range(660, W):
            i = tree.ray_cast(origin, d + col*dx)[2]
            if i is not None:
                frame[row, col] = labels[i]
    assert all(np.any(frame == i) for i in range(1, 5)) and not frame[:, 660].any()
    return frame

def contact_tests():
    data = checks()[1]
    assert set(data) == {'理襟', '扶肩'}
    for k, values in data.items():
        assert values[:2] == prior[k][:2]
    return data

def ground():
    seat = bvh([O[n] for n in ('凳面拼板', '攒边', '抹头')])
    legs = O['欢郎 · 袍前幅']
    indices = {j for i, j in seat.overlap(bvh([legs]))}
    sides = [sum((legs.data.polygons[j].center.x-.206)*s > 0 for j in indices) for s in (-1, 1)]
    bottom = lambda name: min(v.co.z for v in O[name].data.vertices)
    height = max(v.co.z for v in O['凳面拼板'].data.vertices)
    hip = bottom('欢郎 · 下摆') - height
    bag = len(seat.overlap(bvh([O['麻布包袱']])))
    twig = len(bvh([O['袱结']]).overlap(bvh([O['梨枝']])))
    assert min(*sides, bag, twig) > 0
    for name in ('红娘 · 鞋底', '欢郎 · 鞋底', '四足', '足端', '大方石'):
        if name == '大方石':
            assert max(v.co.z for v in O[name].data.vertices) == 0
        else:
            assert bottom(name) == 0
    return sides, hip*1000, bag, twig

def fk():
    bodies = sorted((o for o in p1.objects if 'FK_m' in o), key=lambda o: o.name)
    assert len(bodies) == 2
    woman = next(o for o in bodies if o.name.startswith('红娘'))
    assert abs(woman['height_m']-1.56) < 1e-5 and abs(sum(o['height_m'] for o in bodies)-3.06)<1e-5
    return [o['FK_m'] for o in bodies], json.loads(woman['FK_m'])

def remove(ob):
    bpy.data.objects.remove(ob, do_unlink=True)

def edit_mesh(ob, predicate):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    victims = [v for v in bm.verts if predicate(v.co)]
    assert victims and len(victims) < len(bm.verts)
    bmesh.ops.delete(bm, geom=victims, context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()

windows = '格窗立框 格窗横框 窗棂纵 窗棂横 回纹短棂'.split()
trim = '梁下线脚 撑拱 枋下缘 抱框线 门梃 门带 门边线 门铰 门轴 篾骨'.split()
east = '东墙base 东墙sand 东墙wood 东墙wall'.split()
bench_names = set('凳面拼板 攒边 抹头 束腰 牙板 长枨 短枨 短牙板 四足 足端 牙头'.split())

def simplify_hall():
    for name in windows + trim + east:
        remove(hall.objects[name])
    # The anchor has one open leaf on screen right and three columns before the end wall.
    edit_mesh(O['门芯'], lambda p: p.x < 0)
    for name in ['覆盆柱础', '收分朱柱', '柱头承托', '横梁']:
        edit_mesh(O[name], lambda p: p.y > 6)
    # Continuous east plaster, matching the original inner plane. No window recesses.
    me = bpy.data.meshes.new('东墙素面')
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        x, y, z = v.co
        v.co = (1.63+.224*x, .895+8.8*y, 1.721+3.442*z)
    bm.to_mesh(me)
    bm.free()
    hall.objects.link(bpy.data.objects.new(me.name, me))

def bake(ob, ratio):
    # Bake the source head/neck mask before reducing. No hidden full-body proxies remain.
    if ob.modifiers:
        bpy.context.view_layer.update()
        ob.data = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ob.modifiers.clear()
        ob.vertex_groups.clear()
    dec = ob.modifiers.new('块面简化', 'DECIMATE')
    dec.ratio = ratio
    bpy.context.view_layer.update()
    ob.data = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    ob.modifiers.clear()
    assert len(ob.data.polygons)

def simplify_cast():
    for c in list(S.collection.children):
        if c.name[:2] in ('12','13','14'):
            for ob in list(c.objects):
                remove(ob)
            bpy.data.collections.remove(c)
    S['contacts'] = json.dumps({'1': contacts['1']}, ensure_ascii=False)
    if 'approved_by' in S:
        del S['approved_by']
    S['shot'] = 'S01-C03b-P1 / WM1.5 / E2'
    for text in list(bpy.data.texts):
        bpy.data.texts.remove(text)
    # Drop internal details. Keep hand pads, receiving cloth, foot soles and prop interfaces exact.
    drop = set('瞳 襟扣 带扣 束带 绑带 束发纹 发绳 缠绢 髻花 花心 耳坠 坠珠 绦环 结子'.split())
    ratios = dict(束发=.085, 鬓角=.15, 双丫=.12, 垂鬟=.16, 扁髻=.15, 短襦=.16, 襦袖=.21,
                  腰封=.24, 膝下=.30, 眼球=.17, 垂绦=.19, 发带=.28, 包布系带=.28,
                  白梨瓣=.32, 蕊心=.17, 花苞=.33, 嫩叶=.25)
    for ob in list(p1.objects)+list(props.objects):
        part = ob.name.split(' · ')[-1]
        if part in drop:
            remove(ob)
        elif 'MPFB' in part:
            bake(ob, .075)
            ob.name = ob.name.split(' · ')[0]+' · 头颈体块'
            ob.data.name = ob.name
        elif part in ratios:
            bake(ob, ratios[part])
        elif part in ('象牙褶裙', '裙襕'):
            # Suppress internal fluting while leaving apparent contour and hem height intact.
            vs = ob.data.vertices
            p = np.array([v.co[:] for v in vs]).reshape(-1,132,3)
            avg = sum(np.roll(p, i, axis=1) for i in range(-2,4))/6
            x = (p[:,:,0]+.912)/(p[:,:,1]+3.03)
            edge = np.minimum(x-x.min(1,keepdims=True), x.max(1,keepdims=True)-x)
            w = np.clip(edge/.019, 0, 1)
            w[:1] *= .28
            p[:,:,:2] += (avg-p)[:,:,:2]*w[:,:,None]
            for v, co in zip(vs, p.reshape(-1,3)):
                v.co = co
            ob.data.update()
        elif part == '下摆':
            seat_z = max(v.co.z for v in O['凳面拼板'].data.vertices)
            for v in ob.data.vertices:
                if v.co.z < seat_z+.006:
                    v.co.z = seat_z
            ob.data.update()
    bpy.context.view_layer.update()

def clay():
    m = bpy.data.materials.new('WM1.5 暖灰')
    assert m.node_tree is not None
    m.diffuse_color = (*args.rgb, 1)
    m.roughness, m.specular_intensity = args.roughness, 0
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = m.diffuse_color
    bs.inputs['Roughness'].default_value = args.roughness
    bs.inputs['Specular IOR Level'].default_value = 0
    for ob in meshes():
        ob.data.materials.clear()
        ob.data.materials.append(m)
        if 'palette' in ob:
            del ob['palette']
    for old in list(bpy.data.materials):
        if old != m:
            bpy.data.materials.remove(old, do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)
    S.eevee.taa_render_samples = args.samples
    R.use_compositing = R.use_sequencer = R.use_border = False
    R.image_settings.file_format = 'PNG'
    R.image_settings.color_mode = 'RGB'
    R.filepath = '//'+png.name
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.view_layer.update()

def bake_room():
    # The unoccluded World alone makes the back wall look flush with the jamb.
    # Store irradiance inside the project, with no additional light or shader.
    probe = bpy.data.lightprobes.new('厅内漫射', 'VOLUME')
    probe.resolution_x, probe.resolution_y, probe.resolution_z = 12, 11, 9
    probe.bake_samples = 1024
    probe.surfel_density = 12
    probe.capture_world = True
    probe.normal_bias = .48
    probe.surface_bias = .14
    ob = bpy.data.objects.new(probe.name, probe)
    S.collection.children[0].objects.link(ob)
    ob.location = (0, 7.56, 1.74)
    ob.scale = (2.43, 1.92, 1.87)
    bpy.context.view_layer.update()
    assert 'FINISHED' in bpy.ops.object.lightprobe_cache_bake(subset='ALL')

def projections():
    near = project_px((-1.156,-1.04,1.16))
    door = project_px((0,5.345,1.31))
    tl = project_px((-.7925,5.345,2.456))
    br = project_px((.7925,5.345,.144))
    assert .40*W <= near[0] <= .48*W and door[0] > W/2 and tl[0] < br[0]
    results = []
    light = sun.matrix_world.to_3x3() @ Z
    for name,x,y in [('近柱',-1.156,-1.04),('次柱',-1.156,1.51),('三柱',-1.156,4.06),
                     ('裙摆',-.48,0),('鞋',.13,-.51),('凳左前足',-.019,-.071),('凳右前足',.849,-.071)]:
        p = V((x,y,0))
        q = p+V((-light.x,-light.y,0))*(.15/light.z)
        dx,dy = project_px(q)-project_px(p)
        assert dx>0 and dy>0
        results.append(f'{name} {math.degrees(math.atan2(dy,dx)):.2f}°')
    return near, door, tl, br, results

def audit():
    assert fk()[0] == initial_fk and json.loads(S['contacts']) == {'1': original_contacts}
    assert contact_tests() == hands and projections()[4] == shadows
    g = ground()
    assert abs(g[1]) < .001 and g[0] == supports[0] and g[2:] == supports[2:]
    assert all(n not in bpy.data.objects and n not in bpy.data.meshes for n in windows+trim+east)
    assert not any(any(k in ob.name for k in ('窗','棂','栏杆','匾额','挂落')) for ob in O)
    assert '东墙素面' in O and len(O['门芯'].data.vertices)==8
    hit = S.ray_cast(bpy.context.evaluated_depsgraph_get(), V((0, 4.9, 1.31)), V((0, 1, 0)))
    assert hit[0] and hit[4].name == '厅空墙' and hit[1].y > 9
    assert not R.use_compositing and not R.use_sequencer and R.filepath == '//'+png.name
    assert len(bpy.data.materials) == 1 and not any(im.source=='FILE' for im in bpy.data.images)
    m, = bpy.data.materials
    assert all(len(o.data.materials)==1 and o.data.materials[0]==m for o in meshes())
    bs = m.node_tree.nodes['Principled BSDF'].inputs
    assert np.allclose(bs['Base Color'].default_value[:3], args.rgb)
    assert bs['Specular IOR Level'].default_value == bs['Metallic'].default_value == 0
    assert abs(bs['Roughness'].default_value-args.roughness)<1.e-5
    assert S.eevee.taa_render_samples == args.samples
    print('AUDIT',stats(),g,near,door,shadows,flush=True)
    return g

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def validate_png():
    im = bpy.data.images.load(str(png),check_existing=False)
    assert tuple(im.size) == (W,H)
    a = np.empty(W*H*4, dtype=np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(-1,4)
    assert np.isfinite(a).all() and a[:,3].min()>.999 and a[:,:3].std()>.04
    bpy.data.images.remove(im)

def xy(p):
    return f'({p[0]:.2f}, {p[1]:.2f})'

def make_report():
    total, h, people, props_n, faces = stats()
    return f"""# WM1.5 · S01-C03b-P1 · E2

从 `{src.name}` 派生，Blender {bpy.app.version_string} 后台 EEVEE，1344×756 RGB。单帧渲染含写盘 **{seconds:.2f} 秒**。已重开工程复验并解码 PNG。无贴图、合成、翻转或外部服务调用。

- 网格对象共 **{total}** 个，外廊 {h}、人物 {people}、道具 {props_n}。源工程含四姿势共 {before[0]} 个，仅保留 P1。P1 人物和道具的原始多边形数由 {before[4]} 降至 {faces}。
- 删除三组格窗（{'、'.join(windows)}）及{'、'.join(trim)}。{'、'.join(east)} 合为东墙素面。移除左门扇、后墙外第四组柱梁，保留右扇、门洞、方砖、三柱和素灯。源工程无独立栏杆、匾额、挂落。
- 统一线性 RGB {tuple(args.rgb)}，粗糙度 {args.roughness:g}，金属与镜面权重均为 0。太阳 285°/35°，{args.samples} 采样，开启阴影与 AO。相机 28 mm，X = −0.912 m。厅内漫射探针烘焙另耗 {bake_seconds:.2f} 秒，数据内嵌，门洞中轴射线直达厅后墙。
- 像素原点在左上。近柱轴 {xy(near)}（横向 **{near[0]/W:.2%}**），门洞轴 {xy(door)}（横向 {door[0]/W:.2%}）。门洞内缘左上 {xy(tl)}、右下 {xy(br)}，按原验收平面 Y = 5.345 m 计算，未扣前景遮挡。
- 地面投影均向右下。沿用 matchanchor 的 15 cm 高度投影法，屏幕向右为 0°，顺时针为正。{'、'.join(shadows)}。近柱脚在画幅下方，数值为几何推算。

## 姿态与接触

红娘 1.56 m，双踝中点地面投影至双眼中心相对垂直线前倾 {lean:.2f}°。源 P1 骨盆至颈部为 {torso:.2f}°，保留原 FK。欢郎 1.50 m，保持原少年头部比例和坐姿。面部、发髻及衣饰简化，手与肩领接触网格保留。

| 原 checks() | 最近距离 mm | BVH 相交面配对数 | 屏幕像素 |
|---|---:|---:|---|
""" + ''.join(f'| {k} | {v[0]:.3f} | {v[1]} | {tuple(v[2])} |\n' for k,v in hands.items()) + f"""
两项与源 P1 一致。凳高 370 mm，臀部下摆最低间隙从 {supports[1]:.2f} mm 收至 {final_g[1]:.2f} mm。左右腿袍前幅各有 {final_g[0][0]}、{final_g[0][1]} 个面与凳面相交。包袱与凳面、梨枝与袱结分别有 {final_g[2]}、{final_g[3]} 对相交面。上述相交含原有嵌入。双方鞋底及四足最低 Z 均为 0，与砖面齐平。

同机位逐像素对比前景首个可见物体，剪影交并比 **{iou:.3%}**。分组交并比为{'、'.join(visible)}。此项只比较几何，不含光影及抗锯齿。

## 复现

在工作目录执行。去掉 `--replace` 可防止重写 WM1.5，换成 `--verify` 可只读复核。

```powershell
& 'D:/Blender Foundation/Blender 5.2/blender.exe' -b --factory-startup --disable-autoexec --python-exit-code 1 -P _ledger/_tools/c3_wm/wm2/wm15_simple.py -- --replace --rgb {' '.join(map(str,args.rgb))} --roughness {args.roughness} --samples {args.samples}
```

PNG SHA-256 `{sha(png)}`  
BLEND SHA-256 `{sha(blend)}`
"""

initial_sha = sha(src)
load(src)
prior = json.loads((here/'measured.json').read_text(encoding='utf8'))['metrics']['1']
before = stats()
hands, supports = contact_tests(), ground()
original_contacts = contacts['1']
initial_fk, woman = fk()
eyes = O['红娘 · 眼球'].data.vertices
eye = sum((v.co for v in eyes), V())/len(eyes)
ankle = sum((V(leg[2]) for leg in woman['legs']), V())*.5
ankle.z = 0
lean = math.degrees((eye-ankle).angle(Z))
torso = math.degrees((V(woman['neck'])-V(woman['pelvis'])).angle(Z))
near, door, tl, br, shadows = projections()
ref = proxy_labels()
print('SOURCE',before,hands,supports,lean,torso,flush=True)
if not args.verify:
    simplify_cast()
    simplify_hall()
    clay()
    t = time.perf_counter()
    bake_room()
    bake_seconds = time.perf_counter() - t
    print('BAKE',bake_seconds,flush=True)
    audit()
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True, relative_remap=False)
load(blend)
final_g = audit()
cur = proxy_labels()
def overlap(a,b):
    return np.count_nonzero(a & b)/np.count_nonzero(a | b)
iou = overlap(ref>0,cur>0)
scores = [overlap(ref==i, cur==i) for i in range(1,5)]
visible = [f'{n} {v:.3%}' for n,v in zip(('红娘','欢郎','凳','行装'),scores)]
print('SILHOUETTE',iou,visible,flush=True)
assert iou>.99 and min(scores)>.97
if not args.verify:
    t = time.perf_counter()
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    seconds = time.perf_counter() - t
    print('RENDER',seconds,flush=True)
validate_png()
assert sha(src) == initial_sha
if not args.verify:
    report.write_text(make_report(),encoding='utf-8')
assert all(sha(f) in report.read_text(encoding='utf-8') for f in (blend,png))
print('VERIFIED',png,blend,report,flush=True)
