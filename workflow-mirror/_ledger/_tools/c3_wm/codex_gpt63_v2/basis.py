"""Read current source directly. Historical material is used only for comparison."""
import sys, json, hashlib, ast, math, re
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import ep01_previs_data as DATA
root=here.parents[3]
base=root/'00_全剧/drafts/C3_场景与道具/previz_EP01'
out=base/'EP01_gpt63_astra_白模动画_v2'
old=base/'EP01_gpt63_astra_白模动画_v1'
ref=base/'EP01_全片白模动态预演'
full=out/'PREVIZ-EP01_GPT63_Astra_白模动态预演_552s_v2.mp4'
def read(f):return f.read_text(encoding='utf-8-sig')
def dump(data):return json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)
def sha(f):
    with f.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def png(i):return out/'_frames'/f'g_{i:04}.png'
def put(f,s):
    assert f.is_relative_to(out) or f==root/'_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_v2_回报_v1.md'
    f.write_text(s,encoding='utf8')
def canonical(d):return json.loads(dump(d))
source=Path(DATA.__file__)
digest=sha(source)
assert digest=='dec05b943fa1979468e587f407c22a5cf1cd68ff4c33efc6cb637b9684885870'
assert (DATA.W,DATA.H,DATA.FPS)==(640,360,8)
shots=[]
i=1
for d in DATA.SEGMENTS:
    n=round(d['dur']*DATA.FPS)
    assert n/8==d['dur']
    shots.append(dict(d,start=i,end=i+n-1,frames=n,actor_count=len(d['actors'])))
    i+=n
assert i==4417 and len(shots)==len({a['id'] for a in shots})==87
scenes=sorted({a['scene'] for a in shots})
byid={a['id']:a for a in shots}
groups={s:[a for a in shots if a['scene']==s] for s in scenes}
assert sum(groups.values(),[])==shots
def check_changes():
    spec={
        'T6_M4':((4.23,-2.18,2.66),(-5.51,-4.41,2.30)),
        'T6_M4B':((-.16,-2.68,2.42),(-10.09,-3.71,1.86)),
        'T6_S04_18P3':((-1.07,-2.24,2.50),(-11.06,-2.18,2.11)),
        'T6_M2':((.77,-1.52,2.55),(-9.17,-2.22,1.83)),
        'T6_S04_04':((2.06,-32.92,1.54),(.74,-23.10,.17)),
        'T6_S05_02':((4.40,-1.15,3.07),(-4.23,-5.95,1.51))}
    result={}
    tree=ast.parse(read(source))
    for name in [*spec,'CAM_A','CAM_D','CAM_E','CAM_F']:
        cam,tgt,lens=getattr(DATA,name)
        if name in spec:assert (cam,tgt)==spec[name]
        else:assert tgt[2]==(1.30 if name=='CAM_A' else 1.20)
        ids=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call) and getattr(n.func,'id','')=='S'
             and any(isinstance(z,ast.Starred) and getattr(z.value,'id','')==name for z in n.args)]
        assert ids and all(tuple(byid[x][k] for k in ('cam','tgt','lens'))==(cam,tgt,lens) for x in ids)
        result[name]=dict(cam=cam,tgt=tgt,lens=lens,ids=ids,frames=sum(byid[x]['frames'] for x in ids))
    assert result['T6_S04_18P3']['ids']==['S04-C18-P3']
    d=byid['S05-C06-P1']
    length=math.dist(d['cam'],d['cam_end'])
    assert d['cam_end']==(3.8,-1.49,2.96) and d['move']=='dolly_push' and d['tgt_end']==d['tgt'] and round(length,2)==.70
    result['T6_S05_02'].update(cam_end=d['cam_end'],distance_m=length)
    return result
def compare():
    draft=root/'EP01/drafts'
    docs={k:'\n'.join(read(f) for f in sorted(draft.glob(k+'*.md'))) for k in ['B3_调度_v1','B4_摄影_v1','D2_两级分镜转换表_v1','D3_提示词包']}
    table=read(ref/'EP01_摄影运镜调度总表.md')
    rows={line.split('|')[1].strip():[v.strip() for v in line.split('|')[1:-1]] for line in table.splitlines() if line.startswith('| S0')}
    counts={k:sum(x in v for x in (scenes if k.startswith('B') else byid)) for k,v in docs.items()}
    counts['摄影总表']=sum(x in rows for x in byid)
    diffs={}
    historical={}
    for a,b in zip(shots,json.loads(read(old/'_shots_codex.json')),strict=True):
        sid=a['id']
        assert sid==b['id']
        changes=[k for k,v in canonical(a).items() if b.get(k)!=v]
        if changes:diffs[sid]=changes
        cells=rows[sid]
        mismatches=[]
        for k,j in [('cam',5),('tgt',7),('cam_end',6)]:
            if a[k]!=None and ('('+','.join(f'{v:.2f}' for v in a[k])+')')!=cells[j]:mismatches.append(k)
        if float(cells[1])!=a['dur'] or cells[3]!=str(a['lens'])+'mm':mismatches.append('duration/lens')
        if a['move'].startswith('dolly') and f"{math.dist(a['cam'],a['cam_end']):.2f}" not in cells[4]:mismatches.append(cells[4])
        if mismatches:historical[sid]=mismatches
    return dict(doc_hits=counts,table_differences=historical,v1_differences=diffs)
if __name__=='__main__':
    print(dump(check_changes()))
    print(dump(compare()))