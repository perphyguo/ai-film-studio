# P3. Regenerate the reusable detailed set without touching the first-pass files.
from pathlib import Path
exec((Path(__file__).parent/'common.py').read_text(encoding='utf8'))
def amend(name,changes):
    code=(libdir/(name+'.py')).read_text(encoding='utf8')
    for old,new in changes:
        assert old in code,old
        code=code.replace(old,new)
    exec(compile(code,name+'.py','exec'),globals())
amend('interior_kit',[
    ("ring((x+a*w*.421,y,z+h*.32),w*.093,.019,gold)","""if pull>.44:
            path([(x+a*w*(.5-(1-pull)*.25)+w*(1-pull)*.267*cos(t*tau/36),y+.136*sin(t*tau/36),z+h*.31) for t in range(36)],.014,gold,8,True)
            xx=x+a*w*(.5-(1-pull)*.25)
            rod((xx,y-.135,z+h*.31),(xx+.04,y-.165,z+h*.31-.23),.011,brass)
            lathe((xx+.04,y-.165,z+h*.31-.47),[(0,.038),(.205,.02),(.23,.033),(.269,.02)],gold,16)"""),
    ("solid(x,y-.323,.53,1.42,1.53,.152,m)","""solid(x,y-.323,.53,1.42,1.53,.152,m)
    for b in range(21):
        path([(x-.693+j*.0693,y+.421-b*.072,.683+.021*sin(j*.65+.42*b)+.032*sin(j*.86)) for j in range(21)],.039,m,9)"""),
    ("-.017*j),.341+.055*sin(j*pi/8)","-.015*j),.327+.073*sin(j*pi/9)"),
    ("'南东南北'","'南东北西'"),
    ("W*D*14,'ffe1ac'","W*D*6.4,'ffebd6'"),
    ("W*D*6,'ffead3'","W*D*1.01,'fff3dc'"),
    ("W*D*5,'d8eaff'","W*D*2.01,'b1d6ff'"),
    ("W*D*4.8,'ffe1be'","W*D*1.07,'ffede0'"),
    ("W*D*8,'ffde9f'","W*D*2.2,'ffe5bc'"),
    ("11*k,'ff922b'","5.8*k,'ff922b'"),
    ("emit=2.25","emit=1.48"),
    ("    light('东格主光'","    backdrop(i,X,Y,H)\n    light('东格主光'")])
amend('statues',[
    ("at('金身", """ball((0,-.05,.122),(.727,.44,.125),cloth,36,14)
    for q in (-1,1):
        ball((.25*q,-.426,.551),(.147,.103,.088),m,16,10)
        for j in range(3):
            path([(q*.265,-.382-j*.021,.537),(q*.378,-.441,.599+j*.009),(q*.49,-.375,.728+j*.029)],[.009,.019,.004],robe)
    at('金身"""),
    ("(.21,.67,.44,0)","(.05,.51,.34,0),(.21,.67,.44,0)"),
    ("(.201,.139),(.345,.15)","(.201,.149),(.376,.148)"),
    ("1.453,2.134","1.42,2.134"),
    ("(0,4.24,4.4)","(0,4.24,4.69)"),("4.31,4.4","4.31,4.69"),("4.45,4.4","4.45,4.69"),("4.173,4.4+","4.173,4.69+"),
    ("(0,2.84,4))","(0,2.84,4))"),
    ("2.134)","2.134)"),
    ("467,'ffcb78'","184,'fff1ca'"),
    ("(-.25,-4.77,1.61),(0,1.81,2.935),14.3","(-.05,-4.84,1.78),(0,1.81,2.893),14.6"),
    ("(-3.9,-3.48,1.61),(.16,2.43,2.879),18","(-2.28,-4.35,1.72),(.16,2.43,2.824),15.8"),
    ("solid(x,y,z,.946","solid(x,y,z,.946"),
    ("flush('身光", """for q in (-1,1):
        for j in range(25):
            x=q*(3.33+j*.154);h=2.93+1.04*cos(j*.387)
            lathe((x,4.813,.33),[(0,.069),(h,.059),(h+.368,.006)],brass,8)
    flush('身光"""),
    ("flush('素木","flush('素木"),
    ("rod((5.6,1.67","""for x in [5.23,5.97]:
        bar((x,1.648,.76),(x,1.884,1.123),.113,walnut)
    rod((5.6,1.67""")])
amend('rooms',[
    ("10.23,3.57,rust,.835","10.23,3.57,rust,.869"),
    ("drape(4.37,2.58,.37,.52,3.04,rose)","solid(0,2.47,.766,.163,.059,.018,gold)"),
    ("(1.524,-3.043,1.636),(-.241,.84,1.112),16","(-.579,-3.086,1.625),(.38,.81,1.13),15.4"),
    ("(-1.429,.459,1.425),(.631,2.49,1.012),31","(-1.111,.446,1.328),(.631,2.49,.973),32"),
    ("(.516,-5.918","(.516,-5.918"),
    ("    for k in range(31):","    for k in range(31):"),
    ("    for j in range(7):","    for j in range(7):")])
# keep carved surfaces clean, remove the generic exterior weathering mask
for m in bpy.data.materials:
    if not m.use_nodes:continue
    t=m.node_tree;bs=t.nodes.get('Principled BSDF')
    if not bs:continue
    ip=bs.inputs['Base Color']
    if ip.is_linked:
        a=ip.links[0].from_node
        if a.type=='MIX_RGB' and a.blend_type=='MIX' and a.inputs[1].is_linked:
            t.links.new(a.inputs[1].links[0].from_socket,ip)
    for node in t.nodes:
        if node.type=='BUMP':node.inputs['Strength'].default_value=.135
    if m==plaster or m==gilt or m==robe:
        for l in list(ip.links):t.links.remove(l)
        ip.default_value=color('d4c8ad' if m==plaster else 'e3ac52' if m==gilt else 'b07432')
# transmitted sunlight through translucent paper
t=gauze.node_tree
mixn=nd(t,'MixShader',680,-70)
ray=nd(t,'LightPath',110,-580)
trans=nd(t,'BsdfTransparent',330,-340)
setin(t,mixn,0,ray.outputs['Is Shadow Ray'])
setin(t,mixn,1,t.nodes.get('Principled BSDF').outputs[0]);setin(t,mixn,2,trans.outputs[0])
setin(t,t.nodes.get('Material Output'),'Surface',mixn.outputs[0])
slate=[material('水墨'+str(j),q) for j,q in enumerate(('b8b899','8f9885','6f806f','3f5652','30413e'))]
def painting(x,y,z,w,h):
    solid(x,y,z,w,.048,h,teal)
    solid(x,y-.03,z+.09*h,.863*w,.027,.815*h,cream)
    for v in (0,h):
        rod((x-.56*w,y-.034,z+v),(x+.56*w,y-.034,z+v),.026,walnut)
    for j in range(4):
        pts=[]
        for k in range(51):
            t=k/50
            u=.514-.086*j+.111*sin(t*6.68+j*1.7)+.042*cos(13*t+j*1.238)+.024*sin(31*t)+R(-.014,.014)
            pts.append((x+(t-.5)*w*.862,y-.052-j*.002,z+u*h))
        for v,q in zip(pts,pts[1:]):B.poly([v,q,(q[0],q[1],z+.091*h),(v[0],v[1],z+.091*h)],slate[j])
    ball((x+w*.166,y-.055,z+h*.754),(w*.082,.004,w*.082),rust,24,12)
    for j in range(7):
        xx=x+w*R(-.39,.31);hh=R(.125,.292)*h
        p=V((xx,y-.067,z+.114*h))
        rod(p,p+Z*hh,.006,slate[4],5)
        for k in range(5):
            u=p+Z*hh*(.67+.068*k);b=w*(.077-.011*k)
            B.poly([u+Z*hh*.11,u+V((-b,0,-.021)),u+V((b,0,-.021))],slate[4])
    flush('无款 · 远岫挂轴')
def backdrop(i,X,Y,H):
    light('早照','SUN',(7,-3.7,3.26),5.08,'ffe3b2',.051,(0,0,0))
    if i in (1,2,3,4,6,7,12):
        for j in range(2):
            for a in (-1,1):
                x=a*(X-.17);y=(j-.5)*Y
                bar((x,y,H-.812),(a*(X-.879),y,H-.236),.126,verm)
                for q in (-1,1):bar((x,y,H-.89),(x,y+.68*q,H-.671),.062,gold)
        for j in range(round(X*2/.59)):
            xx=-X+.29+j*.59
            flower(xx,Y-.11,H-.654,.077,gold,6)
        flush('金线花叶 · 替木')
    if i==6:painting(1.365,Y-.046,1.561,.887,1.674)
    if i==7:painting(3.798,Y-.072,1.185,.946,1.986)
    if i in (2,3,12):
        for a in (-1,1):painting(a*X*.607,Y-.065,.915,min(1.61,X*.29),H*.575)
    if i in (5,8,9):painting(-.94 if i!=5 else 3.61,Y-.074,1.062,.893,1.794)
    if i in (4,6,7,3):
        for j in range(32):
            x=R(.12,X*.89);y=R(-Y*.71,.49*Y)
            leaf((x,y,.028),R(.023,.061),pick([petal,pink]),R(0,tau),.17)
        flush('窗前落花')
    if i in (6,7):
        for k in range(6):
            start=V((X+.58,R(-Y*.81,-.2),.2));end=start+V((0,R(.1,.91),R(2.11,4.43)))
            rod(start,end,.024,emerald[0],7)
            for j in range(8):
                p=start.lerp(end,R(.31,.92));q=p+V((0,R(-.68,.68),R(.26,.69)))
                rod(p,q,.011,emerald[1],5)
                for l in range(7):leaf(p.lerp(q,l/7),R(.11,.34),pick(emerald),R(-2.46,2.56),R(-.8,1.3))
        flush('窗外疏影')
s.view_settings.exposure=-.48
sanctuary();hall();lady();study();law();guest(3);back();small(8);small(9);food();arhatroom();guest(12)
for c in s.collection.children:
    c.hide_render=c.hide_viewport=not c.name.startswith('INT_01')
complete('interiors_P3')
