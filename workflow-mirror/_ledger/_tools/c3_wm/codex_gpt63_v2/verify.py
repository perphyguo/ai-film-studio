"""Read-only manifest check and final stdout summary."""
from basis import *
def verify():
    rows=read(out/'SHA256.txt').splitlines()
    found=set()
    for row in rows:
        hashval,size,path=row.split('  ',2)
        f=root/path
        assert f.stat().st_size==int(size) and sha(f)==hashval,path
        found.add(f)
    inventory={f for f in out.rglob('*') if f.is_file() and f!=out/'SHA256.txt'}|set(here.glob('*.py'))|{here/'review.txt'}
    assert len(found)==len(rows) and inventory==found,(inventory-found,found-inventory)
    a=json.loads(read(out/'audit.json'))
    assert a['data_sha256']==sha(source)==digest
    assert a['script_sha256']=={p.name:sha(p) for p in here.glob('*.py')}
    for s in scenes:
        for row in json.loads(read(out/(s+'.pixels.json')))['frames']:
            assert sha(png(row['i']))==row['file_sha256']
    report=root/'_ledger/reviews/CODEX_gpt-6.3-astra_EP01白模动画_v2_回报_v1.md'
    assert sha(out/'SHA256.txt') in read(report) and sha(full) in read(report)
    print('已核验 SHA256.txt',len(rows),'项，逐帧 PNG 与解码时的文件哈希相符。')
    print('产物目录',out)
    for f in sorted(out.glob('*.mp4'))+sorted(out.glob('*.jpg'))+[out/'_shots_codex.json',out/'audit.json',out/'SHA256.txt',report]:
        print(f.name,f.stat().st_size,sha(f))
    print('clips',len(list((out/'clips').glob('*.mp4'))),'PNG',a['png'],'全字段',a['segments_checked'],'视频',a['verified_videos'])
    print('全片',a['videos'][-1])
    print('机位',len(a['cameras']),'组',a['changed_segments'],'段',a['changed_frames'],'帧')
    print('构图',a['composition_gate'],'静帧',a['stills_match'],'DATA',digest)
    print('尚存问题\n'+read(here/'review.txt'))
    print('结构诊断',read(out/'structure.json'))
    for s,tr in a['actual_blender'].items():
        if tr['head_center_outside']:print(s,tr['head_center_outside'])
    print('approved_by: null | spatial_refs | 0 API')
if __name__=='__main__':verify()