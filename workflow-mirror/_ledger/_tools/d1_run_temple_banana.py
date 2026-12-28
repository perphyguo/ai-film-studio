# -*- coding: utf-8 -*-
"""Temple 3D render -> nano-banana-3 variable extension (independent exploration).

Single reference per image, 2304x1296 16:9 lossless masters, 1K raster 16:9,
autoEnhancePrompt False. All jobs one channel, sequential, incremental log.
"""
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from d1_openart_mcp import OpenArtMCP

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger/reviews/raw_research_20261228_temple_banana"
INP = BASE / "inputs_2304x1296"
OUT = BASE / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
LOG = BASE / "openart_run_log.json"
PROMPTS = BASE / "prompts"

SRC = {k: INP / f"temple_{k}_2304x1296.png" for k in ("wide", "middle", "detail", "eaves")}

# ---------------------------------------------------------------- shared modules
def role() -> str:
    return ("Photorealistic live-action cinema still: the exact ancient Chinese mountain temple courtyard of Image 1, "
            "re-photographed on location on 35mm motion-picture film. Image 1 is the sole authority for the camera "
            "position, lens, framing, architecture and every object in the scene.")


LOCK = {
    "wide": ("Strictly preserve the exact camera position, lens framing and complete architectural layout of Image 1: "
             "the gray clay-tile hip-and-gable roof with upturned eaves and ridge ornaments, the corner pagoda behind "
             "on the left, the vermilion-columned side corridors on both sides, the carved stone balustrade and posts, "
             "the central stone staircase, the bronze tripod incense burner in front of the steps, every stone garden "
             "lantern, the two large golden ginkgo trees, the stone-paved courtyard and the low pine-covered hills. "
             "Keep every existing hanging red lantern at its exact hanging point; do not add, remove, move or redesign "
             "any architectural element, lantern, stone, tree or furnishing."),
    "middle": ("Strictly preserve the exact camera position, lens framing and every element of Image 1: the frontal "
               "view of the hall facade, the row of six hanging red lanterns at their exact positions along the eave, "
               "the painted bracket sets (dougong) and green-and-vermilion beams, the lattice doors, the vermilion "
               "columns, the carved stone balustrade and posts, the central stone steps, the bronze tripod incense "
               "burner on its stone pedestal with incense inside, the stone lantern at the left foreground and the "
               "stone-paved ground. Do not add, remove, move or redesign anything."),
    "detail": ("Strictly preserve the exact upward close-up camera angle, crop and every element of Image 1: the two "
               "hanging red lanterns at their exact positions and slightly different apparent sizes, their iron "
               "chains, bamboo ribs, finials and tassels, the dense bracket sets (dougong), the green-and-vermilion "
               "painted beams with fine gilded ornaments, the curved corbels, the vermilion columns and the lattice "
               "panels below. Do not add, remove, move or redesign anything."),
    "eaves": ("Strictly preserve the exact upward three-quarter camera angle, crop and every element of Image 1: the "
              "upturned gray tile eave with its ridge, the exact five ceramic ridge beasts with their existing "
              "postures and silhouettes, the rows of round tile ends with lotus relief, the vermilion fascia with "
              "painted green-and-gold medallions, the hanging bronze wind bell at the lower right, and the soft "
              "background of trees and distant pine ridges. Do not add, remove, move or redesign anything."),
}

MATERIAL = ("Authentic physical materials and natural wear throughout: aged timber with visible grain, hand-brushed "
            "mineral pigment and matte gold on the painted beams; vermilion lacquer with subtle hand-finished depth; "
            "hand-carved limestone with gentle lichen, tiny chips and clean joints; irregular handmade gray clay roof "
            "tiles with soft tonal variation, scattered dry moss and soot in the seams; weathered ceramic with fine "
            "surface grain; aged bronze with a living patina; natural organic foliage with varied leaf translucency "
            "and individual leaves. Every surface responds to light with physically plausible roughness and soft "
            "specular roll-off; natural micro-imperfections everywhere instead of even repetition. Filmed on a "
            "spherical 35mm cinema prime lens with gentle optical falloff to the corners, natural fine film grain, "
            "soft halation on bright edges, true filmic dynamic range, subtle atmospheric haze and realistic contact "
            "shadows.")

NEGATIVE = ("No change to the camera, perspective or architectural layout; nothing added, removed, moved or "
            "redesigned; no modern people, modern objects, modern clothing, wires, signs or vehicles; no lettering, "
            "no text, no watermark, no logo, no border; no illustration, painting or airbrushed surface; no flat "
            "studio light; no HDR oversharpening; no harsh or oversaturated artificial lighting.")

DAY_UNLIT = ("Natural clear late-autumn daylight matching the original sun direction, weather and brightness of "
             "Image 1. All artificial light is gone: every hanging red lantern is switched off in daylight, reading "
             "as matte deep-crimson woven silk with fine ribs, stitched seams, soft fabric creases and a dark unlit "
             "interior - no internal light or glow whatsoever. Every stone garden lantern holds a dark, empty, "
             "shadow-filled firebox with no candle. The lattice doors and screens show the dim shaded darkness of the "
             "hall interior behind aged unlit off-white paper, with no warm backlight. The existing incense smoke "
             "stays soft and wispy.")

# ---------------------------------------------------------------- job prompts
JOBS = {
    "01_wide_day_control": {
        "src": "wide",
        "var": ("Keep the existing time of day, warm autumn sunlight direction, shadow placement, pale sky, golden "
                "ginkgo foliage, scattered yellow leaves on the paving, rising incense smoke and the current lit "
                "state of every lantern exactly as in Image 1. Improve only the photographic realism and material "
                "response of the existing wood, stone, ceramic, bronze, paper, silk and foliage without changing any "
                "object's shape, position or identity."),
    },
    "02_wide_day_unlit": {
        "src": "wide",
        "var": ("Preserve the original warm autumn sunlight direction, the golden ginkgo foliage and the scattered "
                "yellow leaves; keep the same weather and the same time-of-day brightness. " + DAY_UNLIT +
                " Keep the incense in the bronze burner as thin dark-brown sticks with pale ash and delicate smoke."),
    },
    "03_wide_dusk_blue": {
        "src": "wide",
        "var": ("The hour is blue-hour twilight just after sunset. The sky grades from deep dusty indigo above to a "
                "muted pale amber-rose glow low behind the distant ridge; cool twilight ambient fills the courtyard "
                "and lifts the gray tiles and pale paving; all hard direct sunlight is gone. Every hanging red silk "
                "lantern and every stone garden lantern has just been lit from within by real candles: soft warm "
                "amber-gold cores glowing through deep crimson silk, gentle warm pools of light reaching the nearest "
                "eaves, red columns and carved stone railings, naturally fading with distance. Faint, uneven warm "
                "candlelight glimmers deep inside the central lattice doors. The golden ginkgo foliage turns muted "
                "amber-gold in the fading light; incense smoke drifts softly, catching a little warm light."),
    },
    "04_wide_night": {
        "src": "wide",
        "var": ("Deep tranquil autumn night under a clear dark sky. Cool silver-blue moonlight (around 7000K) falls "
                "softly from the upper left, laying a muted blue-gray ambient light over the gray roof tiles, the "
                "paving, the pagoda and the distant pine hills. Every hanging red silk lantern and every stone garden "
                "lantern is now the primary warm light source, lit from within by real candle flames: warm amber-gold "
                "cores at about 2400K softening through deep crimson silk, warm pools of light spilling onto the "
                "painted beams, vermilion columns, carved stone railings and flagstones, falling off quickly and "
                "naturally into deep velvety shadow. Subtle uneven warm candle-glow seeps from deep inside the central "
                "lattice doors. The golden ginkgo canopies read as muted pale gold in the low light. The incense in "
                "the bronze burner is thin dark-brown sticks with tiny glowing ember tips, delicate smoke rising and "
                "softly catching the lantern light."),
    },
    "05_wide_spring_sakura": {
        "src": "wide",
        "var": ("Transform the season completely from autumn to early spring. Replace both large golden ginkgo trees "
                "with mature flowering cherry trees rooted in the same positions and keeping similar canopy "
                "boundaries, so the temple, roof line and pagoda stay clearly visible. Their dark branching limbs "
                "carry layered, translucent pale blush-pink and ivory blossoms with a few fresh green leaves. Remove "
                "every golden autumn leaf from the courtyard paving and replace them with a sparse, natural scatter of "
                "small pale-pink petals resting on the gray flagstones. A gentle breeze carries a modest number of "
                "individual petals diagonally through the courtyard at varied depths, with slight natural motion "
                "blur. Soft clear spring morning sunlight from the original sun direction, luminous pale-blue sky and "
                "gentle haze on the far hills. All hanging red lanterns are unlit in daylight, matte deep-crimson "
                "silk with dark interiors and no glow; the lattice doors show dim shaded hall interiors behind unlit "
                "paper. Keep the architecture, roof silhouette, columns, stairs and incense burner completely "
                "unchanged."),
    },
    "06_wide_rain_cool": {
        "src": "wide",
        "var": ("A quiet, misty morning right after light rain, overcast. The sky is soft, even, cool diffuse "
                "daylight (around 6800K); all hard sunlight and every directional shadow are completely gone. A "
                "restrained, low-saturation palette: cool slate-gray stone, damp moss gray-green, deep wet cinnabar "
                "lacquer, muted amber-bronze autumn foliage. A pale fog softens the distant pagoda and pine hills. "
                "Every flagstone, roof tile and stone railing is dark and wet, holding a soft wet sheen and gentle, "
                "blurred reflections of the eaves and foliage; the paving shows subtle shallow damp patches. The "
                "foliage is beaded with moisture; a few wet leaves cling to the stone. All hanging red lanterns and "
                "stone lanterns are unlit and damp, dark crimson silk with no glow; the lattice doors show dim shaded "
                "interiors behind unlit paper. The incense smoke hangs low and pale in the damp air."),
    },
    "07_middle_day_unlit": {
        "src": "middle",
        "var": ("Serene clear early-morning daylight falling softly from the left, with delicate shade under the deep "
                "eaves. All lanterns are switched off, matte deep-crimson woven silk with fine ribs, stitched seams "
                "and dark unlit interiors - no internal light or glow; the stone lantern at the left foreground has a "
                "dark empty firebox with no candle. The lattice doors show the dim shaded hall interior behind aged "
                "unlit off-white paper, with no warm backlight. In the bronze incense burner, refine the incense into "
                "thin dark-brown sticks with pale ash and a delicate thread of smoke rising and dispersing against "
                "the shaded doorway. Keep the paving leaves natural and scattered."),
    },
    "08_middle_day_monk": {
        "src": "middle",
        "var": ("Serene clear early-morning daylight falling softly from the left, with delicate shade under the deep "
                "eaves. All lanterns are switched off, matte deep-crimson woven silk with fine ribs, stitched seams "
                "and dark unlit interiors - no internal light or glow; the stone lantern at the left foreground has a "
                "dark empty firebox with no candle. The lattice doors show the dim shaded hall interior behind aged "
                "unlit off-white paper, with no warm backlight. In the bronze incense burner, refine the incense into "
                "thin dark-brown sticks with pale ash and a delicate thread of smoke rising. "
                "Add exactly one person: a middle-aged Chinese Buddhist monk standing on the open stone flagstones "
                "just to the left of the bronze incense burner, seen from a three-quarter rear-side view, facing the "
                "burner and the hall, never looking toward the camera. Scale: his shoulder height sits roughly level "
                "with the top rim of the bronze burner, and the crown of his shaved head rises a little above the "
                "stone balustrade posts behind him. He wears a plain faded ash-grey coarse linen monk robe with heavy "
                "natural folds and worn cloth shoes; hands pressed together in a slight bow, holding three thin "
                "burning incense sticks. Both feet rest firmly on the flagstones with crisp contact shadows, and his "
                "soft ground shadow falls in the same direction as the columns' shadows under the morning sun. He "
                "stands clear of the balustrade, the steps and the stone lantern. Exactly one person in the whole "
                "frame, no one else."),
    },
    "09_detail_day_unlit": {
        "src": "detail",
        "var": ("Natural clear daylight in the shaded eave zone, matching the direction of daylight and shadow "
                "placement in Image 1. Change the two existing lit lanterns into the same two unlit red silk lanterns "
                "in daylight: matte deep-crimson woven silk with fine fibers, faint ribs visible through the fabric, "
                "delicate stitched seams, full soft silk tassels with individual threads, dark unlit interiors, no "
                "light source and no glow. The chain, metal rings and bamboo framework stay exactly as they are. The "
                "lattice panels below and behind read as a dim shaded hall interior behind aged unlit paper, with no "
                "yellow backlight. The painted beams and brackets are lit only by soft ambient daylight and bounce "
                "from the courtyard."),
    },
    "10_eaves_spring_sakura": {
        "src": "eaves",
        "var": ("Replace the out-of-focus golden ginkgo behind the eave with a lush canopy of blooming pale-pink and "
                "ivory cherry blossom in soft spring morning sunlight, with gentle mist over the distant pine hills. "
                "A few delicate petals drift across the middle ground and foreground at varied depths with slight "
                "natural motion blur and soft telephoto bokeh. The five ridge beasts become authentic hand-carved "
                "weathered dark-gray fired-clay figures with fine chips, soft edges and dry lichen, keeping each "
                "one's existing posture and silhouette. Add subtle hand-crafted variation and age cracks to the "
                "tiles, thin moss and soot in the tile seams, and a natural tarnished verdigris patina on the bronze "
                "wind bell. The vermilion fascia paint is hand-brushed and gently weathered; warm morning sun grazes "
                "the tile ends and the branch tips."),
    },
}

ORDER = list(JOBS)

# words that must never appear in prompts (avoid reverse-triggering the generative prior)
BANNED = ["cg", "3d", "render", "blender", "cycles", "white model", "game engine", "unreal", "plastic", "cgi"]


def build_prompt(name):
    j = JOBS[name]
    src = j["src"]
    body = "\n\n".join([
        "ROLE: " + role(),
        "GEOMETRY & CAMERA LOCK: " + LOCK[src],
        "LIGHT, ATMOSPHERE & ACTION: " + j["var"],
        "MATERIAL, OPTICS & FILM LOOK: " + MATERIAL,
        "BOUNDARIES: " + NEGATIVE,
    ])
    low = body.lower()
    for w in BANNED:
        if w in ("cg", "3d", "cgi"):
            assert (" " + w + " ") not in (" " + low.replace(".", " ").replace(",", " ").replace(";", " ").replace("-", " ") + " "), (name, w)
        else:
            assert w not in low, (name, w)
    return body


def sha(b):
    return hashlib.sha256(b).hexdigest()


def run(names):
    PROMPTS.mkdir(exist_ok=True)
    client = OpenArtMCP()
    records = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else []
    done = {r["name"] for r in records}
    for name in names:
        if name in done:
            print(f"[{name}] already done, skip", flush=True)
            continue
        j = JOBS[name]
        src = SRC[j["src"]]
        assert src.is_file(), src
        prompt = build_prompt(name)
        (PROMPTS / f"{name}.txt").write_text(prompt, encoding="utf-8")
        up = client.upload(src, label=name + "_" + j["src"])
        refs = [{"type": "image", "id": up["handle"], "label": "Image 1"}]
        params = {"prompt": prompt, "imageCount": 1, "aspectRatio": "16:9", "resolution": "1K",
                  "format": "raster", "autoEnhancePrompt": False, "visualReferences": refs}
        print(f"[{name}] submit src={j['src']} chars={len(prompt)}", flush=True)
        t0 = time.time()
        gen = client.generate("nano-banana-3", "image2image", params)
        hid = gen["historyId"]
        print(f"[{name}] historyId={hid}", flush=True)
        res, txt = client.wait_result(hid, max_rounds=30, sleep_s=6)
        status = str(res.get("status", "")) if isinstance(res, dict) else ""
        print(f"[{name}] status={status} {round(time.time()-t0)}s", flush=True)
        rec = {"name": name, "src": j["src"], "input": str(src), "historyId": hid, "prompt": prompt,
               "result": res, "raw_text": txt}
        if isinstance(res, dict) and res.get("resources"):
            url = res["resources"][0]["url"]
            r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(r, timeout=180) as resp:
                data = resp.read()
            ext = ".png" if ".png" in url.lower() else ".jpg"
            f = OUT / (name + ext)
            f.write_bytes(data)
            rec.update(local_file=str(f), bytes=len(data), sha256=sha(data),
                       source_url=res["resources"][0].get("url"))
            print(f"[{name}] saved {f.name} {len(data)//1024}KB", flush=True)
        else:
            print(f"[{name}] NO RESOURCE: {txt[:400]}", flush=True)
        records.append(rec)
        LOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    return records


if __name__ == "__main__":
    run(sys.argv[1:] or ORDER)
