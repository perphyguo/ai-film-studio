from plan import *
parts=[json.loads((root/('logs/'+p+'_build.json')).read_text(encoding='utf8')) for p in ('master','interiors')]
m=manifest()
for u in m['units']:
    a=parts[int(u['type']=='interior')]
    u.update(a['total'] if u['type']=='master' else a['collections'][u['collection']])
    assert (root/u['blend']).exists() and (root/u['render']).exists()
    u['status']='done'
save('logs/v1_coverage.json',m)
progress('P2 核验完成 · 28 项主图和工程全部存在，logs/v1_coverage.json 为初版快照。P3 已补主尊落座、帘扣、窗光与后窗，追加拍摄中。')

