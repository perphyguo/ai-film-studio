import bpy, collections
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
CATS = ['tile','wall','wood','paint_green','paint_blue','red','gold','bronze','stone','soil','foliage','paper','silk']
mats = {k: bpy.data.materials.new('CLAY_'+k) for k in CATS}
meshes = [m for m in bpy.data.meshes if m.users]
intended = {m.name: [category(x.name) if x else None for x in m.materials] for m in meshes}
swapped = 0
for me in bpy.data.meshes:
    for i, mat in enumerate(me.materials):
        if mat is None: continue
        me.materials[i] = mats[category(mat.name)]; swapped += 1
bad = 0; total = 0
for me in meshes:
    for i, mat in enumerate(me.materials):
        total += 1
        got = mat.name.replace('CLAY_','') if mat else None
        if got != intended[me.name][i]: bad += 1
print('FIXED_LOOP swapped', swapped, 'mesh slots', total, 'mis-assigned', bad)
# distinct final categories present
cnt = collections.Counter(m.name for m in bpy.data.materials if m.name.startswith('CLAY_') and m.users > 0)
print('FIXED_LOOP final material slots usage:', dict(cnt))
