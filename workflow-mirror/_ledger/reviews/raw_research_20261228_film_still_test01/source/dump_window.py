import bpy, sys
from pathlib import Path
out = Path(sys.argv[sys.argv.index('--') + 1])
s = bpy.context.scene
L = []
L.append(f"FILE {bpy.data.filepath}")
L.append(f"SCENE {s.name} engine={s.render.engine} res={s.render.resolution_x}x{s.render.resolution_y}@{s.render.resolution_percentage}%")
L.append(f"cycles samples={s.cycles.samples} adaptive={getattr(s.cycles,'use_adaptive_sampling',None)} threshold={getattr(s.cycles,'adaptive_threshold',None)} device={s.cycles.device} denoise={getattr(s.cycles,'use_denoising',None)}")
L.append(f"camera={s.camera.name if s.camera else None} lens={s.camera.data.lens if s.camera else None} sensor={s.camera.data.sensor_width if s.camera else None}")
L.append(f"view_transform={s.view_settings.view_transform} look={s.view_settings.look} exposure={s.view_settings.exposure} gamma={s.view_settings.gamma}")
L.append(f"world={s.world.name if s.world else None} use_nodes={s.world.use_nodes if s.world else None}")
if s.world and s.world.use_nodes:
    for n in s.world.node_tree.nodes:
        L.append(f"  world.node {n.bl_idname} '{n.name}' " + ("|".join(f"{i.name}={getattr(i,'default_value',None)}" for i in n.inputs if i.type in ('VALUE','RGBA','VECTOR') and i.name in ('Color','Strength','Background','Color1','Color2','Rotation','Scale','Density'))[:200]))
cg = getattr(s, "compositing_node_group", None)
L.append(f"compositor: use_nodes={getattr(s,'use_nodes',None)} group={getattr(cg,'name',None)} nodes={'none' if not cg else len(cg.nodes)}")
if cg:
    for n in cg.nodes:
        L.append(f"  comp.node {n.bl_idname} '{n.name}'")
L.append(f"compositing dir: {s.render.use_compositing} sequencer={s.render.use_sequencer} filter_size={s.render.filter_size}")
L.append("")
L.append("== CAMERAS ==")
for o in bpy.data.objects:
    if o.type == 'CAMERA':
        L.append(f"  {o.name} loc={tuple(round(v,3) for v in o.matrix_world.translation)} rot={tuple(round(v,3) for v in o.matrix_world.to_euler())} lens={o.data.lens} sensor={o.data.sensor_width} dof={o.data.dof.use_dof} fstop={o.data.dof.aperture_fstop} focus={o.data.dof.focus_distance}")
L.append("== LIGHTS ==")
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        d = o.data
        extra = ''
        if d.type == 'AREA': extra = f"size={d.size}"
        if d.type == 'SPOT': extra = f"spot={d.spot_size}"
        L.append(f"  {o.name} type={d.type} energy={round(d.energy,3)} color={tuple(round(c,3) for c in d.color)} loc={tuple(round(v,3) for v in o.matrix_world.translation)} {extra} hide_render={o.hide_render}")
L.append("== OBJECTS (name | type | verts | mats | hide_render) ==")
for o in s.objects:
    if o.type == 'MESH':
        mats = ",".join(sl.material.name if sl.material else "-" for sl in o.material_slots)
        L.append(f"  {o.name} | mesh | v={len(o.data.vertices)} | {mats} | hide={o.hide_render}")
    elif o.type in ('EMPTY','CURVE','LIGHT_PROBE','FONT'):
        L.append(f"  {o.name} | {o.type} | hide={o.hide_render}")
L.append("== MATERIALS ==")
for m in bpy.data.materials:
    if not m.use_nodes: 
        L.append(f"  {m.name} (no nodes)"); continue
    bs = next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    info = ''
    if bs:
        def g(nm):
            i = bs.inputs.get(nm)
            if not i: return None
            v = i.default_value
            try: return tuple(round(x,3) for x in v)
            except TypeError: return round(v,3)
        info = f"base={g('Base Color')} rough={g('Roughness')} metal={g('Metallic')} emit={g('Emission Strength')} emcol={g('Emission Color')}"
    L.append(f"  {m.name} | nodes={len(m.node_tree.nodes)} | {info}")
L.append("== COLLECTIONS ==")
for c in bpy.data.collections:
    L.append(f"  {c.name} | objs={len(c.objects)} | hide_render={c.hide_render}")
out.write_text("\n".join(L), encoding="utf-8")
print("WROTE", out, len(L))
