"""py -3.12 -B -X utf8 run.py [shot ID ...]"""
import ctypes as C,sys,time,os,json,subprocess as sp,shutil
from pathlib import Path
import psutil
here=Path(__file__).resolve().parent
out=here.parent/'out'
tmp=out/'tmp'
tmp.mkdir(exist_ok=True)
env=dict(os.environ,TEMP=str(tmp),TMP=str(tmp),PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',BLENDER_USER_RESOURCES=str(tmp/'resources'))
blender='D:/Blender Foundation/Blender 5.2/blender.exe'
class Memory(C.Structure):
    _fields_=[(k,C.c_ulonglong) for k in ('total','free','used')]
nv=C.CDLL('nvml.dll')
handle=C.c_void_p()
assert nv.nvmlInit_v2()==nv.nvmlDeviceGetHandleByIndex_v2(0,C.byref(handle))==0
def gpu():
    m=Memory()
    if nv.nvmlDeviceGetMemoryInfo(handle,C.byref(m))==0:return m.used/2**20
class Value(C.Structure):
    _fields_=[('status',C.c_ulong),('number',C.c_double)]
class Item(C.Structure):
    _fields_=[('name',C.c_wchar_p),('value',Value)]
pdh=C.WinDLL('pdh.dll')
query=C.c_void_p()
counter=C.c_void_p()
available=(pdh.PdhOpenQueryW(None,0,C.byref(query))==0 and pdh.PdhAddEnglishCounterW(query,r'\GPU Process Memory(*)\Dedicated Usage',0,C.byref(counter))==0)
def dedicated(pid):
    if not available or pdh.PdhCollectQueryData(query):return None
    size,count=C.c_ulong(),C.c_ulong()
    def get(buf):
        return pdh.PdhGetFormattedCounterArrayW(counter,0x200,C.byref(size),C.byref(count),buf)
    get(None)
    if not size.value:return None
    buf=C.create_string_buffer(size.value)
    if get(buf):return None
    items=C.cast(buf,C.POINTER(Item))
    vals=[x.value.number for x in items[:count.value] if x.name.startswith(f'pid_{pid}_') and x.value.status in (0,1)]
    return sum(vals)/2**20 if vals else None
def launch(sid):
    print('START',sid,flush=True)
    args=[blender,'-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-P',str(here/'pilot.py'),'--',sid]
    data=dict(approved_by=None,id=sid,board_base_MiB=gpu(),start_local=time.strftime('%Y-%m-%dT%H:%M:%S%z'),samples=[])
    log=out/(sid+'.log')
    with log.open('wb') as fp:
        start=time.perf_counter()
        p=sp.Popen(args,env=env,cwd=tmp,stdout=fp,stderr=sp.STDOUT)
        proc=psutil.Process(p.pid)
        data['pid']=p.pid
        while p.poll() is None:
            try:m=proc.memory_info()
            except psutil.NoSuchProcess:break
            data['samples'].append(dict(s=round(time.perf_counter()-start,4),rss=m.rss,peak_wset=m.peak_wset,private=m.private,board_MiB=gpu(),process_dedicated_MiB=dedicated(p.pid),available=psutil.virtual_memory().available))
            try:p.wait(.12)
            except sp.TimeoutExpired:pass
        data['exit_code']=p.wait()
        data['blender_wall_s']=time.perf_counter()-start
    def save():
        (out/(sid+'.memory.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
    save()
    if p.returncode:
        print(log.read_text(encoding='utf8',errors='replace')[-1500:])
        raise RuntimeError(p.returncode)
    frames=sorted((tmp/sid).glob('*.png'))
    assert len(frames)==len(json.loads((out/(sid+'.json')).read_text('utf8'))['frames'])
    for label,frame in [('first',frames[0]),('last',frames[-1])]:shutil.copyfile(frame,out/(sid+'_'+label+'.png'))
    t=time.perf_counter()
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','8','-start_number','1','-i',str(tmp/sid/'%04d.png'),'-frames:v',str(len(frames)),'-an','-c:v','libx264','-threads','3','-preset','medium','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart','-metadata','comment=approved_by: null | route A P3a | 0 credits',str(out/(sid+'.mp4'))],check=True,env=env)
    data['encode_s']=time.perf_counter()-t
    save()
    print('DONE',sid,data['blender_wall_s'],len(frames),max(i['peak_wset'] for i in data['samples'])/2**20,flush=True)
if __name__=='__main__':
    for sid in sys.argv[1:] or ['S01-C01-P1','S04-C18-P3','S05-C07-P1']:
        assert sid in ['S01-C01-P1','S04-C18-P3','S05-C07-P1']
        launch(sid)
    nv.nvmlShutdown()
