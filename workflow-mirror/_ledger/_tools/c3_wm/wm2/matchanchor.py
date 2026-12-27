"""WM2 S01-C03b-P1. Run with Blender 5.2 -b --factory-startup --python-exit-code 1 -P matchanchor.py -- [options].
The source blend, its artist scripts and the anchor JPG stay read-only.
"""
import argparse, ast, json, math, sys, tempfile, time, hashlib
from pathlib import Path
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
import numpy as np

here = Path(__file__).resolve().parent
root = here.parents[3]
drafts = root/'00_全剧/drafts'
out = drafts/'C3_场景与道具/renders_WM2_S01-C03b-P1'
anchor = drafts/'D1_EP01/CROP-S01-Corridor_clean_v2.jpg'
base = 'WM2_C03b_P1_'
source = out/(base+'sample.blend')
project = out/(base+'matchanchor.blend')
files = {k:base+'pose1_matchanchor_'+k+'.png' for k in ('color','pure')}
files['hybrid'] = base+'25D_hybrid_matchanchor.png'
W,H = 1344,756
parser = argparse.ArgumentParser()
parser.add_argument('--x', type=float, default=-.912, help='camera X (m)')
parser.add_argument('--az', type=float, default=285, help='clockwise from +Y')
parser.add_argument('--alt', type=float, default=35)
parser.add_argument('--crop', type=float, nargs=3, default=(124,331,1016), metavar=('LEFT','TOP','WIDTH'))
parser.add_argument('--preview', action='store_true', help='test crops in temp only')
parser.add_argument('--verify', action='store_true', help='reopen and check files only')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
assert not (args.verify and args.preview)
tmp = Path(tempfile.gettempdir())/'WM2_C03b_P1_matchanchor'
tmp.mkdir(exist_ok=True)
dest = tmp if args.preview else out
timing = {}

# Load functions only, never run the old build, delivery or hybrid entry points.
def reuse(module,*names):
    path = here/(module+'.py')
    tree = ast.parse(path.read_text(encoding='utf-8-sig'))
    tree.body = [f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in names]
    assert len(tree.body)==len(names)
    exec(compile(tree,str(path),'exec'),globals())

reuse('cast','bvh')
reuse('check_contact','checks')
reuse('shoot','show')
reuse('hybrid','readrgb','save_rgb')
reuse('build','render')

def load_scene(path):
    global S,R,cam,sun,hall,props,poses,contacts,mats
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=True)
    S=bpy.context.scene
    cam=S.camera
    R=S.render
    sun,=[o for o in S.objects if o.type=='LIGHT']
    groups={c.name[:2]:c for c in S.collection.children}
    hall,props=groups['01'],groups['02']
    poses={1:groups['11']}
    contacts=json.loads(S['contacts'])
    mats=bpy.data.materials
    assert sun.data.type=='SUN' and cam.data.lens==28
    assert R.engine=='BLENDER_EEVEE' and (R.resolution_x,R.resolution_y,R.resolution_percentage)==(W,H,100)
    assert S.eevee.use_raytracing and S.eevee.use_fast_gi and S.eevee.use_shadows
    assert S.eevee.fast_gi_method=='AMBIENT_OCCLUSION_ONLY' and S.eevee.taa_render_samples==48
    assert S.view_settings.view_transform=='AgX' and abs(S.view_settings.exposure-.44)<1e-5
    assert [k for k in ('11','12','13','14') if not groups[k].hide_render]==['11']
    assert not hall.hide_render and not props.hide_render and not R.film_transparent
    bpy.context.view_layer.update()

def fingerprint():
    h=hashlib.sha256()
    for ob in sorted(S.objects,key=lambda o:o.name):
        if ob.type!='MESH': continue
        h.update(ob.name.encode())
        h.update(np.array(ob.matrix_world).tobytes())
        h.update(ob.data.materials[0].name.encode())
        for items,prop,n,dtype in [(ob.data.vertices,'co',3,np.float32),(ob.data.loops,'vertex_index',1,np.int32),(ob.data.polygons,'loop_total',1,np.int32)]:
            a=np.empty(n*len(items),dtype)
            items.foreach_get(prop,a)
            h.update(a.tobytes())
    return h.hexdigest()

def project_px(p):
    pt=world_to_camera_view(S,cam,V(p))
    return np.array([pt.x*W,(1-pt.y)*H])

def audit():
    bpy.context.view_layer.update()
    print('MESHES',sum(o.type=='MESH' for o in S.objects),fingerprint())
    assert fingerprint()==original
    result=checks()[1]
    prior=json.loads((here/'measured.json').read_text(encoding='utf8'))['metrics']['1']
    for name,values in result.items():
        assert values[:2]==prior[name][:2]
    assert len(result)==2
    assert abs(cam.location.x-args.x)<1e-5 and abs(cam.location.y+3.03)<1e-5
    assert (sun.rotation_euler.to_matrix()@V((0,0,1))-light).length<1e-5
    pillar=project_px((-1.156,-1.04,1.16))[0]
    door=project_px((0,5.345,1.31))[0]
    print('AXES near / door',pillar,door)
    assert .40*W<=pillar<=.48*W and door>W/2
    for name,x,y in [('near',-1.156,-1.04),('second',-1.156,1.51),('third',-1.156,4.06),('skirt',-.48,0),('shoe',.13,-.51),('bench',-.019,-.071),('bench R',.849,-.071)]:
        p=V((x,y,0))
        q=p+V((-light.x,-light.y,0))*(.15/light.z)
        a,b=project_px(p),project_px(q)
        dx,dy=b-a
        print(name,a.round(2),b.round(2),'deg',round(math.degrees(math.atan2(dy,dx)),2))
        assert dx>0 and dy>0

def sample_plate(bg,left,top,width):
    # Pixel centres in top-left coordinates. The mapping is increasing on both axes.
    h,w=bg.shape[:2]
    assert width>0 and min(left,top)>=0 and left+width<=w and top+width*H/W<=h
    y,x=np.indices((H,W),dtype=np.float32)
    u=np.clip(left+(x+.5)*width/W-.5,0,w-1.001)
    v=np.clip(top+(y+.5)*width/W-.5,0,h-1.001)
    assert np.all(np.diff(u,axis=1)>0) and np.all(np.diff(v,axis=0)>0)
    i,j=u.astype(int),v.astype(int)
    a,b=(u-i)[:,:,None],(v-j)[:,:,None]
    return (1-b)*((1-a)*bg[j,i,:3]+a*bg[j,i+1,:3])+b*((1-a)*bg[j+1,i,:3]+a*bg[j+1,i+1,:3])

def hybrid():
    start=time.perf_counter()
    show(1,True)
    hall.hide_render=True
    R.film_transparent=True
    def take(layer):
        path=tmp/(layer+'.png')
        render(path)
        return readrgb(path)
    fg=take('transparent')
    bpy.ops.mesh.primitive_plane_add(size=20,location=(0,1,0))
    receiver=bpy.context.object
    receiver.name='接影板'
    receiver.data.materials.append(mats['clay'])
    assert receiver not in list(props.objects)+list(poses[1].objects)+list(hall.objects)
    cast=take('receiver_cast')
    props.hide_render=poses[1].hide_render=True
    empty=take('receiver_clear')
    # Estimate transmission from exposed receiver samples, never from the clay silhouette.
    ratio=np.clip(cast[:,:,:3]/np.maximum(empty[:,:,:3],1e-4),.065,1)
    ratio[empty[:,:,3]<.999]=1
    alpha=fg[:,:,3:]
    assert np.mean(alpha)>.05 and alpha[:,[0,-1]].max()==0
    clear=alpha[:,:,0]<.001
    edge=(~clear)&(alpha[:,:,0]<.999)
    rr=np.where(clear[:,:,None],ratio,1)
    padded=np.pad(rr,((1,1),(1,1),(0,0)),mode='edge')
    local=np.minimum.reduce([padded[i:i+H,j:j+W] for i in range(3) for j in range(3)])
    ratio[edge]=local[edge]
    # Differential compositing keeps the receiver's AO and antialiasing at the contact line.
    # The cast pass contains both subject and floor. Replace only the uncovered floor term.
    ground=np.clip((np.arange(H)[:,None,None]-H*.64)/(H*.08),0,1)
    bg=readrgb(anchor)
    crops=[args.crop]
    if args.preview:
        crops.extend([(112,342,1024),(157,425,950),(128,362,1010)])
    for index,crop in enumerate(crops):
        plate=sample_plate(bg,*crop)
        floor=plate*ratio
        rgb=floor*(1-alpha)+fg[:,:,:3]*alpha
        contact=cast[:,:,:3]+(1-alpha)*ratio*(plate-empty[:,:,:3])
        weight=ground*((alpha>0)&(empty[:,:,3:]>.999))
        rgb=np.clip(rgb*(1-weight)+contact*weight,0,1)
        path=dest/(files['hybrid'] if index==0 else 'testcrop%d.png'%index)
        save_rgb(path,rgb)
        print('PLATE',crop,path)
    timing['hybrid incl. passes']=round(time.perf_counter()-start,3)

def save_project():
    R.filepath='//'+files['color']
    sun.name='西偏北晨光 · matchanchor'
    sun.data.name='az%g alt%g'%(args.az,args.alt)
    S['matchanchor']=json.dumps(vars(args))
    # Keep the pose switch but remove legacy batch entry points from this copy.
    for t in list(bpy.data.texts):
        if t.name=='切换姿态.py':
            new=t.as_string().replace('P1_pose%d_%s.png','P1_pose%d_matchanchor_%s.png')
            t.clear()
            t.write(new)
        elif t.name in ('hybrid.py','build.py','deliver.py','shoot.py'):
            bpy.data.texts.remove(t)
    note=bpy.data.texts.new('matchanchor_README.txt')
    note.write('F12 渲染 pose1 分色。切换姿态.py 可切换素模。\n合成与复现请使用工作区 _ledger/_tools/c3_wm/wm2/matchanchor.py，参数见 Scene.matchanchor。\n')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(project),compress=True)

def verify():
    load_scene(project)
    assert R.filepath=='//'+files['color'] and 'clay' in mats
    audit()
    for key,path in files.items():
        a=readrgb(out/path)
        assert a.shape==(H,W,4) and np.isfinite(a).all() and a[:,:,3].min()>.999
        assert a[:,:,:3].std()>.04
        print('REOPEN',key,(out/path).stat().st_size)
        if key=='hybrid':
            ref=sample_plate(readrgb(anchor),*args.crop)
            err=np.mean(np.abs(ref[:,:650]-a[:,:650,:3]))
            print('LEFT PLATE LINEAR MAE',err)
            assert err<.004

load_scene(source)
original=fingerprint()
az,alt=map(math.radians,(args.az,args.alt))
light=V((math.sin(az)*math.cos(alt),math.cos(az)*math.cos(alt),math.sin(alt)))
print('SUN',light)
if args.verify:
    verify()
else:
    cam.location.x=args.x
    sun.rotation_euler=(-light).to_track_quat('-Z','Y').to_euler()
    audit()
    # The original saved color scene had no users for the stage.py clay material.
    if 'clay' not in mats:
        clay=mats['stone'].copy()
        clay.name='clay'
        clay.diffuse_color=(.61,.59,.55,1)
        bs=clay.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=clay.diffuse_color
        bs.inputs['Roughness'].default_value=.84
        bs.inputs['Specular IOR Level'].default_value=.17
    mats['clay'].use_fake_user=True
    if args.preview:
        S.eevee.taa_render_samples=8
    else:
        save_project()
    for kind in ('color','pure'):
        show(1,kind=='pure')
        render(dest/files[kind])
    hybrid()
    if not args.preview:
        verify()
    print('TIMES',timing,flush=True)
