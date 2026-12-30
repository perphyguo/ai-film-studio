from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,subprocess
out=Path('out')
clips=['S04-C18-P3','S05-C07-P1']
def grid(files,target,w):
    h=w*9//16
    canvas=Image.new('RGB',(2*w,2*(h+32)),'#202530')
    draw=ImageDraw.Draw(canvas)
    for i,(file,title) in enumerate(files):
        x,y=(i%2)*w,(i//2)*(h+32)
        with Image.open(out/file) as im:canvas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y+32))
        draw.text((x+10,y+5),title,font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18),fill='white')
    canvas.save(out/target)
if __name__=='__main__':
    for sid in clips:
        a=json.loads((out/(sid+'.json')).read_text(encoding='utf8'))
        n=len(a['frames'])
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=nb_read_frames,r_frame_rate,width,height','-of','json',str(out/(sid+'.mp4'))]))['streams'][0]
        assert int(probe['nb_read_frames'])==n and probe['r_frame_rate']=='8/1'
        for k in ['first','last']:
            p=out/(sid+'.'+k+'.png')
            if p.exists():p.rename(out/(sid+'_'+k+'.png'))
    grid([(sid+'_'+k+'.png',sid+'   '+k) for sid in clips for k in ['first','last']],'check.png',400)
    rows=json.loads((out/'candidates.json').read_text())['rows']
    grid([('S01-C01-P1_first.png','P1    35 mm    13.5%    gap 216 mm')]+[('candidate_'+x['name']+'.png',f"{x['name']}    {x['lens']} mm    {x['width']:.1%}    gap {round(x['gap']*1000)} mm") for x in rows],'S01_candidates.png',960)
    with Image.open(out/'S01_candidates.png') as im: im.resize((864,515)).save(out/'preview.png')
