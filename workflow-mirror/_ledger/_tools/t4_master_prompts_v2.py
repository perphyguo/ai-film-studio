# -*- coding: utf-8 -*-
"""T4 崔寓 7 机位场景母版提示词合成：正文 + 样式尾（取法堂 v3A 母版同一段尾）。
写盘到 c3_master_prompts/T4_master_<name>_v1.txt；逐条断言 <=3995 字符。"""
import io, os, hashlib

TOOLS = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(TOOLS, "c3_master_prompts", "T5_master_05S03_南门入视_v3A.txt")
OUT = os.path.join(TOOLS, "c3_master_prompts")

raw = io.open(SRC, "r", encoding="utf-8", newline="").read().replace("\r\n", "\n")
i = raw.index("Vertical 9:16 live-action")
TAIL = raw[i:].strip()

BODIES = {}

BODIES["正厅南门入视"] = u"""TASK. Turn the greybox blockout (image 1) of an empty hall into a live-action 35mm Tang-dynasty Chinese film still: the main hall of the Cui family's guest quarter in a temple. Use image 1 only for geometry and camera; repaint all else.

STRUCTURE (preserve exactly). Camera just inside the south doorway at standing eye level, looking north up a square hall to a raised stone dais at the far end; beside it a doorway in the north wall to an inner room; on the dais a low seat and a low table before it; two low dining tables on the floor, left and right, each on a rush mat; a paper-lattice window in each side wall; overhead an exposed timber roof of beams, purlins, round rafters, dark boarding.

MATERIALS. Floor: large worn grey fired-clay bricks, fine joints, never concrete. Walls: warm ivory lime plaster, faint tide mark; a waist-high muted earth-red ochre dado with a thin dark timber rail; cinnabar-red timber posts and lintels on stone plinths; dark cedar roof timbers; grey stone dais; rush mats. Immaculately kept.

WALLS. Bare ivory plaster; no murals, paintings, calligraphy or patterns; plain timber paper-lattice windows. No scrolls, banners or wall flowers.

DRESSING (keep each greybox object; centre aisle empty). On the dais: a low dark lacquer seat, a long low table with a celadon tray and one cup, a plain four-panel ochre-and-celadon screen against the north wall. On each dining table: plain celadon dishes, one bronze wine ewer, small cups; a rush mat and cushion beneath. Two unlit bronze lamp stands; a paper sconce; all lamps unlit.

LIGHT. One low late-afternoon sun from the west, left: soft slanted light through the west paper window lays a single clean patch on the brick floor on the left; the rest of the hall in cool even grey shade; no candles, no lamps lit, no second source. Quiet, restrained grey afternoon tonality - the coolest, greyest daylight of the story, yet clean, luminous, never murky.

No people: no figures, silhouettes or mannequins; no readable text or plaques; no folding fan; no weapons; no modern objects; no CGI sheen; no extra tables.

KEEP. Image 1's camera, south doorway framing, dais, north doorway, both tables, both windows, roof timbers."""

BODIES["正厅主位反打"] = u"""TASK. Turn the greybox blockout (image 1) of an empty hall into a live-action 35mm Tang-dynasty Chinese film still: the main hall of the Cui family's guest quarter in a temple, seen from the dais looking back south. Use image 1 only for geometry and camera; repaint all else.

STRUCTURE (preserve exactly). Camera in the inner-room doorway behind the dais at eye level, looking south over the dais and hall to the open south doorway; near foreground the low seat from behind and the long low table on the dais; beyond, two low dining tables, one each hand, each on a rush mat; the south doorway at far centre with a glimpse of a veranda post and sunlit courtyard; a paper-lattice window on the right-hand wall; overhead an exposed timber roof of beams, purlins, rafters, dark boarding.

MATERIALS. Floor: large worn grey fired-clay bricks, fine joints, never concrete. Walls: warm ivory lime plaster, faint tide mark; a waist-high muted earth-red ochre dado with a thin dark timber rail; dark cedar roof timbers; grey stone dais; rush mats. Immaculately kept.

WALLS. Bare ivory plaster; no murals, paintings, calligraphy or patterns; the window a plain timber paper lattice. No scrolls, banners or wall flowers.

DRESSING (keep each greybox object; centre aisle empty). Near: the low dark lacquer seat, the long low lacquer table with a celadon tray and one cup. On each dining table: plain celadon dishes, one bronze wine ewer, small cups; a rush mat and cushion beneath. Two unlit bronze lamp stands; a paper sconce. At the south doorway: a stone threshold, plain timber doors folded open.

LIGHT. One low late-afternoon sun over the camera's right shoulder (south-west), entering by two openings of the same sun: a bright clean patch on the brick floor at the south threshold, and another lower right from the right-hand paper window; both share one direction; all else in cool grey half-shade; no candles, no other beams. Quiet grey tonality, clean and luminous.

No people: no figures, silhouettes or mannequins; no readable text or plaques; no folding fan; no weapons; no modern objects; no CGI sheen; no extra tables.

KEEP. Image 1's camera in the inner doorway, near seat and table, south doorway, right window, both tables, roof timbers."""

BODIES["正厅东南斜视"] = u"""TASK. Turn the greybox blockout (image 1) of an empty hall into a live-action 35mm Tang-dynasty Chinese film still: the main hall of the Cui family's guest quarter in a temple, seen diagonally from the south-east corner. Use image 1 only for geometry and camera; repaint all else.

STRUCTURE (preserve exactly). Camera in the south-east corner at standing eye level, looking diagonally north-west across the laid tables: a tall paper-lattice window high in the left-hand wall; the near dining table in the left foreground, the second in the centre; the raised grey stone dais with its seat, low table and plain screen at the far end; the inner-room doorway beside the dais; the plastered east wall receding on the right; overhead an exposed timber roof of beams, purlins, rafters, dark boarding.

MATERIALS. Floor: large worn grey fired-clay bricks, fine joints, never concrete. Walls: warm ivory lime plaster, faint tide mark; a waist-high muted earth-red ochre dado with a thin dark timber rail; dark cedar roof timbers; grey stone dais; rush mats. Immaculately kept.

WALLS. Bare ivory plaster; no murals, paintings, calligraphy or patterns; the window a plain timber paper lattice. No scrolls, banners or wall flowers.

DRESSING (keep each greybox object; centre aisle empty). On each dining table: plain celadon dishes, one bronze wine ewer, small cups; a rush mat and cushion beneath. On the dais: the low seat, the long low lacquer table with a celadon tray and one cup, the plain four-panel ochre-and-celadon screen behind; unlit bronze lamp stands; a paper sconce.

LIGHT. One low late-afternoon sun from the west; the window is high on the left wall, and its light lays a single slanted patch on the brick floor between the two tables, left of centre; the right-hand side and the east wall stay in soft grey shade; no candles, no lamps lit, no second source. Quiet grey tonality, clean and luminous.

No people: no figures, silhouettes or mannequins; no readable text or plaques; no folding fan; no weapons; no modern objects; no CGI sheen; no extra tables.

KEEP. Image 1's corner camera, high left window, both tables, dais with seat and screen, inner-room doorway, roof timbers, right-hand wall angle."""

BODIES["正厅席次对坐"] = u"""TASK. Turn the greybox blockout (image 1) of an empty hall into a live-action 35mm Tang-dynasty Chinese film still: the main hall of the Cui family's guest quarter in a temple, seen low between the two dining tables. Use image 1 only for geometry and camera; repaint all else.

STRUCTURE (preserve exactly). Camera low at seated eye level in the south of the hall, looking north between the two dining tables: the first low table just left of centre in the foreground, the second further left against the wall; a rush mat at the lower right corner; the raised grey stone dais with its seat, low table and plain screen at the far end; the inner-room doorway left of the dais; a tall paper-lattice window in the left-hand wall; overhead an exposed timber roof of beams, purlins, rafters, dark boarding.

MATERIALS. Floor: large worn grey fired-clay bricks, fine joints, never concrete. Walls: warm ivory lime plaster, faint tide mark; a waist-high muted earth-red ochre dado with a thin dark timber rail; dark cedar roof timbers; grey stone dais; rush mats. Immaculately kept.

WALLS. Bare ivory plaster; no murals, paintings, calligraphy or patterns; the window a plain timber paper lattice. No scrolls, banners or wall flowers.

DRESSING (keep each greybox object; centre aisle empty). On the foreground table: two celadon dishes, one bronze wine ewer, small cups; the second table laid the same; a rush mat and cushion at the lower right; on the dais the low seat, the long low lacquer table with a celadon tray and one cup, and the plain screen behind; unlit bronze lamp stands.

LIGHT. One low late-afternoon sun from the west; the tall window on the left wall lets it slant in and lay a narrow band of light on the brick floor behind the left-hand table; the foreground table, the mat and the lower right corner lie in soft grey shade with gentle bounce; no candles, no lamps lit, no second source. Muted, close grey tonality, clean and luminous.

No people: no figures, silhouettes or mannequins; no readable text or plaques; no folding fan; no weapons; no modern objects; no CGI sheen; no extra tables.

KEEP. Image 1's low camera, foreground table, left table, lower-right mat, left wall window, far dais with seat and screen, roof timbers."""

BODIES["闺房门内视"] = u"""TASK. Turn the greybox blockout (image 1) of an empty bedchamber into a live-action 35mm Tang-dynasty Chinese film still: the bedchamber of the young lady of the house. Use image 1 only for geometry and camera; repaint all else.

STRUCTURE (preserve exactly). Camera standing just inside the doorway of the chamber's east wall, looking west across a small square room to a paper-lattice window in the west wall; beneath the window a low wooden couch-bed with a slim bed-frame post at its corner; to the right a low dressing table with a small lacquer mirror stand; a round drum stool before it; a plain wooden clothes rack along the right-hand wall; dark timber beams and boarding overhead.

MATERIALS. Floor: large worn grey fired-clay bricks, fine joints, never concrete. Walls: warm ivory lime plaster, faint tide mark; a waist-high muted earth-red ochre dado with a thin dark timber rail; dark cedar roof timbers; pale cedar furniture; rush mat. Immaculately kept.

WALLS. Bare ivory plaster; no murals, paintings, calligraphy or patterns; one paper-lattice window of plain timber grid. No scrolls, embroidered hangings, peacock feathers or wall flowers.

DRESSING (keep each greybox object; the floor stays clear). On the couch-bed: a thin mattress, a folded pale celadon quilt and one ivory pillow. On the dressing table: a small lacquer mirror stand, a comb box, a celadon dish. A round wooden drum stool before the table. One plain pale shawl draped over the clothes rack. A paper sconce on the wall, all lamps unlit.

LIGHT. Cool morning sky light only, through the west paper window; soft, diffuse and even, the window the brightest area of the frame; the room in cool blue-grey half-shade, brightest at the bed and fading toward the doorway; no candles, no oil lamps, no direct sun, no sunbeam stripes across the bed, no second light source; gentle bounce on the plaster.

No people: no figures, silhouettes or mannequins; no readable text or plaques; no folding fan; no letter, no writing brush, no ink stone; no modern objects; no CGI sheen; no extra furniture.

KEEP. Image 1's doorway camera, window and bed position, dressing table and stool on the right, clothes rack, roof timbers."""

BODIES["廊道望闺房门"] = u"""TASK. Turn the greybox blockout (image 1) of an empty covered walkway into a live-action 35mm Tang-dynasty Chinese film still: the walkway outside the bedchamber of the young lady of the house. Use image 1 only for geometry and camera; repaint all else.

STRUCTURE (preserve exactly). Camera on a covered brick-paved walkway looking west along it: a row of cinnabar-red timber posts on the left carrying a dark tiled eave; a long plastered house wall running the length of the walk on the right; at the far end the bedchamber's end wall with its plain timber door standing half open; beyond the posts on the left an open sunlit courtyard with worn paving and low whitewashed walls.

MATERIALS. Floor: worn grey square fired-clay bricks along the walk and across the courtyard. Walls: warm ivory lime plaster with a waist-high muted earth-red ochre dado and a thin dark timber rail; cinnabar-red timber posts on stone plinths; dark cedar eave timber and grey tiles; plain cedar door. Dry and immaculately kept.

WALLS. Bare ivory plaster; no murals, paintings, calligraphy or patterns. No scrolls, banners or wall flowers.

DRESSING (keep each greybox object). At the far end: a plain timber door leaf half open, a worn stone threshold, a first glimpse of a dim chamber beyond. Under the eave: one plain paper lantern hanging unlit; a low wooden bench against the right-hand wall; a small stone door-step. Nothing else on the walk.

LIGHT. One clear morning sun from the courtyard side on the left: it rakes low across the walk from the left, so the posts and the lantern cast soft shadows toward the house wall on the right; the brick floor of the walk is bright in a broad diagonal band; the right-hand wall sits in soft reflective shade; no candles, no lamp lit, no second light source. Cool-leaning fresh morning tonality, luminous, never murky.

No people: no figures, silhouettes or mannequins; no readable text or plaques; no folding fan; no weapons; no modern objects; no CGI sheen; no hanging laundry.

KEEP. Image 1's camera, row of posts on the left, the long right-hand wall, the end wall and doorway far ahead, courtyard opening on the left, eave line."""

BODIES["廊下东向西"] = u"""TASK. Turn the greybox blockout (image 1) of an empty covered veranda into a live-action 35mm Tang-dynasty Chinese film still: the veranda outside the guest study at the family's residence. Use image 1 only for geometry and camera; repaint all else.

STRUCTURE (preserve exactly). Camera at the east end of a covered veranda, looking west along it: a row of cinnabar-red timber posts on the left carrying a dark tiled eave; grey brick paving; on the right the plastered south wall of the main hall with its plain doorway; at the far end a plastered end wall with a plain timber study door; in the left foreground a low wooden table on the paving; beyond the posts a sunlit courtyard with low whitewashed walls.

MATERIALS. Floor: worn grey square fired-clay bricks along the veranda and across the courtyard. Walls: warm ivory lime plaster with a waist-high muted earth-red ochre dado and a thin dark timber rail; cinnabar-red timber posts on stone plinths; dark cedar eave timber; plain cedar door. Dry, immaculately kept.

WALLS. Bare ivory plaster; no murals, paintings, calligraphy or patterns. No scrolls, banners or wall flowers.

DRESSING (keep each greybox object). On the low table in the left foreground: a qin, the long seven-stringed zither, wrapped in a plain dark cloth cover and tied with cord, lying lengthwise. A paper sconce on the right-hand wall, unlit; a low wooden bench under the eave; a worn stone step at the study door. Nothing else on the paving.

LIGHT. One low late-afternoon sun from the left, across the courtyard: it rakes under the eave, and the posts cast long soft shadows to the right across the paving toward the hall wall; a broad bright band lies on the left half of the floor; the right-hand wall and the far end sink into cool grey shade; lamps unlit, no second source. Quiet muted grey tonality, clean and luminous.

No people: no figures, silhouettes or mannequins; no readable text or plaques; no folding fan; no weapons; no modern objects; no CGI sheen; no hanging laundry.

KEEP. Image 1's camera, the row of posts, the foreground table with the wrapped qin, the right-hand hall wall, the far end wall and study door, courtyard opening on the left."""

FILES = {
    "正厅南门入视": "T4_master_zhengting_nanmen_v1.txt",
    "正厅主位反打": "T4_master_zhengting_zhuwei_v1.txt",
    "正厅东南斜视": "T4_master_zhengting_dongnan_v1.txt",
    "正厅席次对坐": "T4_master_zhengting_xici_v1.txt",
    "闺房门内视": "T4_master_guifang_mennei_v1.txt",
    "廊道望闺房门": "T4_master_langdao_wangmen_v1.txt",
    "廊下东向西": "T4_master_langxia_dongxi_v1.txt",
}

for k, body in BODIES.items():
    full = body.strip() + "\n\n" + TAIL
    n = len(full); b = len(full.encode("utf-8"))
    print("%-8s chars=%d bytes=%d" % (k, n, b))
    assert n <= 3995, (k, n)
    p = os.path.join(OUT, FILES[k])
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(full)
    h = hashlib.sha256(full.encode("utf-8")).hexdigest()
    print("   ->", os.path.basename(p), h[:16])
print("DONE")
