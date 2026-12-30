import subprocess as sp,ctypes as ct,time,json,shutil,statistics
from pathlib import Path
from PIL import Image
out=Path('out')
class Mem(ct.Structure):
    _fields_=[('cb',ct.c_ulong),('fault',ct.c_ulong),('peak',ct.c_size_t),('rest',ct.c_size_t*9)]
for sid in ['S04-C18-P3','S05-C07-P1']:
    start=time.perf_counter()
    with (out/(sid+'.opt.log')).open('wb') as log:
        p=sp.Popen([r'D:/Blender Foundation/Blender 5.2/blender.exe','-b','-t','0','--factory-startup','--python-exit-code','7','-P','scripts/resume.py','--',sid],stdout=log,stderr=sp.STDOUT)
        m=Mem();m.cb=ct.sizeof(m)
        while p.poll() is None:
            ct.windll.psapi.GetProcessMemoryInfo(ct.c_void_p(int(p._handle)),ct.byref(m),m.cb)
            time.sleep(.05)
        if p.returncode:print(sid,'failed',p.returncode,flush=True);continue
        wall=time.perf_counter()-start
        data=json.loads((out/(sid+'.json')).read_text(encoding='utf8'))
        ts=[x['frame_s'] for x in data['frames']]
        n=len(ts);dest=out/'optimized'/sid
        for k,i in [('first',1),('last',n)]:shutil.copyfile(dest/f'{i:04}.png',out/(sid+'_'+k+'.png'))
        sp.run(['ffmpeg','-y','-framerate','8','-i',str(dest/'%04d.png'),'-frames:v',str(n),'-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(out/(sid+'.mp4'))],stdout=log,stderr=sp.STDOUT,check=True)
        info=dict(approved_by=None,wall_s=wall,with_encode_s=time.perf_counter()-start,peak_working_set_MiB=m.peak/1048576,steady_s=statistics.mean(ts[1:]),first_s=ts[0],steady_range=[min(ts[1:]),max(ts[1:])])
        (out/(sid+'.memory.json')).write_text(json.dumps(info,indent=2))
        print(sid,n,round(wall,2),round(wall/n,3),round(m.peak/1048576),'MiB',flush=True)

