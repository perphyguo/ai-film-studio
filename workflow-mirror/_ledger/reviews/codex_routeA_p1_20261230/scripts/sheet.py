from PIL import Image,ImageDraw,ImageFont,ImageStat
from pathlib import Path
import sys,hashlib
root=Path(__file__).resolve().parents[1]/'out'
names={'EP04_bier':'西廊深处 · 灵柩','detail':'玉簪与斑管','roofs':'崔寓与园墙','EP01':'晨光 · 空炉','EP04':'法会 · 三炷','EP04_axis':'五席与侧廊','EP04_west':'西廊法器与柩','high':'东高窗','EP06':'修书中案','EP15':'灵位开启','tokens':'信物六件','study':'单间书院','rows':'罗汉堂','east':'八尊侧列','front':'正面 · 素纸灯','court':'方丈阶前','run':'厅前至槐','path':'后窗夹道','gate':'素木角门','garden':'湖石香案','west':'西廊纵深','tower':'方丈望塔','overview':'总图'}
def sheet(pref,n,w):
 files=sorted((root/'renders').glob(pref+'*.png'));m=(len(files)+n-1)//n
 if not files:return
 h=w*9//16
 im=Image.new('RGB',((w+14)*n+14,(h+54)*m+84),'#152024');d=ImageDraw.Draw(im)
 font=lambda size:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size)
 d.text((17,16),'普救寺   /   路线 A     P1     '+('室内' if pref=='INT' else '外景')+'    ·    返修验证',font=font(25),fill='#edd4a0')
 d.text((im.width-232,23),'DRAFT     approved_by: null',font=font(14),fill='#c1c9cb')
 for i,f in enumerate(files):
  p=Image.open(f);x=14+i%n*(w+14);y=72+i//n*(h+54)
  im.paste(p.resize((w,h),Image.Resampling.LANCZOS),(x,y))
  code=f.stem[:6];short=f.stem[7:];cap='通寺便门 · 闩闭' if f.stem=='EXT_13_gate' else names.get(short,'正厅常态' if code=='INT_04' else '法堂常态')
  d.text((x,y+h+6),code+'   '+cap,font=font(17),fill='#f9efda')
  d.text((x+w-46,y+h+6),'%02d'% (i+1),font=font(16),fill='#87aea9')
 im.save(root/(pref+'_联系表.jpg'),quality=93,subsampling=0)
for p in ['INT','EXT']:sheet(p,3,int(sys.argv[1]))
