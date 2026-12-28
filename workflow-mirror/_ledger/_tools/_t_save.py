import bpy, numpy as np
src = r"D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_film_still_test01/codex/renders/FINAL_clean.png"
out = r"D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_film_still_test01/logs/_t_roundtrip.png"
im = bpy.data.images.load(src)
W,H = im.size
b = np.empty(W*H*4, np.float32); im.pixels.foreach_get(b)
a = b.reshape(H,W,4).copy()
print("SRC", W, H, "min/max/mean rgb", float(a[...,:3].min()), float(a[...,:3].max()), float(a[...,:3].mean()))
n = bpy.data.images.new("g", width=W, height=H, alpha=False, float_buffer=False)
n.pixels.foreach_set(a.ravel())
n.filepath_raw = out; n.file_format = 'PNG'; n.save()
im2 = bpy.data.images.load(out)
W2,H2 = im2.size
b2 = np.empty(W2*H2*4, np.float32); im2.pixels.foreach_get(b2)
a2 = b2.reshape(H2,W2,4)
d = np.abs(a[...,:3]-a2[...,:3])
print("RT", W2, H2, "maxdiff", float(d.max()), "meandiff", float(d.mean()), "colorspace", im.colorspace_settings.name, n.colorspace_settings.name)
