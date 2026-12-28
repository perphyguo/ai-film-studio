def dress(f,p,B,stand):
 # torso coordinate along spine
 m='coral' if f else 'jade';e='silk' if f else 'pine';d='sash' if f else 'teal'
 L=.516 if f else .462
 def local(x,y,z):return p+B@V((x,y,z*L))
 def drape(n,c,profile,amount=.004,count=13):
  rings=[]
  for z,x,y in profile:
   ring=[]
   for a in angles(80):
    dr=amount*(.7*sin(count*a+z)+.37*sin((count+4)*a+2*z))
    ring.append(local((x+dr)*sin(a),-(y+dr)*cos(a),z))
   rings.append(ring)
  loft(n,c,rings)
 dims=[(.22,.127,.095),(.25,.135,.105),(.293,.124,.096),(.41,.126,.097),(.64,.154,.119),(.745,.157,.116),(.828,.159,.094),(.901,.146,.074),(.945,.096,.064),(.984,.061,.047)]
 drape('短襦' if f else '交领短褐',m,dims)
 drape('中衣领','ivory',[(.89,.065,.069),(.963,.061,.064),(.989,.056,.054)],.001)
 def front(x,t):
  rx,ry=[np.interp(t,[g[0] for g in dims],[g[i] for g in dims]) for i in (1,2)]
  return -ry*sqrt(max(.24,1-(x/rx)**2))
 for s in (1,-1):
  line=[(.042,.965),(.04,.935),(.036,.852),(.003,.732),(-.042,.597),(-.091,.458),(-.113,.37)]
  if s==1:line=line[:4]+[(-.003,.716)]
  points=spline([(x*s,0,t) for x,t in line])
  def tape(n,c,a,b,depth):
   rings=[]
   for q in points:
    rr=[]
    for dx,dh in ((a,0),((a+b)/2,.003),(b,0),(b,-.006),(a,-.006)):
     x=q.x+s*dx;t=q.z
     rr.append(local(x,front(x,t)-depth-dh,t))
    rings.append(rr)
   loft(n,c,rings)
  tape('白交领','white',-.022,.001,.009 if s==1 else .015)
  tape('缘襟',e if f else d,-.005,.03,.014 if s==1 else .02)
  tape('压线','ivory' if f else 'pine',.022,.026,.019 if s==1 else .025)
 for t in [.55,.64]:
  x=(.738-t)*.327
  ell('襟扣',d,local(x,front(x,t)-.028,t),(.009,.006,.007),B,12)
 drape('腰封',d,[(.235,.138,.111),(.243,.143,.116),(.375,.142,.115),(.393,.14,.11)],.001)
 for t in [.25,.362]:
  drape('束带',e,[(t,.145,.117),(t+.014,.145,.117)],.0008)
 if f:
  knot=local(.034,-.114,.312)
  for s in [-1,1]:
   ell('绦环','silk',knot+B@V((s*.035,0,.0)),(.041,.016,.019),B@rot(s*22,'Y'))
  ell('结子','sash',knot,(.021,.023,.022),B)
  def skirt(z,w,a,o):
   frac=min(1,max(0,z/(p.z+.101)))
   center=V((p.x,p.y,z))+o*(B@Z-Z)
   return [center+rot(17)@V(((w+(.004+.01*(1-frac))*cos(22*t+z))*cos(t),(a+.011*cos(22*t+z))*sin(t),.008*sin(8*t)*(1-frac))) for t in angles(132)]
  profile=[(.018,.273,.24,0),(.048,.275,.24,0),(.101,.264,.226,0),(.24,.236,.207,0),(.56,.196,.166,0),(p.z-.12,.179,.151,0),(p.z+.024,.166,.135,.047),(p.z+.128,.127,.101,.131)]
  loft('象牙褶裙','ivory',[skirt(*row) for row in profile[:-2]]+[[p+B@rot(17-[76,78,116,0][P-1])@V(((w+.004*cos(22*t))*cos(t),(a+.004*cos(22*t))*sin(t),z)) for t in angles(132)] for z,w,a in [(.013,.169,.138),(.083,.154,.129),(.142,.124,.094)]])
  loft('裙襕','white',[skirt(z,.277-(z-.05)*.2,.244-(z-.05)*.22,0) for z in (.058,.082)])
  for s in (-1,1):
   pts=spline([knot,knot+.04*s*X-.091*Z,p+V((.134,-.099+s*.028,-.038)),p+V((.154+s*.022,-.106+s*.024,-.18)),p+V((.175+s*.022,-.121+s*.032,-.328+s*.044))])
   if P>=3:pts=spline([knot,knot+X*s*.029-.08*Z,p+V((.159+s*.025,.061,-.06) if P==3 else (.035+s*.033,-.169,-.06)),p+V((.224+s*.018,.069,-.323+s*.038) if P==3 else (.005+s*.041,-.208,-.32+s*.055))])
   loft('垂绦','silk',[oval(q,.015,.004,rot(48),12) for q in pts])
 else:
  if stand:drape('袍摆',m,[(-.391,.206,.143),(-.356,.205,.14),(.03,.171,.13),(.23,.14,.113)])
  else:drape('下摆',m,[(-.164,.166,.123),(-.116,.183,.148),(.087,.169,.139),(.26,.139,.111)])
  ell('带扣','gold',local(0,-.122,.308),(.027,.006,.015),B)
def leg(f,s,p,k,a,F,stand):
 if not f:
  d=k-p
  def section(n,m,d1,d2,profile,fold):
   rings=[];R=frame(d2-d1)
   for t,w in profile:
    ring=[]
    for u in angles(42):
     r=w+fold*cos(9*u+3*t)
     ring.append(mix(d1,d2,t)+R@V((r*cos(u),r*sin(u),0)))
    rings.append(ring)
   loft(n,m,rings)
  section('裤管','pant',p,k,[(0,.079),(.41,.084),(.82,.073),(.9,.057),(1,.048),(1.106,.039)],.003)
  if not stand:
   section('袍前幅','jade',p,k,[(.03,.103),(.31,.1),(.53,.091),(.68,.093)],.004)
   section('袍边','teal',p,k,[(.638,.097),(.683,.097)],.003)
  section('膝下','pant',k,a,([(-.19,.07),(-.089,.073)] if stand else [(-.196,.021),(-.157,.051),(-.096,.068)])+[(.026,.079),(.26,.084),(.51,.075),(.6,.079),(.628,.071),(.688,.069),(.724,.057),(.95,.04)],.003)
  section('绑腿','teal',k,a,[(.65,.078),(.72,.07),(1,.049)],.001)
  for t in [.72,.82,.92]:section('绑带','pine',k,a,[(t,.073-(t-.72)*.071),(t+.035,.072-(t-.72)*.071)],.001)
 center=V((a.x,a.y,0))
 for n,m,rows in [('鞋底','base',[(0,.046,.11,.05),(.018,.05,.118,.052)]),('布鞋','dark' if f else 'ink',[(.015,.051,.119,.052),(.048,.051,.115,.052),(.062,.047,.104,.049),(.079,.045,.069,.016),(.103,.04,.052,.0)])]:
  loft(n,m,[oval(center+F@V((0,-o,h)),x,y,F) for h,x,y,o in rows])
def elbow(q,w,pole):
 length=(w-q).length
 return mix(q,w,.516)+ortho(pole,unit(w-q))*sqrt(max(.003,.271**2-length**2/4))
def sleeve(f,s,q,e,w):
 m='coral' if f else 'jade';edge='silk' if f else 'teal'
 c=1 if f else .895
 u=unit(e-q);v=unit(w-e)
 pts=[q-u*.053,q-u*.029,q,mix(q,e,.24),mix(q,e,.58),mix(q,e,.81),e-.019*u+.012*v,e+.043*v,mix(e,w,.36),mix(e,w,.63),mix(e,w,.737),mix(e,w,.796),mix(e,w,.847),mix(e,w,.902),w]
 width=[.024,.059,.076,.079,.074,.076,.078,.076,.071,.063,.067,.058,.06,.05,.043]
 phi=frame(u).col[0].copy()
 rings=[]
 for i,(p,r) in enumerate(zip(pts,width)):
  R=frame(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)],phi);phi=R.col[0].copy()
  ring=[]
  for t in angles(40):
   dr=c*r+.003*cos(7*t+i*.63)
   ring.append(p+R@V((dr*cos(t),dr*sin(t),0))-Z*(.017 if f else .009)*sin(pi*i/14))
  rings.append(ring)
 for j in range(2):
  rings=[rings[0]]+[[.25*(u+w)+.50*v for u,v,w in zip(a,b,c)] for a,b,c in zip(rings,rings[1:],rings[2:])]+[rings[-1]]
 loft('襦袖' if f else '窄袖',m,rings)
 R=frame(v)
 for n,mat,t,b,r in [('护腕',edge,-.06,-.006,.061),('袖缘','ivory' if f else 'pine',-.014,.002,.05),('滚边',edge,-.063,-.053,.065)]:
  loft(n,mat,[oval(w+v*l,c*(r+o),c*(r+o),R) for l,o in [(t,.002),(b,0)]])





