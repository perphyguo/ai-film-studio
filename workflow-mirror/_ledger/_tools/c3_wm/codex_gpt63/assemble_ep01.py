import sys,json,subprocess,hashlib,time
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageStat
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import ep01_previs_data as DATA
root=here.parents[3]
base=root/'00_全剧/drafts/C3_场景与道具/previz_EP01'
out=base/'EP01_gpt63_astra_白模动画_v1'
ref=base/'EP01_全片白模动态预演'
def read(f):return f.read_text('utf-8-sig')
def put(f,data):
    with f.open('x',encoding='utf8') as fp:fp.write(data)
def dump(data):return json.dumps(data,ensure_ascii=False,indent=2)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def png(i):return out/'_frames'/f'g_{i:04}.png'
shots=[]
i=1
table=read(ref/'EP01_摄影运镜调度总表.md')
docs={key:'\n'.join(read(f) for f in (root/'EP01/drafts').glob(key+'*.md')) for key in ['B3','B4','D2','D3']}
old=json.loads(read(ref/'_shots.json'))
for d,b in zip(DATA.SEGMENTS,old,strict=True):
    n=round(d['dur']*DATA.FPS)
    a=dict(d,start=i,end=i+n-1,frames=n,actor_count=len(d['actors']))
    assert d['id']==b['shot'] and d['id'] in table
    for key in ['cam','tgt','cam_end','tgt_end','lens','move','dur','start','end','frames']:
        assert json.loads(dump(a[key]))==b[key+('_start' if key in ['cam','tgt'] else '')],(d['id'],key)
    assert [(x['char'],x['action']) for x in b['actors']]==[(x['char'],x['action']) for x in a['actors']]
    if d['move']=='drift_y':assert abs(d['cam_end'][1]-d['cam'][1]-.15*d['dur'])<1e-6
    shots.append(a)
    i+=n
assert i==4417 and len(shots)==87
print({k:sum(x['id'] in v for x in shots) for k,v in docs.items()},flush=True)
scenes=sorted(set(x['scene'] for x in shots))
if __name__=='__main__' and 'check' in sys.argv:
    print([(s,sum(x['frames'] for x in shots if x['scene']==s)) for s in scenes])
    sys.exit()
def video(path,group):
    count=sum(x['frames'] for x in group)
    if not path.exists():
        subprocess.run(['ffmpeg','-v','error','-n','-framerate','8','-start_number',str(group[0]['start']),'-i',str(out/'_frames/g_%04d.png'),'-frames:v',str(count),'-c:v','libx264','-threads','3','-pix_fmt','yuv420p','-crf','20',str(path)],check=True)
    obj=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams'][0]
    assert (int(obj['nb_frames']),float(obj['duration']),obj['r_frame_rate'],obj['width'],obj['height'],obj['pix_fmt'],obj['codec_name'])==(count,count/8,'8/1',640,360,'yuv420p','h264')
    return [path.name,count,obj['duration']]
def sheets():
    font=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
    f,g=font(18),font(26)
    for page in range(4):
        sheet=Image.new('RGB',(2016,6*224+84),'#161f29')
        pen=ImageDraw.Draw(sheet)
        pen.text((20,14),f'西厢记    /    EP01     白模调度     ·     首帧   →   尾帧                                    640 × 360     8 fps                                      0{page+1}   /   04',font=g,fill='#e3c994')
        for j,a in enumerate(shots[22*page:22*page+22]):
            x=20+496*(j%4);y=72+224*(j//4)
            for c,k in enumerate(('start','end')):
                im=Image.open(png(a[k])).resize((236,133),Image.Resampling.LANCZOS)
                sheet.paste(im,(x+239*c,y))
            pen.text((x,y+136),a['id']+'    '+a['scale'],font=f,fill='white')
            pen.text((x,y+162),f"{a['lens']} mm     {a['move']}    {a['dur']} s      /     {a['start']:04} – {a['end']:04}",font=f,fill='#92c7cb')
        dst=out/f'PREVIZ-EP01_GPT63_全87镜首尾联系表_{page+1}.jpg'
        if not dst.exists():sheet.save(dst,quality=95,subsampling=0)
def audit():
    assert len(list((out/'_frames').glob('g_*.png')))==4416
    prev=None;diffs=[];static=[]
    for a in shots:
        im=Image.open(png(a['start'])).convert('RGB')
        if prev is not None:diffs.append((sum(ImageStat.Stat(ImageChops.difference(prev,im)).mean)/3,last,a['id']))
        prev=im;last=a['id']
        hashes=set()
        for j in range(a['start'],a['end']+1):
            with Image.open(png(j)) as frame:
                assert frame.size==(640,360)
                hashes.add(hashlib.md5(frame.tobytes()).digest())
        if len(hashes)==1:static.append(last)
    return dict(mae=sorted(diffs,key=lambda x:x[0])[:10],static=static)
if __name__=='__main__':
    (out/'clips').mkdir(exist_ok=True)
    rows=[]
    for scene in scenes:
        while not (out/(scene+'.time')).exists():time.sleep(6)
        group=[x for x in shots if x['scene']==scene]
        for x in group:rows.append(video(out/'clips'/(x['id']+'.mp4'),[x]))
        rows.append(video(out/f'PREVIZ-EP01_GPT63_{scene}_分场白模预演.mp4',group))
        print(scene,rows[-1],flush=True)
    rows.append(video(out/'PREVIZ-EP01_GPT63_Astra_白模动态预演_552s.mp4',shots))
    sheets()
    put(out/'_shots_codex.json',dump(shots))
    for a,b in zip(json.loads(read(out/'_shots_codex.json')),DATA.SEGMENTS,strict=True):
        assert all(a[k]==v for k,v in json.loads(dump(b)).items())
    stats=audit()
    print(stats,flush=True)
    put(out/'audit.json',dump(dict(stats,videos=rows)))
