unit(13)
wallseg(-68,96,-68,115);wallseg(-26,96,-26,115);wallseg(-68,115,-26,115)
def scholar():
    # Implicit limestone with pierced passages, surfaced with dual grid cells
    import numpy as np
    u=np.linspace(-1.48,1.48,72);v=np.linspace(-1.16,1.16,57);w=np.linspace(-.27,3.61,96)
    x,y,z=np.meshgrid(u,v,w,indexing='ij')
    xx=x+.22*np.sin(3.73*z)+.12*np.sin(5.2*y+z)
    yy=y+.11*np.sin(4.2*x+3.4*z)
    def ell(a,b,c,rx,ry,rz):
        return (np.sqrt(((xx-a)/rx)**2+((yy-b)/ry)**2+((z-c)/rz)**2)-1)*min(rx,ry,rz)
    field=np.minimum.reduce([ell(0,0,1.32,.69,.51,1.62),ell(-.13,.04,.23,1,.72,.464),ell(.16,.03,2.47,.83,.55,.61),ell(-.38,-.08,2.84,.41,.385,.55),ell(-.49,.1,1.46,.46,.56,.78),ell(.55,0,.857,.49,.53,.591)])
    for a,b,c,rx,ry,rz in [(-.16,0,1.2,.243,1.49,.38),(.21,0,2.46,.311,1.6,.214),(.61,0,.72,.14,1.35,.169),(0,.06,1.85,2,.222,.23),(-.28,-.43,2.78,.244,.272,.25),(-.5,-.38,.66,.28,.28,.26)]:
        q=-ell(a,b,c,rx,ry,rz);field=np.maximum(field,q)+np.maximum(.13-np.abs(field-q),0)**2/.52
    for f in (6,12,24,41):
        field+=.46/f*np.sin(f*x+np.cos(8*z))*np.cos(.72*f*z+f*y)*np.sin(f*(x-y*.8+z*.29))
    inside=field<0
    offsets=[(i,j,k) for i in (0,1) for j in (0,1) for k in (0,1)]
    tot=sum(inside[a:a+71,b:b+56,c:c+95].astype(int) for a,b,c in offsets)
    ij=np.argwhere((tot>0)&(tot<8))
    lut=np.full(field.shape,-1,int);lut[tuple(ij.T)]=np.arange(len(ij))
    vert=np.zeros(ij.shape);weight=np.zeros((len(ij),1));faces=[]
    for axis in range(3):
        e=np.eye(3,dtype=int)[axis]
        for o in offsets:
            if o[axis]:continue
            a=ij+o;b=a+e;da=field[tuple(a.T)];db=field[tuple(b.T)];mask=(da*db<0)
            vert[mask]+=a[mask]+(da[mask]/(da[mask]-db[mask]))[:,None]*e;weight[mask]+=1
        a=np.argwhere(np.diff(inside,axis=axis));i,j=np.roll(e,1),np.roll(e,2)
        q=np.stack([lut[tuple((a-o).T)] for o in [0,i,i+j,j]],axis=1)
        mask=inside[tuple(a.T)];q[~mask]=q[~mask,::-1]
        faces.extend(q[(q>=0).all(1)].tolist())
    vert=vert/weight*np.array([u[1]-u[0],v[1]-v[0],w[1]-w[0]])+[u[0],v[0],w[0]]
    me=bpy.data.meshes.new('瘦皱漏透 · 湖石')
    me.from_pydata(vert.tolist(),[],faces);me.materials.append(material('湖石','363736','968c72','rock'))
    me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    place(me,(-39.6,98.1,0),.44)
scholar()
for x,y,r in [(-40.33,97.82,.51),(-39.91,98.5,.33),(-38.73,97.84,.39)]:rock(x,y,.02,r,r*.84,r*1.21)
flush('湖石脚')
def garden_table():
    for a in (-1,1):
        for b in (-1,1):
            box((a*.59,b*.273,.39),(.075,.071,.78),door)
            box((a*.59,b*.273,.069),(.09,.086,.092),brass)
            bar((a*.59,b*.273,.46),(a*.36,b*.273,.734),.04,verm)
        box((a*.59,0,.19),(.062,.546,.052),beam)
        box((0,a*.268,.707),(1.18,.07,.113),verm)
        for i in range(-3,4):flower(.14*i,a*.268-.041,.706,.039,gold)
    box((0,0,.794),(1.46,.75,.082),door)
    box((0,0,.771),(1.48,.76,.024),brass)
    inc(0,0,.836,1.43)
    for a in (-1,1):candle(.52*a,0,.836,.78)
    ob=finish('香桌 · 三愿 · 可整体移动');ob.location=(-40,100,0);ob.rotation_euler.z=pi
garden_table()
for a in (-1,1):light('烛边','POINT',(-40+a*.52,100,1.36),6,'ff9634',.106)
cx=-53;cy=106.5
def shore(a,k=1,z=.043):
    r=(1+.073*sin(3*a)+.076*cos(5*a))*k
    return V((cx+r*7.56*cos(a),cy+r*4.33*sin(a),z))
for i in range(96):
    a=i*tau/96;b=(i+1)*tau/96
    B.poly([(cx,cy,.043),shore(a),shore(b)],water)
    p=shore(a,1.035)
    rock(p.x,p.y,0,R(.32,.71),R(.31,.67),R(.19,.55),pick([stone,base,base,moss]))
flush('池塘 · 驳岸')
for xx,yy in [(-49,105.1),(-50.41,105.68),(-50.65,104.89),(-53.1,106.6)]:
    ball((xx,yy,.153),(.334,.179,.146),ivory,20,12)
    ball((xx-.09,yy-.07,.278),(.138,.127,.129),pick([jade,honey]),16,10)
    ball((xx+.052,yy-.14,.25),(.112,.048,.036),honey)
    for a in (-1,1):ball((xx+.061,yy+.094*a,.197),(.224,.102,.114),linen)
    for k in (1,1.55):path([(xx+k*.48*cos(a*.15),yy+k*.31*sin(a*.15),.046) for a in range(34)],.005,celadon,4)
flush('睡鸭 · 涟漪')
for j in range(15):
    a=3.71+j*.159;p=shore(a,1.204,0)
    box(p+Z*.43,(.147,.148,.86),red)
    lathe(p+Z*.78,[(0,.125),(.053,.137),(.118,.072),(.21,.034)],brass,10)
    if j:
        for off,w,m in [(.17,.09,verm),(.63,.06,gold),(.745,.113,door)]:
            bar(prev+Z*off,p+Z*off,w,m)
        for k in range(1,5):bar(prev.lerp(p,k/5)+Z*.18,prev.lerp(p,k/5)+Z*.64,.052,red)
    prev=p
flush('曲栏')
for j in range(32):
    xx=-29.6-j*.57;yy=96.75+3.9*(1-exp(-j*.225))+.65*sin(j*.33)
    slab(xx,yy,.568,1.28,.051,pick(flags))
    for k in (-1,1):rock(xx,yy+k*R(.62,.88),.031,R(.08,.31),R(.09,.29),.036,moss)
flush('苔径')
for x,y,t,h in [(-34.88,97.42,'垂杨',8.1),(-43.3,100.84,'海棠',6.12),(-48,98.3,'梨',8.6),(-32.5,105.9,'梨',7.48),(-42,110,'梨',9.4),(-61,108,'垂杨',9),(-57,112.5,'桃',6.8),(-64,99,'梨',8.4)]:
    plant(x,y,h,t,1.1);meadow(x,y,2.67,2,28)
path([(-35,97.39,3.36),(-36,96.72,3.46),(-36.9,96,3.23),(-37.3,95.51,2.84),(-37.63,95,2.28)],[.11,.074,.061,.039,.013],bark)
flush('越墙柳枝')
for p in [(-42,97.4),(-32,112),(-58,98),(-66,106),(-51,113),(-28,101)]:bamboo(*p)
for x,y in [(-42.54,99.32),(-33,101.5),(-43.51,103.6),(-48,98.2)]:
    for j in range(25):
        p=V((x+R(-1,1),y+R(-.6,.6),0));q=p+Z*R(.29,.72)
        rod(p,q,.009,emerald[0],5)
        for i in range(9):leaf(p.lerp(q,R(.2,.83)),R(.1,.26),pick(emerald),R(0,tau),R(.2,1))
        for k in range(12):
            a=k*tau/12
            ball(q+V((.074*cos(a),.074*sin(a),.018)),(.05,.05,.044),pink if j%2 else rose,6,4)
        ball(q+Z*.057,.037,gold,8,4)
    flush('牡丹')
for x in [-38,-36,-34]:
    for y in [106,107.7]:rod((x,y,0),(x,y,2.68),.067,honey)
for y in [106,107.7]:rod((-38.4,y,2.55),(-33.6,y,2.55),.086,beam)
for k in range(14):
    x=-38.41+.365*k
    rod((x,105.7,2.68),(x,108,2.68),.043,honey)
    for j in range(5):place(pick(sprigs['梨']),(x,105.9+.39*j,2.67+R(-.14,.13)),R(0,tau),.52)
flush('荼蘼架')
for i in range(1400):
    p=V((R(-54,-29),R(96.5,102),R(.058,.067)))
    leaf(p,R(.02,.078),pick([pink,petal,rose]),R(0,tau),.122)
flush('落英')
cam((-29.2,99.87,2.01),(-42,101.35,2.03),29)
cam((-35.52,103.31,1.61),(-39.8,99.56,1.56),37,'_三愿',night=True)
cam((-40.87,105.6,1.45),(-52,106.24,1.05),39,'_池塘')

