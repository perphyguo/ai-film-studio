"""Additional close-range sculpture and incense study. Uses the P3 material library."""
from pathlib import Path
here=Path(__file__).resolve().parent
src=(here/'refine.py').read_text(encoding='utf8').split('sanctuary();hall()')[0]
src=src.replace('exec(compile(code,name+',"""if name=='statues':
        p=code.index('    for sign in (-1,1):\\n        ball((sign*.378')
        q=code.index("    at('金身",p)
        code=code[:p]+(here/'kasaya.py').read_text(encoding='utf8')+'\\n'+code[q:]
        code=code.replace("for j in range(25):","for j in range(0):")
        code=code.replace('1.627','1.627').replace('(.201,.149),(.376,.148)','(.201,.146),(.376,.145)')
    exec(compile(code,name+""")
exec(compile(src,'refine.py','exec'))
def ritual_details():
    # cast foliage on the mandorla and flanking textile end banners
    for sign in [-1,1]:
        for k in range(12):
            a=sign*(.34+k*.175)
            def firept(v,r):return (r*sin(a+v),4.385,4.69+r*cos(a+v))
            path([firept(-.064,2.392),firept(-.061,2.55),firept(.013,2.719),firept(.052,2.874),firept(.073,2.694),firept(.044,2.431)],[.017,.052,.038,.006,.035,.02],brass)
        for j in range(3):
            xx=sign*(3.59+j*1.213)
            solid(xx,4.811,1.15,1.139,.059,4.88,blue if j==1 else rust)
            for q in (-1,1):solid(xx+q*.52,4.763,1.15,.018,.02,4.88,gold)
            for k in range(5):
                z=1.674+k*.962
                ring((xx,4.761,z),.363,.017,brass,True,32)
                flower(xx,4.741,z,.31,gold,12)
            for k in range(31):
                p=(xx+(k-15)*.036,4.8,1.15)
                rod(p,(p[0],4.8,.91),.009,brass,5)
    flush('毗邻织幡 · 光焰')
    ma=bpy.data.materials.new('香篆 · 淡烟');ma.use_nodes=True
    nt=ma.node_tree;nt.nodes.clear()
    transparent=nd(nt,'BsdfTransparent',-180,0)
    emission=nd(nt,'Emission',-180,-120)
    setin(nt,emission,0,(.61,.64,.7,1));setin(nt,emission,1,.74)
    mx=nd(nt,'MixShader',120,0)
    setin(nt,mx,0,.049);setin(nt,mx,1,transparent.outputs[0]);setin(nt,mx,2,emission.outputs[0])
    output=nd(nt,'OutputMaterial',340,0);setin(nt,output,0,mx.outputs[0])
    for k in range(-1,2):
        def sp(t):return V((k*.123+.173*t*sin(9*t+.53*k)+t*t*.46,.566+t*.217*cos(7.43*t+k*.313),2.13+t*1.61))
        for j in range(4):
            path([sp(b/45)+V((j*.003*sin(b*.51),.0019*j,0)) for b in range(46)],[.002+(j+1)*.0061*sin(b*pi/45) for b in range(46)],ma,6)
    flush('三炷 · 轻烟')
    # multi-level lotus petals
    for j in range(2):
        for k in range(28):
            a=(k+j*.5)*tau/28
            v=V((sin(a),-cos(a),0));e=V((cos(a),sin(a),0));p=V((0,2.84,1.092+j*.111))
            start=len(B.v)
            for l in range(11):
                t=l/10
                for b in range(9):
                    u=b/4-1
                    B.v.append(p+v*(1.745+.115*sin(t*pi)+.16*t-.046*u*u)+e*(.214*u*max(.001,sin(t*pi))**.73)+Z*(.361*t+.044*u*u))
                    q=len(B.v)-1
                    if b*l:B.face((q-10,q-9,q,q-1),gilt if b in (1,8) else robe,True)
    flush('仰莲 · 双层')
sanctuary()
ritual_details()
cam((-3.44,-3.216,1.58),(0,2.6,2.29),23,'_香烟')
arhatroom()
for c in s.collection.children:c.hide_render=c.hide_viewport=not c.name.startswith('INT_01')
complete('ritual')

