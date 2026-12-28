def checks():
 from bpy_extras.object_utils import world_to_camera_view
 data={}
 bpy.context.view_layer.update()
 for i,c in poses.items():
  groupdata=data[i]={}
  def find(char,*names):
   return [ob for ob in c.objects if ob.name.split('.')[0] in [char+' · '+n for n in names]]
  for note,point,wrist in contacts.get(str(i),[]):
   targets={'扶肩':['窄袖','交领短褐'],'理襟':['缘襟','白交领','压线'],'理袖':['窄袖'],'按包袱':[]}
   target=bvh(find('欢郎',*targets[note]) if targets[note] else [bag])
   hand=find('欢郎' if i==3 else '红娘','手掌','手指','拇指')
   verts=[v.co for ob in hand for v in ob.data.vertices if (v.co-V(point)).length<.088]
   dist=min(target.find_nearest(co)[3] for co in verts)
   hits=len(target.overlap(bvh(hand)))
   pt=world_to_camera_view(S,cam,V(point))
   groupdata[note]=[round(dist*1000,3),hits,[round(pt.x*1344),round((1-pt.y)*756)]]
  if i==4:
   for ob in c.objects:
    if 'MPFB' in ob.name:groupdata[ob.name]=max(q.co.z for q in ob.data.vertices)
 print('CHECK',data,flush=True)
 return data
def cast_rays():
 show(1);bpy.context.view_layer.update()
 for v in [(-.12,-.019,1.50),(-.17,-.008,1.55),(-.2,-.06,1.31),(-.27,.05,1.45),(.9,0,.8)]:
  hit=S.ray_cast(bpy.context.evaluated_depsgraph_get(),V(v),sun.rotation_euler.to_matrix()@Z)
  print(v,hit[4],hit[1])

