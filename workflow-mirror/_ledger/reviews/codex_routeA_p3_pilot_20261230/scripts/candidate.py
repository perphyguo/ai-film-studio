from pathlib import Path
import sys
src=Path(__file__).with_name('pilot.py').read_text(encoding='utf-8-sig')
exec(src.split("print('PREP'")[0].replace("show_cavity=True","show_cavity=False").replace("show_specular_highlight=True","show_specular_highlight=False").replace("'FXAA'","'OFF'"))
q,a=cast[0]
q.arm.location=(*a['p0'],a['z'])
q.arm.rotation_euler.z=math.radians(a['yaw0'])
s.frame_set(1)
table=bpy.data.objects['束腰案.003']
props=bpy.data.objects['主案 · 盏心']
orig=[o.location.z for o in (table,props)]
results=[]
for name,lens,y,z,gap,aim in [('A',45,.30,1.63,.28,1.235),('B',48,.46,1.76,.29,1.24),('C',50,.54,1.89,.30,1.25)]:
    for o,h in zip((table,props),orig):o.location.z=h+gap-.216
    cam.location=(.23,y,z)
    cam.rotation_euler=(Vector((0,3.17,aim))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    d=dict(d,lens=lens)
    q.mesh.hide_render=False
    bpy.context.view_layer.update()
    act=actor_read(q,a,bpy.context.evaluated_depsgraph_get(),np.array(cam.matrix_world.inverted()))
    pixels=[]
    for hide in [False,True]:
        q.mesh.hide_render=hide
        r.filepath=str(out/('candidate_'+name+'.png' if not hide else 'mask_tmp.png'))
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(r.filepath,check_existing=False)
        px=np.empty(len(im.pixels),dtype=np.float32)
        im.pixels.foreach_get(px)
        pixels.append(px.reshape(D.H,D.W,4))
        bpy.data.images.remove(im)
        if hide:Path(r.filepath).unlink()
    iy,ix=np.where(np.max(np.abs(pixels[0]-pixels[1]),axis=2)>.015)
    box=act['bbox_uv']
    results.append(dict(name=name,lens=lens,cam=list(cam.location),aim=aim,gap=gap,bbox_uv=box,width=box[2]-box[0],visible_height_px=int(iy.max()-iy.min()+1),resolution=[D.W,D.H],above_table_m=act['bottom_top_m'][1]-.744-gap))
    print('TEST',results[-1],flush=True)
(out/'candidates.json').write_text(json.dumps(dict(approved_by=None,rows=results),indent=1,default=float),encoding='utf8')
print('DURATION',[(x,sum(round(e['dur']*D.FPS) for e in D.SEGMENTS if e['scene']==x)) for x in sorted(set(e['scene'] for e in D.SEGMENTS))])
