# Reapply P3 amendments in memory, including the close-range robe sculpture.
def alter(name,code):
 if name=='interior_kit':
  code=code.replace('sill=1.48','sill=5.5 if i==1 and side==1 else 3.35 if i==2 else 1.48').replace('(-5.37,-3.46,0,2.89)','(-.95,.95,0,2.89)').replace("newdoor(4.415,Y,.01,1.91,2.88,-.35,'内室门')","plain(0,Y,.01,1.90,2.87,'内室轻扉',pi)")
  code=code.replace('gauze if i!=7 or side!=0 else paper','rouge if i==7 and side in (0,2) else moonpaper if i==1 else gauze').replace('newdoor(0,-Y,.012,gap,min(3.57,H-.57)-.024,0,\'前门\')',"""if i==7:plain(0,-Y,.012,gap,2.67,'书斋素扉')
    else:newdoor(0,-Y,.012,gap,min(3.57,H-.57)-.024,1.54 if i==4 else 0,'前门')""")
  code=code.replace('gap=2.4','gap=1.36 if i==7 else 2.4').replace('min(3.57,H-.57)),','(2.7 if i==7 else min(3.57,H-.57))),').replace('win=side in (1,3)','win=i!=7 and side in (1,3)')
 if name=='statues':
  a=code.index('    for sign in (-1,1):\n        ball((sign*.378');b=code.index("    at('金身",a)
  code=code[:a]+read('kasaya').replace('sign<0 and arhat%2==0','(sign<0 and arhat%4 in (0,2)) or (sign>0 and arhat%4 in (2,3))').replace('        if raised:\n            pts=[(-.269','        if raised:\n            pts=[(-.269').replace('        path(pts,rs','        if raised and sign>0:pts=[(-u,v,w) for u,v,w in pts]\n        path(pts,rs').replace('            path([(-.467','            pivot=len(B.v)\n            path([(-.467').replace('        else:\n            path([(sign*.335','            if sign>0:B.v[pivot:]=[(-u,v,w) for u,v,w in B.v[pivot:]]\n        else:\n            path([(sign*.335')+'\n'+code[b:]
  code=code.replace('for j in range(25):','for j in range(0):')
  code=code[:code.index('    table(0,.571')]+"""    shrine()
    s.camera=cam((0,-4.84,1.78),(0,2.15,3.15),14.4)
    cam((-2.28,-4.35,1.72),(.16,2.43,2.824),15.8,'_夜课',night=True)
"""
 if name=='rooms':
  code=code.replace('screen(0,4.24,4.52,3.18,0,teal)','''solid(0,2.96,0,4.1,2.12,.2,walnut)
    solid(0,2.96,.158,4.13,2.15,.042,honey)
    flush('主位台 200mm',.005)
    screen(-3.31,4.42,2.59,2.91,0,teal)''').replace('chair(0,3.36,royal=True)','chair(0,3.36,z=.2,royal=True)').replace('2.82,.843)','2.82,.843,z=.2)').replace('tea(.41,2.52);lamp(-1.06,2.51);scrolls(-.49,2.49,.76,2)',"""bowl(0,2.77,.96,.097,celadon);lamp(-1.06,2.51,.96);scrolls(.83,2.49,.96,2);flush('主案 · 盏心')""")
  code=code.replace('    table(-4.355',"""    global col
    flush('瓶花')
    main=col;col=child(main,'EP15_灵位',True)
    table(-4.355""").replace('drape(0,1.64,1.04,10.23,3.57,rust,.869)','col=main')
  code=code.replace('    table(-1.026',"""    global col
    flush('两班')
    chair(2.8,4.65,-.36,z=.54)
    table(2.8,3.91,1.53,.69,.72,.54);tea(2.8,3.91,1.26);flush('阶上东席')
    main=col;col=child(main,'EP06_修书中案',True)
    table(-1.026""").replace("flush('阶下 · 修书')","flush('阶下 · 修书');col=main")
  code=code[:code.index('    table(.37,.224')]+"""    tokens()
"""+code[code.index('    table(3.421'):]
 return code
exec(compile(read('refine').split('sanctuary();hall()')[0].split("read_text(encoding='utf8'))",1)[1].replace('compile(code,name','compile(alter(name,code),name'),'refine.py','exec'),globals())
def painting(*a):pass
rouge=material('纸 · 淡朱','bb6351','f2a48c','wall',emit=.55)
moonpaper=material('透纸 · 中性','e2e7ee',emit=.28)
units['INT-07']['dims_m']=[5.4,4.8,3.65]
def shrine():
 global col
 main=col
 day=child(main,'STATE_EP01');night=child(main,'STATE_EP04',True)
 for o in list(main.objects):
  if o.type=='LIGHT':
   move(o,day)
   if o.name.startswith('东格'):o.location.z=6.12
 for sign in [-1,1]:
  for j,(u,sz) in enumerate([(3.21,1.32),(5.27,1.02)]):
   x=sign*u;sy=3.48 if j else 2.95
   for z,w,h,m in [(0,2.37,.27,base),(.27,2.18,.13,honey),(.4,2.05,.48,red),(.88,2.32,.126,gold)]:
    if j:solid(x,sy,z,min(1.60,w*.725),2.27,h,m)
    else:solid(sign*3.91,sy,z,1.10,2.27,h,m)
   lathe((x,sy,1.006),[(0,.92),(.13,1.01),(.23,.87)],gilt,40)
   if not j:
    ring((x,3.65,3.44),.84,.042,brass,True,60)
    for k in range(7):
     t=(k-3)*.132
     ball((x+t,2.73,3.87-.36*abs(t)),(.083,.081,.18-.16*abs(t)),gilt)
   flush('胁座')
   statue(x,sy,1.233,sz,-sign*.22,1+j+(2 if sign>0 else 0))
   list(col.objects)[-1].name=('弟子' if j else '胁侍菩萨')+('东' if sign>0 else '西')
 table(0,.571,5.22,1,1.001,m=red)
 for sign in [-1,1]:
  vase(sign*2,.56,1.001);bowl(sign*1.08,.51,1.001,.235,brass)
  for i in range(5):ball((sign*1.08+.12*sin(i*1.257),.51+.12*cos(i*1.257),1.19),.085,honey)
 flush('供花果')
 # Same vessel, independent ash and sticks
 exec('def vessel('+read('common').split('def inc(')[1].split('    for j in (-1,0,1):')[0],globals())
 vessel(0,.566,1.001,1.87)
 rod((0,.566,1.415),(0,.566,1.452),.246,stone,40);flush('案炉与香灰')
 for col,n in [(day,1),(night,3)]:
  for sign in [-1,1]:
   for j in range(n):
    x=sign*(2.26+2.4*j);y=1.23-.61*j;z=3.91-.36*j
    rod((x-.54,y,6.7),(x+.54,y,6.7),.044,brass)
    for d in [-1,1]:
     rod((x+.41*d,y,6.7),(x+.41*d,y,H),.012,brass)
     solid(x+d*.427,y-.029,z,.029,.022,6.7-z,gold)
    solid(x,y,z,.94,.041,6.7-z,teal if j==1 else rust)
    for k in range(4):flower(x,y-.035,z+.38+k*(6.7-z-.66)/3,.19,gold)
    for k in range(19):rod((x+(k-9)*.045,y,z),(x+(k-9)*.045,y,z-.245),.01,gold)
    flush('幡 · '+str(sign*(j+1)))
 col=night
 light('银蓝月 · 唯一主光','AREA',(4.74,-3.83,6.62),5100,'a4ccff',5.6,(-1.7,2,1.73))
 sticks((0,.566,1.448),1.87)
 for j in range(5):
  lathe((0,-.57-.96*j,.02),[(0,.36),(.068,.45),(.12,.448),(.167,.39),(.18,.16)],linen,48)
  for k in range(6):ring((0,-.57-.96*j,.063+.018*k),.436-.003*(k-2)**2,.009,honey)
  flush('中轴蒲团 0.90')
 for sign in [-1,1]:
  for i in range(9):
   for x in [10.07,11.13]:seat(sign*x,-4.12+1.01*i)
  flush('两廊空蒲团')
 table(-7.96,3.84,2.96,1.14,.52)
 for z,w,d,h in [(.52,2.58,.91,.089),(.609,2.41,.864,.611),(1.22,2.61,.982,.077),(1.297,2.42,.833,.118),(1.415,2.211,.671,.081)]:solid(-7.96,3.84,z,w,d,h,honey)
 flush('素木灵柩',.01)
 table(-5.1,.47,3.72,1.22)
 block=read('statues').split('    table(5.26,1.535,2.4,.83)')[1].split("    flush('鼓铎")[0]
 exec('if True:'+block,globals())
 for x in [5.23,5.97]:bar((x,1.648,.76),(x,1.884,1.123),.113,walnut)
 o=flush('鼓铎 · 木鱼 · 钹磬');o.location=(-10.1,-1.07,0)
 for x in [-6.78,-5.78]:
  solid(x,.56,.76,.052,.08,1.56,honey);solid(x,.56,.76,.091,.55,.067,beam)
  rod((x,.56,2.29),(x,.56,2.39),.055,brass)
 solid(-6.28,.56,2.16,1.29,.085,.078,beam)
 for sign in [-1,1]:
  x=-6.28+sign*.205;rod((x,.56,2.19),(x,.56,1.89),.014,cord)
 for j in range(9):
  r=.175+.053*cos(j*pi/2)
  lathe((-6.28+(j-4)*.082,.59,1.68+.086*cos(j*.785)),[(0,r),(.046,r)],bronze,32,(0,-1,0))
 flower(-6.28,.534,1.63,.118,gold)
 flush('云板一架')
 lathe((-5.73,.089,.76),[(0,.092),(.022,.098),(.121,.054),(.143,.02),(.24,.015),(.26,.032),(.31,.005)],brass,32)
 rod((-5.53,.12,.794),(-5.19,.12,.794),.015,gold)
 for a in range(4):
  for sign in [-1,1]:
   path([(-5.36+sign*u,.12+r*cos(a*pi/2),.799+r*sin(a*pi/2)) for u,r in [(.05,0),(.082,.036),(.122,.037),(.164,0)]],.007,gold)
 flush('金刚铃杵')
 col=main
 light_obj=light('金身回光','AREA',(-2,-1.51,4.44),184,'fff1ca',3,(0,2.84,4));move(light_obj,day)
def arhatroom():
 room(11);rug(0,0,3.8,7.13,teal)
 for sign in [-1,1]:
  x=sign*5.19
  solid(x,0,0,2.05,8.91,.617,base);solid(x,0,.617,2.14,8.96,.128,honey)
  for j in range(8):
   y=(j-3.5)*1.096
   # rings sit in the plane of each side wall
   for k in range(48):
    t=k*tau/48;u=t+tau/48
    rod((x+sign*.49,y+.44*cos(t),1.86+.44*sin(t)),(x+sign*.49,y+.44*cos(u),1.86+.44*sin(u)),.016,gold)
   statue(x,y,.746,.612,-sign*(pi/2+.17*sin(j*1.4)),j+1+(8 if sign==1 else 0))
   ob=list(col.objects)[-1];ob.rotation_euler.x=.064*cos(2*j);ob.rotation_euler.y=.055*sin(j)
   ob.scale.z=.618+.052*sin(j*4)
  for j in range(6):seat(sign*3,-2.76+1.09*j)
 table(0,3.54,3.2,.81);inc(0,3.54,.76,1.31)
 for sign in [-1,1]:lamp(sign*1.2,3.54,.76)
 flush('礼案');cam((0,-4.69,1.71),(0,1.24,1.53),13)
local('furniture')
if kind!='window':
 sanctuary()
 if kind=='ritual':
  r=read('ritual').split('    # multi-level lotus petals')[1].split('\nsanctuary()')[0]
  exec('if True:'+r,globals())
  cam((-3.44,-3.216,1.58),(0,2.6,2.29),23,'_香烟')
 else:
  hall();lady();study();law();guest(3);back();small(8);small(9);food();guest(12)
 arhatroom()
 for c in s.collection.children:c.hide_render=c.hide_viewport=not c.name.startswith('INT_01')
else:study()
save_asset('interiors_P3' if kind=='int' else kind)
if kind=='int':
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.endswith('_夜课'))
 for c in bpy.data.collections:
  if c.name.startswith('STATE'):c.hide_viewport=c.hide_render=c.name.endswith('01')
 save_asset('interiors')
