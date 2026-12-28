from pathlib import Path
import sys,bpy,numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from catalog import *
bpy.ops.wm.read_factory_settings(use_empty=True)
m=read('logs/final_shots.json')
selected={}
for name in ('EXT','INT'):
    picks=[]
    for u in m['units']:
        if not u['id'].startswith(name):continue
        picks.append(u['render'])
        more={'EXT-00':['鸟瞰'],'EXT-05':['廊下'],'EXT-11':['书院闲阶','书院外','后窗夹道_补光','厅前_补光'],'EXT-13':['月下香案','池塘'],'INT-01':['夜课_法会','香烟_法会'],'INT-04':['把盏'],'INT-06':['帘下'],'INT-07':['七弦夜窗','润纸窥窗_案焦','前窗'],'INT-10':['厨_精修']}
        for tail in more.get(u['id'],[]):
            options=[p for p in u['renders'] if p.endswith('_'+tail+'.png')]
            picks.append(sorted(options,key=lambda p:'P3/' in p)[-1])
    selected[name]=picks
    n=4;W,H=512,288;rows=(len(picks)+n-1)//n
    gap=7;X=(W+gap)*n+gap;Y=(H+gap)*rows+gap
    sheet=np.ones((Y,X,4),np.float32);sheet[:,:,:3]=.007
    for j,f in enumerate(picks):
        im=bpy.data.images.load(str(root/f));im.colorspace_settings.name='Non-Color'
        im.scale(W,H)
        buf=np.empty(W*H*4,np.float32);im.pixels.foreach_get(buf)
        x=gap+(j%n)*(W+gap);y=Y-(1+j//n)*(H+gap)
        sheet[y:y+H,x:x+W]=buf.reshape(H,W,4)
        bpy.data.images.remove(im)
    im=bpy.data.images.new('选片',width=X,height=Y,float_buffer=True)
    im.pixels.foreach_set(sheet.ravel())
    s=bpy.context.scene;s.view_settings.view_transform='Raw';s.view_settings.look='None'
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
    s.render.image_settings.color_mode='RGB'
    to=root/('renders/CONTACT_'+name+'_FINAL.jpg')
    assert not to.exists()
    im.save_render(str(to),scene=s)
    print(to,len(picks),flush=True)
save('logs/final_order.json',selected)

