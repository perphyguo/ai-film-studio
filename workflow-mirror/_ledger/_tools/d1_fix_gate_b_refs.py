# -*- coding: utf-8 -*-
"""Local 0-generation clean plates: crop away earth-red dado from two Gate-B reference crops."""
from pathlib import Path
from PIL import Image

W = Path(r'D:\漫剧\03_西厢记\21集_工作流')
D1 = W / '00_全剧' / 'drafts' / 'D1_EP01'

# 1) Boudoir: keep upper wall + full lattice window only (y<318), no earth-red dado band
src = Image.open(D1 / 'CROP-S01-Boudoir.png').convert('RGB')
out1 = D1 / 'CROP-S01-Boudoir_clean_v2.png'
src.crop((0, 0, src.width, 318)).save(out1)
print('BOUDOIR', out1.name, Image.open(out1).size)

# 2) Corridor: keep left 1140px of 1920 master (vermilion columns, pale square stone paving,
#    deep corridor perspective, far hall doorway, left courtyard wall); excludes right-wall red/ochre dado
src2 = Image.open(W.parent / '资产' / '02_场景' / '崔寓母版_廊道望门_v1_ref1920.jpg').convert('RGB')
assert src2.size == (1920, 1098), src2.size
out2 = D1 / 'CROP-S01-Corridor_clean_v2.jpg'
src2.crop((0, 0, 1140, 1098)).save(out2, quality=95)
print('CORRIDOR', out2.name, Image.open(out2).size)
