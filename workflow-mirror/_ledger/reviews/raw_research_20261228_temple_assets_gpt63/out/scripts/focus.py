from pathlib import Path
import sys
p=Path(__file__).parent
code=(p/'window_render.py').read_text(encoding='utf8').split("exec(compile(driver,")[0]
exec(code)
driver=driver.replace("    if True:pass","""    o.data.dof.use_dof=True
    o.data.dof.aperture_fstop=1.84
    o.data.dof.focus_distance=3.804
    o.data.dof.aperture_blades=8
    o.location.x+=.0274
    o.location.y-=.031
    o.location.z+=.0053
    o['png']=o['png'][:-4]+'_案焦.png'
    if True:pass""")
exec(compile(driver,'detail_render.py','exec'))
