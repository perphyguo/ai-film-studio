def coiffure(f,A,H):
 # H at atlanto-occipital joint. Local anterior = -Y, origin below ears.
 def q(x,y,z):return A+H@V((x,y,z))
 for s in (-1,1):
  ell('眼球','ivory',q(s*.030,-(.068 if f else .081),.106 if f else .112),(.013,.012,.012),H)
  ell('瞳','hair',q(s*.030+(.001 if f else -.001),-(.079 if f else .092),.105 if f else .113),(.005,.002,.005),H,16)
 # dome follows brow at front and drops towards nape
 rings=[]
 for j in range(21):
  ring=[]
  for a in angles(72):
   tilt=.49*cos(a)+.23*cos(2*a)-.13-.037*cos(6*a)
   t=tilt+(pi*.498-tilt)*j/20
   ring.append(q(.091*sin(a)*cos(t),.006-(.112 if f else .113)*cos(a)*cos(t),.117+(.103 if f else .116)*sin(t)))
  rings.append(ring)
 loft('束发','ink',rings)
 for s in (-1,1):
  ell('鬓角','ink',q(s*.069,-.013,.116),(.017,.051,.065),H@rot(-22,'X'))
  if f:
   ell('垂鬟','hair',q(s*.083,.039,.15),(.045,.069,.065),H@rot(-s*22,'Y'))
   ell('双丫','ink',q(s*.079,.025,.211),(.046,.047,.051),H@rot(s*21,'Y'),28)
   ell('缠绢','sash',q(s*.079,.025,.195),(.048,.049,.018),H@rot(s*23,'Y'))
   for a in angles(5):
    ell('髻花','white',q(s*(.116+.01*cos(a)),.001,.198+.01*sin(a)),(.007,.009,.008),H,12)
   ell('花心','gold',q(s*.116,-.007,.198),(.007,.007,.007),H,12)
   tube('耳坠','gold',[q(s*.078,0,.067),q(s*.079,0,.043)],.0016)
   ell('坠珠','white',q(s*.079,0,.04),(.006,.006,.009),H,12)
   # binding tails hang with gravity
   tip=q(s*.104,.066,.17)
   loft('发带','sash',[oval(tip+H@V((.011*s*sin(t*4),t*.055,.0))-Z*(t*.231),.012*(1-.17*t),.0028,rot(t*76),10) for t in [i/18 for i in range(19)]])
  else:
   tube('束发纹','hair',spline([q(.079*s,-.024,.144),q(.086*s,.025,.129),q(.069*s,.082,.131),q(.043*s,.093,.176),q(.02*s,.065,.211)]),.005)
 if not f:
  lathe('束髻','teal',q(0,.036,.214),[(0,.036),(.018,.04),(.034,.038)],32,H)
  lathe('发绳','pine',q(0,.036,.223),[(0,.041),(.004,.041)],32,H)
  ell('扁髻','ink',q(0,.036,.257),(.057,.05,.032),H,28)



