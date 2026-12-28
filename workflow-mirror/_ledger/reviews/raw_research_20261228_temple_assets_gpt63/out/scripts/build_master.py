from pathlib import Path
exec((Path(__file__).parent/'common.py').read_text(encoding='utf8'))
include('architecture')
include('axis')
include('plant')
include('towers')
include('wings')
include('garden')
if (libdir/'adjust.py').exists():include('adjust')
complete('master')

