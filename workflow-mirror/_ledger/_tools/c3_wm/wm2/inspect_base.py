import bpy,os,sys,numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
import mpfb_proxy as p
for sex in ['female','male']:
 m='asian-'+sex+'-young'
 print(m,os.path.getsize(os.path.join(p.MACRO_DIR,m+'.target.gz')))
 me=p._load_base(m)
 v=np.array([q.co[:] for q in me.vertices])
 print(v.min(0),v.max(0))
 for z in [.02,.05,.27,.485,.53,.55,.60,.64,.69,.73,.77,.8,.822,.84,.85,.86,.87,.88,.89,.9,.91,.92,.93,.94,.95,.96,.97,.98,.99]:
  a=v[(abs(v[:,2]-z)<.006)&(v[:,0]>=0)]
  if len(a):
   a=a[a[:,0].argsort()]
   print(z, ' '.join('%d..%d y %d..%d'%(*(np.array([q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()])*1000),) for q in np.split(a,np.where(np.diff(a[:,0])>.021)[0]+1)))
 print('mouth, eye etc:',[(k,np.round(x,4)) for k,x in enumerate(v) if x[1]>.059 and x[2]>.9][:8])
 print('groups',[(g.identifier,[i.identifier for i in g.enum_items]) for g in bpy.context.scene.eevee.bl_rna.properties if g.type=='ENUM'])
print(os.listdir(os.path.join(p.MACRO_DIR,'..','..','3dobjs')))

