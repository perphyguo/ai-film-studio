# -*- coding: utf-8 -*-
"""本机 MPFB 2 自带 CC0 人体基础网格（base.obj）白模代理 · 零下载零额度

base.obj 为 MakeHuman/MPFB 基础人体：Y-up、分米单位、T-pose，19,158 顶点 / 18,486 面。
本模块转成 Blender Z-up 米制、脚底 z=0、面向局部 +Y（与 wm_lib.make_doll 一致），
按 A2 身高缩放、按 D3 色码上纯色，并用顶点加权刚体旋转做轻量摆姿（垂臂/牵缰/骑坐/回头）。
仅结构层示意，不带身份、五官、服装；不修改 MPFB 原始文件。
"""
import bpy, math, gzip, os
from mathutils import Vector, Matrix

MPFB_BASE = (r"C:/Users/acer/AppData/Roaming/Blender Foundation/Blender/5.2/"
             "extensions/blender_org/mpfb/data/3dobjs/base.obj")
COLORS = {
    '张生': (0.30, 0.58, 0.85, 1),
    '崔莺莺': (0.93, 0.89, 0.74, 1),
    '红娘': (0.88, 0.30, 0.24, 1),
    '老夫人': (0.42, 0.20, 0.52, 1),
    '法聪': (0.62, 0.62, 0.60, 1),
    '琴童': (0.36, 0.42, 0.55, 1),
    '店小二': (0.72, 0.52, 0.28, 1),
}
HEIGHTS = {'张生': 1.78, '崔莺莺': 1.64, '红娘': 1.56, '老夫人': 1.62,
           '法聪': 1.70, '琴童': 1.60, '店小二': 1.68}

MACRO_DIR = os.path.join(os.path.dirname(MPFB_BASE), "..", "targets", "macrodetails")
MALE_CHARS = {'张生', '琴童', '法聪', '店小二'}
_BASE_CACHE = {}

def _macro_for(char):
    return 'asian-male-young' if char in MALE_CHARS else 'asian-female-young'

def _clamp01(x):
    return max(0.0, min(1.0, x))

def _smooth(edge0, edge1, x):
    t = _clamp01((x - edge0) / (edge1 - edge0))
    return t * t * (3 - 2 * t)

def _load_base(macro=None):
    """只读解析 base.obj，仅取 `g body` 组（剔除 helper-tights 2,650 面与 750 面关节辅助体），
    可选叠加 MPFB 自带 CC0 macro target（asian-male-young / asian-female-young），
    返回归一化到身高 1.0 m（脚底 z=0、面向 +Y）的 Mesh 副本。"""
    if macro in _BASE_CACHE:
        return _BASE_CACHE[macro].copy()
    verts, faces = [], []
    group = None
    with open(MPFB_BASE, encoding='utf-8', errors='ignore') as fp:
        for line in fp:
            if line.startswith('v '):
                verts.append([float(x) for x in line.split()[1:4]])
            elif line.startswith('g '):
                group = line[2:].strip()
            elif line.startswith('f ') and group == 'body':
                faces.append(tuple(int(tok.split('/')[0]) - 1 for tok in line.split()[1:]))
    if macro:
        tp = os.path.join(MACRO_DIR, macro + '.target.gz')
        if os.path.exists(tp):
            with gzip.open(tp, 'rt', encoding='utf-8') as fp:
                for line in fp:
                    tok = line.split()
                    if len(tok) >= 4:
                        i = int(tok[0])
                        if 0 <= i < len(verts):
                            verts[i][0] += float(tok[1])
                            verts[i][1] += float(tok[2])
                            verts[i][2] += float(tok[3])
    # 分米 Y-up → 米 Z-up、面向 +Y
    M = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Scale(0.1, 4)
    pts = [M @ Vector(p) for p in verts]
    zs = [p.z for p in pts]
    z0, h = min(zs), max(zs) - min(zs)
    used = sorted({i for f in faces for i in f})
    remap = {old: new for new, old in enumerate(used)}
    pts = [Vector((pts[i].x / h, pts[i].y / h, (pts[i].z - z0) / h)) for i in used]
    faces = [tuple(remap[i] for i in f) for f in faces]
    mesh = bpy.data.meshes.new("MPFB_BASE_BODY_" + str(macro))
    mesh.from_pydata(pts, [], faces)
    mesh.update()
    _BASE_CACHE[macro] = mesh
    return mesh.copy()

def _rot_verts(mesh, orig_z, pivot, axis, angle, weights):
    """按 orig_z 预存的原始高度做顶点加权绕轴旋转。"""
    for v, z0 in zip(mesh.vertices, orig_z):
        w = weights(z0, v.co)
        if w <= 1e-5:
            continue
        R = Matrix.Rotation(angle * w, 4, axis)
        v.co = pivot + (R @ (v.co - pivot))

def _mat(char):
    name = 'PV_MPFB_' + char
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            n.inputs['Base Color'].default_value = COLORS[char]
            n.inputs['Roughness'].default_value = 0.85
            break
    m.diffuse_color = COLORS[char]
    return m

def make_proxy(char, name, x, y, world_z, yaw_deg=0.0, pose='stand',
               arms='down', head_turn_deg=0.0, collection=None):
    """返回一个按 A2 身高、D3 色码、指定姿态的 MPFB 真人轮廓白模对象。
    pose: 'stand' / 'sit'（骑坐）；arms: 'down' / 'fwd_one'（单手牵缰）。"""
    H = HEIGHTS[char]
    mesh = _load_base(_macro_for(char))  # 归一化身高 1.0，脚底 z=0，面向 +Y；下方关节坐标均为归一化单位
    orig_z = [v.co.z for v in mesh.vertices]
    sh_p = 0.84  # 肩高 ≈ 1.42/1.695
    hip_p = 0.53  # 髋高 ≈ 0.90/1.695

    # 1) base.obj 本身为 A-pose（双臂已自然垂于体侧），只需轻微内收 10°
    ang_arm = math.radians(10)
    for sign in (1, -1):
        pivot = Vector((sign * 0.12, 0.0, sh_p))
        def w_arm(z0, co, sign=sign):
            return _smooth(0.09, 0.16, abs(co.x)) * _smooth(0.60, 0.72, z0)
        _rot_verts(mesh, orig_z, pivot, Vector((0, 1, 0)), sign * ang_arm, w_arm)
    # 单手牵缰：右臂（+X）向前抬 25°
    if arms == 'fwd_one':
        pivot = Vector((0.12, 0.0, sh_p))
        def w_r(z0, co):
            return _smooth(0.09, 0.16, co.x) * _smooth(0.60, 0.72, z0)
        _rot_verts(mesh, orig_z, pivot, Vector((1, 0, 0)), math.radians(25), w_r)

    # 2) 骑坐：大腿前伸 + 小腿下垂
    if pose == 'sit':
        for sign in (1, -1):
            hip_piv = Vector((sign * 0.055, 0.0, hip_p))
            def w_thigh(z0, co):
                return _smooth(0.54, 0.50, z0)
            _rot_verts(mesh, orig_z, hip_piv, Vector((1, 0, 0)), math.radians(42), w_thigh)
            # 膝枢轴 = 原膝 (x,0,0.28) 绕髋转 42° 后的位置
            knee_piv = Vector((sign * 0.055, 0.167, 0.344))
            def w_shin(z0, co):
                return _smooth(0.30, 0.26, z0)
            _rot_verts(mesh, orig_z, knee_piv, Vector((1, 0, 0)), math.radians(-50), w_shin)

    # 3) 回头（颈枢轴）
    if abs(head_turn_deg) > 1e-3:
        neck_piv = Vector((0.0, 0.0, 0.88))
        def w_head(z0, co):
            return _smooth(0.86, 0.92, z0)
        _rot_verts(mesh, orig_z, neck_piv, Vector((0, 0, 1)), math.radians(head_turn_deg), w_head)

    for v in mesh.vertices:
        v.co *= H

    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(_mat(char))
    obj.location = (x, y, world_z)
    obj.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    if collection is not None:
        collection.objects.link(obj)
    else:
        bpy.context.scene.collection.objects.link(obj)
    return obj
