# -*- coding: utf-8 -*-
"""西厢后花园（梨花深院）母版提示词合稿 v2 —— 收敛花木、池塘入画、单扇小角门、去塔"""
import io, os, hashlib

BASE = r"D:/漫剧/03_西厢记/21集_工作流"
ref = io.open(os.path.join(BASE, "_ledger/_tools/c3_master_prompts/T4_master_zhengting_nanmen_v1.txt"), encoding="utf-8").read()
TAIL = ref[ref.index("Vertical 9:16 live-action"):].strip()

paras = [
u"TASK. A 16:9 widescreen empty scene plate, no people: the walled rear garden of the Cui family's lodging at Pujuesi temple, Yuan dynasty (late 13th-century China), a clear spring afternoon, the old pear tree at the height of its white bloom; a quiet, slightly neglected garden of an old official family, mostly moss, grey stone, weathered plaster and white blossom.",
u"VIEW. Eye level on worn mossy flagstones inside the garden, looking south-east across the pond toward the whitewashed partition wall, about twice a man's height, running from the near right to the far left, grey tile cap, ivory lime plaster weathered with rain stains and moss at the foot. Near the far left end a small single-leaf timber gate, one metre wide, stands half open on a dark passage, a low stone sill at its foot, no steps. Beyond the wall only one plain grey-tiled roof ridge and a pale jade-blue sky with soft cloud; no pagoda, no other roofs.",
u"GARDEN. Centre-right, the hero: one old pear tree, gnarled dark trunk leaning over the wall, low drooping branches, one cloud of white blossom; petals scattered moderately on moss and slabs, a few on the water and in the air. Lower left foreground: a small stone-rimmed pond filling the left third of the frame, still olive-green water mirroring blossom, wall and sky; two ducks asleep, heads tucked, floating near the bank under the low branch. At middle distance a tall weathered grey Taihu rock against the wall, beside it a low stone offering table with a small bronze censer. Right edge an old willow just in leaf and a low stone bench; a clump of slender bamboo in the far corner; along the wall foot a bed of peonies in bud, no open pink flowers; a mossy flagstone path curving between moss beds and stone.",
u"LIGHT. One low warm afternoon sun from the south-west behind the camera's right shoulder: long soft shadows of trunk, rock and wall falling left across moss, petals and water; the white wall in clean luminous warm-grey half shade, blossom and new leaf glowing; no lamps, no candles, no second light.",
u"No people, no monks, no pagoda, no pavilion, no lotus pond, no rockery hills, no pink blossom, no rose trellis, no stone balustrade, no text or characters, no modern objects.",
]

body = "\n\n".join(paras)
full = body + "\n\n" + TAIL
assert len(full) <= 3995, len(full)
out = os.path.join(BASE, "_ledger/_tools/c3_master_prompts/HJ_master_houhuayuan_lihuashenyuan_v2.txt")
with io.open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(full)
print("chars", len(full), "body", len(body), "sha256", hashlib.sha256(full.encode("utf-8")).hexdigest())
print("file", out, os.path.getsize(out))
