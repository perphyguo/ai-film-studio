# -*- coding: utf-8 -*-
"""EP01 S02-S05 场景母版提示词合稿 v1（2026-12-23）
样式尾逐字取自 T4_master_zhengting_nanmen_v1.txt（自 'Vertical 9:16 live-action' 起），与 S01 同一条尾。
每篇 total <= 3995 字符。
"""
import io, os, hashlib

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REF = os.path.join(BASE, "_ledger", "_tools", "c3_master_prompts", "T4_master_zhengting_nanmen_v1.txt")
OUT = os.path.join(BASE, "_ledger", "_tools", "c3_master_prompts")

_ref = io.open(REF, encoding="utf-8").read()
TAIL = _ref[_ref.index("Vertical 9:16 live-action"):].strip()

STYLE_TAIL = TAIL  # includes the "Frame format for this plate: horizontal 16:9 widescreen..." line

PROMPTS = {}

PROMPTS["EP01_master_S02_pujindu_fuqiao_v1.txt"] = u"""TASK. A new 16:9 widescreen empty scene plate, no people: the Yellow River ferry crossing at Pujin in the Yuan dynasty (late 13th-century China), a clear early morning, dawn mist lifting.

VIEW. Camera standing on the earthen east bank, low, looking out along a long pontoon bridge that runs from the right foreground straight away to the far left distance. Broad yellow-brown river, slow powerful eddies, small whitecaps, pale gold reflections; the far bank low brown hills fading in haze, the faint grey city wall and gate tower of Puzhou on high ground far right; a few water birds low over the water.

BRIDGE. Yuan-era bamboo-cable pontoon bridge: a row of about twenty stout wooden ferry boats side by side, lashed with thick braided bamboo cables to heavy timber anchor posts on the bank, planks laid crosswise for the roadway, low rope railings on both sides; a mule cart's track worn along the boards; no iron chains, no steel truss, no modern engineering.

BANK. Trampled yellow earth and stone, dry reeds bending in the wind, a weathered wharf post, coils of bamboo rope, a broken cart wheel; at the left foreground on a low stone plinth stands one ancient cast-iron ox, dark, rust-pitted, its back and horns rubbed smooth, weather-worn, in three-quarter view, a talisman against the river.

LIGHT. One low golden morning sun at the camera's back-left (east-south-east): warm grazing light on the planks, a broad golden shimmer path on the water, the boats' long shadows falling right; cool blue-grey in the hollows; thin mist glowing over the far water; sky pale jade-blue with a band of warm cloud; no sun disc in frame, no second light.

No people, no horses, no sailing boats under sail, no text or characters on any post or board, no modern objects."""

PROMPTS["EP01_master_S03_zhuangyuandian_menqian_v1.txt"] = u"""TASK. A new 16:9 widescreen empty scene plate, no people: a street in Puzhou city in the Yuan dynasty (late 13th-century China), early morning, outside a modest travellers' inn, the Zhuangyuan Inn.

VIEW. Eye level from the middle of the street looking diagonally at the inn front on the left: a single-storey timber shop with grey-tile eaves, plank door standing open onto a dark flagstone interior, one worn stone step, paper-lattice windows, and a courtyard gate beside it; the street runs away to the right with tiled roofs, grey brick and rammed-earth walls, a timber archway and other shop fronts fading in sunlit haze; on the right side a stone well-head with a wooden windlass and a long stone water trough.

DETAILS. At the inn door hangs one long plain dyed-cloth banner, faded ochre and indigo, blank with no characters, hung from a bamboo pole; a paper lantern under the eave; a wooden bench and trestle table outside; a hitching post with an iron ring; two wine jars, a wooden bucket, a broom, a handcart with sacks. A few shallow puddles from the night's rain lie in the paving, catching the light. Every board, plaque and paper is blank or worn away; no legible writing anywhere.

LIGHT. One low golden morning sun from the right down the length of the street, raking across the brick paving and the timber front of the inn, long soft shadows stretching left, warm dust haze glowing in the air, the far end of the street bright and airy; no lamps lit, no second light.

No people, no horses, no text anywhere, no modern objects."""

PROMPTS["EP01_master_S04_shanmen_fodian_huilang_v1.txt"] = u"""TASK. A new 16:9 widescreen empty scene plate, no people: the courtyard and cloister walk of Pujuesi temple in the Yuan dynasty (late 13th-century China), seen from just inside the mountain gate on a bright early morning.

VIEW. Standing eye level on the central stone-paved path, looking uphill along the temple axis. Ahead, a flight of worn grey-stone steps climbs to a high terrace; on it rises the great Buddha hall, a tall dark-timber hall with a deep overhanging double eave of smoke-grey glazed tiles, cinnabar-red lacquer columns, carved bracket sets under the eaves, its ridge high against the pale morning sky. Red-pillared cloister walks with grey tile roofs flank both sides of the court and lead the eye up to the hall; on the right the two-storied bell tower with a heavy tiled roof and timber stair; old gnarled cypresses and pines between the buildings; stone lanterns and a large bronze incense burner on the paved court; behind the camera, the grey-tiled roof of the mountain gate; far left above the roofs, the upper storeys of a square grey brick pagoda rise into the sky.

LIGHT. One low golden morning sun from the right (east-south-east), raking across the courtyard and the hall's face, warm gold on the red columns and stone steps, long shadows of cypresses and eaves falling to the left; cool luminous shade under the cloister eaves, thin haze far off; a few wisps of incense smoke, no fire; no second light.

No people, no monks, no text or characters on any plaque, banner or board, no modern objects, no white marble balustrades."""

PROMPTS["EP01_master_S05_fodian_langxia_v1.txt"] = u"""TASK. A new 16:9 widescreen empty scene plate, no people: the veranda of the great Buddha hall at Pujuesi temple in the Yuan dynasty (late 13th-century China), early morning after a night of wind; looking along the colonnade and out into the courtyard.

VIEW. Standing eye level under the deep eaves, close to a row of tall cinnabar-red lacquer columns on carved grey stone bases, lotus-petal carved, that recede from the right foreground into the left distance; overhead heavy timber beams, carved cloud-scroll bracket sets, dark rafters and a deep overhanging eave of smoke-grey glazed tiles; the grey stone veranda floor, laid in large worn slabs and mossy at the joints; two stone steps descending at the left to the courtyard; the edge of a carved grey stone balustrade.

COURTYARD. Below and left, a flagged path and court with a great old pear tree in full white blossom leaning over a red temple wall; petals fallen thick on the mossy stones and scattered up the steps, one faint line of shallow footprints pressed in the soft moss of the path; a weathered bronze incense burner on a stone pedestal; grey-tile roofs beyond; a few petals drifting in the air.

LIGHT. One low golden morning sun from the right (east-south-east): warm light along the outer row of columns and across the veranda floor, the inner half of the colonnade in cool luminous shade, long soft column shadows falling left; bright airy morning glow, sunlit petals glowing; no candles, no second light.

No people, no monks, no text or characters on any plaque, banner or board, no modern objects."""


if __name__ == "__main__":
    for fn, body in PROMPTS.items():
        full = body.strip() + "\n\n" + STYLE_TAIL
        assert len(full) <= 3995, (fn, len(full))
        p = os.path.join(OUT, fn)
        with io.open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(full)
        h = hashlib.sha256(full.encode("utf-8")).hexdigest()
        print(fn, len(full), h[:16], hashlib.sha256(io.open(p, "rb").read()).hexdigest()[:16])
