# Shared lacquer qin from the window close-up
def qin(x,y,z,name):
 src=read('window').split('x0=.654;y0=2.536;z0=.701')[1].split('inc(1.527')[0]
 exec('x0=.654;y0=2.536;z0=.701'+src,globals())
 o=flush(name);o.location=(x-.654,y-2.536,z-.701)
def study():
 global lattice
 hole=.94+(2.3814-.94)*2.5/6;hz=1.62
 if kind=='window':
  ns=globals();ns.update(hole=hole,hz=hz,original_lattice=lattice)
  exec('def lattice('+read('window').split('def lattice(')[1].split('\nstudy()')[0].replace('m!=paper or x<0','m!=rouge or x<0').replace(',paper)',',rouge)'),ns)
 room(7)
 if kind=='window':
  box((hole,-2.4,hz),(.21,.003,.21),rouge);cover=finish('EP10 · 完纸补片')
  cover.hide_viewport=cover.hide_render=True
  s.camera=cam((hole+.024,-2.466,hz+.012),(hole,-2.4,hz),29,'_润纸窥窗');s.camera.data.clip_start=.002
 bed(-1.59,.65);screen(-1.54,2.09,1.62,1.88,0,ash)
 table(.46,1.83,2.32,.727,.701);qin(.46,1.83,.701,'七弦十三徽')
 lamp(-.438,1.842,.701,.7);inc(1.38,1.82,.701,.61);flush('疏灯')
 seat(.45,.996);flush('琴垫')
 table(.34,-.39,1.86,.776);writekit(.412,-.435);flush('笔墨')
 seat(.28,-1.22);flush('蒲席')
 solid(2.125,.69,0,.741,1.05,.531,honey)
 for j in range(13):solid(2.125,.69,.04+j*.04,.758,1.066,.011,beam)
 for y in [.34,1.04]:solid(2.125,y,0,.77,.046,.55,ink)
 ring((2.122,.146,.381),.075,.009,brass,True);flush('藤箱')
 cam((.18,-2.26,1.55),(-.12,1.04,1.06),16)
 cam((-.52,.39,1.32),(.47,1.828,.83),29,'_理琴',night=True)
 cam((.02,.92,1.41),(.74,-2.4,1.49),21,'_前窗')
def tokens():
 table(.42,.12,4.3,1.15);flush('空案')
 cloth=material('月白细麻','d5cfba','fffcf1','wall')
 def panel(points,z,m):
  p=[(x,y,z+.003*sin(x*27+y*18)) for x,y in points]
  B.poly(p,m);path(p,.005,m,7,True)
 def stitch(x,y,z,r,ma):
  for j in range(6):
   a=j*pi/3
   path([(x+r*sin(a+t)*sin(5*t),y+r*cos(a+t)*sin(5*t),z) for t in [i*.0628 for i in range(11)]],.0025,ma,5)
 for j in range(34):
  for k in range(10):
   def pos(i,h):
    x=-1.67+i*.122;y=-.411+h*.105
    return (x,y,.771+.006*sin(15*x+3*y)+.003*cos(y*11))
   B.poly([pos(j,k),pos(j+1,k),pos(j+1,k+1),pos(j,k+1)],teal)
 for y in [-.376,.61]:path([(pos(i,0)[0],y,pos(i,0 if y<0 else 10)[2]+.004) for i in range(35)],.004,linen)
 flush('包袱布')
 x=-1.22
 panel([(x+u,v+.12) for u,v in [(-.199,-.31),(.199,-.31),(.199,.05),(.377,.014),(.399,.217),(.104,.293),(0,.234),(-.104,.293),(-.399,.217),(-.377,.014),(-.199,.05)]],.792,cloth)
 for i in [-1,1]:
  path([(x+i*.097,.413,.801),(x-i*.054,.206,.801),(x-i*.099,-.17,.801)],.011,linen)
 flush('信物 1 · 素白汗衫')
 x=-.52
 panel([(x-.197,.219),(x,.398),(x+.197,.219),(x+.163,-.084),(x,-.168),(x-.163,-.084)],.792,rust)
 for i in [-1,1]:path([(x,.38,.798),(x+i*.081,.487,.798),(x+i*.122,.398,.798),(x+i*.148,.343,.798)],.006,rust)
 stitch(x,.12,.804,.075,gold);flush('信物 2 · 裹肚')
 for x in [-.13,.056]:
  panel([(x-.066,.404),(x+.053,.404),(x+.057,-.022),(x+.167,-.052),(x+.17,-.114),(x+.114,-.158),(x-.061,-.147)],.793,petal)
  for y in [.338,.361]:rod((x-.066,y,.801),(x+.053,y,.801),.006,rose)
  stitch(x,.084,.8,.047,rose)
 flush('信物 3 · 绣袜')
 qin(1.014,.112,.787,'信物 4 · 断纹瑶琴')
 rod((1.925,-.078,.805),(1.925,.259,.805),.006,celadon,16,.015)
 for j in range(5):ball((1.925+.031*sin(j*1.257),.273+.033*cos(j*1.257),.805),(.024,.026,.014),celadon)
 ball((1.925,.274,.816),.019,gold);flush('信物 5 · 玉簪')
 rod((2.212,-.102,.808),(2.212,.319,.808),.023,honey,24)
 for y in [-.088,.098,.306]:rod((2.212,y,.808),(2.212,y+.009,.808),.025,beam,24)
 for j in range(26):ball((2.212+R(-.013,.013),R(-.081,.297),.828),(.005,.011,.003),walnut)
 flush('信物 6 · 斑竹笔管')
 cam((.4,-.51,4.56),(.4,.12,.79),30,'_六件')
