import bpy
p = bpy.types.RenderSettings.bl_rna.properties['engine']
print("ENGINES:", [e.identifier for e in p.enum_items])
