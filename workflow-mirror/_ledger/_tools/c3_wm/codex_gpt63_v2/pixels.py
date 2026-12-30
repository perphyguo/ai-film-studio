"""Fully decode, verify PNG CRCs, and retain content hashes independently of file hashes."""
from basis import *
from PIL import Image,ImageStat,ImageChops
from pixel_fp import pixel_sha
import time,io,itertools
from projection import trace_check
def mae(a,b):return sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3
def check_scene(s):
    results=[]; fingerprints=[]
    for d in groups[s]:
        unique=set();same=[]
        for i in range(d['start'],d['end']+1):
            path=png(i)
            raw=path.read_bytes()
            with Image.open(io.BytesIO(raw)) as im:
                assert im.format=='PNG' and im.size==(640,360) and im.mode=='RGB',path
                im.verify()
            with Image.open(io.BytesIO(raw)) as im:
                im.load()
                rgb=im.tobytes()
                assert len(rgb)==640*360*3
            h=hashlib.sha256(b'640x360:'+rgb).hexdigest()
            fingerprints.append(dict(i=i,pixel_sha256=h,file_sha256=hashlib.sha256(raw).hexdigest()))
            unique.add(h)
            if i in (d['start'],d['end']):
                assert pixel_sha(path)[0]==h
                same.append(pixel_sha(old/'_frames'/path.name)[0]==h)
        results.append(dict(id=d['id'],frames=d['frames'],unique_pixels=len(unique),first=fingerprints[-d['frames']]['pixel_sha256'][:12],last=h[:12],v1_edges_equal=same))
    trace=trace_check(s)
    put(out/(s+'.pixels.json'),dump(dict(approved_by=None,shots=results,frames=fingerprints,trace=trace)))
    print(s,len(fingerprints),'static',[d['id'] for d in results if d['unique_pixels']==1],trace['head_center_outside'],flush=True)
def comparisons():
    data=[];last=None
    for d in shots:
        with Image.open(png(d['start'])) as im:
            if last is not None:data.append([mae(last,im),prior,d['id']])
            last=im.copy();prior=d['id']
    v=[]
    for a,b in itertools.combinations(groups['S02'],2):
        with Image.open(png(a['start'])) as p,Image.open(png(b['start'])) as q:
            continued=all(i['id'].startswith(('S02-C02-','S02-C03-')) for i in [a,b])
            v.append(dict(a=a['id'],b=b['id'],continued=continued,mae=mae(p,q)))
    return dict(adjacent=sorted(data,key=lambda x:x[0]),S02=sorted(v,key=lambda x:x['mae']))
if __name__=='__main__':
    for s in sys.argv[1:] or scenes:
        while not (out/(s+'.time')).exists():time.sleep(3)
        check_scene(s)