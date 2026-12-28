from pathlib import Path
driver=(Path(__file__).parent/'detail_render.py').read_text(encoding='utf8')
driver=driver.replace("kind.startswith('interiors')","kind=='ritual'").replace("    if o['night'] or 'proof' in args:pass","    if o['night']:o['png']=o['png'][:-4]+'_法会.png'").replace("'_精修.png'","'_法会.png'").replace('s.cycles.samples=28','s.cycles.samples=32')
exec(compile(driver,'detail_render.py','exec'))
