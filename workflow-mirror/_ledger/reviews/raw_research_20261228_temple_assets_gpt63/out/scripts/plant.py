# Botanical meshes in linked branch sprays
palette={'槐':emerald,'梨': [petal]*5+[pink]+emerald[:2],'松':needles,'海棠':[pink]*5+[rose,petal]+emerald[:3],'垂杨':emerald[1:],'桃':[rose,pink,pink,petal]+emerald[:2],'桂':emerald+[gold]}
def twig(t):
    pine=t=='松'
    for j in range(10):
        a=R(0,tau);r=R(.24,.83)
        p=V((cos(a)*r,sin(a)*r,R(-.19,.23)+(.29 if not pine else .04)))
        rod((0,0,-.09),p,.011,bark,4,.004)
        for l in range(12):
            q=p*R(.38,1.1)+V((R(-.16,.16),R(-.16,.16),R(-.125,.132)))
            ma=pick(palette[t])
            if ma in (pink,petal,rose):
                a=R(0,tau);b=R(-1.28,1.28)
                for i in range(4):leaf(q,R(.035,.079),ma,a+pi*.5*i,b*math.sin(i*pi*.5+.75))
            else:leaf(q,R(.065,.204),ma,R(0,tau),R(-1.3,1.3))
    return B.done(t+' · 叶花簇',asset=True)
sprigs={t:[twig(t) for j in range(3)] for t in palette}
def plant(x,y,h,t='槐',spread=1):
    flush('植栽')
    lean=V((R(-.12,.12),R(-.09,.09),0))*h;pine=t=='松'
    def stem(u):return V((x,y,0))+Z*(h*u)+lean*u+V((.028*h*sin(9*u),.024*h*sin(14*u),0))
    path([stem(j/16) for j in range(17)],[h*(.039*(1-j/17)**.84+.021*exp(-j)) for j in range(17)],bark,10)
    for i in range(7):
        a=i*tau/7
        path([stem(.08),V((x,y,0))+V((cos(a),sin(a),.25))*h*.053,V((x,y,0))+V((cos(a),sin(a),-.1))*h*.118],[h*.019,h*.022,.009],bark,6)
    for i in range(17):
        u=.28+i/24;a=2.4*i+R(-.42,.42)
        w=h*R(.24,.424)*(1.36-u)*spread
        axis=V((cos(a),sin(a),0));perp=V((-sin(a),cos(a),0))
        p=stem(u);q=p+w*(.52*axis+Z*R(.12,.52));r=q+w*(axis*.5+Z*R(-.12,.27 if pine else .62)+perp*R(-.2,.22))
        path([p,p.lerp(q,.51)+Z*.168,q,r],[.014*h,.01*h,.007*h,.021],bark,7)
        for j in range(5):
            b=q.lerp(r,j/5);c=b+perp*(-1)**j*w*R(.13,.43)+Z*R(.14,.71)+axis*R(.07,.57)
            path([b,b.lerp(c,.42)+Z*.11,c],[.049,.028,.007],bark,5)
            for l in range(2):
                cen=c+V((R(-.36,.36),R(-.36,.36),R(-.24,.22)));rad=R(.058,.135)*h
                place(pick(sprigs[t]),cen,(R(-.4,.4),R(-.36,.36),R(0,tau)),(rad,rad,rad*(.74 if pine else 1.13)))
            if t=='垂杨' and j%2==0:
                for k in range(3):
                    d=c+axis*R(-.17,.19);length=R(.4,.84)*max(.2,d.z)
                    def shoot(f):return d+V((.24*sin(f*3.4)+f*.31,.14*sin(k+f*5),-f*length))
                    path([shoot(m/7) for m in range(8)],.009,emerald[0],4)
                    for m in range(24):leaf(shoot(m/24),R(.09,.19),pick(emerald),R(0,tau),R(-1.5,-.91))
    flush(t+' · 枝干')
def bamboo(x,y,N=17):
    for j in range(N):
        p=V((x+R(-1.25,1.25),y+R(-.86,.86),0));h=R(2.6,6.6)
        v=V((R(-.14,.14),R(-.13,.13),1))*h
        r=R(.028,.066)
        rod(p,p+v,r,emerald[0],8,r*.48)
        for i in range(1,13):
            q=p+v*i/13;rod(q-Z*.017,q+Z*.012,r*1.09,emerald[4],8)
            if i<5:continue
            a=R(0,tau)
            t=q+V((.72*cos(a),.72*sin(a),R(.2,.7)))
            rod(q,t,.014,emerald[1],5,.004)
            for l in range(11):
                o=q.lerp(t,R(.41,1.15));b=a+R(-1.15,1.15)
                d=V((cos(b),sin(b),R(-1.5,.42)))*R(.16,.39);e=V((-sin(b),cos(b),0))*.032
                B.poly([o,o+d*.47+e,o+d,o+d*.48-e],pick(emerald))
    flush('疏竹 · 竹节')
def rock(x,y,z,r,d,h,mat=stone):
    ii=len(B.v);n=11
    for k in range(5):
        for j in range(n):
            a=j*tau/n;rad=[.75,1,.95,.75,.49][k]*R(.88,1.08)
            B.v.append((x+cos(a)*r*rad,y+sin(a)*d*rad,z+([-0.14,.24,.54,.82,.97][k]+R(-.046,.046))*h))
            if k:
                a=ii+k*n+j;b=ii+k*n+(j+1)%n
                B.face((a-n,b-n,b,a),mat,True)
    B.face(tuple(range(ii+4*n,ii+5*n)),mat)
def meadow(x,y,w,d,count=72):
    for j in range(count):
        xx=x+R(-.5,.5)*w;yy=y+R(-.5,.5)*d
        rock(xx,yy,.023,R(.18,.73),R(.15,.52),R(.04,.18),moss)
        for i in range(10):
            p=V((xx+R(-.16,.16),yy+R(-.15,.15),.04))
            leaf(p,R(.15,.37),pick(emerald),R(0,tau),R(.44,1.53))
        if j%8==0:rock(xx,yy,.0,R(.19,.66),R(.12,.51),R(.2,.59),pick([base,stone]))
    flush('草石与青苔')
def far():
    for j in range(3):
        ma=material('山岚',*([('617575','a1afb0'),('859598','c5c4b8'),('9ca7a9','ced2d1')][j]),emit=.31+j*.17)
        n=320;ii=len(B.v)
        for k in range(8):
            for l in range(n):
                a=l*tau/n;r=135+52*j+6*k+R(-1,1)
                h=13+11*j+6*sin(9*a+j)+7*sin(15*a+2*j)+5*cos(21*a+j)+R(-2.5,2.5)
                B.v.append((r*cos(a),60+r*sin(a),-1+k*h/7))
                b=ii+k*n+l;c=ii+k*n+(l+1)%n
                if k:
                    B.face((b-n,b,c),ma,True);B.face((c,c-n,b-n),ma,True)
    flush('层峦 · 庭外')

