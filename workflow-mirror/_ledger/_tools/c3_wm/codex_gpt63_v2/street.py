wood=(.41,.29,.20)
tile=(.19,.22,.26)
stone=(.49,.48,.45)
wall=(.77,.73,.64)
dark=(.18,.12,.09)
if scene=='S02':
    part((0,0,-.12),(220,180,.24),(.28,.44,.48))
    for i in range(80):
        part((17.25-i*.5,0,.62),(.494,3.2,.14),wood)
    for x in range(-20,17,4):
        part((x,0,.22),(3.6,5,.6),dark)
        for side in (-1,1):
            part((x,side*2.48,.23),(3.54,1.65,.57),dark,None,True)
            part((x,side*1.55,.94),(.14,.14,.55),wood)
            part((x,side*1.55,1.19),(.2,.2,.08),stone)
    for x in (-27,22):
        part((x,0,.33),(9,90,.66),stone)
    for y in (-13,16):
        part((-28.5,y,2.44),(3.2,4.5,3.6),wall)
        for j in range(5):part((-28.5,y,4.32+.24*j),(4.5-.64*j,6-.4*j,.25),tile)
    part((14,-10,.35),(3,1.8,.7),tile)
    part((14,-10,1.2),(2,.9,.95),tile,None,True)
    part((12.8,-10,1.45),(.75,.66,.64),tile,None,True)
    for i in range(70):
        part((-18+i*.5,-13+math.sin(i*13)*1.6,.008),(.18,.4+i%6*.26,.012),(.8,.75,.56))
    for i in range(22):
        part((-46,-60+6*i,0),(15,17,8+i%5*3),(.46,.53,.54),None,True)
else:
    part((0,-6,-.11),(60,24,.2),stone)
    for i in range(-10,11):
        part((i*1.6,-3,-.05),(1.59,6,.1),(.56,.55,.51))
    for x,w in [(-7.9,16.2),(10,16)]:part((x,.24,2),(w,.48,4),wall)
    part((1.1,2,1.6),(2.4,.1,3.2),dark)
    for x in [-12,-9,-6,-3,.13,2.07,5,8,11]:
        part((x,-.12,1.72),(.19,.24,3.44),wood)
        part((x,-.12,.17),(.31,.35,.34),tile)
    for x in (-7.5,-4.5,-1.5,3.5,6.5):
        part((x,-.04,1.75),(2.3,.1,1.62),dark)
        for j in range(9):part((x-1+j*.25,-.11,1.75),(.06,.07,1.62),wood)
        for z in (1,1.72,2.5):part((x,-.11,z),(2.36,.08,.075),wood)
    part((0,-.16,3.3),(36,.35,.32),wood)
    part((1.1,-.27,2.93),(1.84,.17,.54),dark)
    part((0,.1,3.86),(36,3,.23),tile).rotation_euler.x=.29
horse=link('坐骑')
coat=(.46,.31,.21)
part((0,0,.586),(1.35,.424,.422),coat,horse,True)
part((0,0,.776),(.52,.46,.108),dark,horse,True)
part((-.53,0,.833),(.325,.30,.66),coat,horse,True).rotation_euler.y=-.48
part((-.798,0,1.036),(.49,.257,.264),coat,horse,True).rotation_euler.y=-.55
for side in (-1,1):
    part((-.697,.085*side,1.177),(.079,.064,.146),coat,horse,True)
    part((-.81,.124*side,1.086),(.039,.025,.039),dark,horse,True)
part((.708,0,.457),(.103,.117,.55),dark,horse,True).rotation_euler.y=-.31
legs=[]
for i in (-1,1):
    for j in (-1,1):
        pivot=link('腿',None,horse)
        pivot.location=(i*.446,j*.129,.52)
        legs.append((pivot,i*j))
        part((0,0,-.12),(.163,.135,.365),coat,pivot,True)
        part((0,0,-.342),(.084,.091,.303),coat,pivot,True)
        part((0,0,-.48),(.125,.109,.08),dark,pivot,True)
def travel():
    if scene=='S02':
        span=next(row[-1] for row in DATA.S02_V3 if row[0]==sid)
        if not span:
            horse.location.z=-30
            return
        p=max(0,2*u-1) if 'C07' in sid else u
        horse.location=(span[0]+(span[1]-span[0])*p,0,.69)
        moving=span[0]!=span[1] and p>0
    else:
        horse.location=(-1.7+1.5*u if 'C01' in sid else -.2+1.4*u,-3.4,0 if len(cast)==3 else -30)
        moving=True
    for leg,sign in legs:
        angle=sign*math.radians(12)*math.sin(2*math.pi*t) if moving else 0
        leg.rotation_euler.y=angle
        leg.scale.z=1/math.cos(angle)
