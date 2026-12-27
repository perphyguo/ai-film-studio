# -*- coding: utf-8 -*-
"""Quaternius Universal Animation Library 1/2 (CC0) 白模人物代理 · 零额度本地预演

资产（均随包 License.txt: CC0 1.0 Universal，个人/教育/商业可用、免署名）:
  _ledger/_assets/Quaternius_UAL1_Standard/.../UAL1_Standard.glb（43 段，男假人，1.829 m）
  _ledger/_assets/Quaternius_UAL2_Standard/.../UAL2_Standard.glb（43 段，男假人）
  _ledger/_assets/Quaternius_UAL2_Standard/.../Female Mannequin/.../Mannequin_F.glb（女假人，1.806 m）
三套骨架 65 骨骨骼名完全一致，可交叉套用 UAL1/UAL2 全部动作；
按 A2 身高缩放、按 wm_lib.COLORS / D3 七色上纯色，供 S02/S04 动态白模预演复用。
"""
import bpy, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = r"D:/漫剧/03_西厢记/21集_工作流"
_UAL1 = os.path.join(ROOT, "_ledger/_assets/Quaternius_UAL1_Standard",
                     "Universal Animation Library[Standard]", "Unreal-Godot", "UAL1_Standard.glb")
_UAL2 = os.path.join(ROOT, "_ledger/_assets/Quaternius_UAL2_Standard",
                     "Universal Animation Library 2[Standard]")
UAL2_GLB = os.path.join(_UAL2, "Unreal-Godot", "UAL2_Standard.glb")
FEMALE_GLB = os.path.join(_UAL2, "Female Mannequin", "Unreal-Godot", "Mannequin_F.glb")

HEIGHTS = {'张生': 1.78, '崔莺莺': 1.64, '红娘': 1.56, '琴童': 1.60,
           '法聪': 1.70, '店小二': 1.68, '杜将军': 1.82, '老夫人': 1.62}
# 与 wm_lib.COLORS / D3 §3.2 七色完全一致
COLORS = {
    '张生': (0.30, 0.58, 0.85, 1.0),
    '崔莺莺': (0.93, 0.89, 0.74, 1.0),
    '红娘': (0.88, 0.30, 0.24, 1.0),
    '老夫人': (0.42, 0.20, 0.52, 1.0),
    '法聪': (0.62, 0.62, 0.60, 1.0),
    '琴童': (0.36, 0.42, 0.55, 1.0),
    '店小二': (0.72, 0.52, 0.28, 1.0),
    '杜将军': (0.82, 0.82, 0.86, 1.0),
}
FEMALE_CHARS = {'崔莺莺', '红娘', '老夫人'}
BASE_H = 1.829  # 男假人 T-pose 实测高度（兼容旧脚本）
_TEMPLATES = {}
_ACTIONS = None


def _mat(name, rgba):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.diffuse_color = rgba
    return m


def _import_and_cache(path, want_mesh=True, want_arm=True):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next((o for o in new if o.type == 'ARMATURE'), None)
    mesh = next((o for o in new if o.type == 'MESH' and o.name != 'Icosphere'), None)
    arm_data = arm.data if arm else None
    mesh_data = mesh.data if mesh else None
    actions = {a.name: a for a in bpy.data.actions if a.name not in _ACTIONS}
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    return arm_data, mesh_data, actions


def load_template(library='UAL1', gender='M'):
    """按 (库, 性别) 缓存骨架/网格数据；动作库合并 UAL1+UAL2。"""
    global _ACTIONS
    if _ACTIONS is None:
        _ACTIONS = {}
        _, _, a1 = _import_and_cache(_UAL1)
        _ACTIONS.update(a1)
        _, _, a2 = _import_and_cache(UAL2_GLB)
        _ACTIONS.update(a2)
    key = (library, gender)
    if key in _TEMPLATES:
        return _TEMPLATES[key]
    if gender == 'F':
        ad, md, _ = _import_and_cache(FEMALE_GLB)
        base_h = 1.806
    else:
        path = _UAL1 if library == 'UAL1' else UAL2_GLB
        ad, md, _ = _import_and_cache(path)
        base_h = 1.829
    _TEMPLATES[key] = dict(arm_data=ad, mesh_data=md, actions=_ACTIONS, base_h=base_h)
    return _TEMPLATES[key]


def action_names():
    load_template()
    return sorted(_ACTIONS.keys())


class QuatActor:
    """单个带动作的 Quaternius 假人实例。"""

    def __init__(self, char, name, loc=(0, 0, 0), yaw_deg=-90.0, action='Idle_Loop',
                 collection=None, color=None, height=None, library='UAL1', gender=None):
        t = load_template(library, gender or ('F' if char in FEMALE_CHARS else 'M'))
        col = collection or bpy.context.scene.collection
        self.char = char
        self.action = None
        self.arm = bpy.data.objects.new(name + "_Rig", t['arm_data'])
        self.arm.location = loc
        self.arm.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
        h = height or HEIGHTS.get(char, 1.70)
        s = h / t['base_h']
        self.arm.scale = (s, s, s)
        col.objects.link(self.arm)
        self.arm.animation_data_create()

        me = t['mesh_data'].copy()
        rgba = color or COLORS.get(char, (0.55, 0.58, 0.62, 1.0))
        joint = (rgba[0] * 0.45, rgba[1] * 0.45, rgba[2] * 0.45, 1.0)
        me.materials.clear()
        me.materials.append(_mat("QAL_%s_Main" % char, rgba))
        me.materials.append(_mat("QAL_%s_Joints" % char, joint))
        self.mesh = bpy.data.objects.new(name + "_Mesh", me)
        self.mesh.parent = self.arm
        col.objects.link(self.mesh)
        # Blender 5 glTF 导入只保留顶点组，不自动生成 Armature 修改器；必须显式绑定本实例骨架
        mods = [m for m in self.mesh.modifiers if m.type == 'ARMATURE']
        if mods:
            for mod in mods:
                mod.object = self.arm
        else:
            mod = self.mesh.modifiers.new("Skin", 'ARMATURE')
            mod.object = self.arm
        self.set_action(action)

    def set_action(self, name):
        act = load_template()['actions'][name]
        self.arm.animation_data.action = act
        try:
            self.arm.animation_data.action_slot = act.slots[0]
        except Exception:
            pass
        self.action = act
        self.frame_range = (float(act.frame_range[0]), float(act.frame_range[1]))

    def set_time(self, time_s, fps=8.0, speed=1.0, offset=0.0):
        """按真实时间循环播放当前动作（动作源为 30fps，按秒映射）。"""
        a, b = self.frame_range
        span = max(b - a, 1.0)
        f = a + ((time_s * 30.0 * speed + offset) % span)
        bpy.context.scene.frame_set(int(round(f)) + 1)

    def set_pose_delta(self, bone, axis, deg):
        """在当前帧动画姿态上叠加一个固定骨骼偏角（例如夹缰、分腿）。"""
        pb = self.arm.pose.bones.get(bone)
        if pb is None:
            return
        pb.rotation_mode = 'XYZ'
        idx = 'XYZ'.index(axis)
        pb.rotation_euler[idx] += math.radians(deg)
