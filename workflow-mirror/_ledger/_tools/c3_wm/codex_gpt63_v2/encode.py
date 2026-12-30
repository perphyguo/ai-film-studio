"""Encode each shot once. Lossless stream concatenation at shot boundaries."""
from basis import *
import subprocess,time
from composition_gate_autorun import run_after_render
def run(args):
    r=subprocess.run(args,capture_output=True)
    if r.returncode or r.stderr:
        print(r.stderr.decode('utf8','replace'),flush=True)
        raise RuntimeError(str(args))
    return r.stdout
def video(path,group,inputs=None):
    count=sum(x['frames'] for x in group)
    if not path.exists():
        cmd=['ffmpeg','-v','error','-xerror','-nostdin','-n']
        if inputs:
            playlist=out/(group[0]['scene'] if len(group)<87 else 'EP01')
            playlist=playlist.with_suffix('.ffconcat')
            put(playlist,'ffconcat version 1.0\n'+''.join(f"file '{x.relative_to(out).as_posix()}'\n" for x in inputs))
            cmd+=['-f','concat','-safe','0','-auto_convert','0','-i',str(playlist),'-c','copy']
        else:
            cmd+=['-framerate','8','-start_number',str(group[0]['start']),'-threads','2','-i',str(out/'_frames/g_%04d.png'),'-frames:v',str(count),'-c:v','libx264','-threads','3','-pix_fmt','yuv420p','-crf','20']
        run(cmd+['-metadata','comment=EP01 v2 | spatial_refs | draft | approved_by: null','-movflags','+faststart',str(path)])
    data=json.loads(run(['ffprobe','-v','error','-threads','2','-count_frames','-show_streams','-show_packets','-show_data_hash','sha256','-show_entries','packet=pts_time,duration_time,data_hash:stream=nb_read_frames,nb_frames,width,height,pix_fmt,codec_name,r_frame_rate,avg_frame_rate,duration,start_time','-of','json',str(path)]))
    obj,=data['streams']
    assert (int(obj['nb_frames']),int(obj['nb_read_frames']),float(obj['duration']),obj['r_frame_rate'],obj['avg_frame_rate'],obj['width'],obj['height'],obj['pix_fmt'],obj['codec_name'],float(obj['start_time']))==(count,count,count/8,'8/1','8/1',640,360,'yuv420p','h264',0.),(path,obj)
    packets=sorted(data['packets'],key=lambda p:float(p['pts_time']))
    assert len(packets)==count and all(float(p['pts_time'])==j/8 and float(p['duration_time'])==.125 for j,p in enumerate(packets))
    hashes=[p['data_hash'] for p in packets]
    return dict(file=path.relative_to(out).as_posix(),first=group[0]['start'],last=group[-1]['end'],**obj,packet_sequence_sha256=hashlib.sha256(''.join(hashes).encode()).hexdigest()),hashes
def main():
    (out/'clips').mkdir(exist_ok=True)
    rows=[]
    allhash=[]
    parts=[]
    for scene,group in groups.items():
        while not (out/(scene+'.time')).exists():time.sleep(3)
        assert sha(source)==digest
        gate=run_after_render('EP01-v2-'+scene,str(out/'_composition_gate'/scene))
        assert gate and gate['status']=='PASS'
        clips=[];hashes=[]
        for x in group:
            path=out/'clips'/(x['id']+'.mp4')
            row,h=video(path,[x])
            clips.append(path);rows.append(row);hashes.extend(h)
            print('OK',path.name,row['nb_read_frames'],flush=True)
        part=out/f'PREVIZ-EP01_GPT63_{scene}_分场白模预演_v2.mp4'
        row,h=video(part,group,clips)
        assert hashes==h,scene
        parts.append(part);rows.append(row);allhash.extend(h)
        print('OK',row,flush=True)
        put(out/(scene+'.probe.json'),dump([r for r in rows if scene in r['file']]))
    row,h=video(full,shots,parts)
    assert h==allhash
    rows.append(row)
    print('OK',row,flush=True)
    assert len(rows)==93
    put(out/'videos.json',dump(rows))
if __name__=='__main__':
    with (out/'encode.log').open('a',encoding='utf8',buffering=1) as log:
        from contextlib import redirect_stdout
        with redirect_stdout(log):
            main()