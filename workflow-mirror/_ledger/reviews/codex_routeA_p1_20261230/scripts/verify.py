"""py -3.12 -B verify.py [seal]. Paths in SHA256.txt resolve from out/."""
import hashlib,json,sys,math,runpy
from pathlib import Path
from PIL import Image,ImageStat
here=Path(__file__).resolve().parent
out=here.parent/'out';reviews=here.parents[1];root=here.parents[3]
report=reviews/'CODEX_路线A_P1_硬伤返修与锚点回写_回报_v1.md'
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads((out/p).read_text(encoding='utf8'))
def checks():
 m=read('manifest.json')
 assert m['approved_by'] is None and m['credits']==0
 for n,sha in m['inputs'].items():assert h(root/n)==sha,n
 src=runpy.run_path(str(root/'_ledger/_tools/c3_wm/ep01_previs_data.py'))['SEGMENTS']
 cam=read('EP01_87段机位重对表.json')
 rows=cam['segments']
 assert len(rows)==len(set(v['id'] for v in rows))==87
 assert sum(v['dur'] for v in rows)==552
 md=(out/'EP01_87段机位重对表.md').read_text(encoding='utf8')
 for a,b in zip(src,rows):
  assert (a['id'],a['dur'])==(b['id'],b['dur']) and ('|'+b['id']+'<br>') in md
  assert b['reason'] and b['risk'] and b['lens']>0
  assert tuple(b['old']['cam'])==a['cam']
  for k in ('cam','tgt','cam_end','tgt_end'):assert len(b[k])==3 and all(map(math.isfinite,b[k]))
  assert [o['char'] for o in b['actors']]==[o['char'] for o in a['actors']]
  for o in b['actors']:assert all(map(math.isfinite,(*o['p0'],*o['p1'],o['yaw0'],o['yaw1'],o['z'])))
 anchor=read('锚点回写表.json');groups=anchor['groups']
 assert len(groups)==5 and sum(len(g['rows']) for g in groups)==71
 md=(out/'锚点回写表.md').read_text(encoding='utf8')
 for g in groups:
  for row in g['rows']:
   assert row['old'] and row['new'] and row['decision'] and ('|'+row['key']+' ') in md
 assert len(m['repairs'])==16 and len(m['assets'])==6 and len(m['units'])==28
 assert len(m['shots'])==30==len(set(o['pixel_sha256'] for o in m['shots']))
 assert len(list(out.glob('*.blend')))==6
 assert len(list((out/'renders').glob('*.png')))==30
 for o in m['shots']:
  with Image.open(out/o['file']) as im:
   assert im.size==(1024,576) and hashlib.sha256(im.tobytes()).hexdigest()==o['pixel_sha256']
   assert ImageStat.Stat(im.convert('L')).stddev[0]>12
 for p in out.glob('*联系表.jpg'):
  with Image.open(p) as im:im.verify()
 print('6 blend | 28 units | 30 unique PNG | 16 fixes | 5 groups / 71 entries | 87 shots / 552.0s | 0 credits')
def inventory():
 files={p.relative_to(out).as_posix():p for p in out.rglob('*') if p.is_file() and p.name!='SHA256.txt' and p.name not in {'codex_stderr_start_20261230_132821.txt','codex_stream_start_20261230_132821.log'}}
 files.update({'../scripts/'+p.name:p for p in here.glob('*.py')})
 files['../../'+report.name]=report
 return files
def seal():
 checks()
 path=out/'SHA256.txt'
 if sys.argv[-1]=='seal':
  path.write_text(''.join(h(p)+'  '+n+'\n' for n,p in sorted(inventory().items())),encoding='utf8')
 d={n:sha for sha,n in (x.split('  ',1) for x in path.read_text(encoding='utf8').splitlines())}
 assert set(d)==set(inventory())
 for n,v in d.items():assert h(out/n)==v,n
 print('SHA-256 VERIFIED',len(d),'/',len(d),' index digest',h(path))
if __name__=='__main__':seal()
