"""Blender -b --factory-startup --python-exit-code 1 -P build.py -- int|ext|ritual|window"""
from pathlib import Path
import sys,bpy,math
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
out=here.parent/'out'
baseline=here.parents[1]/'raw_research_20261228_temple_assets_gpt63/out'
lib=baseline/'scripts'
kind=sys.argv[-1]
def read(name):return (lib/(name+'.py')).read_text(encoding='utf8')
def local(name):exec(compile((here/(name+'.py')).read_text(encoding='utf-8-sig'),str(here/(name+'.py')),'exec'),globals())
code=read('common').replace('Path(__file__).resolve().parent','lib').replace("from plan import units,root,save,progress","from plan import units\nroot=out")
exec(compile(code,'common.py','exec'),globals())
def child(parent,name,off=False):
 c=bpy.data.collections.new(name);parent.children.link(c)
 c.hide_viewport=c.hide_render=off
 return c
def move(o,c):
 for old in list(o.users_collection):old.objects.unlink(o)
 c.objects.link(o)
def plain(x,y,z,w,h,label,a=0,opened=0):
 flush('门槛')
 for sign in [-1,1]:
  u=-sign*w/4
  for j in range(4):box((-sign*(j+.5)*w/8,0,h/2),(w/8-.005,.052,h),honey if j%2 else beam)
  for f in (.09,.74,.93):box((u,.04,h*f),(w/2,.042,.087),beam)
  xh=-sign*(w/2-.089)
  ball((xh,-.034,h*.47),.024,black)
  ring((xh,-.054,h*.47-.048),.052,.009,black,True)
  o=finish(label+('·左' if sign<0 else '·右'),.002)
  o.location=V((x,y,z))+spin(a)@V((sign*w/2,0,0))
  o.rotation_euler.z=a-sign*opened;o['closed_Z']=a;o['open_Z']=a-sign*1.55
def sticks(pos,k):
 for i in [-1,0,1]:
  p=V(pos)+V((i*.032*k,0,0));q=p+V((i*.033*k,0,.36*k))
  rod(p,q,.0055*k,cord,12);ball(q,.007*k,hot)
  flush('线香 %d'%(i+2))
def save_asset(name):
 bpy.context.view_layer.update()
 s['approved_by']='null';s['route']='A / P1 / draft';s.render.filepath='//renders/'
 s['切换']='STATE_EP01 / STATE_EP04 互斥，同时切视口与渲染。EP15 灵位、EP06 修书默认关。'
 bpy.context.preferences.filepaths.save_version=0
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
 bpy.ops.wm.save_as_mainfile(filepath=str(out/('pujuesi_'+name+'.blend')),compress=True,check_existing=False)
 print('WROTE',name,stats(s.objects),flush=True)
if kind=='ext':local('outside')
else:local('inside')
