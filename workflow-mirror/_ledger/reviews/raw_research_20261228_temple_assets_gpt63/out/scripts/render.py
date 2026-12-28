import sys,bpy,time,json,os,gc
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import root,save,progress
args=sys.argv[sys.argv.index('--')+1:]
kind=args.pop(0)
proof='proof' in args
bpy.ops.wm.open_mainfile(filepath=str(root/('assets/pujuesi_'+kind+'.blend')))
s=bpy.context.scene
bpy.context.preferences.filepaths.temporary_directory=str(root/'tmp')
dev='CPU'
try:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='CUDA';prefs.refresh_devices()
    for d in prefs.devices:
        d.use=d.type=='CUDA'
        if d.use:dev=d.name
except Exception as e:print(e)
s.cycles.device='GPU' if dev!='CPU' else 'CPU'
print('DEVICE',dev,flush=True)
s.render.use_persistent_data=False
s.render.resolution_percentage=30 if proof else 100
s.cycles.samples=3 if proof else 24
if proof:s.cycles.adaptive_min_samples=1
def match(o,k):
    return k=='all' or k==o['unit'] or k==o.name or k=='main' and not o['night']
cams=[o for o in s.objects if o.type=='CAMERA' and 'unit' in o]
cams.sort(key=lambda o:next((i for i,k in enumerate(args) if match(o,k)),999))
for o in cams:
    if not any(match(o,k) for k in args):continue
    to=root/('tmp/proofs/'+o.name+'.png' if proof else o['png'])
    if to.exists():continue
    for c in s.collection.children:
        if kind=='interiors':c.hide_render=c.name!=o['unit'].replace('-','_')+'_'+c.name[7:]
    s.camera=o;s.render.filepath=str(to)
    if (root/'scripts/lightgrade.py').exists():exec((root/'scripts/lightgrade.py').read_text(encoding='utf8'))
    print('START',o.name,flush=True)
    start=time.perf_counter()
    bpy.ops.render.render(write_still=True)
    dt=round(time.perf_counter()-start,2)
    print('DONE',o.name,dt,flush=True)
    if not proof:
        rec=dict(id=o['unit'],render=o['png'],seconds=dt,spp=s.cycles.samples,width=s.render.resolution_x,height=s.render.resolution_y,device=dev,denoiser=s.cycles.denoiser,adaptive=s.cycles.use_adaptive_sampling)
        save('logs/'+o.name+'.json',rec)
        progress('成图 '+o['png']+' · '+str(dt)+' s')
    gc.collect()

