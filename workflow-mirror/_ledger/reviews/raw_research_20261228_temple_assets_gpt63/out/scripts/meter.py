from pathlib import Path
exec((Path(__file__).parent/'common.py').read_text(encoding='utf8'))
include('architecture')
include('axis')
s.camera=bpy.data.objects[units['EXT-03']['collection']]
s.render.filepath=str(root/'tmp/meter.png')
print('TOTAL',stats(s.objects),flush=True)
bpy.ops.render.render(write_still=True)
print('SECONDS',time.perf_counter()-t0)

