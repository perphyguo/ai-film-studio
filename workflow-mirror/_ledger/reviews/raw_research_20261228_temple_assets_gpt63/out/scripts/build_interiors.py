from pathlib import Path
exec((Path(__file__).parent/'common.py').read_text(encoding='utf8'))
include('interior_kit')
include('statues')
include('rooms')
sanctuary();hall();lady();study();law();guest(3);back();small(8);small(9);food();arhatroom();guest(12)
for c in s.collection.children:
    c.hide_render=c.hide_viewport=not c.name.startswith('INT_01')
s.view_settings.exposure=-.21
complete('interiors')
