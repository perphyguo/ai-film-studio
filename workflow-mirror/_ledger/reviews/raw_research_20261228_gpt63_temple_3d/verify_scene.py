import bpy,os,json,struct,sys
from pathlib import Path
import numpy as np
d=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(d/'temple_scene.blend'),load_ui=False)
s=bpy.context.scene
data=dict(blender=bpy.app.version_string,objects=len(s.objects),meshes=len(bpy.data.meshes),faces=sum(len(m.polygons) for m in bpy.data.meshes),verts=sum(len(m.vertices) for m in bpy.data.meshes),instances=sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'),materials=len(bpy.data.materials),used_materials=len({ma.name for m in bpy.data.meshes for ma in m.materials}),files=[im.name for im in bpy.data.images if im.source=='FILE'],lights=len(bpy.data.lights),camera=s.camera.name,render=s.render.engine,samples=s.cycles.samples,look=s.view_settings.look,exposure=s.view_settings.exposure)
def save(im,name):
    dst=d/name
    assert not dst.exists()
    im.filepath_raw=str(dst)
    im.file_format='PNG'
    im.save()
for key in ('wide','middle','detail','eaves'):
    f=d/(key+'.png')
    with open(f,'rb') as fp:
        head=fp.read(29)
    assert head[24]==16 and head[25]==2 and struct.unpack('>II',head[16:24])==(2400,1296)
    im=bpy.data.images.load(str(f))
    a=np.empty(2400*1296*4,np.float32)
    im.pixels.foreach_get(a)
    a=a.reshape(1296,2400,4)
    rec=json.loads((d/(key+'.json')).read_text())
    data[key]=dict(time=rec['render_seconds'],bytes=f.stat().st_size,colorspace=im.colorspace_settings.name,white=float((a[:,:,:3].min(2)>.995).mean()),black=float((a[:,:,:3].max(2)<.0004).mean()))
    for j,q in enumerate(rec['native_windows']):
        x=q['x'];y=1296-432-q['y_top']
        p=a[y:y+432,x:x+640].copy()
        t=bpy.data.images.load(str(d/('Native_'+key+str(j+1)+'.png')))
        chk=np.empty(640*432*4,np.float32)
        t.pixels.foreach_get(chk)
        data[key]['patch_'+str(j+1)]=float(np.abs(chk-p.ravel()).mean())
        bpy.data.images.remove(t)
    assert data[key]['patch_1']<.0001 and data[key]['patch_2']<.0001
    im.scale(1200,648)
    save(im,'Proof_'+key+'.png')
    bpy.data.images.remove(im)
print(data,flush=True)
with open(d/'verification.json','x',encoding='utf-8') as out:json.dump(data,out,indent=2)
