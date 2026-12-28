# Exterior joinery
src=root.parents[1]/'raw_research_20261228_clay_dedup/bases/temple_scene_dedup.blend'
with bpy.data.libraries.load(str(src),link=False) as (a,b):
    b.collections=[n for n in a.collections if n[:2] in {'01','02','03','05'}]
original=[o for c in b.collections for o in c.objects if o.type=='MESH']
def variants(prefix):return list({o.data.name:o.data for o in sorted(original,key=lambda o:o.name) if o.data.name.startswith(prefix)}.values())
dgs=variants('三跳');lans=variants('绛纱');sls=variants('八角石灯');caps=variants('莲花纹');posts=variants('莲苞')
for m in bpy.data.materials:
    if m.name.startswith('灯笼绢'):
        bs=m.node_tree.nodes.get('Principled BSDF')
        if bs:
            ip=bs.inputs['Emission Strength']
            for link in list(ip.links):m.node_tree.links.remove(link)
            ip.default_value=.12
def oldhall():
    greens=[material('碧釉'+str(j),a,b,'tile',.265) for j,(a,b) in enumerate([('123233','34696a'),('13393c','487773'),('102931','2f6261'),('163433','488580')])]
    for o in original:
        if o.data.name.startswith(('夯土','雨后','八角石灯')):continue
        if o.data.name.startswith('绛纱') and abs(o.location.x)<3:continue
        if o.data.name.startswith(('合瓦','正脊','莲花纹')):
            for i,m in enumerate(o.data.materials):
                if m.name.startswith('筒瓦'):o.data.materials[i]=greens[int(m.name.split()[1][:2])%4]
        col.objects.link(o)
        o.location=V((0,33.8,0))+o.location*1.55;o.scale*=1.55
    for c in b.collections:bpy.data.collections.remove(c)
    for i in (-1,1):
        for j,y in enumerate([12,21,29]):
            place(pick(sls),(i*[5.2,6.5,7.2][j],y,0),R(-.15,.15),R(.87,1.18))
def rafter(x,y,z,w,d,h,angle=0,type='roof',pitch=.225):
    # Profiled gable, individual pantiles and coiled finials
    flush('檐下木作')
    W=w*.5;D=d*.5
    wall=type=='wall';main=type=='roof'
    N=max(4,round(w/pitch));M=3 if wall else 8
    for side in (-1,1):
        def pt(t,u,b=0):
            up=(.04 if wall else min(.63,h*.32))*max(0,1-(W-abs(t))/min(2.05,W*.42))**2.2*(1-u)
            return V((t,side*D*(1-u),h*(.42*u+.58*u*u)+up+b))
        for k in range(N+1):
            t=-W+w*k/N
            path([pt(t,i/M) for i in range(M+1)],.057 if not wall else .041,pick(tiles),7 if main else 5)
            P=pt(t,0)
            rod(P,P+V((0,side*.078,0)),.09 if not wall else .062,end,10)
            if main:
                for l in range(1,M):
                    A=pt(t,l/M);Q=pt(t,(l+.17)/M)
                    rod(A,Q,.062,tiles[1],7)
                if side==-1:
                    ring((t,-D-.082,P.z),.069,.007,end,True,10)
                    flower(t,-D-.085,P.z,.056,end,6)
            if k==N:break
            tt=t+w/N
            for i in range(M):
                a=i/M;b=(i+1)/M
                vs=[pt(t,a),pt(tt,a),pt(tt,b),pt(t,b)]
                B.poly(vs if side<0 else vs[::-1],pick(tiles))
            if not wall:
                for b,m in [(-.085,beam),(-.215,verm),(-.285,jade)]:
                    bar(pt(t,0,b),pt(tt,0,b),.13 if m!=jade else .043,m)
                if k%2==0:
                    rod(pt(t,0,-.19),pt(t,.45,-.17),.079,raf,8)
                    rod(pt(t,0,-.19),pt(t,0,-.19)+V((0,side*.095,0)),.071,gold,8)
            else:bar(pt(t,0,-.055),pt(tt,0,-.055),.08,base)
        for a in (-1,1):
            path([pt(a*W,j/M,.059) for j in range(M+1)],.113 if main else .071,end)
            if wall:continue
            path([pt(a*W,j/M,-.123) for j in range(M+1)],.14,verm)
            if main:
                q=pt(a*W,0,-.13)
                rod(q,q-Z*.4,.012,brass)
                lathe(q-Z*.64,[(0,.109),(.043,.11),(.1,.08),(.18,.068),(.238,.023)],bronze,16)
                rod(q-Z*.62,q-Z*.83,.011,brass);ball(q-Z*.76,.041,brass)
                box(q-Z*.89,(.092,.012,.18),brass)
                for j in range(3):
                    p=pt(a*W,.077+.105*j,.12)
                    ball(p+Z*.1,(.089,.16,.115),end)
                    ball(p+V((0,side*.11,.238)),.092,end)
                    path([p+V((0,-side*.084,.14)),p+V((0,-side*.21,.23)),p+V((0,-side*.18,.33))],[.059,.044,.01],tiles[1])
        if main:
            # closed barge gable
            for a in (-1,1):
                for j in range(M):
                    p=pt(a*(W-.85),j/M);q=pt(a*(W-.85),(j+1)/M)
                    B.poly([p,q,(q.x,q.y,-.43),(p.x,p.y,-.43)],beam)
    box((0,0,h+.065),(w+.14,.22,.16),end)
    if main:
        box((0,0,h+.22),(w+.32,.245,.21),tiles[1])
        box((0,0,h+.368),(w+.41,.34,.098),end)
        for i in range(round(w/.4)):
            flower(-W+(i+.5)*w/round(w/.4),-.128,h+.225,.084,tiles[0])
        for a in (-1,1):
            def q(r,b):return (a*(W+r),0,h+b)
            path([q(-.36,.33),q(.04,.36),q(.23,.58),q(.22,.87),q(.08,1),q(-.13,.93)],[.156,.273,.213,.125,.067,.017],end,12)
            for j in range(4):
                path([q(.12+j*.025,.28+j*.1),q(.41+.025*j,.39+j*.111),q(.51,.65+j*.097)],[.102,.08,.012],tiles[1])
            ring((a*W,-.24,h+.5),.067,.012,brass,True)
    me=B.done('卷檐灰筒瓦 · '+type,asset=True)
    return place(me,(x,y,z),angle)
def wallseg(x,y,X,Y,h=3.1):
    w=math.hypot(X-x,Y-y);a=math.atan2(Y-y,X-x);u=(x+X)/2;v=(y+Y)/2
    for z,H,D,m in [(h*.5,h,.38,plaster),(.26,.52,.448,base),(.55,.087,.48,stone),(h-.122,.168,.46,base)]:
        box((u,v,z),(w,D,H),m,spin(a))
    for j in range(1,round(w/5)):
        t=j/round(w/5);box((x+t*(X-x),y+t*(Y-y),h/2),(.49,.5,h),plaster,spin(a))
    flush('粉墙 · 青砖勒脚')
    rafter(u,v,h,w+.12,1.08,.22,a,'wall',.235)
def threshold(x,y,w=2.5,h=2.55,a=0,label='院门',opening=1.33):
    for k in (-1,1):
        u,v,_=V((x,y,0))+spin(a)@V((k*(w/2+.17),0,0))
        box((u,v,h/2),(.32,.49,h),red,spin(a))
        box((u,v,.25),(.43,.61,.5),stone,spin(a))
    box((x,y,h),(w+.83,.52,.34),beam,spin(a))
    box((x,y,h+.205),(w+.97,.68,.12),jade,spin(a))
    newdoor(x,y,.036,w,h-.21,opening,label,a)
    rafter(x,y,h+.39,w+1.49,1.98,.56,a,'gate')
def pave(x,y,w,d,dz=.013,k=1):
    nx=max(1,round(w/(1.17*k)));ny=max(1,round(d/(.72*k)))
    for j in range(ny):
        for i in range(nx+(j%2)):
            a=max(0,i-.5*(j%2));b=min(nx,i+1-.5*(j%2))
            slab(x+w*((a+b)/2/nx-.5),y+d*((j+.5)/ny-.5),w*(b-a)/nx-.01,d/ny-.01,dz,pick(flags))
        if len(B.f)>35000:flush('错缝石铺墁')
    flush('错缝石铺墁')
def stair(x,y,pl,w):
    n=max(1,round(pl/.15))
    for k in range(n):
        h=pl*(k+1)/n
        box((x,y-.36*(n-k-.5),h*.5),(w,.37,h),stone)
        box((x,y-.36*(n-k-.5)-.13,h-.024),(w+.06,.146,.048),lightstone)
    for a in (-1,1):
        bar((x+a*w/2,y-.36*n,.072),(x+a*w/2,y,pl+.072),.158,lightstone)
    flush('踏跺与垂带',.006)
def front(x,y,w,d,pl,h,n=3,gate=False,openhall=False):
    t=pl+h;u=w/n
    box((x,y,pl*.48),(w+1.75,d+2.35,pl*.96),base)
    box((x,y,pl-.067),(w+1.89,d+2.47,.134),stone)
    box((x,y,.07),(w+1.99,d+2.5,.14),stone)
    flush('条石台明',.014)
    stair(x,y-d/2-1.235,pl,u+.48)
    if gate: 
        for k in range(2):box((x,y+d/2+1.41+k*.36,.1125-.075*k),(u+.5,.36,.225-.15*k),stone)
    for a in (-1,1):
        v=y+a*d/2
        for j in range(n+1):
            xx=x-w/2+u*j
            pillar(xx,v,pl,h,.185 if w<13 else .228)
            place(pick(dgs),(xx,v,t+.12),pi if a>0 else 0,sc=.74)
            for sign in ((-1,1) if 0<j<n else ([1] if j==0 else [-1])):
                bar((xx+sign*.12,v,t-.61),(xx+sign*.94,v,t-.17),.128,verm)
                bar((xx+sign*.12,v-.09,t-.61),(xx+sign*.94,v-.09,t-.17),.026,gold)
        if not openhall:
            box((x+a*w/2,y,t-h*.5),(.22,d,h),plaster)
            box((x+a*w/2,y,pl+.39),(.28,d,.78),base)
        box((x+a*w/2,y,t+.13),(.35,d+.33,.6),verm)
    box((x,y,t+.81),(w+.8,d+.93,.27),beam)
    flush('朱柱 · 云头雀替')
    me=frieze(w+.58)
    for a in (-1,1):place(me,(x,y+a*d/2,t-5.18),pi if a>0 else 0)
    if not openhall:
        if not gate:
            box((x,y+d/2,pl+h*.5),(w,.25,h),plaster)
            box((x,y-d/2+.57,pl+h*.5),(w,.18,h),shadow)
        for j in range(n):
            xx=x-w/2+u*(j+.5);v=y-d/2+.34
            if j==n//2:
                if gate:
                    newdoor(x,y,pl,u,h-.09,.94,'山门')
                    box((xx,y,t-.025),(u,.29,.3),beam)
                else:
                    newdoor(xx,v,pl,u-.26,h*.765,.0,'朱扉')
                    lattice(xx,v,pl+h*.78,u-.15,h*.215)
            else:
                if gate:box((xx,y,pl+h*.5),(u,.4,h),plaster)
                for jj in range(4):
                    cx=xx+u*(jj-1.5)/4
                    box((cx,v,pl+h/2),(u/4-.017,.16,h),door)
                    box((cx,v-.11,pl+.58),(u/4-.153,.082,.75),verm)
                    flower(cx,v-.158,pl+.58,.149,brass,6)
                    lattice(cx,v-.112,pl+1.112,u/4-.089,h-1.45)
            if abs(j-n//2)==1:place(pick(lans),(xx,y-d/2-.73,t-.57),sc=.73)
        flush('格扇 · 菱花窗')
    rafter(x,y,t+.83,w+2.72,d+3.1,d*.28)
def gallery(x,y,L,a=0,scale=1):
    def P(u,v,z):return V((x,y,0))+spin(a)@V((u,v,z))
    box(P(0,0,.083),(L,2.71,.166),stone,spin(a))
    for side in (-1,1):
        for z,H,D,m in [(2.9,.27,.26,verm),(3.12,.18,.34,jade),(3.229,.051,.37,gold)]:
            box(P(0,side*1.11,z),(L,D,H),m,spin(a))
        N=round(L/3)
        for j in range(N+1):
            t=(L-.4)*(j/N-.5)
            X,Y,_=P(t,side*1.11,0)
            pillar(X,Y,.16,2.68,.139)
            if j%3==1 and side<0:place(pick(lans),P(t+.68,side*1.11,2.43),sc=.53)
            if j<N:
                for q in (-1,1):
                    b=t+(1-q)*.5*(L-.4)/N
                    bar(P(b,side*1.11,2.34),P(b+.61*q,side*1.11,2.84),.112,verm)
    box(P(0,0,3.28),(L,2.64,.16),beam,spin(a))
    flush('回廊 · 梁柱')
    rafter(x,y,3.48,L+.11,3.46,.89,a,'gallery')

