"""Final assembly checks. Run after encode.py and pixels.py."""
from basis import *
from pixels import comparisons
from sheets import page
import subprocess,time
from composition_gate_autorun import run_after_render
from pixel_fp import collect,JS
def get(f):return json.loads(read(f))
def main():
    assert sha(source)==digest
    gate=run_after_render('EP01-v2-final',str(out/'_composition_gate'))
    assert gate and gate==dict(status='PASS',whitebox_flags=0,total_flags=11)
    report=out/'_composition_gate/composition_gate_EP01_v1.json'
    assert all(sha(report)==sha(report.parent/s/report.name) for s in scenes)
    flags=get(report)['flagged']
    assert all(f[0][:3] in ('S02','S03') for f in flags)
    stills={d['file']:d['pixel_sha256'] for d in collect()}
    assert len(stills)==30 and stills=={d['file']:d['pixel_sha256'] for d in get(Path(JS))['rows']}
    put(out/'_shots_codex.json',dump(shots))
    checked=get(out/'_shots_codex.json')
    for a,d in zip(checked,DATA.SEGMENTS,strict=True):
        assert {k:a[k] for k in d}==canonical(d)
        assert a==canonical(byid[a['id']])
    assert len(checked)==87 and all(len(d)==13 for d in DATA.SEGMENTS)
    changes=check_changes()
    refs=compare()
    affected=[i for c in changes.values() for i in c['ids']]
    assert set(affected)==set(refs['v1_differences']) and len(affected)==24
    videos=get(out/'videos.json')
    assert len(videos)==93 and {x['file'] for x in videos}=={f.relative_to(out).as_posix() for f in out.rglob('*.mp4')}
    assert len(list((out/'clips').glob('*.mp4')))==87
    assert {png(i) for i in range(1,4417)}==set((out/'_frames').glob('*.png'))
    frames=[];summary=[];traces={};timing={}
    for s in scenes:
        a=get(out/(s+'.pixels.json'))
        frames.extend(a['frames'])
        summary.extend(a['shots'])
        tr=a['trace']
        traces[s]={k:v for k,v in tr.items() if k!='edges'}
        assert tr['verified_frames']==len(a['frames']) and len(tr['edges'])==len(groups[s])
        start,end=map(float,read(out/(s+'.time')).split())
        timing[s]=dict(start=start,end=end,seconds=end-start,shots=len(groups[s]),frames=len(a['frames']))
    assert [f['i'] for f in frames]==list(range(1,4417))
    assert [a['id'] for a in summary]==[a['id'] for a in shots]
    assert sum(t['verified_frames'] for t in traces.values())==4416
    print('verified',len(frames),'frames',flush=True)
    pages=[page(i) for i in range(4)]
    assert [x for p in pages for x in p['ids']]==list(byid) and len(list(out.glob('*.jpg')))==4
    stats=comparisons()
    cam_match=[a['id'] for a in summary if a['id'] in affected and not any(a['v1_edges_equal'])]
    unchanged=[a['id'] for a in summary if a['id'] not in affected and all(a['v1_edges_equal'])]
    put(out/'differences.json',dump(stats))
    # Validate each shot and scene index against its full presentation range.
    for r in videos:
        f=Path(r['file'])
        if f.parent.name=='clips':group=[byid[f.stem]]
        elif f.name==full.name:group=shots
        else:group=groups[next(s for s in scenes if s in f.name)]
        n=sum(x['frames'] for x in group)
        assert (r['first'],r['last'])==(group[0]['start'],group[-1]['end'])
        assert int(r['nb_frames'])==int(r['nb_read_frames'])==n and float(r['duration'])==n/8
        assert (r['r_frame_rate'],r['avg_frame_rate'],r['width'],r['height'],r['codec_name'],r['pix_fmt'])==('8/1','8/1',640,360,'h264','yuv420p')
    audit=dict(approved_by=None,role='spatial_refs',generation_credits=0,model='gpt-6.3-astra',cli='0.180.0-alpha.5.1',
        data_sha256=digest,script_sha256={p.name:sha(p) for p in sorted(here.glob('*.py'))},
        segments_checked=len(checked),source_fields_per_segment=len(DATA.SEGMENTS[0]),total_duration_s=552.0,
        moves=dict(Counter(d['move'] for d in shots)),segments_with_actors=sum(bool(d['actors']) for d in shots),
        cameras=changes,changed_segments=len(affected),changed_frames=sum(c['frames'] for c in changes.values()),
        pixel_comparison=dict(adjusted_both_different=cam_match,unadjusted_both_equal=unchanged),
        png=dict(decoded=len(frames),missing=0,format='640x360 RGB',crc_verified=True,pixel_hash='sha256(640x360: + RGB)'),
        verified_videos=len(videos),packet_sequence_match=True,shots=summary,
        pages=pages,videos=videos,actual_blender=traces,timing=timing,
        stills_match=len(stills),composition_gate=gate,non_whitebox_flags=flags,reference_comparison=refs,
        static=[a['id'] for a in summary if a['unique_pixels']==1],mae=stats['adjacent'][:10],
        s02_min_non_continuation=next(x for x in stats['S02'] if not x['continued']),
        verification_finished=time.time())
    put(out/'audit.json',dump(audit))
    print('OK',videos[-1]['file'],videos[-1]['nb_read_frames'],videos[-1]['duration'],audit['static'],audit['s02_min_non_continuation'],len(cam_match),len(unchanged))
if __name__=='__main__':main()