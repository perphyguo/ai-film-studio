import bpy, collections
CATS = {'tile','wall','wood','paint_green','paint_blue','red','gold','bronze','stone','soil','foliage','paper','silk'}
def category(n):
    if '瓦' in n or '筒瓦' in n or '合瓦' in n: return 'tile'
    if '粉墙' in n or '夯土' in n: return 'wall'
    if '石绿' in n: return 'paint_green'
    if '花青' in n: return 'paint_blue'
    if '金' in n: return 'gold'
    if '朱' in n: return 'red'
    if '铜' in n or '铁' in n: return 'bronze'
    if any(k in n for k in ('石','岩')) and '苔' not in n: return 'stone'
    if any(k in n for k in ('木','槅扇','椽','丝绦')): return 'wood'
    if any(k in n for k in ('苔','土')): return 'soil'
    if any(k in n for k in ('银杏','松','树皮','草','叶')): return 'foliage'
    if '窗纱' in n or '纸' in n: return 'paper'
    if '绢' in n or '灯笼' in n: return 'silk'
    if '香火' in n: return 'gold'
    if '火' in n or '灯' in n: return 'silk'
    return 'wall'
# emulate original loop on a copy: record intended per (mesh, slot) first
meshes = [m for m in bpy.data.meshes if m.users]
intended = {}
for m in meshes:
    intended[m.name] = [category(x.name) if x else None for x in m.materials]
# run original-style loop (touching object slots)
mats = {k: bpy.data.materials.new('CLAY_'+k) for k in CATS}
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    for slot in o.material_slots:
        if slot.material is None: continue
        slot.material = mats[category(slot.material.name)]
wrong = collections.Counter(); total = collections.Counter()
for m in meshes:
    for i, mat in enumerate(m.materials):
        want = intended[m.name][i]
        got = mat.name.replace('CLAY_','') if mat else None
        total[want] += 1
        if got != want: wrong[want] += 1
print('ORIGINAL_LOOP intended slots by cat:', dict(total))
print('ORIGINAL_LOOP mis-assigned slots :', dict(wrong))
# how many objects wrong
bad_objs = 0; tot_objs = 0
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    tot_objs += 1
    for i, slot in enumerate(o.material_slots):
        want = intended[o.data.name][i]
        got = slot.material.name.replace('CLAY_','') if slot.material else None
        if got != want: bad_objs += 1; break
print('ORIGINAL_LOOP objects with >=1 wrong slot:', bad_objs, '/', tot_objs)
sample = [(o.name, o.data.name) for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('莲花纹瓦当','三跳斗栱'))][:3]
for n,mn in sample:
    print('SAMPLE', n, mn, [s.material.name for s in bpy.data.objects[n].material_slots], 'intended', intended[mn])
