# -*- coding: utf-8 -*-
"""西厢后花园（梨花深院）月夜版母版提示词 —— 以 v2 为参考图，夜/月光/香案烛火/睡鸭入池"""
import io, os, hashlib

BASE = r"D:/漫剧/03_西厢记/21集_工作流"
ref = io.open(os.path.join(BASE, "_ledger/_tools/c3_master_prompts/T4_master_zhengting_nanmen_v1.txt"), encoding="utf-8").read()
DAYTAIL = ref[ref.index("Vertical 9:16 live-action"):].strip()
# keep optics/material tail, replace daylight palette wording with night palette
NIGHTTAIL = DAYTAIL.replace(
 "shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic)",
 "shot on 35mm colour negative film (Kodak Vision3 500T night aesthetic)").replace(
 "Color discipline: bright airy natural daylight palette built on warm ivory plaster, muted celadon, pale mineral ochre, weathered cedar wood, and restrained natural foliage greens; shadows remain clean transparent warm-gray rather than muddy black; realistic human skin tones stay bright, clear, and naturally luminous with delicate blood undertones.",
 "Color discipline: moonlit night palette of cool silver-blue, deep slate green, pale blossom white and ivory plaster reading blue-grey, broken only by one small warm amber pool of candlelight at the stone offering table; shadows remain clean transparent cool blue-grey rather than muddy black.").replace(
 "Tonal hierarchy: open luminous high-key brightness with rich airy midtones and gentle natural highlight roll-off without blown-out chalky whites, anchored by crisp real-world contact shadows and subtle negative fill in folds and eaves so the frame stays three-dimensional and never flat.",
 "Tonal hierarchy: deep but clearly readable night exposure, moonlit midtones, gentle highlight roll-off on blossom, crisp moon-cast contact shadows and long shadow shapes so the frame stays three-dimensional and never flat.").replace(
 "Light physics: strictly motivated by real natural daylight, open sky bounce, and translucent diffusion, illuminating actors, matte textiles, and architecture together with zero artificial frontal studio flash.",
 "Light physics: strictly motivated by one moon high at upper left and two small candle flames on the stone table, with soft sky bounce; no lamps, no frontal flash, no second moon.").replace(
 "semi-matte natural skin showing fine pores and unretouched reality even in bright light; ", "")

paras = [
u"TASK. Same garden, same camera position and same lens as the daylight reference plate, no people: the walled rear garden of the Cui family's lodging at Pujuesi temple, Yuan dynasty (late 13th-century China), now a clear moonlit spring night, the old pear tree in full bloom; a quiet, slightly neglected garden of an old official family, mostly moss, grey stone, weathered plaster and white blossom.",
u"VIEW. Identical eye-level composition to the reference: on worn mossy flagstones looking south-east across the pond toward the whitewashed partition wall running from the near right to the far left, grey tile cap, weathered ivory plaster; near the far left end the small single-leaf timber gate stands half open on a dark passage; beyond the wall only one plain grey-tiled roof ridge and a clear night sky with a full moon high at upper left and a few thin clouds.",
u"GARDEN. Same layout as the reference: centre-right the old pear tree in full white blossom, petals now pale silver-blue in moonlight, a few drifting down; lower left foreground the small stone-rimmed pond filling the left third of the frame, still water mirroring the moon, the blossom and the wall; two ducks asleep, heads tucked, floating half hidden near the bank beneath the low branch; at middle distance the tall weathered grey Taihu rock against the wall, beside it the low stone offering table carrying a small bronze censer and two short lit candles whose tiny warm amber flames are the only warm light; right edge the old willow just in leaf and the low stone bench; slender bamboo in the far corner; a bed of peonies in bud along the wall foot; mossy flagstones.",
u"LIGHT. One full moon high at the upper left, slightly behind the camera's left shoulder, casting cool silver light and long soft shadows of trunk, rock, gate and wall to the right and forward across moss, petals and water; the white wall glows pale blue-grey; the two candle flames on the stone table make a small warm amber pool on the table top, the censer and the nearest stone; dense clear night sky, no other light source.",
u"No people, no monks, no pagoda, no pavilion, no pink blossom, no lanterns, no text or characters, no modern objects.",
]

body = "\n\n".join(paras)
full = body + "\n\n" + NIGHTTAIL
assert len(full) <= 3995, len(full)
out = os.path.join(BASE, "_ledger/_tools/c3_master_prompts/HJ_master_houhuayuan_lihuashenyuan_yueye_v1.txt")
with io.open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(full)
print("chars", len(full), "body", len(body), "sha256", hashlib.sha256(full.encode("utf-8")).hexdigest())
print("file", out, os.path.getsize(out))
