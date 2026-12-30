"""py -3.12 -B -X utf8 gate.py — original B3 functions, no edits to code or actor data."""
import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
out=here.parent/'out'
root=here.parents[3]
assets=here.parents[1]/'codex_routeA_p1_20261230/out'
tools=root/'_ledger/_tools/c3_wm'
sys.path.insert(0,str(tools))
import b3_composition_check as B
D=B.PD
ids=['S01-C01-P1','S04-C18-P3','S05-C07-P1']
def h(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=1,allow_nan=False),encoding='utf8')
def read(p):return json.loads(p.read_text('utf-8-sig'))
def inputs():
    files=[Path(D.__file__),Path(B.__file__),tools/'quat_proxy.py',tools/'codex_gpt63_v2/render_ep01.py',*here.parent.glob('*.md')]
    checks={name:digest for digest,name in (x.split('  ',1) for x in (assets/'SHA256.txt').read_text('utf-8-sig').splitlines())}
    for name in ['pujuesi_interiors_P3.blend','pujuesi_master_P3.blend','pujuesi_window.blend','pujuesi_ritual.blend','manifest.json','几何复测.json','机位静态抽检.json','锚点回写表.json','EP01_87段机位重对表.json']:
        assert h(assets/name)==checks[name]
        files.append(assets/name)
    for name in ['UAL1_Standard.glb','UAL2_Standard.glb','Mannequin_F.glb']:
        files.append(next(f for f in (root/'_ledger/_assets').glob('Quaternius_UAL*_Standard/**/'+name) if f.parent.name=='Unreal-Godot'))
    return {p.relative_to(root).as_posix():h(p) for p in files}
def main():
    assert h(Path(D.__file__))=='00b64faef7d65f98346bb8a87a728390627319fbeb2d97299eb9100263f2011d'
    assert len(D.SEGMENTS)==87 and sum(v['dur'] for v in D.SEGMENTS)==552
    assert all(a.get('z') is not None for d in D.SEGMENTS for a in d['actors'])
    rows=[r for sid in ids for r in B.run(sid) if r['id']==sid]
    assert len(rows)==3
    cnt,flags=B.summarize(rows)
    all_flags=B.summarize(B.run())[1]
    assert flags==[f for f in all_flags if f[0] in ids]
    file=Path(B.write_report(rows,cnt,flags,out))
    gate=read(file)
    gate.update(approved_by=None,credits=0,all_segments_counts={k:sum(f[3]==k for f in all_flags) for k in ('FAIL','REVIEW')},
        DEFAULT_Z=B.DEFAULT_Z,explicit_z={s:sorted(set(a['z'] for d in D.SEGMENTS if d['scene']==s for a in d['actors'])) for s in B.DEFAULT_Z},
        actor_count=sum(len(d['actors']) for d in D.SEGMENTS))
    dump(file,gate)
    dump(out/'inputs.json',dict(approved_by=None,sha256=inputs()))
    for f in flags:print('FLAG',f)
    for row in rows:print(row['id'],row['start'],row['end'] if row['end']!=row['start'] else '=')
if __name__=='__main__':main()
