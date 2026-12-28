# Versioned blocking fixes and camera plates, preserving P1 intact.
from pathlib import Path
exec((Path(__file__).parent/'common.py').read_text(encoding='utf8'))
def amend(n,edits):
    src=(libdir/(n+'.py')).read_text(encoding='utf8')
    for a,b in edits:
        assert a in src,a
        src=src.replace(a,b)
    exec(compile(src,n+'.py','exec'),globals())
amend('architecture',[
("            box((x,y+d/2,pl+h*.5),(w,.25,h),plaster)","""            if x==-37 and y>89:
                for a in (-1,1):box((x+a*4.05,y+d/2,pl+h*.5),(1.9,.25,h),plaster)
                box((x,y+d/2,pl+.47),(6.2,.25,.94),plaster)
                box((x,y+d/2,pl+3.335),(6.2,.25,.73),plaster)
                lattice(x,y+d/2+.032,pl+.94,6.2,2.03,paper)
            elif x==-56 and y<70:
                box((x-1.77,y+d/2,pl+h*.5),(10.46,.25,h),plaster)
                box((x+6.18,y+d/2,pl+h*.5),(1.64,.25,h),plaster)
                box((x+4.41,y+d/2,pl+3.65),(1.92,.25,1.5),plaster)
                newdoor(x+4.41,y+d/2,pl,1.9,2.89,.19,'后堂便门',pi)
            else:box((x,y+d/2,pl+h*.5),(w,.25,h),plaster)"""),
("sc=.73","sc=.73")])
include('axis')
include('plant')
include('towers')
amend('wings',[
("front(-56,69,14","front(-56,67.7,14"),
("front(-56,79,10,6","front(-56,79.42,10,5.35"),
("gallery(-53.4,83.91,13.52)","gallery(-47.99,83.91,2.41)"),
("gallery(-37.5,83.91,11.75)","gallery(-40.54,80.52,5.38)"),
("gallery(-51.1,58.9,9.11)","gallery(-50.86,57.78,8.12)"),
("gallery(-45,73.2,24.8,pi/2)","gallery(-45,71.6,28,pi/2)"),
("far()","")])
include('garden')
include('adjust')
def use(i):
    global col,uid
    uid='EXT-%02d'%i;col=bpy.data.collections[units[uid]['collection']]
use(0)
ground=material('苍苔院地','384324','838049','wall')
ob=bpy.data.objects['地景']
ob.data.materials[0]=ground;ob.scale.x=2.56;ob.scale.y=2.56
for x,y,w,d in [(-22.63,72.65,6.8,48),(-33.8,48.17,29.6,4.14),(-23,11,8,4),(-46,11,39,3.61),(-48.18,29,3.02,35),(-30.93,15.4,3.97,5.96),(22.48,48.46,6.82,87.1),(46.5,9.25,41.2,5.81),(45.5,73.16,40,4.11),(32,59.21,14,20.2),(31,48,14.42,3.12),(31,-4.2,10,4.63),(20.78,5.7,27.86,3),(0,-59,8.92,30),(43.4,98,35,2.6),(-22.33,24.6,4.48,37)]:
    pave(x,y,w,d,.024,1.95)
for a in (-1,1):
    for j in range(9):
        x=a*R(80,93);y=R(-20,4)+j*16
        plant(x,y,R(7.2,13.6),pick(['松','槐','桂']))
    for j in range(5):
        plant((30+j*9.2)*a,R(-16,-6),R(7.5,11.9),pick(['松','槐','梨']))
for x,y in [(-54,22),(-66,29),(-52,41),(51,111),(66,99),(-14,102),(65,14)]:
    meadow(x,y,6,5,41);plant(x,y,R(6,9.6),'桂')
for a in (-1,1):
    for j in range(8):
        meadow(a*R(75,104),-10+j*17,13,8,22)
# denser paving to connect south gate to reception, both sides of pagoda
pave(-14.8,9.5,11.67,2.711,.033,1.3)
pave(-31.2,47.09,3.5,3.55,.03,1.55)
pave(58.4,48.5,12.12,2.62,.029,1.6)
pave(44,12.21,36,1.7,.03,1.52)
# move dressing away from steps, adjust cameras
use(11)
aim('EXT_11_西厢崔寓_书院闲阶',(-34.88,80.92,1.61),(-37.25,86.63,1.56),21)
aim('EXT_11_西厢崔寓_厅前',(-54.13,54,1.66),(-56,65,2.41),22)
cam((-36.76,75.71,1.65),(-36.4,87,3.71),22,'_书院外')
cam((-30.32,94.39,1.362),(-37.46,94.761,1.58),24,'_后窗夹道')
use(0)
s.camera.data.ortho_scale=271
s.camera.location.y=49
bird=bpy.data.objects['EXT_00_总平面_鸟瞰']
bird.data.ortho_scale=241
aim(bird.name,(91,-181,193),(0,55,.3),42)
use(14)
aim('EXT_14_塔院与舍利塔',(-52,-12,11),(-31,32,16.31),24)
use(2)
cam((.116,5.78,1.84),(0,32.6,7.23),22,'_晨钟')
use(13)
cam((-33.47,102.74,1.64),(-41.5,99.41,1.614),31,'_花阴')
cam((-37.58,102.04,1.438),(-40.45,99.827,1.319),37,'_月下香案',night=True)
for a in (-1,1):
    light('香案近光','POINT',(-40+.52*a,100,1.343),9.6,'ffa54a',.21)
# architectural context for distant horizon, kept out of the two plates at render time
use(15)
far()
s.view_settings.exposure=-.235
complete('master_P3')

