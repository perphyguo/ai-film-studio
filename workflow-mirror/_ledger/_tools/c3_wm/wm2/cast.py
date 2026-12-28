module('head');module('cloth')
def bvh(objects):
 v=[];faces=[]
 for obj in objects:
  i=len(v);v.extend(q.co[:] for q in obj.data.vertices);faces.extend([tuple(i+k for k in q.vertices) for q in obj.data.polygons])
 return BVHTree.FromPolygons(v,faces)
def digits(s,p,d,n,target=None,note=None):
 # projecting distal pads individually onto the performed costume
 n=unit(n);d=ortho(unit(d),n);u=d.cross(n)
 def surface(q):
  if target:
   hit,normal,idx,dist=target.ray_cast(q+n*.095,-n,.166)
   if hit is not None:return hit
  return q
 p=surface(V(p))
 def pt(x,y,z=0):return p+u*x+d*y+n*z
 w=pt(0,-.07,.024)
 loft('手掌','skin',[oval(pt(0,t,z),a,b,axes(u,d.cross(u),d),20) for t,a,b,z in [(-.107,.028,.025,.026),(-.064,.024,.019,.022),(-.035,.031,.02,.019),(-.006,.035,.017,.017),(.014,.031,.012,.015),(.022,.023,.006,.013)]])
 if note:
  contacts.setdefault(str(P),[]).append([note,list(p),list(w)])
 for j,L in enumerate([.051,.066,.075,.068]):
  x=s*(j-1.5)*.016
  path=[pt(x*.89,.001,.017)]
  for k,t in enumerate([.26,.6,.84,1]):
   q=pt(x*(1+.24*t),.008+t*L)
   z=[.014,.009,.006,.005][k] if target else [.016,.011,.001,-.009][k]
   path.append(surface(q)+z*n)
  tube('手指','skin',path,[.009,.0087,.008,.007,.005],12)
  ell('手指','skin',path[-1],(.0054,.0054,.0054),N=10)
 path=[pt(s*.017,-.04,.019),pt(s*.034,-.032,.017),pt(s*.044,-.012,.011),pt(s*.047,.008,.006)]
 tube('拇指','skin',path,[.016,.014,.011,.008]);ell('拇指','skin',path[-1],(.008,.008,.008),N=12)
 return w,d
def fk(f,p,B,A,H,legs,arms,stand):
 macro='asian-female-young' if f else 'asian-male-young'
 assert os.path.isfile(os.path.join(mpfb_proxy.MACRO_DIR,macro+'.target.gz'))
 me=mpfb_proxy._load_base(macro)
 body=object3(tag+'MPFB '+macro,me)
 me.materials.append(mats['skin'])
 zv=[q.co.z for q in me.vertices];h=(wm_lib.HEIGHTS['红娘'] if f else 1.50)/(max(zv)-min(zv))
 zneck=.867 if f else .86;yn=.033 if f else .024
 base=V((0,-yn,zneck))
 sh=1.56 if f else 1.50-(.99349642-zneck)*h*1.075
 L=(A-p).length
 R={};G={}
 def seg(a,b,c,d,scale):
  r=(b-a).rotation_difference(d-c).to_matrix()
  return lambda v:c+(r@(v-a))*scale
 for s in [-1,1]:
  j,k,a,F=legs[s];q,e,w,D=arms[s]
  j0=V((s*.053,-.012,.533));k0=V((s*.088,-.01,.275));a0=V((s*.104,-.004,.055))
  q0=V((s*.101,-.004,.802));e0=V((s*.197,-.011,.684));w0=V((s*.255,-.102,.61))
  G[s]=[seg(j0,k0,j,k,h),seg(k0,a0,k,a,h),lambda v,a=a,a0=a0,F=F:a+F@((v-a0)*h)]
  R[s]=[seg(q0,e0,q,e,h),seg(e0,w0,e,w,h),seg(w0,w0+V((s*.039,-.07,-.06)),w,w+D,h)]
 skin=[]
 sm=mpfb_proxy._smooth
 for i,q in enumerate(me.vertices):
  v=V((q.co.x,-q.co.y,q.co.z));x,y,z=v;s=1 if x>0 else -1
  ax=abs(x)
  head=A+H@((v-base)*h*(1 if f else 1.075))
  if P!=4 and -y>.072 and ax<.021:
   lip=(.89 if f else .888)
   head+=H@Z*((.0048 if P==2 else .003)*math.exp(-((z-lip)/.007)**2-((ax-.012)/.007)**2))
  spine=p+B@V((x*h*(.945 if f else .88),(y+.016)*h*.91,(z-.533)*L/(zneck-.533)))
  co=spine.lerp(head,sm(.82,zneck,z))
  if z>.828:skin.append(i)
  if z<.84 and ax>.08:
   u,l,r=R[s]
   arm=u(v).lerp(l(v),sm(.17,.219,ax)).lerp(r(v),sm(.066,.13,-y)*sm(.213,.253,ax))
   co=co.lerp(arm,sm(.081,.125,ax)*sm(.475,.545,z))
  if z<.58:
   u,l,r=G[s]
   leg=u(v).lerp(l(v),sm(.30,.245,z)).lerp(r(v),sm(.08,.04,z))
   co=co.lerp(leg,sm(.566,.487,z))
  q.co=co
 me.flip_normals();me.update()
 me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),True,dtype=bool))
 mask=body.vertex_groups.new(name='衣外 | 颈首');mask.add(skin,1,'REPLACE')
 md=body.modifiers.new('衣下隐藏 | FK 全身保留','MASK');md.vertex_group=mask.name
 body['height_m']=1.56 if f else 1.5
 body['FK_m']=json.dumps(dict(pelvis=list(p),neck=list(A),legs=[[list(v) for v in legs[s][:3]] for s in [-1,1]],arms=[[list(v) for v in arms[s][:3]] for s in [-1,1]]))
def actor(f):
 global tag,boy,anchor
 tag='红娘 · ' if f else '欢郎 · '
 stand=f or P==4
 if f:
  p=V([(-.471,.046,.803),(-.501,.017,.793),(-.449,.005,.834),(-.537,-.165,.83746547)][P-1])
  B=rot([76,78,116,0][P-1])@rot([38,46,9,0][P-1],'X')
  H=rot([69,67,74,0][P-1])@rot([32,23,30,0][P-1],'X')@rot([3,-9,-5,0][P-1],'Y')
 else:
  p=V((.206,.008,.462)) if not stand else V((.429,-.35,.81785354))
  B=rot([-10,-17,-7,0][P-1])@rot([-4,0,3,0][P-1],'X')@rot([-4,-1,7,0][P-1],'Y')
  H=rot([-68,-62,-65,0][P-1])@rot([-30,-22,-33,0][P-1],'X')@rot([1,5,1,0][P-1],'Y')
  anchor=(p,B)
 A=p+B@Z*(.516 if f else .462)
 dress(f,p,B,stand)
 coiffure(f,A,H)
 tube('颈','skin',[A-.064*(B@Z),A,A+H@V((0,.008,.048))],[.051,.045,.046],32)
 legs={};arms={}
 for s in [-1,1]:
  if stand:
   F=rot((63 if P<4 else 0)+s*10)
   j=p+F@V((s*.08,0,0));a=V((p.x,p.y,.074))+F@V((s*.118,-s*.105 if P<4 else .0,0))
   k=mix(j,a,.51)-F@Y*(.078 if P==2 else .04)
  else:
   j=p+s*.082*X;k=j+V((.028+s*.052,-.345,.002+s*.017));a=V((k.x+.033+s*.024,k.y-.031-s*.079,.072));F=rot(10+s*13)
  legs[s]=(j,k,a,F);leg(f,s,j,k,a,F,stand)
 parts=flush()
 for s in [-1,1]:
  q=A+B@V((s*(.137 if f else .142),0,-.082 if f else -.073))
  pole=V((s*.87,.49,-1)) if not f else V((-.32,s*.63,-1))
  if P==4:
   c=q+V((s*.065,0,-.532));w,D=digits(s,c,-Z,s*X)
   pole=Y
  elif f:
   u,T=anchor
   def cloth(*names):return bvh([ob for name,ob in boy.items() if name.split(' · ')[-1] in names])
   if P in [1,2] and s==1:
    c=u+T@V((-.158,-.034,.455))
    w,D=digits(s,c,(.49,-1,-.34),(-.1,-.61,1),cloth('窄袖','交领短褐'),'扶肩')
   elif P==1:
    c=u+T@V((-.001,-.132,.335))
    w,D=digits(s,c,(1,0,.20),T@(-Y+.21*Z),cloth('缘襟','白交领','交领短褐','压线'),'理襟')
   elif P==2:
    c=u+T@V((-.187,-.064,.266))
    w,D=digits(s,c,(.46,0,-1),(-.53,-1,0),cloth('窄袖'),'理袖')
   elif s==1:
    w,D=digits(s,q+V((.41,.304,.115)),(.57,.53,.81),(.57,.65,-.68))
    pole=-Z+.3*X
   else:
    w,D=digits(s,q+V((.201,-.17,-.44)),(.6,.13,-.8),(.09,-1,0))
  else:
   if P==3 and s==1:
    w,D=digits(s,(.574,-.077,.503),(.91,-.26,-.18),(-.4,-.69,1),bvh([bag]),'按包袱')
   elif P==2 and s==1:
    w,D=digits(s,p+V((.06,-.187,.252)),(-.55,.06,.65),(-.15,-1,.27))
   else:
    k=legs[s][1]
    c=k+V((.002,.069,.08))
    w,D=digits(s,c,(-.4*s,-1,0),(.07*s,0,1),bvh([v for k,v in parts.items() if k.endswith(('袍边','袍前幅','裤管','膝下'))]))
  e=elbow(q,w,pole)
  if f and P==1 and s==-1:e=V((-.176,-.188,.798))
  if not f and P==3 and s==1:e=V((.453,-.005,.691))
  if P==4:e=mix(q,w,.5)+.053*Y
  arms[s]=(q,e,w,D);sleeve(f,s,q,e,w)
  print('reach',P,tag,s,round((q-w).length,3),[round(v,3) for v in w])
 fk(f,p,B,A,H,legs,arms,stand)
 parts.update(flush())
 if not f:boy=parts
def pose(i):
 global P
 P=i
 C=group(['11 • P1 整领','12 • P2 耳语','13 • P3 引路','14 • P4 旧法对照 禁生产'][i-1])
 actor(False);actor(True)
 return C
contacts={}






