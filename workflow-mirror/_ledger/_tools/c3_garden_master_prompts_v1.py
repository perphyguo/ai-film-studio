# -*- coding: utf-8 -*-
"""西厢后花园（梨花深院）母版提示词合稿 v1 —— 正文 + 公共样式尾（同 T4/EP01 母版 1743 字符尾）"""
import io, os, hashlib

BASE = r"D:/漫剧/03_西厢记/21集_工作流"
ref = io.open(os.path.join(BASE, "_ledger/_tools/c3_master_prompts/T4_master_zhengting_nanmen_v1.txt"), encoding="utf-8").read()
TAIL = ref[ref.index("Vertical 9:16 live-action"):].strip()

paras = [
u"TASK. A new 16:9 widescreen empty scene plate, no people: the walled rear garden of the Cui family's lodging at Pujuesi temple in the Yuan dynasty (late 13th-century China), a clear spring afternoon in full pear blossom.",
u"VIEW. Standing eye level on worn stone slabs inside the garden, looking south-east across a small pond toward a high whitewashed garden wall. The wall runs from the near right into the far left, capped by a narrow course of grey tiles; near its left end a small timber corner gate stands half open on a dark passage. Beyond and above the wall rise the grey-tiled eave of a modest study and the roof ridge of a larger hall, with a grey brick pagoda top far off under a pale jade-blue sky and soft cloud.",
u"GARDEN. An old pear tree in full white blossom leans over the wall at centre-right, low branches drooping, petals drifting down and lying thick on the mossy slabs; a few petals floating on the pond. At lower left a small stone-rimmed pond, still green water, two ducks asleep on its grassy bank. Before the pond stands one tall weathered grey Taihu rock, pocked and hollowed, with a low stone incense table beside it carrying a small bronze censer. A weeping willow trails thin new-green strands at the right edge, a low stone bench beneath it; a clump of slender bamboo fills the far corner by the wall; a low bed of peonies in bud, a crabapple in pale pink bloom, and a climbing rose trellis on the wall; a mossy flagstone path winds between the beds.",
u"LIGHT. One low warm afternoon sun from the south-west behind the camera's right shoulder: long soft shadows of trunk, rock and wall falling left across moss and petals; the white wall in clean luminous warm-grey half shade, blossom and new leaves glowing; no lamps, no candles, no second light.",
u"No people, no monks, no pavilion, no lotus pond, no rockery hills, no ornamented stone balustrade, no text or characters anywhere, no modern objects.",
]

body = "\n\n".join(paras)
full = body + "\n\n" + TAIL
assert len(full) <= 3995, len(full)
out = os.path.join(BASE, "_ledger/_tools/c3_master_prompts/HJ_master_houhuayuan_lihuashenyuan_v1.txt")
with io.open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(full)
print("chars", len(full), "body", len(body), "sha256", hashlib.sha256(full.encode("utf-8")).hexdigest())
print("file", out, os.path.getsize(out))
