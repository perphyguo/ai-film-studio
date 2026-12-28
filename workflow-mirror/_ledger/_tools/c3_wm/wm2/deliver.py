def deliver():
 import statistics
 objStats={}
 for c in [hall,props,*poses.values()]:
  objStats[c.name]=[[o.name,len(o.data.vertices),len(o.data.polygons)] for o in c.objects]
 for i in poses:
  for kind in ('color','pure'):
   show(i,kind=='pure')
   render(out/('WM2_C03b_P1_pose%d_%s.png'%(i,kind)))
 show(1)
 R.filepath='//WM2_C03b_P1_pose1_color.png'
 bpy.context.preferences.filepaths.save_version=0
 for space in bpy.context.screen.areas if bpy.context.screen else []:
  if space.type=='VIEW_3D':
   v=space.spaces.active;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
   v.shading.color_type='MATERIAL'
 switch=bpy.data.texts.new('切换姿态.py')
 switch.write("""# 选择姿态 1–4 与是否素模，运行本段后 F12。4 为禁用对照。
import bpy
pose, pure = 1, False
for c in bpy.context.scene.collection.children:
    if c.name[:2] in ('11','12','13','14'):
        c.hide_render = c.hide_viewport = int(c.name[:2]) != 10+pose
    for ob in c.objects:
        if 'palette' in ob:
            ob.data.materials[0]=bpy.data.materials['clay' if pure else ob['palette']]
bpy.context.scene.render.filepath='//WM2_C03b_P1_pose%d_%s.png'%(pose,'pure' if pure else 'color')
""")
 for name in ['build','stage','props','head','cloth','cast','shoot','check_contact','deliver','hybrid']:
  source=bpy.data.texts.new(name+'.py')
  source.write((here/(name+'.py')).read_text(encoding='utf-8-sig'))
 S['shot']='S01-C03b-P1 / F2 / 6s';S['approved_by']='null'
 S['contacts']=json.dumps(contacts,ensure_ascii=False)
 blend=out/'WM2_C03b_P1_sample.blend'
 bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
 module('hybrid')
 validation={}
 for name in list(timing)[:8]+['WM2_C03b_P1_25D_hybrid_pose1.png']:
  f=out/name
  a=readrgb(f);assert a.shape==(756,1344,4)
  rgb=a[:,:,:3];rgb=np.where(rgb<=.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055)
  gray=255*(rgb[:,:,0]*.2126+rgb[:,:,1]*.7152+rgb[:,:,2]*.0722)
  assert gray.std()>8 and gray.min()<215 and gray.max()>45 and a[:,:,3].min()>.99
  validation[name]=[f.stat().st_size,*[round(float(q),2) for q in [gray.min(),gray.mean(),gray.max(),gray.std()]]]
 info=dict(version=bpy.app.version_string,objects=objStats,contacts=contacts,metrics=metrics,timing=timing,checks=validation,blend=str(blend.relative_to(root)))
 (here/'measured.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
 print('VERIFIED',len(validation),timing,flush=True)
deliver()

