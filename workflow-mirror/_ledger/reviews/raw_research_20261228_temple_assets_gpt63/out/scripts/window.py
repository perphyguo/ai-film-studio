"""EP10 practical paper opening at actor eye line. EP09 qin close-up."""
from pathlib import Path
here=Path(__file__).resolve().parent
src=(here/'refine.py').read_text(encoding='utf8').split('sanctuary();hall()')[0]
exec(compile(src,'refine.py','exec'))
original_lattice=lattice
hole=1.12+3.1136*3.5/13
hz=1.62
def lattice(x,y,z,w,h,m=paper,detail=1):
    if m!=paper or x<0:return original_lattice(x,y,z,w,h,m,detail)
    original_lattice(x,y,z,w,h,None,detail)
    left=hole-.105;right=hole+.105;bottom=hz-.105;top=hz+.105
    for a,b,c,d in [(x-w/2,left,z,z+h),(right,x+w/2,z,z+h),(left,right,z,bottom),(left,right,top,z+h)]:
        solid((a+b)/2,y,c,b-a,.018,d-c,paper)
    inside=[];edge=[]
    for j in range(64):
        a=j*tau/64
        r=.105/max(abs(cos(a)),abs(sin(a)))
        inside.append((hole+.042*cos(a)*R(.87,1.09),y-.004,hz+.039*sin(a)*R(.86,1.15)))
        edge.append((hole+r*cos(a),y-.004,hz+r*sin(a)))
    for j in range(64):
        B.poly([inside[j-1],inside[j],edge[j],edge[j-1]],paper)
        p=V(inside[j]);q=V(inside[j-1]);b=p.lerp(q,.6)+V((R(-.003,.003),R(.002,.009),R(-.004,.005)))
        B.poly([p,q,b],cream)
        if j%3==1:rod(p,p+V((.001,.006,.005)),.0006,linen,4)
study()
# An independent patch restores an unbroken sheet for the preceding take.
box((hole,-3.3,hz),(.21,.003,.21),paper)
cover=finish('EP10 · 完整窗纸补片 · 显示即封孔')
cover.hide_viewport=cover.hide_render=True
# sculpt the qin waist and lacquered top without changing the position of strings
# hide the previous combined qin and incense group, then re-stage.
for ob in col.objects:
    if ob.name.startswith('七弦'):ob.hide_viewport=ob.hide_render=True
x0=.654;y0=2.536;z0=.701
def half(t):
    return .093+.041*t+.012*sin(pi*t)-.032*exp(-((t-.183)/.025)**2)-.018*exp(-((t-.786)/.045)**2)
N=128;M=26
for i in range(N+1):
    t=i/N;r=half(t)
    for j in range(M):
        a=j*tau/M
        B.v.append((x0+(t-.5)*1.378,y0+r*cos(a),z0+.038+.028*sin(a)))
        if i:
            q=i*M+j;l=i*M+(j+1)%M
            B.face((q-M,l-M,l,q),ink,True)
B.face(tuple(reversed(range(M))),walnut);B.face(tuple(range(N*M,N*M+M)),walnut)
for b in (-1,1):
    path([(x0+(i/N-.5)*1.378,y0+b*half(i/N),z0+.038) for i in range(N+1)],.0029,brass,5)
for x in [.023,1.286]:
    solid(x,y0,z0,.051,.142,.018,ink)
    solid(x,y0,z0+.051,.014,.164,.029,honey)
for k in range(7):
    y=y0+(k-3)*.019
    path([(-.024,y,z0+.032),(.023,y,z0+.081),(1.286,y,z0+.081),(1.327,y,z0+.033)],.00147,ivory,8)
    ball((1.327,y,z0+.03),(.012,.007,.014),gold)
for k,t in enumerate((1/8,1/6,1/5,1/4,1/3,2/5,1/2,3/5,2/3,3/4,4/5,5/6,7/8)):
    ball((.023+t*1.263,y0+.079,z0+.059),.0068 if k!=6 else .009,ivory)
inc(1.527,2.489,.701,.687);candle(-.275,2.519,.701)
flush('琴桌 · 断纹七弦及徽位')
light('琴面反光','AREA',(.69,1.761,1.498),22,'ffc783',1.44,(.689,2.441,.773))
s.camera=cam((hole+.042,-3.354,hz+.009),(hole,-3.302,hz),29,'_润纸窥窗')
s.camera.data.clip_start=.002
cam((-.244,1.432,1.252),(.629,2.516,.881),33,'_七弦夜窗',night=True)
complete('window')
