# -*- coding: utf-8 -*-
"""EP01 逐镜白模：色码人偶 + 材质小库（C3 补渲用）
色码（D3 §0 / 本库实现值，sRGB 线性近似）：
  张生 sky-blue (0.30,0.58,0.85) | 崔莺莺 ivory (0.93,0.89,0.74) | 红娘 coral (0.88,0.30,0.24)
  老夫人 deep-purple (0.42,0.20,0.52) | 法聪 ash-grey (0.62,0.62,0.60)
  琴童 slate-blue (0.36,0.42,0.55) | 店小二 ochre-brown (0.72,0.52,0.28)
身高中轴（与 A2 一致）：张生 1.78 / 莺莺 1.64 / 红娘 1.56 / 老夫人 1.62 / 法聪 1.70 / 琴童 1.60 / 店小二 1.68
"""
import bpy, bmesh, math
from mathutils import Matrix, Vector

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


def get_mat(char):
    name = 'WM_人偶_' + char
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = None
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            bsdf = n
            break
    c = COLORS[char]
    bsdf.inputs['Base Color'].default_value = c
    bsdf.inputs['Roughness'].default_value = 0.85
    try:
        bsdf.inputs['Specular IOR Level'].default_value = 0.15
    except Exception:
        pass
    m.diffuse_color = c
    return m


def _cone(bm, r1, r2, depth, center, segs=18):
    M = Matrix.Translation(Vector(center))
    try:
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                              radius1=r1, radius2=r2, depth=depth, matrix=M)
    except TypeError:
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                              diameter1=r1 * 2, diameter2=r2 * 2, depth=depth, matrix=M)


def _ell(bm, radii, center):
    M = Matrix.Translation(Vector(center)) @ Matrix.Diagonal((radii[0], radii[1], radii[2], 1))
    bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=10, radius=1.0, matrix=M)


def make_doll(char, name, x, y, world_z, yaw_deg=0.0, pose='stand', seat_z=0.45,
              arms='down', head_fwd=0.0, collection=None, tilt_deg=0.0):
    """建一个色码人偶并返回对象。局部 +Y = 面向；yaw=0 面向 +Y（北），yaw=180 面向 -Y（南）。
    网格建在本地坐标（脚底 z=0，身高 H），对象放在 (x, y, world_z)。seat_z 为世界高度（坐姿座面顶）。"""
    H = HEIGHTS[char]
    z0 = 0.0
    bm = bmesh.new()
    if pose == 'sit':
        seat_local = seat_z - world_z
        hip = seat_local + 0.04
        _cone(bm, 0.27, 0.23, max(0.05, hip - z0), (0, 0, z0 + (hip - z0) / 2))
        t0, t1 = hip, hip + 0.30 * H
        _cone(bm, 0.23, 0.20, t1 - t0, (0, 0, (t0 + t1) / 2))
        _ell(bm, (0.245 * H / 1.6, 0.14 * H / 1.6, 0.075), (0, 0, t1 - 0.02))
        _cone(bm, 0.048, 0.045, 0.05 * H, (0, 0, t1 + 0.025 * H))
        hz = t1 + 0.10 * H
        _ell(bm, (0.078 * H, 0.085 * H, 0.092 * H), (0, head_fwd, hz))
        _ell(bm, (0.022 * H, 0.035 * H, 0.022 * H), (0, head_fwd + 0.075 * H, hz - 0.005 * H))
        if arms == 'fwd':
            for sx in (-1, 1):
                _cone(bm, 0.045, 0.04, 0.30, (sx * 0.16, 0.12, hip + 0.12 * H))
        elif arms == 'down':
            for sx in (-1, 1):
                _cone(bm, 0.045, 0.038, 0.30 * H, (sx * 0.24, 0.02, hip + 0.14 * H))
    else:
        _cone(bm, 0.235, 0.19, 0.50 * H, (0, 0, z0 + 0.25 * H))
        _cone(bm, 0.19, 0.215, 0.34 * H, (0, 0, z0 + 0.67 * H))
        _ell(bm, (0.245 * H / 1.6, 0.135 * H / 1.6, 0.07), (0, 0, z0 + 0.83 * H))
        _cone(bm, 0.05, 0.047, 0.055 * H, (0, 0, z0 + 0.855 * H))
        hz = z0 + 0.93 * H
        _ell(bm, (0.078 * H, 0.085 * H, 0.092 * H), (0, head_fwd, hz))
        _ell(bm, (0.022 * H, 0.035 * H, 0.022 * H), (0, head_fwd + 0.075 * H, hz - 0.005 * H))
        if arms == 'fwd':
            for sx in (-1, 1):
                _cone(bm, 0.048, 0.04, 0.30 * H, (sx * 0.20, 0.13, z0 + 0.66 * H))
        elif arms == 'fwd_one':
            _cone(bm, 0.048, 0.038, 0.34 * H, (0.20, 0.16, z0 + 0.64 * H))
            _cone(bm, 0.045, 0.038, 0.30 * H, (-0.24, 0.02, z0 + 0.50 * H))
        elif arms == 'back':
            for sx in (-1, 1):
                _cone(bm, 0.045, 0.038, 0.26 * H, (sx * 0.20, -0.14, z0 + 0.62 * H))
        else:
            for sx in (-1, 1):
                _cone(bm, 0.048, 0.04, 0.34 * H, (sx * 0.235, 0.02, z0 + 0.50 * H))

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(get_mat(char))
    obj.location = (x, y, world_z)
    obj.rotation_euler = (math.radians(-tilt_deg), 0, math.radians(yaw_deg))
    if collection is not None:
        collection.objects.link(obj)
    else:
        bpy.context.scene.collection.objects.link(obj)
    return obj


def ensure_collection(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def clear_collection(c):
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
