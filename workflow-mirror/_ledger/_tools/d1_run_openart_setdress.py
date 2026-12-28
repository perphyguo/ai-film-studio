# -*- coding: utf-8 -*-
"""Step 2: 甲/乙/丙(2.5D-Prop + WM1.5-Prop) set-dressed pilot via OpenArt nano-banana-3.

Unified channel: all jobs on OpenArt MCP model nano-banana-3, mode image2image.
Read-only on protected dirs; outputs go to _explore_setdressed/ parallel branch.
"""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from d1_openart_mcp import OpenArtMCP

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
OUT = W / "00_全剧/drafts/D1_EP01/_explore_setdressed"
OUT.mkdir(parents=True, exist_ok=True)
LOG = W / "_ledger/reviews/raw_research_20261228_setdress_explore"
LOCK = json.loads((W / "_ledger/style_lock_bright02.json").read_text(encoding="utf-8"))
STYLE = LOCK["global_style_head"] + "\n\n" + LOCK["global_style_tail"]

REF = {
    "hall": W.parent / "资产/02_场景/崔寓母版_正厅陈设版_EP01_v1_ref1920.jpg",
    "matriarch": W / "00_全剧/approved/C2_定妆/C2_定妆-老夫人_v1.jpg",
    "corridor": W / "00_全剧/drafts/D1_EP01/CROP-S01-Corridor_clean_v2.jpg",
    "card_hh": W / "00_全剧/drafts/D1_EP01/联卡_红娘_欢郎_v1.jpg",
    "prop_25d": W / "00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1/2_5D_Prop_C03b_P1_hybrid.png",
    "prop_wm": W / "00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1/WM1_5_Prop_C03b_P1_simple_bg.png",
}

E1_ACTION = """MOMENT & ACTION: Outside the matriarch's main hall in the covered morning veranda, freshly named in voice-over, the young maid Hongniang (coral-orange woven jacket, ivory pleated ramie skirt, twin hair buns tied with crimson ribbons) leans forward about twenty degrees beside a low cedar stool, both hands gently steadying the shoulder and smoothing the crossed collar of the thirteen-year-old boy servant Huanlang (deep bamboo-green cotton-linen short robe, dark teal piping, narrow sleeves, one small tight topknot) while whispering a fond reminder. Huanlang sits comfortably on the stool, chin tilted up to meet her gaze with a shy pleased smile; one hand rests on a linen bundle beside him. Exactly two people, both outside the hall, never looking into the lens; the interaction must read clearly even in a small silent thumbnail.

SURFACE-BOUND DETAILS (enrich only existing objects and surfaces, never change their inventory, positions or silhouettes): Hongniang's coral-orange jacket carries fine ivory vine embroidery along the crossed collar; Huanlang's dark teal piping is softly worn with a sliver of ivory inner under-collar. Hongniang's fingertips draw subtle radial creases at his crossed collar; his palm presses a gentle dent into the coarse unbleached ramie bundle knotted with visible cross-weave; a freshly snapped sprig of white pear blossom rests beside the bundle. The low cedar stool shows mortised apron rails, grain along each member's long axis and a softly burnished edge; the existing columns keep intact matte vermilion lacquer over faint timber grain without peeling; the existing pale flagstones show subtle tone variation and clean hairline joints. One warm morning sun from upper left casts crisp warm-gray contact shadows under stool legs, cloth shoes, hem and fingers; a 28mm spherical prime softly eases the foreground edge while hands and faces stay sharp. Freely enrich micro-scale organic textures—fabric weave, tiny collar creases, loose hair wisps, blossom density and stone grain—while strictly preserving the locked architecture, column position, empty doorway and light direction.
"""

GEMINI_DEPTH = """THREE-DEPTH SET DRESSING (rich lived-in Jiangnan elegance without clutter):
- Foreground soft frame: the dark-cedar flower stand and overhanging white camellia sprigs enter softly from the lower-right frame edge, slightly out of focus to create foreground optical depth without blocking the doorway or the figures.
- Midground inhabited layer: behind the figures along the white lime-washed veranda wall sits the slim cedar console table dressed with restrained scholar-household objects—celadon vase, folded linen runner, rolled scrolls, and matte-bronze censer—while a translucent pale-ivory silk valance softens the upper timber eaves and a single unlit pale-silk hexagonal lantern hangs cleanly in the upper-left bay.
- Background garden breathing depth: beyond the veranda posts, sunlit pale bamboo fronds and a weathered pale-grey Taihu stone anchor the bright courtyard, casting delicate dappled leaf shadows onto the far flagstones.
- BRIGHT02 PALETTE & BREATHING-SPACE RULE: every added furnishing strictly obeys the bright airy Jiangnan ivory-and-celadon palette (pale celadon, weathered warm cedar, unbleached ivory silk, matte antique bronze, muted natural leaf greens). Never introduce heavy black-lacquer bulk, ornate gold leaf, crimson-red drapes, or crowded antique-shop clutter; preserve at least 35% open sunlit wall and flagstone breathing space so the frame remains luminous, airy, and three-dimensional.

OPTICAL SEPARATION & BOUNDED AUTONOMY: 28mm spherical prime lens focuses crisply on Hongniang's hands, Huanlang's smiling upturned face, and the linen bundle; the foreground camellia sprigs soften gently at the right edge while the midground console objects and background bamboo recede with natural optical falloff. Single warm morning sun from upper left casts unified transparent warm-gray contact shadows under stool legs, console legs, flower stand, and shoes. Freely enrich micro-scale organic craft—wood joinery grain, celadon crackle glaze, sheer silk weave, natural leaf veins, scattered fallen petals—while strictly preserving the locked column axis, doorway, light direction, and two-figure action.

GUARDRAILS: No grey clay or 3D white-model surfaces, no floating furniture lacking floor contact shadows, no dark gloomy black-wood walls, no lit candles or glowing night lanterns in daylight, no ornate gold leaf, no cluttered bazaar props blocking the two characters.
"""

JOBS = {
    "A_furnished_hall": {
        "refs": [("Image 1", REF["hall"]), ("Image 2", REF["matriarch"])],
        "body": """REFERENCE ROLES (2 images — A-CAMERA FURNISHED HALL STUDY):
Image 1 = sole authority for the furnished matriarch's main hall: large square stone flagstones, central striped woven rug, continuous golden silk ceiling swags, paired large lattice windows, intact vermilion columns, central four-panel floral screen with carved rosewood armchair and footstool, left couch with brown throw and garment rack, right hanging scrolls, chests and small side tables, and warm morning window light. Reproduce its rich, layered set dressing and architecture faithfully; do not empty the room.
Image 2 = face identity, age proportion, hairstyle and costume colour of the matriarch ONLY; never copy its studio pose.

MOMENT & ACTION: In her furnished main hall, the widowed matriarch sits composed in the central carved armchair, one hand resting on the curved armrest and the other near a single uncovered celadon teacup on the adjacent side table, delivering a calm, authoritative family-background line in voice-over; her gaze is slightly off-axis and never meets the lens. The frame carries the full lived-in elegance of a Tang official residence without becoming a crowded antique shop.

SURFACE-BOUND DETAILS: the golden ceiling swags show soft woven-silk folds and a faint satin sheen along the draped edge; the four-panel floral screen carries restrained mineral-pigment bird-and-flower motifs on aged lacquer; the woven striped rug shows pile depth and cross-weave irregularity; the carved armchair and side tables show mortised joinery and grain along each member; the celadon glaze has a quiet crackle and soft window reflection; large flagstones show subtle stone-to-stone tone variation and clean hairline joints. One warm morning sun from the lattice windows casts gentle window-mullion light patches and grounded contact shadows under each furniture leg. 28mm spherical prime, foreground and background gently eased while the matriarch's face and hands stay crisp. Freely enrich micro-scale organic textures while strictly preserving the hall architecture, furniture inventory and light direction.

GUARDRAILS: No early-scheme small blue bricks, low floor tables, wall lamps or bare matte walls; no clay or 3D white-model surfaces, no ornate gold leaf, no excessive palace extravagance, no text, no watermarks, no borders.""",
    },
    "B_single_anchor_edit": {
        "refs": [("Image 1", REF["corridor"]), ("Image 2", REF["card_hh"])],
        "body": """REFERENCE ROLES (2 images — CONTROLLED SET-DRESSING STUDY):
Image 1 = sole authority for the existing architecture, camera position, perspective, column positions, square stone paving, empty doorway, and natural upper-left morning daylight.
Image 2 = identity, age proportion, hairstyle and costume colour of Hongniang (LEFT) and Huanlang (RIGHT) ONLY; never copy its stiff frontal stance.

CREATE AN ALTERNATIVE, TASTEFULLY FURNISHED SET-DRESSING STUDY WITHIN THIS SAME VERANDA, adding a restrained arrangement of historically appropriate wooden furnishings in the available side areas: a dark-cedar waisted flower stand with a pale celadon basin of white camellia branches entering softly at foreground right; a slim aged-cedar narrow console along the white veranda wall holding one pale celadon long-neck vase with pear blossom, two tied ivory-paper scroll volumes and a small unlit matte-bronze censer; a translucent unbleached ivory silk valance softening the upper eaves with one unlit pale-silk hexagonal palace lantern in the upper-left bay; and beyond the veranda posts, restrained green bamboo culms with a weathered pale-grey Taihu scholar rock. Keep the central circulation route and the two-figure interaction completely open, preserve at least 35% open sunlit wall and flagstone breathing space, and keep every new object believable in scale, grounded with natural contact shadows consistent with the existing upper-left morning light. Maintain the clean intact well-maintained material condition and luminous restrained Jiangnan palette.

""" + E1_ACTION + GEMINI_DEPTH,
    },
    "C1_25d_prop": {
        "refs": [("Image 1", REF["prop_25d"]), ("Image 2", REF["card_hh"])],
        "body": """REFERENCE ROLES (2 images — 2.5D-PROP SET-DRESSED EXPLORATION):
Image 1 = spatial, camera, lighting, performance, and set-dressing blocking authority. Preserve the exact real photographic corridor, column positions, doorway, square stone paving, intact vermilion lacquer and upper-left morning light, plus the silhouette, scale, and floor-contact shadows of every grey set-dressing block and of the two figures. Translate EVERY matte-grey volume into authentic live-action Song-Ming Jiangnan materials with zero clay remaining:
- foreground right tall stand + foliage block -> weathered dark-cedar waisted flower stand holding a pale celadon glazed basin with living white camellia branches and matte dark-green leaves;
- midground wall-side long narrow block + tabletop blocks -> slim aged cedar console table holding one pale celadon long-neck vase with a fresh pear-blossom bough, two tied ivory-paper scroll volumes, and a small matte-bronze censer (unlit);
- upper-beam draped plane + hanging hexagon block -> translucent unbleached sheer ivory silk veranda valance softly stirred by morning air, plus one hand-framed pale-silk hexagonal palace lantern (unlit in daylight) with a muted cedar frame and simple celadon tassel;
- far courtyard low blocks -> restrained Taihu garden scholar-rock beside slender fresh green bamboo culms catching soft morning sky light.
Image 2 = face identity, age proportion, hairstyle, and costume colour of Hongniang (LEFT) and Huanlang (RIGHT) ONLY; never copy its stiff frontal stance.

""" + E1_ACTION + GEMINI_DEPTH,
    },
    "C2_wm15_prop": {
        "refs": [("Image 1", REF["prop_wm"]), ("Image 2", REF["corridor"]), ("Image 3", REF["card_hh"])],
        "body": """REFERENCE ROLES (3 images — WM1.5-PROP SET-DRESSED EXPLORATION):
Image 1 = spatial, camera, lighting, performance, and set-dressing blocking authority ONLY. Preserve the exact architecture shell, column positions, doorway, two-figure interaction, and the silhouette, scale, and floor-contact shadows of every grey set-dressing block. Translate EVERY matte-grey volume into authentic live-action Song-Ming Jiangnan materials with zero clay remaining:
- foreground right tall stand + foliage block -> weathered dark-cedar waisted flower stand holding a pale celadon glazed basin with living white camellia branches and matte dark-green leaves;
- midground wall-side long narrow block + tabletop blocks -> slim aged cedar console table holding one pale celadon long-neck vase with a fresh pear-blossom bough, two tied ivory-paper scroll volumes, and a small matte-bronze censer (unlit);
- upper-beam draped plane + hanging hexagon block -> translucent unbleached sheer ivory silk veranda valance softly stirred by morning air, plus one hand-framed pale-silk hexagonal palace lantern (unlit in daylight) with a muted cedar frame and simple celadon tassel;
- far courtyard low blocks -> restrained Taihu garden scholar-rock beside slender fresh green bamboo culms catching soft morning sky light.
Image 2 = architectural material, vermilion lacquer finish, stone flagstone tone, and bright upper-left morning daylight colour authority ONLY; DO NOT reproduce its empty bare floor or bare eaves.
Image 3 = identity, age proportion, hairstyle, and costume colour of Hongniang (LEFT) and Huanlang (RIGHT) ONLY; never copy its stiff frontal stance.

""" + E1_ACTION + GEMINI_DEPTH,
    },
}


def run(names):
    client = OpenArtMCP()
    records = []
    for name in names:
        job = JOBS[name]
        for _, p in job["refs"]:
            assert p.is_file(), (name, p)
        refs = []
        for label, p in job["refs"]:
            up = client.upload(p, label)
            refs.append({"type": "image", "id": up["handle"], "label": label})
        prompt = job["body"] + "\n\n" + STYLE
        low = job["body"].lower()
        for w in LOCK["banned_ai_gloss_words"]:
            assert w not in low, (name, "banned gloss", w)
        params = {
            "prompt": prompt, "imageCount": 1, "aspectRatio": "16:9",
            "resolution": "1K", "format": "raster", "autoEnhancePrompt": False,
            "visualReferences": refs,
        }
        print(f"[{name}] submit refs={len(refs)} chars={len(prompt)}", flush=True)
        gen = client.generate("nano-banana-3", "image2image", params)
        hid = gen["historyId"]
        print(f"[{name}] historyId={hid} start", flush=True)
        res, txt = client.wait_result(hid)
        print(f"[{name}] done: {txt[:600]}", flush=True)
        records.append({"name": name, "historyId": hid, "refs": [str(p) for _, p in job["refs"]],
                        "prompt": prompt, "result": res, "raw_text": txt})
        (LOG / "openart_run_log.json").write_text(
            json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    return records


if __name__ == "__main__":
    run(sys.argv[1:] or list(JOBS))
