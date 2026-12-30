"""Open in Blender Text Editor. Switch room and state in memory only. No automatic save."""
import bpy
EPISODE=4
ROOM=1
scene=bpy.context.scene
rooms=[c for c in scene.collection.children if c.name.startswith('INT_')]
selected=next((c for c in rooms if c.name.startswith(f'INT_{ROOM:02d}_')),None)
if selected:
 for c in rooms:c.hide_render=c.hide_viewport=c!=selected
 cams=[o for o in selected.objects if o.type=='CAMERA']
 if cams:scene.camera=cams[0]
for c in bpy.data.collections:
 if c.name.startswith('STATE_EP'):c.hide_render=c.hide_viewport=(c.name!=('STATE_EP04' if EPISODE==4 else 'STATE_EP01'))
 if c.name.startswith(('EP06_','EP15_')):c.hide_render=c.hide_viewport=not c.name.startswith(f'EP{EPISODE:02d}_')
if not rooms:
 scene.camera=next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith('EXT_03_'))
bpy.context.view_layer.update()
