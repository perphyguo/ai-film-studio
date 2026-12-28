# register crop with the floor projection. All raster I/O is via Blender.
def readrgb(file):
 im=bpy.data.images.load(str(file),check_existing=False)
 w,h=im.size;px=np.empty(h*w*4,np.float32);im.pixels.foreach_get(px)
 bpy.data.images.remove(im)
 a=px.reshape(h,w,4)[::-1].copy()
 rgb=a[:,:,:3]
 rgb[:]=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
 return a
def save_rgb(fn,img):
 h,w=img.shape[:2]
 output=bpy.data.images.new('WM2 composite',w,h,alpha=True,float_buffer=True)
 rgba=np.ones((h,w,4),np.float32);rgba[:,:,:3]=img
 output.pixels.foreach_set(rgba[::-1].copy().ravel())
 S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=0
 output.save_render(str(fn),scene=S)
 bpy.data.images.remove(output)
def hybrid():
 t0=time.perf_counter()
 show(1,True);hall.hide_render=True;R.film_transparent=True
 # 28 mm shift lens, matched to the ground lines in the lower crop
 cropw=752;scale=1344/cropw;top=549;horizon=487
 camera(y=-3.13,z=1.975,shift=((horizon-top)*scale-378)/1344)
 cd.shift_x=.125
 def take(n):
  file=here/(n+'.png');render(file);return readrgb(file)
 fg=take('P1_alpha')
 group('仅接影')
 box('接影板','clay',(0,1,-.03),(14,15,.06),0)
 flush()
 cast=take('P1_floor')
 props.hide_render=True;poses[1].hide_render=True
 empty=take('P1_clear')
 bg=readrgb(dst.parent/'D1_EP01/CROP-S01-Corridor_clean_v2.jpg')
 h,w=bg.shape[:2];y,x=np.indices((756,1344),dtype=np.float32)
 # horizontally reflect the source to put the raking morning light at screen right
 u=w-.5-(x+.5)/scale;v=top-.5+(y+.5)/scale
 u=np.clip(u,0,w-1.01);v=np.clip(v,0,h-1.01)
 i=u.astype(int);j=v.astype(int);a=(u-i)[:,:,None];b=(v-j)[:,:,None]
 plate=(1-b)*((1-a)*bg[j,i,:3]+a*bg[j,i+1,:3])+b*((1-a)*bg[j+1,i,:3]+a*bg[j+1,i+1,:3])
 ratio=np.clip(cast[:,:,:3]/np.maximum(empty[:,:,:3],.0001),.095,1)
 ratio[empty[:,:,3]<.999]=1
 # attenuate at alpha edges, do not composite receiver geometry
 alpha=fg[:,:,3:]
 floor=plate*(1-(1-ratio)*(1.*(1-alpha)))
 rgb=floor*(1-alpha)+fg[:,:,:3]*alpha
 save_rgb(out/'WM2_C03b_P1_25D_hybrid_pose1.png' if final else here/'hybrid.png',rgb)
 timing['hybrid_total']=round(time.perf_counter()-t0,3)
hybrid()


