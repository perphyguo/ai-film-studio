def build_props():
 global props,bag
 props=group('02 • 凳与行装')
 cx,cy=.415,.068
 for j in (-1,0,1):
  box('凳面拼板','oak',(cx,cy+.094*j,.35),(.932,.093,.04),.005)
 for s in [-1,1]:
  box('攒边','wood',(cx,cy+s*.16,.345),(1.025,.043,.05),.006)
  box('抹头','wood',(cx+s*.488,cy,.345),(.046,.28,.05),.006)
  box('束腰','dark',(cx,cy+s*.136,.312),(.937,.039,.025),.003)
  box('牙板','wood',(cx,cy+s*.139,.279),(.91,.042,.052),.004)
  box('长枨','oak',(cx,cy+s*.139,.122),(.91,.03,.035),.004)
  box('短枨','wood',(cx+s*.435,cy,.092),(.034,.29,.04))
  box('短牙板','wood',(cx+s*.435,cy,.274),(.04,.29,.085))
  for t in [-1,1]:
   p=V((cx+s*.434,cy+t*.139,0))
   box('四足','wood',p+.16*Z,(.062,.061,.32),.006)
   box('足端','dark',p+.019*Z,(.065,.064,.038),.005)
   rail('牙头','wood',p+.191*Z,p-s*.116*X+.274*Z,.042,.04)
 B=V((.653,.025,.369))
 rings=[]
 for z,r in [(0,.76),(.009,.93),(.028,.998),(.071,1.025),(.12,.96),(.151,.81),(.176,.54),(.187,.285),(.19,.14)]:
  ring=[]
  for a in angles(84):
   rr=r*(1+(.022+z*.24)*sin(11*a+z*7)+.034*sin(5*a-z*10))
   ring.append(B+V((.19*rr*cos(a),.15*rr*sin(a),z*(1+.06*sin(4*a+z*7)))))
  rings.append(ring)
 loft('麻布包袱','ivory',rings)
 for s in [-1,1]:
  path=[B+V((s*x,y,z)) for x,y,z in [(.161,-.083,.034),(.153,-.096,.104),(.103,-.081,.147),(.032,-.028,.19),(.0,.0,.215),(-.04,.033,.239),(-.08,.061,.256),(-.111,.076,.224)]]
  rings=[]
  for i,p in enumerate(path):
   R=frame(path[min(7,i+1)]-path[max(0,i-1)],Y)
   rings.append(oval(p,[.018,.051,.061,.031,.024,.023,.033,.004][i],.012 if i<6 else .008,R))
  loft('包布系带','white',rings)
 ell('袱结','ivory',B+.211*Z,(.042,.036,.032))
 # pear twig through knot
 P=B+V((.0,-.02,.213))
 def branch(points,w):
  pts=spline([P+V(pt) for pt in points]);tube('梨枝','dark',pts,np.linspace(w,.0013,len(pts)),9)
  return pts
 stem=branch([(-.062,-.046,-.035),(.05,.017,.033),(.135,.01,.054),(.201,-.001,.131),(.23,.014,.193),(.282,.008,.22)],.006)
 tips=[stem[-1],stem[16],stem[20]]
 for start,end in [((.135,.01,.054),(.24,-.022,.07)),((.201,-.001,.131),(.156,.016,.193)),((.23,.014,.193),(.241,.04,.253)),((.05,.017,.033),(.098,-.018,.112))]:
  tip=branch([start,tuple(mix(V(start),V(end),.43)+V((.007,0,.01))),end],.003)
  tips.extend([tip[-1],tip[5]])
  ell('嫩叶','leaf',tip[4]+.013*X,(.024,.008,.004),rot(25,'Y')@rot(58,'X'),12)
 for j,p in enumerate(tips):
  R=rot(j*64%95-47)@rot(54+19*sin(9*j),'X')
  if j in (3,6,9):
   ell('花苞','white',p,(.008,.008,.012),R,12);continue
  for a in angles(5):
   W=R@rot(a*180/pi+12*j)@rot(-21,'Y')
   ell('白梨瓣','white',p+.012*(W@X),(.013,.009,.0038),W,12)
  ell('蕊心','gold',p+.005*(R@Z),(.007,.007,.006),R,12)
 bag=flush()['麻布包袱']

