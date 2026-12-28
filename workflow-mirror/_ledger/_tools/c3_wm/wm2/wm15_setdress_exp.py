"""WM1.5 Prop | offline parallel derivative of wm15_simple.py.
Blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P wm15_setdress_exp.py
No overwrite. --check runs all geometry tests in memory. --verify reopens the outputs.
"""
import sys, json, hashlib, time, math, random
from math import cos, sin, pi, tau
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view


here = Path(__file__).resolve().parent
root = here.parents[3]
out = root / '00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1'
W, H = 1344, 756
Z = V((0, 0, 1))
LIGHT = V((math.sin(math.radians(285))*math.cos(math.radians(35)),
           math.cos(math.radians(285))*math.cos(math.radians(35)), math.sin(math.radians(35))))

src=out/'WM1_5_C03b_P1_simple_bg_matchanchor.blend'
plate=root/'00_全剧/drafts/D1_EP01/CROP-S01-Corridor_clean_v2.jpg'
png=out/'WM1_5_Prop_C03b_P1_simple_bg.png'
hybrid=out/'2_5D_Prop_C03b_P1_hybrid.png'
blend=png.with_suffix('.blend')
report=root/'_ledger/reviews/raw_research_20261228_setdress_explore/WM15_Prop_codex_report.md'
paths=(png,hybrid,blend,report)
verify='--verify' in sys.argv
check='--check' in sys.argv
if not verify and not check:
    for file in paths:
        if file.exists() or file.is_symlink(): raise FileExistsError(file)

def project_px(point):
    p=world_to_camera_view(S,cam,V(point))
    return V((W*p.x,H*(1-p.y)))

def bvh(obs):
    vs,fs=[],[]
    for ob in obs:
        n=len(vs)
        vs.extend(v.co[:] for v in ob.data.vertices)
        fs.extend(tuple(i+n for i in p.vertices) for p in ob.data.polygons)
    return BVHTree.FromPolygons(vs,fs)


def load(path):
    global S, R, cam, sun, hall, props, p1, poses, contacts, O
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    S = bpy.context.scene
    O = S.objects
    R, cam = S.render, S.camera
    sun, = [o for o in O if o.type == 'LIGHT']
    groups = {c.name[:2]: c for c in S.collection.children}
    hall, props, p1 = (groups[k] for k in ('01', '02', '11'))
    poses = {1: p1}
    contacts = json.loads(S['contacts'])
    bpy.context.view_layer.update()
    assert (R.resolution_x, R.resolution_y, R.resolution_percentage) == (W, H, 100)
    assert R.engine == 'BLENDER_EEVEE' and not R.film_transparent
    assert S.eevee.use_raytracing and S.eevee.use_fast_gi and S.eevee.use_shadows
    assert S.eevee.fast_gi_method == 'AMBIENT_OCCLUSION_ONLY'
    assert sun.data.type == 'SUN' and sun.data.use_shadow
    assert (sun.matrix_world.to_3x3() @ Z - LIGHT).length < 1e-5
    assert (cam.location - V((-.912, -3.03, 1.16))).length < 1e-5 and cam.data.lens == 28
    assert all(not c.hide_render for c in (hall, props, p1))
    assert all(o.matrix_world.is_identity for c in (p1, props, hall) for o in c.objects)

def meshes():
    return [o for o in O if o.type == 'MESH']

def stats():
    fg = list(p1.objects) + list(props.objects)
    return (len(meshes()), len(hall.objects), len(p1.objects), len(props.objects),
            sum(len(o.data.polygons) for o in fg))

def ground():
    seat = bvh([O[n] for n in ('凳面拼板', '攒边', '抹头')])
    legs = O['欢郎 · 袍前幅']
    indices = {j for i, j in seat.overlap(bvh([legs]))}
    sides = [sum((legs.data.polygons[j].center.x-.206)*s > 0 for j in indices) for s in (-1, 1)]
    bottom = lambda name: min(v.co.z for v in O[name].data.vertices)
    height = max(v.co.z for v in O['凳面拼板'].data.vertices)
    hip = bottom('欢郎 · 下摆') - height
    bag = len(seat.overlap(bvh([O['麻布包袱']])))
    twig = len(bvh([O['袱结']]).overlap(bvh([O['梨枝']])))
    assert min(*sides, bag, twig) > 0
    for name in ('红娘 · 鞋底', '欢郎 · 鞋底', '四足', '足端', '大方石'):
        if name == '大方石':
            assert max(v.co.z for v in O[name].data.vertices) == 0
        else:
            assert bottom(name) == 0
    return sides, hip*1000, bag, twig

def fk():
    bodies = sorted((o for o in p1.objects if 'FK_m' in o), key=lambda o: o.name)
    assert len(bodies) == 2
    woman = next(o for o in bodies if o.name.startswith('红娘'))
    assert abs(woman['height_m']-1.56) < 1e-5 and abs(sum(o['height_m'] for o in bodies)-3.06)<1e-5
    return [o['FK_m'] for o in bodies], json.loads(woman['FK_m'])

def projections():
    near = project_px((-1.156,-1.04,1.16))
    door = project_px((0,5.345,1.31))
    tl = project_px((-.7925,5.345,2.456))
    br = project_px((.7925,5.345,.144))
    assert .40*W <= near[0] <= .48*W and door[0] > W/2 and tl[0] < br[0]
    results = []
    light = sun.matrix_world.to_3x3() @ Z
    for name,x,y in [('近柱',-1.156,-1.04),('次柱',-1.156,1.51),('三柱',-1.156,4.06),
                     ('裙摆',-.48,0),('鞋',.13,-.51),('凳左前足',-.019,-.071),('凳右前足',.849,-.071)]:
        p = V((x,y,0))
        q = p+V((-light.x,-light.y,0))*(.15/light.z)
        dx,dy = project_px(q)-project_px(p)
        assert dx>0 and dy>0
        results.append(f'{name} {math.degrees(math.atan2(dy,dx)):.2f}°')
    return near, door, tl, br, results

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def xy(p):
    return f'({p[0]:.2f}, {p[1]:.2f})'


names=['21 花几与山茶','22 条案与清供','23 梁下素纱与宫灯','24 庭石与竹']
def mesh(name,points,faces,bevel=0):
    m=bpy.data.meshes.new(name)
    m.from_pydata(points,[],faces)
    m.update()
    m.materials.append(mat)
    o=bpy.data.objects.new(name,m)
    group.objects.link(o)
    if bevel:
        mod=o.modifiers.new('细倒角','BEVEL')
        mod.width=bevel
        mod.segments=2
        mod.harden_normals=True
    return o

def box(name,x,y,z,w,d,h,b=.003):
    return mesh(name,[(x+i*w/2,y+j*d/2,z+k*h) for k in (0,1)
                     for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
                [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],b)

def loft(name,rings,cap=True):
    n=len(rings[0])
    faces=[(k+i,k+(i+1)%n,k+(i+1)%n+n,k+i+n)
           for k in range(0,(len(rings)-1)*n,n) for i in range(n)]
    if cap: faces += [tuple(reversed(range(n))),tuple(range(len(faces),len(faces)+n))]
    return mesh(name,sum(rings,[]),faces)

def turn(name,x,y,z,profile,n=16,phase=0):
    return loft(name,[[(x+r*cos(tau*i/n+phase),y+r*sin(tau*i/n+phase),z+h)
                        for i in range(n)] for h,r in profile])

def rod(name,a,b,r,r2=None,n=8,flat=False):
    a,b=V(a),V(b)
    w=Z if flat else (b-a).normalized()
    u=Z if abs(w.z)<1e-7 else w.orthogonal().normalized()
    v=w.cross(u)
    return loft(name,[[p+(u*cos(tau*i/n)+v*sin(tau*i/n))*radius for i in range(n)]
                      for p,radius in ((a,r),(b,r2 or r))])

def leaf(name,a,d,width,bend):
    a,d=V(a),V(d)
    u=V((-d.y,d.x,0)).normalized()*width
    mid=a+d*.46+Z*bend
    return mesh(name,[a,mid+u,mid+Z*width*.4,mid-u,a+d],
                [(0,2,1),(0,3,2),(1,2,4),(2,3,4)])

def furniture(tag,x,y,w,d,h):
    box(tag+'面',x,y,h-.045,w,d,.045,.005)
    box(tag+'束腰',x,y,h-.073,w-.046,d-.046,.028)
    for i in (-1,1):
        dx=(w/2-.052)*i
        dy=(d/2-.052)*i
        box(tag+'长牙',x+dx,y,h-.133,.033,d-.10,.061)
        box(tag+'横牙',x,y+dy,h-.133,w-.10,.033,.061)
        box(tag+'横枨',x,y+dy,.115,w-.10,.022,.027)
        for j in (-1,1):
            box(tag+'足',x+dx,y+j*dy,0,.046,.046,h-.072)
    if tag=='花几':
        box(tag+'屉板',x,y,.14,w-.082,d-.082,.024)
    else:
        box(tag+'长枨',x+.093,y,.148,.024,d-.10,.029)

def camellia():
    x,y,h=.655,-.585,.515
    furniture('花几',x,y,.372,.372,h)
    turn('折沿盆',x,y,h,[(0,.097),(.02,.097),(.024,.11),(.151,.153),
         (.156,.166),(.174,.166),(.178,.15),(.153,.141)],20)
    turn('盆土',x,y,h+.147,[(0,.141),(.012,.141)],20)
    root=V((x,y,h+.153))
    fork=root+V((-.034,0,.125))
    rod('山茶主枝',root,fork,.022,.014)
    rng=random.Random(57)
    for j,(dx,dy,dz) in enumerate([(-.174,.012,.049),(-.023,.108,.088),(.03,-.112,.098),
                            (.155,.055,.12),(-.048,-.059,.164),(.075,.044,.205),(-.164,-.096,.056)]):
        tip=fork+V((dx,dy,dz))
        rod('山茶分枝',fork,tip,.011,.005)
        for i in range(11):
            a=i*2.40+j
            start=fork.lerp(tip,.45+.054*i)
            d=V((cos(a),sin(a),rng.uniform(-.55,.9)))*rng.uniform(.077,.126)
            leaf('山茶叶',start,d,.032,.016)
        if j in (0,2,4,5):
            top=tip+Z*.015
            turn('茶花心',*tip,[(-.006,.011),(.03,.022),(.04,.008)],8)
            for i in range(6):
                a=tau*i/6
                leaf('山茶瓣',top-Z*.012,(.046*cos(a),.046*sin(a),.032),.023,.005)

def console():
    x,y,h=1.343,1.38,.813
    furniture('条案',x,y,.348,1.55,h)
    turn('长颈瓶',1.314,.957,h,[(0,.058),(.016,.058),(.03,.067),(.088,.093),(.129,.09),
         (.174,.067),(.2,.034),(.318,.026),(.34,.039),(.35,.039),(.35,.028),(.315,.019)])
    for i in range(2):
        xx=1.278+i*.093
        rod('书卷', (xx,1.267,h+.039),(xx,1.628,h+.039),.039,n=12)
        rod('卷轴', (xx,1.25,h+.039),(xx,1.645,h+.039),.012)
    turn('香炉',x,1.897,h,[(0,.053),(.016,.053),(.028,.072),(.066,.092),(.083,.081),
         (.088,.087),(.096,.087),(.114,.031),(.117,.012),(.135,.018),(.142,.009)],12)
    for i in (-1,1):
        rod('炉耳',(x+i*.077,1.897,h+.066),(x+i*.11,1.897,h+.109),.011)

def pendants():
    # Detachable folded textile. Its only support is the underside of the transverse beam.
    rows=[]
    for j in range(10):
        t=j/9
        row=[]
        for i in range(49):
            u=i/48
            a=12*pi*u+.45*sin(7*u)+t*.47
            bottom=2.095-.215*sin(pi*u)**1.3-.055*u+.016*cos(a)
            row.append((.352+1.134*u+.023*t*sin(7*u),1.506+(.038+t*.021)*cos(a)+.015*t*sin(10*u),
                        3.0275*(1-t)+bottom*t))
        rows.append(row)
    o=mesh('素纱垂片',sum(rows,[]),[(i,i+49,i+50,i+1) for j in range(9) for i in range(j*49,j*49+48)])
    mod=o.modifiers.new('片厚','SOLIDIFY')
    mod.thickness=.003
    mod.offset=0
    x,y=-1.976,1.032
    point=O['挑檐椽'].ray_cast(V((x,y,2.7)),Z)
    assert point[0]
    rod('灯绳',(x,y,1.873),point[1],.006)
    phase=.23
    turn('素绢六角宫灯',x,y,1.511,[(0,.094),(.058,.162),(.335,.162),(.404,.094)],6,phase)
    for i in range(6):
        a=phase+tau*i/6
        u,v=cos(a),sin(a)
        for (h,r),(h2,r2) in zip([(1.511,.094),(1.569,.162),(1.846,.162)],[(1.569,.162),(1.846,.162),(1.915,.094)]):
            rod('灯骨',(x+u*r,y+v*r,h),(x+u*r2,y+v*r2,h2),.006)
    for z in [1.49,1.913]:
        turn('灯盖',x,y,z,[(0,.105),(.024,.105)],6,phase)
    turn('灯纽',x,y,1.937,[(0,.046),(.032,.019)],8)
    turn('灯穗',x,y,1.333,[(0,.023),(.109,.012),(.126,.021),(.145,.009),(.159,.009)],8)

    for ob in group.objects:
        if ob.name.startswith(('灯骨','灯盖','灯纽','灯穗','素绢')):
            for v in ob.data.vertices:
                v.co=V((x,y,1.622))+(v.co-V((x,y,1.645)))*.872
            ob.data.update()

def garden():
    rng=random.Random(19)
    def stone(x,y,levels):
        x+=.35; y-=.965
        rings=[]
        for h,dx,r,d in levels:
            ring=[]
            for i in range(9):
                a=i*tau/9+rng.uniform(-.12,.12)
                k=rng.uniform(.78,1.14)
                ring.append((x+dx+k*r*cos(a),y+k*d*sin(a),-.2+h))
            rings.append(ring)
        o=loft('湖石',rings)
        tri=o.modifiers.new('石面','TRIANGULATE')
    stone(-3.09,2.64,[(0,0,.46,.258),(.118,.021,.547,.284),(.265,-.035,.359,.238),(.321,-.029,.227,.155)])
    stone(-3.31,2.639,[(.145,0,.203,.18),(.38,-.062,.187,.156),(.515,-.123,.105,.138),
                       (.666,-.137,.152,.171),(.794,-.024,.148,.166),(.868,-.084,.082,.084)])
    stone(-2.96,2.66,[(.116,0,.242,.229),(.32,.056,.136,.16),(.548,.014,.106,.116),
                      (.667,.078,.165,.167),(.78,.081,.058,.094)])
    stone(-3.18,2.641,[(.586,0,.067,.075),(.656,.029,.262,.123),(.755,-.021,.291,.153),
                       (.85,-.02,.172,.117),(.913,.036,.092,.072)])
    stone(-2.59,2.473,[(0,0,.203,.136),(.145,.027,.224,.191),(.292,-.017,.177,.137),(.346,-.085,.088,.087)])
    for j,(x,y,h,slant) in enumerate([(-3.85,2.65,1.94,-.26),(-3.81,2.88,2.34,.125),
                 (-3.73,3.31,1.72,-.179),(-3.49,3.46,2.026,.24),(-3.61,3.37,2.51,.016)]):
        base=V((x+.61,y-1.245,-.2))
        axis=V((slant*.77,.029,h*.78))
        rod('竹竿',base,base+axis,.019,.01,9,True)
        for k in range(1,9):
            p=base+axis*(k/9)
            rad=.023-k*.001
            rod('竹节',p,p+axis*.009,rad,flat=True)
            if k<4 or (k+j)%2: continue
            for side in [-1,1]:
                q=p+V((side*rng.uniform(.14,.324),rng.uniform(-.17,.17),rng.uniform(.11,.26)))
                rod('竹枝',p,q,.006,.002)
                for i in range(6):
                    leaf('竹叶',p.lerp(q,.36+.125*i),(side*rng.uniform(.054,.19),rng.uniform(-.101,.105),
                         rng.uniform(-.169,.064)),.016,.029)

def bundle(prefix):
    # Keep assemblies easy to select. No merging or remeshing of the reference.
    parts=[ob for ob in group.objects if ob.name.split('.')[0]==prefix]
    if len(parts)<2:return
    vs,fs=[],[]
    for ob in parts:
        m=ob.data
        off=len(vs)
        vs.extend(v.co[:] for v in m.vertices)
        fs.extend(tuple(i+off for i in f.vertices) for f in m.polygons)
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(m)
    mesh(prefix,vs,fs)

def build():
    global mat, group
    mat,=bpy.data.materials
    for name,fn in zip(names,(camellia,console,pendants,garden)):
        group=bpy.data.collections.new(name)
        S.collection.children.link(group)
        fn()
        for tag in ['茶花心','山茶分枝','山茶叶','山茶瓣','竹节','竹枝','竹叶','灯骨','炉耳']:
            bundle(tag)
    bpy.context.view_layer.update()
    R.filepath='//'+png.name
    S['variant']='WM1.5 Prop / setdress study'
    bpy.context.preferences.filepaths.save_version=0


def signature():
    h=hashlib.sha256()
    for o in sorted([*hall.objects,*props.objects,*p1.objects],key=lambda a:a.name):
        h.update(o.name.encode())
        h.update(np.array([v.co[:] for v in o.data.vertices],np.float32).tobytes())
        h.update(np.array([l.vertex_index for l in o.data.loops],np.int32).tobytes())
        h.update(np.array([p.loop_total for p in o.data.polygons],np.int32).tobytes())
    return (h.hexdigest(),fk()[0],S['contacts'],tuple(cam.matrix_world.to_quaternion()),
            cam.data.shift_x,cam.data.shift_y,sun.data.energy,sun.data.angle,S.eevee.taa_render_samples)

def hands():
    fingers=O['红娘 · 手指']
    a=bvh([fingers])
    values=[]
    for name in ['压线','窄袖']:
        b=bvh([O['欢郎 · '+name]])
        values.append((min(b.find_nearest(v.co)[3] for v in fingers.data.vertices)*1000,len(a.overlap(b))))
    return values

def support():
    records={}
    for prefix,receiver in [('花几足','大方石'),('条案足','大方石'),('湖石','院石'),('竹竿','院石'),
            ('折沿盆','花几面'),('长颈瓶','条案面'),('书卷','条案面'),('香炉','条案面'),
            ('素纱垂片','横梁'),('灯绳','挑檐椽')]:
        dif=[]
        sign=1 if receiver in ('横梁','挑檐椽') else -1
        for ob in O:
            if ob.name.split('.')[0]!=prefix:continue
            points=[v.co for v in ob.data.vertices]
            level=max(p.z*sign for p in points)
            if prefix=='湖石' and level<.199:continue
            pts=[p for p in points if abs(p.z*sign-level)<.00001]
            p=sum(pts,V())/len(pts)
            ok,q,_,_=O[receiver].ray_cast(p-.05*sign*Z,sign*Z)
            assert ok,(ob.name,p)
            dif.append(abs(q.z-p.z)*1000)
        records[prefix]=(receiver,len(dif),max(dif))
        assert max(dif)<.005,(prefix,dif)
    return records

def raster(groups):
    # Camera-space z buffer, pixel centres. Include the original bench and luggage.
    mask=np.zeros((H,W),np.uint8)
    depth=np.full((H,W),-1.)
    people=np.zeros_like(mask)
    added=np.zeros_like(mask)
    deps=bpy.context.evaluated_depsgraph_get()
    frame=cam.data.view_frame(scene=S)
    f=W*abs(frame[0].z)/(frame[0].x-frame[3].x)
    center=project_px(cam.location+cam.matrix_world.to_3x3()@V((0,0,-1)))
    for i,c in enumerate([p1,props]+groups,1):
        for o in c.objects:
            m=o.evaluated_get(deps).data
            v=np.array([q.co[:] for q in m.vertices])-np.array(cam.location)
            z=1/v[:,1]
            pts=np.column_stack((center.x+f*v[:,0]*z-.5,center.y-f*v[:,2]*z-.5,z))
            for tri in m.loop_triangles:
                (x,y,d),(a,b,e),(g,h,k)=pts[list(tri.vertices)]
                l=max(0,math.ceil(min(x,a,g)));r=min(W,math.floor(max(x,a,g))+1)
                t=max(0,math.ceil(min(y,b,h)));u=min(H,math.floor(max(y,b,h))+1)
                if r<=l or u<=t:continue
                a-=x;b-=y;g-=x;h-=y
                det=a*h-b*g
                if abs(det)<1e-8:continue
                xx=np.arange(l,r)-x;yy=np.arange(t,u)[:,None]-y
                A=(h*xx-g*yy)/det;B=(a*yy-b*xx)/det
                keep=(A>=0)&(B>=0)&(A+B<=1)
                if i==1:people[t:u,l:r][keep]=1
                if i>2:added[t:u,l:r][keep]=i
                val=d+A*(e-d)+B*(k-d)
                keep&=val>depth[t:u,l:r]
                depth[t:u,l:r][keep]=val[keep]
                mask[t:u,l:r][keep]=i
    return mask,people,added

def plate_pixels():
    im=bpy.data.images.load(str(plate),check_existing=False)
    w,h=im.size
    assert (w,h)==(1140,1098),(w,h)
    data=np.empty(w*h*4,np.float32)
    im.pixels.foreach_get(data)
    bpy.data.images.remove(im)
    data=data.reshape(h,w,4)[::-1]
    x=(np.arange(W)+.5)*w/W-.5
    y=(np.arange(H)+.5)*w/W-.5+335
    x=x.clip(0,w-1.001); a=x.astype(int); b=y.astype(int)
    x=(x-a)[None,:,None];y=(y-b)[:,None,None]
    rows=data[:,a]*(1-x)+data[:,a+1]*x
    return (rows[b]*(1-y)+rows[b+1]*y).astype(np.float32)

def audit():
    assert signature()==base and hands()==dist and ground()==contacts_g
    assert abs(near.x/W-.4046)<.0001
    assert len(bpy.data.materials)==1 and all(o.data.materials[0]==bpy.data.materials[0] for o in meshes())
    bs=bpy.data.materials[0].node_tree.nodes['Principled BSDF'].inputs
    assert abs(bs['Roughness'].default_value-.96)<1e-5 and bs['Emission Strength'].default_value*max(bs['Emission Color'].default_value[:3])==0
    hit=S.ray_cast(bpy.context.evaluated_depsgraph_get(),V((0,4.9,1.31)),V((0,1,0)))
    assert hit[0] and hit[4].name=='厅空墙'
    groups=[S.collection.children[n] for n in names]
    anchors=support()
    print('CHECK',stats(),dist,contacts_g,near,tl,br,shadows,anchors,flush=True)
    global mask
    mask,people,added=raster(groups)
    blocked=np.count_nonzero((mask>=3)&(people>0))
    opening=np.count_nonzero(added[round(tl.y):round(br.y),round(tl.x):round(br.x)])
    photo=np.count_nonzero(added[64:250,1027:1224])
    space=(mask==0).mean()
    pixels=[int((mask==i).sum()) for i in range(3,7)]
    print('CROSS',np.bincount(added[64:250,1027:1224].flatten()));print('VISIBILITY',blocked,opening,photo,space,pixels,flush=True)
    assert all((np.count_nonzero(added[64:250,1027:1224]==i)==0) for i in range(3,7))
    assert not blocked and not opening and not photo and space>=.35 and min(pixels)>0
    return anchors,space,pixels

initial=[sha(f) for f in (src,plate,here/'wm15_simple.py')]
load(src)
before=stats()
base=signature()
dist=hands()
contacts_g=ground()
near,door,tl,br,shadows=projections()
if verify:load(blend)
else:build()
anchors,space,pixels=audit()

def compose():
    # The three EEVEE layers share the original camera, light, sampling and geometry.
    main=S.view_layers[0]
    clean=S.view_layers.new('Bare receivers')
    front=S.view_layers.new('Foreground alpha')
    for c in [props,p1]+[S.collection.children[n] for n in names]:
        clean.layer_collection.children[c.name].exclude=True
    front.layer_collection.children[hall.name].exclude=True
    R.film_transparent=True
    R.use_compositing=True
    S.view_settings.view_transform='Standard'
    S.view_settings.look='None'
    S.view_settings.exposure=0
    S.view_settings.gamma=1
    t=S.compositing_node_group=bpy.data.node_groups.new('Ratio + alpha','CompositorNodeTree')
    def node(ty):return t.nodes.new(ty)
    def link(a,b):t.links.new(a,b)
    def layer(l):
        n=node('CompositorNodeRLayers')
        n.layer=l.name
        return n.outputs
    def mathop(kind,a,b):
        n=node('ShaderNodeMath')
        n.operation=kind
        link(a,n.inputs[0])
        if isinstance(b,float):n.inputs[1].default_value=b
        else:link(b,n.inputs[1])
        return n.outputs[0]
    def mix(kind,f,a,b):
        n=node('ShaderNodeMix')
        n.data_type='RGBA'
        n.blend_type=kind
        if isinstance(f,float):n.inputs[0].default_value=f
        else:link(f,n.inputs[0])
        link(a,n.inputs[6]);link(b,n.inputs[7])
        return n.outputs[2]
    def picture(im):
        n=node('CompositorNodeImage')
        n.image=im
        return n.outputs[0]
    im=bpy.data.images.new('Corridor crop',width=W,height=H,alpha=True,float_buffer=True)
    bg=plate_pixels()[::-1].copy()
    x=bg[:,:,:3]
    x[:]=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
    im.pixels.foreach_set(bg.ravel())
    im.update()
    background=picture(im)
    clay=picture(bpy.data.images.load(str(png),check_existing=False))
    full=layer(main)
    baseplate=layer(clean)
    alpha=layer(front)['Alpha']
    # Full / clean luminance, in scene linear, bounded to avoid amplifying dark noise.
    ratio=mathop('DIVIDE',full['Image'],mathop('MAXIMUM',baseplate['Image'],.0001))
    ratio=mathop('MINIMUM',mathop('MAXIMUM',ratio,.24),1.0)
    shade=mix('MULTIPLY',1.,background,ratio)
    final=mix('MIX',alpha,shade,clay)
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    output=node('NodeGroupOutput')
    link(final,output.inputs[0])
    bpy.context.view_layer.update()


def readpng(file):
    im=bpy.data.images.load(str(file),check_existing=False)
    assert tuple(im.size)==(W,H)
    data=np.empty(W*H*4,np.float32)
    im.pixels.foreach_get(data)
    bpy.data.images.remove(im)
    assert np.isfinite(data).all()
    rgb=data.reshape(H,W,4)[::-1,:,:3]
    assert rgb.std()>.035
    return rgb

def timed(file):
    if file.exists() or file.is_symlink(): raise FileExistsError(file)
    R.filepath=str(file)
    t=time.perf_counter()
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    seconds=time.perf_counter()-t
    print('RENDER',file.name,seconds,flush=True)
    return seconds

def compare():
    a,b=readpng(png),readpng(hybrid)
    bg=plate_pixels()[:,:,:3]
    blank=(mask==0)
    core=~blank
    for d in (-3,3):
        for ax in (0,1):
            core &= np.roll(mask!=0,d,ax)
            blank &= np.roll(mask==0,d,ax)
    delta=(bg-b).mean(axis=2)
    print('QA median changes (8-bit)',np.median(np.abs(a-b)[core])*255,
          np.median(np.abs(bg-b)[blank])*255,flush=True)
    counts=[]
    for x,y,r,t in [(1250,646,1344,756),(1150,438,1344,590),(70,477,466,587),(688,571,1240,755)]:
        counts.append(int(np.count_nonzero((blank & (delta>.026))[y:t,x:r])))
    print('GROUND WINDOWS',counts,flush=True)
    assert np.median(np.abs(a-b)[core])<.02 and np.median(np.abs(bg-b)[blank])<.035
    return counts

if not check and not verify:
    assert not blend.exists()
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True,relative_remap=False)
    load(blend)
    assert audit()==(anchors,space,pixels)
    t1=timed(png)
    compose()
    t2=timed(hybrid)
    load(blend)
if not check:
    counts=compare()
assert initial==[sha(f) for f in (src,plate,here/'wm15_simple.py')]

for name in names:
    c=S.collection.children[name]
    print(name,len(c.objects),sum(len(o.data.polygons) for o in c.objects))
print('SHA SOURCE',initial,'GEOMETRY',base[0],flush=True)
if not check:
    print('SHA OUTPUT',[(f.name,sha(f)) for f in (blend,png,hybrid,Path(__file__))],flush=True)
