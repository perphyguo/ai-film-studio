camera(y=-3.03,shift=-.121)
poses={}
def show(i,clay=False):
 for j,c in poses.items():c.hide_render=c.hide_viewport=(i!=j)
 for c in [hall,props,*poses.values()]:
  for ob in c.objects:
   if 'palette' not in ob:ob['palette']=ob.data.materials[0].name
   ob.data.materials[0]=mats['clay' if clay else ob['palette']]
for i in ([1] if mode=='test' else [1,2,3,4]):
 poses[i]=pose(i)
 if not final:
  show(i,i==2);render(here/('test%d.png'%i))
print('CONTACTS',contacts)

if mode=='hybrid':module('hybrid')

module('check_contact');metrics=checks()
if mode=='review':cast_rays()

if final:module('deliver')
