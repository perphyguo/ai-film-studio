"""Compare actual Blender poses and optical axes with DATA on the render clock."""
from basis import *
from collections import defaultdict
def blend(a,b,u):return [x+(y-x)*u for x,y in zip(a,b,strict=True)]
def ranges(numbers):
    pairs=[]
    for n in numbers:
        if not pairs or n!=pairs[-1][1]+1:pairs.append([n,n])
        else:pairs[-1][1]=n
    return pairs
def placement(d,a,t,u):
    if d['scene']=='S02':
        left,right=next(s[-1] for s in DATA.S02_V3 if s[0]==d['id'])
        x=left+(right-left)*(max(0,2*u-1) if a['phase'] or d['id']=='S02-C07-P1' else u)
        pos=[x,0,1.52-.539*1.78/1.829] if a['char']=='张生' else [x-.88,-.78,.69]
        return pos,-90
    pos=blend(a['p0'],a['p1'],u)+[a['z'] or 0]
    if a.get('yaw_keys'):
        for (k,p),(l,q) in zip(a['yaw_keys'],a['yaw_keys'][1:]):
            if k<=u<=l:return pos,DATA.qyaw(p+(q-p)*(u-k)/(l-k))
    return pos,a['yaw0']+math.remainder(a['yaw1']-a['yaw0'],360)*u
def trace_check(scene):
    log=read(out/(scene+'.log'))
    assert digest in log and 'Blender quit' in log and 'Traceback' not in log
    data=[json.loads(line) for line in read(out/(scene+'.jsonl')).splitlines()]
    group=groups[scene]
    expect=list(range(group[0]['start'],group[-1]['end']+1))
    assert [r['i'] for r in data]==expect
    assert [int(v) for v in re.findall(r"Saved: .*g_(\d{4})\.png",log)]==expect
    assert re.findall(r'^DONE (\S+)',log,re.M)==[d['id'] for d in group]
    misses=defaultdict(list)
    err=Counter()
    num=0;dolly={};edges={}
    for r in data:
        d=byid[r['id']]
        i=r['i']
        assert d['start']<=i<=d['end'] and d['lens']==r['lens']
        k=i-d['start'];u=k/(d['frames']-1);t=k/8
        v=t/d['dur'] if d['move']=='drift_y' else (3-2*u)*u*u
        pos=blend(d['cam'],d['cam_end'] or d['cam'],v)
        tgt=blend(d['tgt'],d['tgt_end'] or d['tgt'],v)
        axis=[(b-a)/math.dist(pos,tgt) for a,b in zip(pos,tgt)]
        errors=dict(cam_m=math.dist(pos,r['cam']),target_m=math.dist(tgt,r['tgt']),axis_vector=math.dist(axis,r['axis']))
        for k1,e in errors.items():
            err[k1]=max(err[k1],e)
            assert e<1e-5,(i,k1,e)
        if i in [d['start'],d['end']]:
            edge=edges.setdefault(d['id'],[])
            edge.append({p:r[p] for p in ['i','cam','tgt','lens']})
            if len(edge)==2 and d['move'].startswith('dolly'):dolly[d['id']]=math.dist(edge[0]['cam'],edge[1]['cam'])
        for a,b in zip(d['actors'],r['actors'],strict=True):
            action=a['alt_action'] if a['phase'] and t<a['phase'] else a['action']
            assert b['char']==a['char'] and b['action']==action and b['bone']
            root0,yaw=placement(d,a,t,u)
            dr=math.dist(root0,b['root'])
            da=abs(math.remainder(yaw-b['yaw'],360))
            assert dr<1e-5 and da<1e-4,(i,dr,da)
            err['actor_m']=max(err['actor_m'],dr)
            err['yaw_deg']=max(err['yaw_deg'],da)
            num+=1
            if not b['uv'] or any(j<0 or j>1 for j in b['uv']):
                misses[d['id']+' '+a['char']].append(i)
    return dict(scene=scene,verified_frames=len(data),verified_actor_frames=num,max_error=dict(err),dolly_m=dolly,head_center_outside={k:ranges(v) for k,v in misses.items()},edges=edges)
if __name__=='__main__':
    for s in sys.argv[1:] or scenes:
        info=trace_check(s)
        print(dump({k:v for k,v in info.items() if k!='edges'}))