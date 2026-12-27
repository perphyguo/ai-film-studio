# -*- coding: utf-8 -*-
"""T4 崔寓 7 镜 D1 提示词合成：正文 + D1 样式尾（取 05-05_v3b 同一段尾）。
写盘到 d1_prompts_v2/T4_D1_<shot>_v1.txt；逐条断言 <=3995 字符。"""
import io, os, hashlib

TOOLS = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(TOOLS, "d1_prompts_v2", "05-05_v3b.txt")
OUT = os.path.join(TOOLS, "d1_prompts_v2")

raw = io.open(SRC, "r", encoding="utf-8", newline="").read().replace("\r\n", "\n")
i = raw.index("Vertical 9:16 live-action")
TAIL = raw[i:].strip()
print("TAIL_LEN", len(TAIL))

B = {}

B["08-01"] = u"""Two plates of one hall, one camera. Image 1 is a LIT colour-coded mannequin blocking render: it fixes each person's place, pose, scale, ground contact and the sunlight. Image 2 is the empty scene master: it fixes the ivory plaster walls, the earth-red dado, the side windows, the dais, both laid tables, mats and roof timbers. Rebuild it as the real hall of Image 2, replacing each coloured mannequin with the real person mapped below, same position, pose, facing and size.

Mapping: the purple figure seated on the dais at the far end = the matriarch (face: image 3), a stately woman in her sixties in a deep-purple embroidered robe and a pearl-and-gold headdress, sitting upright on the low seat behind the long table, hands still in her lap, facing down the hall. The coral figure standing beside the left-hand table = her maidservant (face: image 5), a young woman with twin buns, coral blossoms and red hair ribbons, coral-red embroidered short jacket, pale peach skirt, holding a bronze wine ewer in both hands, body half turned toward the dais. The celadon figure standing upright near the front on the centre line, back to the camera = the young scholar (face: image 4), a tall slim young man in a pale celadon robe with ivory sleeve panels and a plain black sash, hair in a simple topknot with a white jade hairpin, sleeves folded, facing the dais.

Scene and furniture exactly as Image 2; the light exactly as Image 1: one low late-afternoon sun from the west window on the left, laying a single clean slanted patch on the brick floor on the left side; the rest of the hall in cool, even grey shade; no second patch from any other source, no candles, no lamps lit. Quiet, grey, the coolest daylight of the story, yet clean and luminous, never murky.
Moment: the banquet is laid and no one has yet spoken; the scholar has just stepped in and pauses a breath before bowing. No folding fan, no letter, no weapon, nothing in the scholar's hands. Exactly three people.
Faces sharply resolved: clear eyes with natural catchlights, fine skin texture, crisp hair; the three faces closely match images 3, 4 and 5. Real living people of flesh and blood: no mannequin surfaces, no clay, no blockout walls."""

B["08-02"] = u"""Two plates of one hall, one camera looking back south from the inner doorway. Image 1 is a LIT colour-coded mannequin blocking render: it fixes each person's place, pose, scale, ground contact and the sunlight. Image 2 is the empty scene master: it fixes the walls, dado, dais, both laid tables, mats, the south doorway and the side window. Rebuild it as the real hall of Image 2, replacing each coloured mannequin with the real person mapped below, same position, pose, facing and size.

Mapping: the purple figure in the near foreground, seen from behind on the dais = the matriarch (face: image 3), deep-purple embroidered robe, pearl-and-gold headdress, sitting upright on the low seat, back to the camera. The celadon figure at the right, half risen beside a low table = the young scholar (face: image 4), pale celadon robe, black sash, topknot with a white jade pin, one knee still on the rush mat, turned toward the south doorway, looking up at the entering lady. The ivory figure standing in the open doorway at the far centre = the young noblewoman (face: image 5), high chignon with jade hairpins, ivory embroidered jacket, pale celadon skirt, standing straight just inside the threshold, hands at her sides. The coral figure half a step behind her at the door = her maidservant, young, twin buns with coral blossoms and red ribbons, coral-red embroidered short jacket, pale peach skirt, one hand just lifted from guiding her, face turned toward her.

Scene and furniture exactly as Image 2; the light exactly as Image 1: one low sun over the camera's right shoulder enters by two openings: a bright clean patch on the brick floor at the threshold, and a second lower right from the west window; both from one sun, one direction, no third beam; all else in cool grey half-shade; no candles, no lamps lit.
Moment: the lady has just come in and the scholar has half risen to look at her; nobody speaks. No folding fan, no letter. Exactly four people.
Faces sharply resolved: clear eyes with natural catchlights, fine skin texture, crisp hair; the faces closely match images 3, 4 and 5. Real living people of flesh and blood: no mannequin surfaces, no clay, no blockout walls."""

B["08-03"] = u"""Two plates of one hall, one camera. Image 1 is a LIT colour-coded mannequin blocking render: it fixes each person's place, pose, scale, ground contact and the sunlight. Image 2 is the empty scene master: it fixes the ivory plaster walls, the earth-red dado, the high window on the left wall, the dais, both laid tables, mats and roof timbers. Rebuild it as the real hall of Image 2, replacing each coloured mannequin with the real person mapped below, same position, pose, facing and size.

Mapping: the ivory figure standing in the middle of the hall = the young noblewoman (face: image 3), high chignon with jade hairpins, ivory embroidered jacket, pale celadon skirt, standing straight with both hands at her sides, head turned slightly aside toward the left of frame and chin a little down, not bowing. The celadon figure seated cross-legged at the right on the rush mat = the young scholar (face: image 4), pale celadon robe, plain black sash, topknot with a white jade pin, sitting at his low table with his body half turned away and one hand stopped on his knee, head lowered. The purple figure on the dais at the back = the matriarch (face: image 5), deep-purple embroidered robe and pearl-and-gold headdress, seated upright with her hands still, watching.

Scene and furniture exactly as Image 2; the light exactly as Image 1: the latticed window high on the left wall lets one low late-afternoon sun lay a single slanted patch on the brick floor between the two tables; the right-hand side and the east wall stay in soft grey shade; one sun only, no candles, no lamps lit.
Moment: the sentence has just been spoken and the hall has gone silent; the lady does not bow. No folding fan, no letter, no weapon. Exactly three people.
Faces sharply resolved: clear eyes with natural catchlights, fine skin texture, crisp hair; the three faces closely match images 3, 4 and 5. Real living people of flesh and blood: no mannequin surfaces, no clay, no blockout walls."""

B["08-04"] = u"""Two plates of one hall, one camera low between the two laid tables. Image 1 is a LIT colour-coded mannequin blocking render: it fixes each person's place, pose, scale, ground contact and the sunlight. Image 2 is the empty scene master: it fixes the ivory plaster walls, the earth-red dado, the high window on the left wall, the two tables with celadon dishes, the rush mat at lower right, the dais and the inner doorway. Rebuild it as the real hall of Image 2, replacing each coloured mannequin with the real person mapped below, same position, pose, facing and size.

Mapping: the ivory figure standing at the left, leaning forward with both hands held out together = the young noblewoman (face: image 3), high chignon with jade hairpins, ivory embroidered jacket, pale celadon skirt, neck bent, eyes lowered, holding a warm wine cup out in both hands; a few drops spilled on the table. The celadon figure seated cross-legged at the right on the rush mat = the young scholar (face: image 4), pale celadon robe, plain black sash, topknot with a white jade pin, sitting still with his hands resting on his knees, not reaching for the cup, eyes on the little spill on the wood. The purple figure small and soft in the background on the dais = the matriarch (face: image 5), deep-purple embroidered robe and pearl-and-gold headdress, watching with her hands still.

Scene and furniture exactly as Image 2; the light exactly as Image 1: one low late-afternoon sun from the west window on the left lays a narrow band of light on the brick floor behind the standing lady; her back and shoulder are rim-lit, while the foreground table and the seated man lie mostly in soft cool grey shade with gentle bounce; one sun only, no candles, no lamps lit.
Moment: the cup hangs in the air between them, neither taken nor withdrawn. No folding fan, no letter, no weapon. Exactly three people.
Faces sharply resolved: clear eyes with natural catchlights, fine skin texture, crisp hair; the three faces closely match images 3, 4 and 5. Real living people of flesh and blood: no mannequin surfaces, no clay, no blockout walls."""

B["05-01"] = u"""Two plates of one bedchamber, one camera from the doorway. Image 1 is a LIT colour-coded mannequin blocking render: it fixes each person's place, pose, scale, ground contact and the light. Image 2 is the empty scene master: it fixes the ivory plaster walls, the earth-red dado, the west latticed window, the couch-bed, the dressing table, the stool and the clothes rack. Rebuild it as the real chamber of Image 2, replacing each coloured mannequin with the real person mapped below, same position, pose, facing and size.

Mapping: the ivory figure standing at the far right of the room beside the window = the young noblewoman (face: image 3), high chignon with jade hairpins, ivory embroidered jacket, pale celadon skirt, one hand resting on the wooden window sill, face in profile toward the paper lattice, eyes on the panes, perfectly still. The coral figure bending over the couch-bed = her maidservant (face: image 4), twin buns with coral blossoms and red hair ribbons, coral-red embroidered short jacket, pale peach skirt, both hands smoothing the folded quilt, back and shoulder to the doorway.

Scene and furniture exactly as Image 2; the light exactly as Image 1: cool morning sky light only, through the west paper window, soft and even, the window the brightest thing in frame; the room in cool blue-grey half-shade, brightest at the bed and fading toward the doorway; no direct sun on the bed, no sunbeam stripes, no candles, no second light source.
Moment: a quiet morning; nothing moves but the maid's hands. No folding fan, no letter, no writing brush, no ink stone. Exactly two people.
Faces sharply resolved: clear eyes with natural catchlights, fine skin texture, crisp hair; both faces closely match images 3 and 4. Real living people of flesh and blood: no mannequin surfaces, no clay, no blockout walls."""

B["05-02"] = u"""Two plates of one covered walkway, one camera looking west at the bedchamber door. Image 1 is a LIT colour-coded mannequin blocking render: it fixes each person's place, pose, scale, ground contact and the sunlight. Image 2 is the empty scene master: it fixes the row of red timber posts on the left, the long plaster wall on the right, the half-open door at the far end, the lantern, the courtyard and the tiled eave. Rebuild it as the real walkway of Image 2, replacing each coloured mannequin with the real person mapped below, same position, pose, facing and size.

Mapping: the ochre figure at the door on the left = the elderly abbot (face: image 5), close-cropped grey hair, an ochre kasaya over a grey robe, one hand raised as if he has just knocked, collar and hem still disordered from hurrying. The coral figure in the half-open doorway = the maidservant (face: image 4), twin buns with coral blossoms and red hair ribbons, coral-red embroidered short jacket, pale peach skirt, half turned back from the door toward the room. The purple figure nearest the camera on the right, one hand on the door frame = the matriarch (face: image 3), deep-purple embroidered robe and pearl-and-gold headdress, having hurried up, steadying herself against the frame.

Scene and furniture exactly as Image 2; the light exactly as Image 1: one clear morning sun from the courtyard side on the left rakes low across the walk, so the posts and the three figures cast soft shadows toward the house wall on the right; the brick floor bright in a broad diagonal band; one sun only, no candles, no lamp lit, no second source.
Moment: the instant before anyone speaks, all three caught mid-turn. No folding fan, no weapon, no letter; nothing in their hands but the door frame. Exactly three people.
Faces sharply resolved: clear eyes with natural catchlights, fine skin texture, crisp hair; the three faces closely match images 3, 4 and 5. Real living people of flesh and blood: no mannequin surfaces, no clay, no blockout walls."""

B["08-05"] = u"""Two plates of one covered veranda, one camera looking west. Image 1 is a LIT colour-coded mannequin blocking render: it fixes each person's place, pose, scale, ground contact and the sunlight. Image 2 is the empty scene master: it fixes the row of red timber posts on the left, the low table with the wrapped qin in the foreground, the plaster walls, the study door at the far end, the bench and the courtyard. Rebuild it as the real veranda of Image 2, replacing each coloured mannequin with the real person mapped below, same position, pose, facing and size.

Mapping: the coral figure ahead, nearer the study door = the maidservant (face: image 4), twin buns with coral blossoms and red hair ribbons, coral-red embroidered short jacket, pale peach skirt, seen from behind, walking west with one hand held forward as she leads the way. The celadon figure a step behind her = the young scholar (face: image 3), pale celadon robe, plain black sash, topknot with a white jade pin, seen from behind, walking with heavy steps, head a little low, arms hanging.

Scene and furniture exactly as Image 2; the light exactly as Image 1: one low late-afternoon sun from the left across the courtyard rakes in under the eave, so the posts cast long soft shadows to the right across the brick paving toward the hall wall; a broad bright band lies on the left half of the floor, the right wall and the far study door sink into cool grey shade; one sun only, lamps unlit.
Moment: they have taken only a few steps; a post's shadow lies across the scholar's path. The wrapped qin rests on the low table in the foreground, still tied. No folding fan, no letter, no weapon. Exactly two people.
Faces sharply resolved: clear eyes with natural catchlights, fine skin texture, crisp hair; where a face is visible it closely matches images 3 and 4. Real living people of flesh and blood: no mannequin surfaces, no clay, no blockout walls."""

for k, body in B.items():
    full = body.strip() + "\n\n" + TAIL
    n = len(full)
    print("%-6s chars=%d body=%d" % (k, n, len(body.strip())))
    assert n <= 3995, (k, n)
    p = os.path.join(OUT, "T4_D1_%s_v1.txt" % k)
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(full)
    print("   ->", os.path.basename(p), hashlib.sha256(full.encode("utf-8")).hexdigest()[:16])
print("DONE")
