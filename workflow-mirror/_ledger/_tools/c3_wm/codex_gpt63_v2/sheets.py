"""Place unaltered 16:9 start and end thumbnails in timeline order."""
from basis import *
from PIL import Image,ImageDraw,ImageFont
def font(n,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if bold else '')+'.ttc',n)
def page(index):
    batch=shots[index*22:index*22+22]
    changes=compare()['v1_differences']
    W,H=2240,1632
    paper='#111a22';white='#f4f1e8';gold='#f2c380';muted='#9fb5c1';aqua='#8ad1ca'
    sheet=Image.new('RGB',(W,H),paper)
    draw=ImageDraw.Draw(sheet)
    title=font(35,True);head=font(20,True);body=font(18);small=font(16)
    def txt(x,y,s,f,c=white,anchor='lt'):
        draw.text((x,y),s,font=f,fill=c,anchor=anchor)
    txt(35,29,'西厢记    /    EP01    佛殿惊艳',title)
    txt(625,39,'白模动态预演   V2      ·      首帧    →    尾帧',head,gold)
    txt(2204,35,f'{index*22+1:02} – {index*22+len(batch):02}   /   87 镜           {index+1:02}  /  04',head,muted,'rt')
    draw.line((36,87,W-36,87),fill='#44545f',width=2)
    for j,d in enumerate(batch):
        x=36+546*(j%4);y=112+242*(j//4)
        changed=d['id'] in changes
        txt(x,y,d['id'],head,gold if changed else aqua)
        label=d['scale']
        txt(x+528,y+1,label,body if draw.textlength(label,font=body)<366 else small,white,'rt')
        for c,k in enumerate(('start','end')):
            with Image.open(png(d[k])) as im:
                sheet.paste(im.resize((264,148),Image.Resampling.LANCZOS),(x+264*c,y+33))
        draw.line((x+264,y+33,x+264,y+180),fill=paper,width=2)
        move={'fixed':'固定','drift_y':'横移 0.15 m/s','dolly_push':'缓推 0.70 m','dolly_eye':'缓推 0.18 m'}[d['move']]
        txt(x,y+194,f"{d['lens']} mm     {move}     {d['dur']:g} s",body,muted)
        txt(x+528,y+194,f"{d['start']:04} – {d['end']:04}",body,muted,'rt')
    draw.line((36,1565,W-36,1565),fill='#44545f',width=2)
    txt(36,1586,'草稿     /     仅供空间与调度参考',body,white)
    txt(760,1586,'金色镜号表示与 v1 相比有调整',body,gold)
    txt(W-36,1586,'640 × 360      /      8 fps      /      552.0 s',body,muted,'rt')
    dst=out/f'PREVIZ-EP01_GPT63_全87镜首尾联系表_{index+1}_v2.jpg'
    sheet.save(dst,quality=95,subsampling=0)
    with Image.open(dst) as im:
        im.load();assert im.size==(W,H)
    return dict(file=dst.name,ids=[a['id'] for a in batch])
if __name__=='__main__':
    for idx in (sys.argv[1:] or [1,2,3,4]):
        print(page(int(idx)-1))