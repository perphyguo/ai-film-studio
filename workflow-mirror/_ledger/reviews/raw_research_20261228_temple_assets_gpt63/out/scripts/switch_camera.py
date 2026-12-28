"""Blender Text Editor: set ID and optional CAMERA, then Run Script.
Preview only. For graded night renders use the command-line recipes.
"""
import bpy
ID='INT-07'
CAMERA=''  # optional, exact Blender object name
s=bpy.context.scene
key=ID.replace('-','_')+'_'
c=next(c for c in s.collection.children if c.name.startswith(key))
o=bpy.data.objects[CAMERA] if CAMERA else bpy.data.objects.get(c.name)
if o is None:o=next(obj for obj in c.objects if obj.type=='CAMERA')
assert o.name in c.objects
for group in s.collection.children:
    group.hide_viewport=group.hide_render=(ID.startswith('INT') and group!=c)
s.camera=o
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
print(c.name,o.name)

