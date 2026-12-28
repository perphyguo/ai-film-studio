# Shared interior set dressing, metres
cream=material('竹纸','dfc494','fff0c4','wall',emit=.08)
gauze=material('窗月','fff1ca',emit=2.25)
rust=material('缂丝绛','711e1e','b94e29','wall')
teal=material('黛织','18363b','447471','wall')
ash=material('青灰绫','535663','a69e8b','wall')
walnut=material('黑胡桃','331812','884127','x',.37)
mirror=material('镜铜','ecd399',rough=.13,metal=.91)
floors=[material('楠木板',a,b,'x',.39) for a,b in [('563526','af7754'),('4d3023','9f6541'),('57382a','986448')]]
def solid(x,y,z,w,d,h,m):box((x,y,z+h/2),(w,d,h),m)
def at(name,x,y,z=0,a=0,b=0):
    ob=finish(name,b);ob.location=(x,y,z);ob.rotation_euler.z=a;return ob
def room(i,kitchen=False):
    global W,D,H
    if not kitchen:unit('INT-%02d'%i)
    W,D,H=units[uid]['dims_m']
    if kitchen:W=9.6
    X=W/2;Y=D/2
    solid(0,0,-.23,W+.28,D+.28,.17,beam)
    nx=round(W/(1.22 if i in (1,2,10,11) else 2.47));ny=round(D/(.74 if i in (1,2,10,11) else .273))
    for j in range(ny):
        for l in range(nx+j%2):
            a=max(0,l-.5*(j%2));b=min(nx,l+1-.5*(j%2))
            solid((a+b)*X/nx-X,(j+.5)*D/ny-Y,-.071,W*(b-a)/nx-.006,D/ny-.005,.071,pick(flags if i in (1,2,10,11) else floors))
    flush('地面 · 缝分',.002)
    solid(0,0,H,W+.4,D+.4,.22,beam)
    for j in range(round(W/.58)+1):solid(-X+j*W/round(W/.58),0,H-.144,.095,D,.15,honey)
    for j in range(5):
        y=(j-2)*D/4
        solid(0,y,H-.335,W,.25,.23,verm)
        solid(0,y,H-.358,W,.26,.035,gold)
        solid(0,y,H-.448,W,.193,.093,blue)
    flush('明栿 · 椽顶',.006)
    # full walls with actual openings
    for side in range(4):
        L=[W,D,W,D][side];a=side*pi/2
        x,y=[(0,-Y),(X,0),(0,Y),(-X,0)][side]
        start=-L/2
        win=side in (1,3) or side==2 and i==7
        gap=2.4 if i in (1,2,4,11) else 1.72
        sill=1.48 if i in (1,2,11) else .95
        top=H-.72
        holes=[]
        if win:holes=[(-L*.32,L*.32,sill,top)]
        if side==0:
            holes=[(-L*.441,-gap/2-.26,.92,top),(-gap/2,gap/2,0,min(3.57,H-.57)),(gap/2+.26,L*.441,.92,top)]
        if side==2 and i==4:holes=[(-5.37,-3.46,0,2.89)]
        for l,r,low,high in holes:
            solid((start+l)/2,-.112,0,l-start,.2,H,plaster)
            if low:solid((l+r)/2,-.112,0,r-l,.2,low,plaster)
            solid((l+r)/2,-.112,high,r-l,.2,H-high,plaster)
            if low:
                lattice((l+r)/2,0,low,r-l,high-low,gauze if i!=7 or side!=0 else paper)
                for q in (l,r):solid(q,0,0,.114,.21,H,door)
                solid((l+r)/2,0,low-.081,r-l+.2,.25,.083,honey)
            else:
                for q in (l,r):solid(q,0,0,.17,.24,H,red)
                solid((l+r)/2,0,high,r-l+.27,.25,.15,beam)
            start=r
        if start<L/2:solid((start+L/2)/2,-.112,0,L/2-start,.2,H,plaster)
        for z,h,m in [(H-.75,.18,jade),(H-.57,.041,gold),(H-.53,.16,verm)]:solid(0,0,z,L,.193,h,m)
        if not any(l==0 for _,_,l,_ in holes):
            for z,h,m in [(0,.36,walnut),(.36,.052,honey),(.72,.048,door)]:solid(0,0,z,L,.109,h,m)
        at('南东南北'[side]+' · 围护槛窗',x,y,0,a,.002)
    newdoor(0,-Y,.012,gap,min(3.57,H-.57)-.024,0,'前门')
    if i==4:newdoor(4.415,Y,.01,1.91,2.88,-.35,'内室门')
    for b in (-1,1):
        for c in (-1,1):pillar(b*(X-.26),c*(Y-.28),0,H-.47,.172)
        if i in (1,2,4,11):
            for v in [-.52,.53]:pillar(b*X*(.54 if i in (1,2) else .78),v*Y,0,H-.43,.23 if i in (1,2) else .174)
    flush('内柱与柱础')
    light('东格主光','AREA',(X-.19,-D*.123,H*.61),W*D*14,'ffe1ac',min(4,D*.56),(-1,1,.53))
    light('南窗','AREA',(0,-Y+.2,H*.57),W*D*6,'ffead3',W*.6,(0,.7,.97))
    light('西窗','AREA',(-X+.18,.37,H*.56),W*D*5,'d8eaff',D*.51,(0,.72,1))
    light('天花漫反射','AREA',(0,-.5,H-.56),W*D*4.8,'ffe1be',W*.67,(0,0,0))
    if i in (1,2,4,11):
        light('高窗','AREA',(X*.56,-.7,H*.75),W*D*8,'ffde9f',2,(0,2,1.5))
def table(x,y,w=1.9,d=.84,h=.76,z=0,m=walnut,a=0):
    flush('案头')
    solid(0,0,h-.068,w,d,.068,m)
    solid(0,0,h-.087,w+.016,d+.017,.021,honey)
    for v in (-1,1):
        solid(0,v*(d/2-.076),h-.15,w-.19,.06,.077,m)
        solid(0,v*(d/2-.076),.155,w-.19,.04,.041,m)
        for q in (-1,1):
            xx=q*(w/2-.109);yy=v*(d/2-.076)
            solid(xx,yy,0,.084,.084,h-.077,m)
            solid(xx,yy,.042,.092,.09,.029,brass)
            bar((xx,yy,h-.31),(xx-q*min(w*.18,.22),yy,h-.116),.047,m)
        solid(v*(w/2-.109),0,.175,.058,d-.12,.066,m)
    at('束腰案',x,y,z,a,.006)
def chair(x,y,a=0,z=0,royal=False):
    flush('茶器')
    w=.87 if royal else .62
    for q in (-1,1):
        for b in (-1,1):
            solid(q*(w/2-.053),b*.238,0,.062,.063,1.15 if b>0 else .74,walnut)
        solid(q*(w/2-.053),0,.723,.079,.613,.055,honey)
        solid(0,q*.238,.161,w-.084,.039,.04,walnut)
    solid(0,0,.396,w,.61,.091,walnut);solid(0,0,.487,w-.09,.53,.057,rust if royal else teal)
    solid(0,.24,.487,w*.47,.047,.65,door)
    path([(-w*.6,.195,1.09),(-w*.44,.245,1.145),(0,.28,1.19),(w*.44,.245,1.145),(w*.6,.195,1.09)],.044,honey)
    flower(0,.212,.947,.11,gold)
    at('主位' if royal else '客位',x,y,z,a,.004)
def bowl(x,y,z,r=.092,m=celadon):
    lathe((x,y,z),[(0,r*.42),(.1*r,.48*r),(.14*r,.35*r),(.32*r,.72*r),(.72*r,r),(.77*r,.97*r),(.69*r,.91*r),(.27*r,.36*r)],m,24)
    ring((x,y,z+.733*r),.984*r,.005,brass)
    rod((x,y,z+r*.465),(x,y,z+r*.51),r*.74,door,24)
def tea(x,y,z=.76):
    solid(x,y,z,.63,.34,.022,door)
    z+=.022
    for a in (-1,1):bowl(x+a*.222,y-.045,z,.075,ivory)
    lathe((x,y,z),[(0,.068),(.044,.113),(.12,.12),(.165,.08),(.178,.095),(.207,.041),(.23,.023)],celadon)
    path([(x-.06,y,z+.085),(x-.144,y,z+.127),(x-.182,y,z+.184)],[.046,.025,.021],celadon)
    ring((x+.111,y,z+.116),.066,.012,celadon,True)
    ball((x,y,z+.231),.022,brass)
def rug(x,y,w,d,m=rust,z=0):
    solid(x,y,z,w,d,.016,m)
    for v in (-1,1):
        for f,k in ((.05,.031),(.114,.013),(.194,.02)):
            solid(x+v*(w/2-f),y,z+.016,k,d-.06,.003,linen)
            solid(x,y+v*(d/2-f),z+.016,w-.06,k,.003,linen)
        for j in range(int(w/.037)):
            xx=x-w/2+.03+j*.037;rod((xx,y+v*d/2,z+.01),(xx,y+v*(d/2+.082),z+.006),.006,linen,5)
        for j in range(int(d/.345)):
            yy=y-d/2+.23+j*.345
            box((x+v*(w/2-.148),yy,z+.022),(.06,.06,.006),linen,spin(pi/4))
    flush('织毯')
def scrolls(x,y,z,n=4):
    for j in range(n):
        a=R(-.11,.11)
        for k,m in [(0,ink if j%2 else teal),(.006,cream),(.036,teal)]:
            box((x,y,z+j*.043+k+.002),(.395,.264,.031 if k==.006 else .006),m,spin(a))
        for l in (-1,1):box((x+l*.11,y,z+j*.043+.042),(.013,.27,.005),linen,spin(a))
def writekit(x,y,z=.76):
    solid(x,y,z,.68,.401,.007,cream)
    for a in (-1,1):rod((x+a*.348,y-.22,z+.026),(x+a*.348,y+.22,z+.026),.026,honey)
    rod((x-.08,y-.197,z+.024),(x+.22,y+.08,z+.046),.011,ink)
    rod((x+.22,y+.08,z+.046),(x+.28,y+.133,z+.047),.013,black,10,.001)
    scrolls(x-.612,y+.066,z)
    lathe((x+.543,y+.165,z),[(0,.076),(.19,.08),(.197,.073),(.17,.064)],honey)
    for j in range(7):
        p=V((x+.543,y+.165,z+.174));q=p+V((R(-.092,.092),R(-.054,.054),R(.16,.314)))
        rod(p,q,.01,door);rod(q,q+Z*.071,.014,ink,8,.001)
    solid(x+.55,y-.102,z,.201,.114,.026,ink)
    ball((x+.55,y-.102,z+.022),(.081,.046,.011),black)
def books(x,y,w=1.8,a=0):
    flush('简帖')
    for q in (-1,0,1):solid(q*w/2,0,.0,.067,.431,2.163,beam)
    for j in range(6):solid(0,0,.109+j*.398,w+.112,.48,.06,walnut)
    for j in range(5):
        for q in (-1,1):
            xx=q*w/4;z=.169+j*.398
            if (j+q)%3:scrolls(xx,0,z,random.randint(3,7))
            else:
                for k in range(5):
                    for v in range(2):
                        p=(xx+(k-2)*.115,-.185,z+.059+.11*v)
                        rod(p,(p[0],.186,p[2]),.055,cream,16)
                        ball(p,.025,honey)
    at('经柜 · 卷帙',x,y,0,a)
def screen(x,y,w,h,z=0,m=teal):
    flush('陈设')
    for j in range(5):
        t=w/5;xx=(j-2)*t;v=-.082*abs(j)
        solid(xx,v,.11,t,.093,h-.11,walnut)
        solid(xx,v-.05,.36,t-.087,.022,h-.46,m)
        for k in (-1,1):
            solid(xx+k*(t/2-.067),v-.071,.4,.012,.017,h-.54,gold)
            solid(xx+k*t*.34,0,0,.062,.47,.115,beam)
        for l in range(2):
            q=xx+R(-.24,.13)*t
            path([(q,v-.094,.41),(q+.081,v-.094,.41+h*.26),(q-.075,v-.094,h*.68),(q+.02,v-.094,h*.86)],[.018,.015,.011,.005],brass)
            for k in range(10):
                zz=R(.37,.86)*h
                path([(q,v-.089,zz),(q+(-1)**k*t*.155,v-.092,zz+.092),(q+(-1)**k*t*.267,v-.092,zz+.062)],[.006,.024,.002],gold,5)
        flower(xx,v-.088,.237,.076,brass)
    at('五扇竹影屏',x,y,z)
def seat(x,y):
    lathe((x,y,.019),[(0,.28),(.046,.397),(.121,.402),(.178,.32),(.185,.11)],linen,36,flute=.024)
    for j in range(8):ring((x,y,.171-.017*j),.341+.055*sin(j*pi/8),.009,honey)
def drape(x,y,z,w,h,m,pull=.66):
    for a in [-1,1]:
        ii=len(B.v)
        for k in range(33):
            t=k/32;g=1-pull*sin(t*pi*.72)
            for j in range(29):
                u=j/28
                B.v.append((x+a*w*(.5-.5*u*g),y+(.062+.05*g)*cos(u*tau*5+.3*t),z+h*(1-t)+.043*sin(13*u)*t))
                if k and j:
                    p=ii+k*29+j;B.face((p-30,p-29,p,p-1),gold if j==27 or k==31 else m,True)
        ring((x+a*w*.421,y,z+h*.32),w*.093,.019,gold)
    rod((x-w*.55,y,z+h),(x+w*.55,y,z+h),.036,honey)
    flush('褶帷 · 金边')
def bed(x,y,m=ash,fancy=False):
    table(x,y,1.48,2.44,.41)
    solid(x,y,.41,1.43,2.38,.12,linen)
    solid(x,y-.323,.53,1.42,1.53,.152,m)
    for j in range(4):solid(x,y+.261+j*.041,.683,1.421,.018,.009,linen)
    flush('绣衾',.023)
    ball((x,y+.819,.641),(.493,.226,.139),pink if fancy else linen,28,16)
    if fancy:
        for a in [-1,1]:
            for b in [-1,1]:
                lathe((x+a*.704,y+b*1.164,.39),[(0,.048),(2.24,.05),(2.33,.078),(2.42,.026)],walnut)
        solid(x,y,2.662,1.673,2.65,.1,door)
        flush('架子床')
        drape(x,y-1.16,.48,1.53,2.18,rose)
        drape(x,y+1.15,.49,1.53,2.16,pink,.14)
    flush('枕')
def lamp(x,y,z=.76,k=1):
    candle(x,y,z,k)
    light('烛光','POINT',(x,y,z+.59*k),11*k,'ff922b',.094)
def vase(x,y,z):
    lathe((x,y,z),[(0,.116),(.067,.092),(.246,.159),(.368,.067),(.477,.063),(.501,.09)],celadon)
    for j in range(6):
        p=V((x,y,z+.48));q=p+V((R(-.31,.32),R(-.24,.24),R(.19,.66)))
        rod(p,q,.008,beam)
        for k in range(7):
            v=p.lerp(q,R(.42,1))+V((R(-.055,.055),0,R(-.03,.03)))
            flower(*v,.052,pick([pink,petal,rose]),5)

