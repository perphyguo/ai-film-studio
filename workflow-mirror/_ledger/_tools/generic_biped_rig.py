# -*- coding: utf-8 -*-
"""Generic biped previz rig (zero-cost, local Blender).

19-bone armature: hips, spine, chest, neck, head, shoulder/upper_arm/forearm/hand .L/.R,
thigh/shin/foot .L/.R.  Character faces local -Y (same convention as the capsule test),
character's left = +X.  A rigid wooden-mannequin proxy mesh is bound to the bones with
single-bone vertex groups (no weight painting, no deformation blending) -> deterministic,
reusable, and good enough to read silhouette / occlusion / framing.

Usage (inside Blender):
    import generic_biped_rig as gb
    rig = gb.create_generic_biped(coll, "RIG_A", 1.64, body_mat, face_mat)
    # rig["arm"] is the armature object (key its location / rotation_euler for root motion)
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

# proportions as fraction of total height H
FR = dict(
    ankle=0.075, knee=0.285, hip=0.530, hips_top=0.615, spine_top=0.720,
    chest_top=0.835, neck_top=0.885, head_top=1.000,
    clav_x=0.028, clav_z=0.802, shoulder_x=0.105, shoulder_z=0.805,
    elbow_x=0.112, elbow_z=0.635, wrist_x=0.114, wrist_z=0.485, hand_tip_z=0.385,
    hip_x=0.052, ball_y=-0.085, ball_z=0.018,
)


def _rrect(sx, sy, sz, cx, cy, cz):
    M = Matrix.Identity(4)
    M[0][0] = sx; M[1][1] = sy; M[2][2] = sz
    M[0][3] = cx; M[1][3] = cy; M[2][3] = cz
    return M


class _Builder:
    """accumulates rigid proxy parts into one bmesh with per-part vertex-group + material."""

    def __init__(self, group_names, n_mats):
        self.bm = bmesh.new()
        self.dl = self.bm.verts.layers.deform.verify()
        self.group_names = group_names
        self.gmap = {n: i for i, n in enumerate(group_names)}
        self.n_mats = n_mats

    def _assign(self, verts, mat_idx, group, smooth=True):
        gi = self.gmap[group]
        faces = set()
        for v in verts:
            v[self.dl][gi] = 1.0
            for f in v.link_faces:
                faces.add(f)
        for f in faces:
            f.material_index = mat_idx
            f.smooth = smooth

    def ellipsoid(self, center, radii, group, mat_idx=0, u=18, v=12):
        r = 1.0
        try:
            res = bmesh.ops.create_uvsphere(self.bm, u_segments=u, v_segments=v, radius=r)
        except TypeError:
            res = bmesh.ops.create_uvsphere(self.bm, u_segments=u, v_segments=v, diameter=r)
        vs = res["verts"]
        for vt in vs:
            vt.co = Vector((vt.co.x * radii[0] + center[0],
                            vt.co.y * radii[1] + center[1],
                            vt.co.z * radii[2] + center[2]))
        self._assign(vs, mat_idx, group, True)

    def cone(self, p0, p1, r0, r1, group, mat_idx=0, segs=14):
        p0 = Vector(p0); p1 = Vector(p1)
        d = p1 - p0
        depth = d.length
        kw = dict(cap_ends=True, cap_tris=False, segments=segs, depth=depth)
        try:
            res = bmesh.ops.create_cone(self.bm, radius1=r0, radius2=r1, **kw)
        except TypeError:
            res = bmesh.ops.create_cone(self.bm, diameter1=r0, diameter2=r1, **kw)
        vs = res["verts"]
        q = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
        mid = (p0 + p1) * 0.5
        for vt in vs:
            vt.co = mid + (q @ vt.co)
        self._assign(vs, mat_idx, group, True)

    def box_verts(self, pts8, quads6, group, mat_idx=0, smooth=False):
        vs = [self.bm.verts.new(p) for p in pts8]
        faces = []
        for q in quads6:
            faces.append(self.bm.faces.new([vs[i] for i in q]))
        gi = self.gmap[group]
        for v in vs:
            v[self.dl][gi] = 1.0
        for f in faces:
            f.material_index = mat_idx
            f.smooth = smooth
        return vs, faces

    def to_object(self, name, coll, mats):
        me = bpy.data.meshes.new(name)
        self.bm.normal_update()
        # make normals consistent per connected island
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        self.bm.to_mesh(me)
        self.bm.free()
        for m in mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        for g in self.group_names:
            ob.vertex_groups.new(name=g)
        return ob


def _cube_quads():
    return [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def create_generic_biped(coll, name, H, body_mat, face_mat):
    """Build armature + mannequin mesh.  Returns dict with arm/mesh/rest/lengths."""
    k = H / 1.64
    h = lambda v: v * H

    # ------------------------------------------------ bones
    specs = [
        ("hips",  (0, 0, h(FR["hip"])),        (0, 0, h(FR["hips_top"])),   None,    False),
        ("spine", (0, 0, h(FR["hips_top"])),   (0, 0, h(FR["spine_top"])),  "hips",  True),
        ("chest", (0, 0, h(FR["spine_top"])),  (0, 0, h(FR["chest_top"])),  "spine", True),
        ("neck",  (0, 0, h(FR["chest_top"])),  (0, 0, h(FR["neck_top"])),   "chest", True),
        ("head",  (0, 0, h(FR["neck_top"])),   (0, 0, h(FR["head_top"])),   "neck",  True),
    ]
    for side, sx in (("L", 1.0), ("R", -1.0)):
        specs += [
            ("shoulder.%s" % side,  (sx * h(FR["clav_x"]), 0, h(FR["clav_z"])), (sx * h(FR["shoulder_x"]), 0, h(FR["shoulder_z"])), "chest", False),
            ("upper_arm.%s" % side, (sx * h(FR["shoulder_x"]), 0, h(FR["shoulder_z"])), (sx * h(FR["elbow_x"]), 0, h(FR["elbow_z"])), "shoulder.%s" % side, True),
            ("forearm.%s" % side,   (sx * h(FR["elbow_x"]), 0, h(FR["elbow_z"])), (sx * h(FR["wrist_x"]), 0, h(FR["wrist_z"])), "upper_arm.%s" % side, True),
            ("hand.%s" % side,      (sx * h(FR["wrist_x"]), 0, h(FR["wrist_z"])), (sx * h(FR["wrist_x"]), 0, h(FR["hand_tip_z"])), "forearm.%s" % side, True),
            ("thigh.%s" % side,     (sx * h(FR["hip_x"]), 0, h(FR["hip"])), (sx * h(FR["hip_x"]), 0, h(FR["knee"])), "hips", False),
            ("shin.%s" % side,      (sx * h(FR["hip_x"]), 0, h(FR["knee"])), (sx * h(FR["hip_x"]), 0, h(FR["ankle"])), "thigh.%s" % side, True),
            ("foot.%s" % side,      (sx * h(FR["hip_x"]), 0, h(FR["ankle"])), (sx * h(FR["hip_x"]), h(FR["ball_y"]), h(FR["ball_z"])), "shin.%s" % side, True),
        ]

    arm_data = bpy.data.armatures.new(name + "_armdata")
    arm = bpy.data.objects.new(name + "_armature", arm_data)
    coll.objects.link(arm)
    for o in list(bpy.context.selected_objects):
        o.select_set(False)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    for (bn, hd, tl, par, con) in specs:
        b = eb.new(bn)
        b.head = Vector(hd)
        b.tail = Vector(tl)
        b.roll = 0.0
        if par:
            b.parent = eb[par]
            b.use_connect = bool(con)
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.select_set(False)
    for pbone in arm.pose.bones:
        pbone.rotation_mode = "QUATERNION"

    rest = {b.name: b.matrix_local.copy() for b in arm_data.bones}
    rest_local_rot = {n: m.to_quaternion() for n, m in rest.items()}

    # ------------------------------------------------ materials (body / darker joints / face wedge)
    accent = body_mat.copy()
    accent.name = body_mat.name + "_joint"
    bs = accent.node_tree.nodes.get("Principled BSDF")
    if bs:
        c = bs.inputs["Base Color"].default_value
        bs.inputs["Base Color"].default_value = (c[0] * 0.66, c[1] * 0.66, c[2] * 0.66, 1.0)
        bs.inputs["Roughness"].default_value = 0.72
    mats = [body_mat, accent, face_mat]

    group_names = [s[0] for s in specs]
    B = _Builder(group_names, len(mats))

    # ------------------------------------------------ torso
    B.ellipsoid((0, 0, h(0.556)), (0.147 * k, 0.105 * k, 0.110 * k), "hips", 0, 20, 14)
    B.ellipsoid((0, 0.004, h(0.650)), (0.130 * k, 0.096 * k, 0.100 * k), "spine", 0, 20, 14)
    B.ellipsoid((0, 0.0, h(0.736)), (0.154 * k, 0.106 * k, 0.130 * k), "chest", 0, 20, 14)
    # neck
    B.cone((0, 0.005, h(0.828)), (0, 0.008, h(0.900)), 0.050 * k, 0.046 * k, "neck", 0)
    # head
    B.ellipsoid((0, 0.004, h(0.932)), (0.078 * k, 0.095 * k, 0.112 * k), "head", 0, 22, 14)
    # face wedge (points forward -Y) = facing indicator
    hw, hh = 0.030 * k, 0.028 * k
    yb, yt = -0.082 * k, -0.170 * k
    zc = h(0.928)
    face_pts = [(-hw, yb, zc - hh), (hw, yb, zc - hh), (hw, yb, zc + hh), (-hw, yb, zc + hh), (0.0, yt, zc - 0.006 * k)]
    fv = [B.bm.verts.new(p) for p in face_pts]
    for tri in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)):
        f = B.bm.faces.new([fv[i] for i in tri])
        f.material_index = 2
        f.smooth = False
    gi = B.gmap["head"]
    for v in fv:
        v[B.dl][gi] = 1.0

    # ------------------------------------------------ limbs
    for side, sx in (("L", 1.0), ("R", -1.0)):
        sh = Vector((sx * h(FR["shoulder_x"]), 0, h(FR["shoulder_z"])))
        el = Vector((sx * h(FR["elbow_x"]), 0, h(FR["elbow_z"])))
        wr = Vector((sx * h(FR["wrist_x"]), 0, h(FR["wrist_z"])))
        hp = Vector((sx * h(FR["hip_x"]), 0, h(FR["hip"])))
        kn = Vector((sx * h(FR["hip_x"]), 0, h(FR["knee"])))
        an = Vector((sx * h(FR["hip_x"]), 0, h(FR["ankle"])))
        # arm
        B.ellipsoid(sh, (0.056 * k,) * 3, "upper_arm." + side, 1, 14, 10)
        B.cone(sh, el, 0.051 * k, 0.042 * k, "upper_arm." + side, 0)
        B.ellipsoid(el, (0.043 * k,) * 3, "forearm." + side, 1, 14, 10)
        B.cone(el, wr, 0.041 * k, 0.031 * k, "forearm." + side, 0)
        B.ellipsoid(wr, (0.031 * k,) * 3, "hand." + side, 1, 12, 8)
        hc = Vector((sx * h(FR["wrist_x"]), 0.004, h(0.437)))
        B.ellipsoid(hc, (0.024 * k, 0.047 * k, 0.064 * k), "hand." + side, 0, 14, 10)
        # leg
        B.ellipsoid(hp, (0.084 * k,) * 3, "thigh." + side, 1, 16, 12)
        B.cone(hp, kn, 0.082 * k, 0.058 * k, "thigh." + side, 0, 16)
        B.ellipsoid(kn, (0.060 * k,) * 3, "shin." + side, 1, 16, 12)
        B.cone(kn, an, 0.056 * k, 0.040 * k, "shin." + side, 0, 16)
        B.ellipsoid(an, (0.046 * k,) * 3, "foot." + side, 1, 12, 8)
        # foot wedge (heel +Y -> toe -Y), toe slightly narrower / lower
        hx = 0.046 * k
        heel_y, toe_y = 0.046 * k, -0.132 * H
        top_h, top_t = 0.102 * k, 0.074 * k
        x0, x1 = sx * h(FR["hip_x"]) - hx, sx * h(FR["hip_x"]) + hx
        pts = [
            (x0, heel_y, 0.0), (x1, heel_y, 0.0), (x1, toe_y, 0.0), (x0, toe_y, 0.0),
            (x0, heel_y, top_h), (x1, heel_y, top_h), (x1 + (1 if sx < 0 else -1) * (-0.007 * k) * 0, toe_y, top_t), (x0, toe_y, top_t),
        ]
        B.box_verts(pts, _cube_quads(), "foot." + side, 0, smooth=False)

    mesh_ob = B.to_object(name + "_proxy", coll, mats)

    # bind: armature modifier + parent
    mesh_ob.parent = arm
    mesh_ob.matrix_parent_inverse = Matrix.Identity(4)
    mod = mesh_ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm

    Lt = h(FR["hip"]) - h(FR["knee"])
    Ls = h(FR["knee"]) - h(FR["ankle"])
    Lu = (Vector((h(FR["elbow_x"]), 0, h(FR["elbow_z"]))) - Vector((h(FR["shoulder_x"]), 0, h(FR["shoulder_z"])))).length
    Lf = (Vector((h(FR["wrist_x"]), 0, h(FR["wrist_z"]))) - Vector((h(FR["elbow_x"]), 0, h(FR["elbow_z"])))).length
    Lh = h(FR["wrist_z"]) - h(FR["hand_tip_z"])

    return dict(
        arm=arm, mesh=mesh_ob, H=H, k=k, rest=rest, rest_rot=rest_local_rot,
        Lt=Lt, Ls=Ls, Lu=Lu, Lf=Lf, Lh=Lh,
        z_ankle=h(FR["ankle"]), hip_x=h(FR["hip_x"]),
        bones=group_names,
    )
