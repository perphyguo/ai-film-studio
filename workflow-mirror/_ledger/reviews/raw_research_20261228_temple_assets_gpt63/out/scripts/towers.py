def hip(x,y,z,r,r2,h,tier):
    # four mitred trapezoids with a lifted eave
    for side in range(4):
        a=side*pi/2
        def point(t,k,dz=0):
            w=r*(1-k)+r2*k
            return V((x,y,z))+spin(a)@V((w*t,-w,h*(.3*k+.7*k*k)+.54*abs(t)**4*(1-k)+dz))
        n=round(2*r/.255)
        for i in range(n):
            t=i*2/n-1;u=(i+1)*2/n-1
            for k in range(6):
                A=k/6;D=(k+1)/6
                B.poly([point(t,A),point(u,A),point(u,D),point(t,D)],pick(tiles))
            path([point(t,k/6) for k in range(7)],.061,tiles[0],7)
            p=point(t,0);rod(p,p+spin(a)@V((0,-.084,0)),.096,end,10)
            for off,m,width in [(-.084,beam,.153),(-.221,verm,.119),(-.302,gold,.037)]:
                bar(point(t,0,off),point(u,0,off),width,m)
            if i%2==0:rod(point(t,0,-.2),point(t,.56,-.19),.067,raf,8)
        path([point(1,k/8,.098) for k in range(9)],.141,end,10)
        p=point(1,0)
        path([point(1,.21,.14),p+Z*.18,p+spin(a)@V((.22,-.22,.53)),p+spin(a)@V((.24,-.24,.8))],[.18,.18,.09,.018],tiles[1])
        rod(p-Z*.18,p-Z*.62,.018,brass)
        lathe(p-Z*.8,[(0,.148),(.06,.139),(.14,.086),(.22,.062)],bronze,16)
        rod(p-Z*.8,p-Z*1.08,.012,brass)
        box(p-Z*1.02,(.117,.025,.2),brass,spin(a))
    flush('翼角 · 第%d檐'%tier)
def towerFrame(x,y,z,w,h,bell=False):
    for j in range(4):
        a=j*pi/2
        def pos(t,dz):return V((x,y,z+dz))+spin(a)@V((t*w,-w,0))
        for t in (-1,-.33,.33):
            X,Y,H=pos(t,0)
            pillar(X,Y,H,h,.171 if not bell else .229)
            place(pick(dgs),pos(t,h+.1),a,.68)
        for f,m,D in [(.0,verm,.32),(.24,jade,.15),(.342,gold,.044)]:
            box(pos(0,h+f),(2*w+.26,.35,D),m,spin(a))
        if not bell:
            box(pos(0,h/2)+spin(a)@V((0,.52,0)),(1.8*w,.21,h),plaster,spin(a))
            for t in (-.632,0,.632):
                box(pos(t,h*.45)+spin(a)@V((0,.394,0)),(.47*w,.12,h*.73),door,spin(a))
                box(pos(t,h*.56)+spin(a)@V((0,.319,0)),(.39*w,.044,h*.42),shadow,spin(a))
                for k in range(-3,4):
                    box(pos(t+k*.052,h*.56)+spin(a)@V((0,.27,0)),(.045,.067,h*.46),verm,spin(a))
                for k in (-1,0,1):box(pos(t,h*(.56+k*.16))+spin(a)@V((0,.27,0)),(.411*w,.067,.046),brass,spin(a))
        else:
            for t in (-.66,.66):
                for l in range(-3,4):box(pos(t+l*.083,.45),(.1,.1,.8),red,spin(a))
                box(pos(t,.81),(.645*w,.17,.15),verm,spin(a))
    box((x,y,z+h+.53),(2*w+.48,2*w+.48,.215),beam)
    flush('塔身 · 栏栱')
unit(14)
pave(-31,32,23.8,27,k=1.2)
for X in (-43,-19.6):wallseg(X,18.5,X,45.5,2.5)
for Y in (18.5,45.5):
    wallseg(-43,Y,-32.6,Y,2.5);wallseg(-29.4,Y,-19.6,Y,2.5);threshold(-31,Y,2.83,2.41,label='塔院门')
for j in range(5):box((-31,32,.11+.2*j),(12-.27*j,12-.27*j,.218),stone if j%2 else base)
stair(-31,26.5,1,3.8)
z=1.02
for j in range(7):
    w=4.77-.367*j;h=3.35 if j==0 else 2.61-.067*j
    towerFrame(-31,32,z,w,h)
    hip(-31,32,z+h+.68,w+1.52,w-.55 if j<6 else .14,1.36 if j<6 else 2.05,j+1)
    z+=h+1.49
    if j<6:
        for k,m in enumerate((beam,jade,verm)):
            box((-31,32,z-.44+.185*k),(w*2-.42+k*.23,w*2-.42+k*.23,.189),m)
z+=1.16
lathe((-31,32,z),[(0,.64),(.4,.43),(.64,.47),(1.02,.21),(3.87,.11),(4.37,.005)],brass,32)
for j in range(9):
    r=.74-.056*j
    lathe((-31,32,z+.88+.276*j),[(0,r),(.07,r),(.18,r*.57)],gold,24)
ball((-31,32,z+3.75),.259,gold,24,12)
flush('相轮 · 宝珠')
print('PAGODA',z+4.37,flush=True)
cam((-54,-8,8),(-31,32,15.6),24)
unit(6)
for j in range(3):box((32,62,.125+j*.25),(11.9-.28*j,11.9-.28*j,.25),stone if j%2==0 else base)
stair(32,56.25,.75,3.4)
towerFrame(32,62,.75,5,4.5,True);hip(32,62,5.93,6.85,3.53,1.52,1)
box((32,62,6.95),(9.72,9.72,.38),red)
towerFrame(32,62,7.14,4.33,4.26,True)
hip(32,62,12.1,6.37,.06,2.73,2)
lathe((32,62,14.73),[(0,.47),(.27,.57),(.67,.238),(1,.044)],brass)
lathe((32,62,7.98),[(0,1.46),(.08,1.5),(.15,1.48),(.29,1.32),(.62,1.22),(1.94,1.1),(2.4,.96),(2.57,.73),(2.65,.31),(2.91,.18)],bronze,48)
for r,k in [(1.44,.14),(1.23,.72),(1.14,1.83),(.97,2.38)]:ring((32,62,7.98+k),r,.044,brass)
for j in range(32):
    a=tau*j/32
    for k in range(3):ball((32+1.19*cos(a),62+1.19*sin(a),9+.245*k),.078,brass,8,4)
rod((32,62,10.77),(32,62,11.85),.124,black)
box((32,62,11.52),(9,.49,.44),beam)
rod((33.8,59.66,8.78),(33.8,64,8.78),.204,honey,20)
for y in (60.2,63.4):rod((33.8,y,8.78),(33.8,y,11.91),.037,black)
flush('梵钟与鲸杵')
cam((22,40,4.6),(32,62,7.65),25)

