import bpy,sys,numpy as np
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import root,progress
bpy.ops.wm.read_factory_settings(use_empty=True)
args=sys.argv[sys.argv.index('--')+1:]
kind=args[0]; proof='proof' in args; n=4 if kind=='EXT' else 3
d=root/('tmp/proofs' if proof else 'renders')
files=sorted(d.glob(kind+'*.png'))
W,H=(400,225) if kind=='EXT' else (480,270)
rows=(len(files)+n-1)//n
step=6
X=(W+step)*n+step;Y=(H+step)*rows+step
sheet=np.ones((Y,X,4),np.float32);sheet[:,:,:3]=.009
for j,f in enumerate(files):
    im=bpy.data.images.load(str(f))
    im.scale(W,H)
    buf=np.empty(W*H*4,np.float32);im.pixels.foreach_get(buf)
    x=step+(j%n)*(W+step);y=Y-(1+j//n)*(H+step)
    sheet[y:y+H,x:x+W]=buf.reshape(H,W,4)
    bpy.data.images.remove(im)
im=bpy.data.images.new('Proof',width=X,height=Y,float_buffer=True)
im.pixels.foreach_set(sheet.ravel())
s=bpy.context.scene;s.view_settings.view_transform='Standard';s.view_settings.look='None'
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
s.render.image_settings.color_mode='RGB'
to=d/('CONTACT_'+kind+('_'+args[1] if len(args)>1 else '')+'.jpg')
if to.exists():raise FileExistsError(to)
im.save_render(str(to),scene=s)
if not proof:progress(('P1' if kind=='EXT' else 'P2')+' 首轮出图齐备，'+str(len(files))+' 张 '+kind+' 与 '+to.name+' 已写；'+('进入 P2 室内。' if kind=='EXT' else '进入 P3 检查。'))

