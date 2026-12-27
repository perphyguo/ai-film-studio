# -*- coding: utf-8 -*-
"""EP01 S01 崔寓正厅·陈设版 母版提示词合稿（样式尾同 T4 母版 zhengting_nanmen；正文 ≤ 2250，总 ≤ 3995）
输出：_ledger/_tools/c3_master_prompts/EP01_master_S01_zhengting_chenzhu_v1.txt
"""
import io, os, hashlib

BASE = r"D:/漫剧/03_西厢记/21集_工作流"
ref = io.open(os.path.join(BASE, "_ledger/_tools/c3_master_prompts/T4_master_zhengting_nanmen_v1.txt"), encoding="utf-8").read()
TAIL = ref[ref.index("Vertical 9:16 live-action"):].strip()

paras = [
u"TASK. Repaint image 1 as the same hall on a fresh morning of the Yuan dynasty (13th-century China): the main hall of the Cui family's residence inside a temple, camera standing in the open south doorway looking north. Keep all structure of image 1: brick floor, ivory plaster with waist-high earth-red dado, cinnabar-red posts, exposed cedar roof, paper-lattice windows, stone dais and north inner doorway. Replace only furniture and light.",
u"FURNITURE - 13th-century Yuan, heavy and rounded, black and vermilion lacquer worn to soft sheen, carved cloud-scroll spandrels; no Ming/Qing shapes, no rush mats, no floor-sitting. On the dais: a tall four-panel wooden floor screen (ink-wash landscape above, plain carved panel below, scroll feet); before it a round-backed folding armchair with horseshoe back, crossed legs, curled arms, a low lacquer footstool in front; left, a narrow side table with cloud apron: bronze censer, one candlestick, a white bottle with a single peony branch; right, a second table with a celadon lidded jar and two celadon bowls. Mid-hall left: a second armchair and a tall lacquer drawer table with a lacquer box. Under the west window a wooden couch with three-sided railing, mattress and bolster; a low chest at the east wall; an open clothes rack with one dark robe; a basin stand with bronze basin; two camphor chests in the corner.",
u"DRESSING. Faded pale-ochre valance looped back under the beams; one worn ochre-and-indigo rug in the centre aisle on bare brick; a blank dark-wood plaque above the dais (no characters); one unlettered ink-wash scroll on the east wall. Old but fine, spare, lived-in: nothing new or gilded, nothing paired; a half-finished cup left on a table.",
u"LIGHT. Warm golden morning. The open south door behind camera fills the hall with soft warm daylight; one low sun from the east-south-east enters by the east window, laying one warm lattice-patterned patch on the brick floor at right, reaching north-west; the west window at left holds soft sky light only, no sunbeam, no floor patch; one sun, no candles, no lamps. Bright, airy, luminous, clean warm-grey shade.",
u"No people, silhouettes or mannequins; no text anywhere; no folding fan; no modern objects; no low mats or floor cushions.",
]
body = "\n\n".join(paras)
full = body + "\n\n" + TAIL
print("body", len(body), "tail", len(TAIL), "total", len(full))
assert len(full) <= 3995, len(full)
out = os.path.join(BASE, "_ledger/_tools/c3_master_prompts/EP01_master_S01_zhengting_chenzhu_v1.txt")
with io.open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(full)
print("WROTE", out, os.path.getsize(out), hashlib.sha256(full.encode("utf-8")).hexdigest()[:16])
