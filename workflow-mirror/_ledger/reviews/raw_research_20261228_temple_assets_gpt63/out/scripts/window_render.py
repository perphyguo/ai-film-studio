from pathlib import Path
driver=(Path(__file__).parent/'detail_render.py').read_text(encoding='utf8')
driver=driver.replace("kind.startswith('interiors')","kind=='window'").replace("    if o['night'] or 'proof' in args:pass","    if True:pass").replace('s.cycles.samples=28','s.cycles.samples=32').replace("            if l.name.startswith('烛光'):","            if l.name.startswith('琴面'):continue\n            if l.name.startswith('烛光'):").replace('exposure=-.55','exposure=.041')
exec(compile(driver,'detail_render.py','exec'))
