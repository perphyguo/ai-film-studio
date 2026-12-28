# -*- coding: utf-8 -*-
"""White-model -> live-action A/B matrix on OpenArt MCP (temple courtyard).

Groups (single channel per group, sequential, incremental log):
  A  CLAY_DAYLIGHT solo                 nb3 1K       2
  B  CLAY_DAYLIGHT + real photo anchor  nb3 1K       2
  C  CLAY_PARTITION + anchor            nb3 1K       2
  D  original colour middle + anchor    nb3 1K       2 (control)
  E  real photo as base, edited         nb3 1K       2 (reverse route)
  F  clay + anchor                      gpt-image-2-6-sunburst 1K high 2 (model swap)
  G  clay + anchor                      seedream-5-pro 1K     2 (model swap)
  H  partition + anchor @2K             nb3 2K       2 (resolution)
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
BASE = W / "_ledger/reviews/raw_research_20261228_temple_clay_ab"
INP = BASE / "inputs"
BASES = BASE / "bases"
OUT = BASE / "outputs"
PROMPTS = BASE / "prompts"
for d in (OUT, PROMPTS):
    d.mkdir(parents=True, exist_ok=True)
LOG = BASE / "openart_run_log.json"

SRC = {
    "clay_daylight": BASES / "clay_daylight_middle.png",
    "clay_partition": BASES / "clay_partition_middle.png",
    "color_middle": W / "_ledger/reviews/raw_research_20261228_temple_banana/inputs_2304x1296/temple_middle_2304x1296.png",
    "anchor": INP / "anchor_nanchan_16x9.jpg",
}

# ------------------------------------------------------------------ prompt blocks
ROLE = ("Create a convincing live-action location photograph of a full-scale historic Chinese temple courtyard, "
        "as if shot on an actual filming location for a historical feature film. 16:9 widescreen.")

BLUEPRINT = ("Image 1 is the spatial and architectural blueprint: keep its exact camera position, framing, "
             "perspective, field of view, horizon, the roofline, the row of hanging lanterns, the columns, the carved "
             "stone balustrades and posts, the central staircase, the bronze incense burner, the stone lanterns and "
             "the paving in their exact places. The uniform gray surfaces in Image 1 are a temporary placeholder for "
             "geometry only - replace every surface with authentic real-world material photographed at full scale.")

BLUEPRINT_SOLO = ("Image 1 is the only reference and the spatial and architectural blueprint: keep its exact camera "
                  "position, framing, perspective, field of view, horizon, the roofline, the row of hanging lanterns, "
                  "the columns, the carved stone balustrades and posts, the central staircase, the bronze incense "
                  "burner, the stone lanterns and the paving in their exact places. The uniform gray surfaces in "
                  "Image 1 are a temporary placeholder for geometry only - replace every surface with authentic "
                  "real-world material photographed at full scale.")

ANCHOR_ROLE = ("Image 2 is a photographic reference for real material appearance, outdoor sunlight behavior, "
               "atmospheric depth and film tonal response only. Do not copy the architecture, camera angle or layout "
               "of Image 2. If the references conflict, always keep the geometry and composition of Image 1. "
               "Overlaid at 50% on Image 1 there must be no double edges on the roofline, columns, stairs or railings.")

COLOR_BLUEPRINT = ("Image 1 is the spatial and architectural blueprint: keep its exact camera position, framing, "
                   "perspective, field of view, horizon, the roofline, the row of hanging lanterns, the columns, the "
                   "carved stone balustrades and posts, the central staircase, the bronze incense burner, the stone "
                   "lanterns and the paving in their exact places. The colours and the artificial light baked into "
                   "Image 1 belong to a different moment: it is clear late-autumn mid-afternoon daylight and every "
                   "lantern is unlit. Repaint every surface as authentic real-world material photographed at full "
                   "scale.")

FACTS = """SCENE, LIGHT AND MATERIAL HISTORY (checkable facts)
Clear late-autumn mid-afternoon. One low sun from the upper left rakes across the courtyard, striking the steps, the bronze burner and the front of the hall; the deep veranda, the undersides of the eaves and the recesses between the columns stay distinctly dark, filled only by cool sky light. No fill light under the eaves; no artificial light anywhere, every lantern is unlit.
Roof: individually fired gray clay tiles, uneven tone, chipped and slipped edges, dry moss and pine needles in the valleys.
Timber: aged dark wood, faded vermilion lacquer with fine vertical cracks, dust in the carved joints, dull matte finish.
Painted beams: hand-brushed mineral green and blue pigments, flaking, matte, gilded ornaments worn down to the wood.
Stone: worn bluestone slabs and carved balustrades, centre-worn rounded step edges, hairline cracks, damp darker stains, lichen only in the shaded joints; blackened soot at the burner base.
Bronze: oxidized dark censer with ash crust, uneven polished spots on touched edges; thin gray incense smoke breaking into curls in the light.
Lanterns: real silk over bamboo ribs, slightly uneven, matte deep crimson, unlit in daylight.
Foliage and background: dense irregular real branches with translucent leaves; hazy layered mountain ridges.
Do not keep simplified foliage, distant conical trees or toy-like roof ornaments: rebuild them as real things at full scale."""

FINISH = """OPTICS, FILM, FINISH
Shot on location on 35mm motion-picture film with a vintage spherical prime lens at T4, natural optical falloff, gentle highlight roll-off, lifted natural shadows with real black depth, subtle edge chromatic aberration, fine organic film grain and soft halation on sunlit edges. Unretouched camera plate, documentary-grade."""

REVERSE = """Create a convincing live-action location photograph, continuing exactly the real hall and courtyard of Image 1 as if the same crew photographed the same location minutes later on 35mm motion-picture film.

Image 1 is the subject, the light and the authority: keep its camera position, framing, perspective, the hall, the roof, the timber facade, the stone steps, the stone balustrades, the bronze censer, the trees and the sky in their exact places. Keep the same clear blue sky and the same direction of real sunlight, with shadows falling the same way.

Change only the season and add one person. It is now late autumn: the trees beside and behind the hall carry thinner, golden-amber foliage, and a sparse natural scatter of small dry yellow leaves rests on the steps and the stone paving, with a few drifting in the air. One elderly Chinese monk in a faded gray-brown robe walks slowly across the forecourt from the right at a natural small scale, seen in three-quarter back view, both feet on the paving with a soft contact shadow falling in the same direction as the shadows of the balustrade. Thin gray incense smoke rises from the bronze censer. Everyone else is gone.

The organic materials keep their true age: weathered gray clay tiles with moss in the joints, dark aged timber with cracks and dust, worn pale stone with darker damp stains and lichen in the shaded joints, an oxidized dark bronze censer with ash crust.

Shot on location on 35mm motion-picture film with a vintage spherical prime lens at T4, natural optical falloff, gentle highlight roll-off, lifted natural shadows with real black depth, subtle edge chromatic aberration, fine organic film grain and soft halation on sunlit edges. Unretouched camera plate, documentary-grade."""


def prompt_clay(anchor: bool) -> str:
    parts = [ROLE, "REFERENCE ROLES",
             BLUEPRINT if anchor else BLUEPRINT_SOLO]
    if anchor:
        parts.append(ANCHOR_ROLE)
    parts += [FACTS, FINISH]
    return "\n\n".join(parts)


def prompt_color_anchor() -> str:
    return "\n\n".join([ROLE, "REFERENCE ROLES", COLOR_BLUEPRINT, ANCHOR_ROLE, FACTS, FINISH])


def prompt_reverse() -> str:
    return REVERSE


# ------------------------------------------------------------------ jobs
CLAY = prompt_clay(True)
CLAY_SOLO = prompt_clay(False)
COLOR = prompt_color_anchor()

TARGETS = {
    "nano-banana-3": "nano-banana-3",
    "gpt26": "gpt-image-2-6-sunburst",
    "seedream5pro": "byte-plus-seedream-5-pro",
}

JOBS = {
    "A1_clay_only_a": dict(tgt="nano-banana-3", refs=["clay_daylight"], prompt=CLAY_SOLO, res="1K", grp="A"),
    "A2_clay_only_b": dict(tgt="nano-banana-3", refs=["clay_daylight"], prompt=CLAY_SOLO, res="1K", grp="A"),
    "B1_clay_anchor_a": dict(tgt="nano-banana-3", refs=["clay_daylight", "anchor"], prompt=CLAY, res="1K", grp="B"),
    "B2_clay_anchor_b": dict(tgt="nano-banana-3", refs=["clay_daylight", "anchor"], prompt=CLAY, res="1K", grp="B"),
    "C1_partition_anchor_a": dict(tgt="nano-banana-3", refs=["clay_partition", "anchor"], prompt=CLAY, res="1K", grp="C"),
    "C2_partition_anchor_b": dict(tgt="nano-banana-3", refs=["clay_partition", "anchor"], prompt=CLAY, res="1K", grp="C"),
    "D1_color_anchor_a": dict(tgt="nano-banana-3", refs=["color_middle", "anchor"], prompt=COLOR, res="1K", grp="D"),
    "D2_color_anchor_b": dict(tgt="nano-banana-3", refs=["color_middle", "anchor"], prompt=COLOR, res="1K", grp="D"),
    "E1_photo_base_edit_a": dict(tgt="nano-banana-3", refs=["anchor"], prompt=REVERSE, res="1K", grp="E"),
    "E2_photo_base_edit_b": dict(tgt="nano-banana-3", refs=["anchor"], prompt=REVERSE, res="1K", grp="E"),
    "F1_gpt26_clay_anchor_a": dict(tgt="gpt26", refs=["clay_daylight", "anchor"], prompt=CLAY, res="1K", grp="F"),
    "F2_gpt26_clay_anchor_b": dict(tgt="gpt26", refs=["clay_daylight", "anchor"], prompt=CLAY, res="1K", grp="F"),
    "G1_seedream5pro_clay_anchor_a": dict(tgt="seedream5pro", refs=["clay_daylight", "anchor"], prompt=CLAY, res="1K", grp="G"),
    "G2_seedream5pro_clay_anchor_b": dict(tgt="seedream5pro", refs=["clay_daylight", "anchor"], prompt=CLAY, res="1K", grp="G"),
    "H1_nb3_2k_partition_anchor_a": dict(tgt="nano-banana-3", refs=["clay_partition", "anchor"], prompt=CLAY, res="2K", grp="H"),
    "H2_nb3_2k_partition_anchor_b": dict(tgt="nano-banana-3", refs=["clay_partition", "anchor"], prompt=CLAY, res="2K", grp="H"),
}
ORDER = list(JOBS)

BANNED = ["render", "blender", "cycles", "white model", "game engine", "unreal", "plastic", "cgi"]


def audit(name, text):
    low = text.lower()
    norm = low.replace(".", " ").replace(",", " ").replace(";", " ").replace("-", " ").replace("(", " ").replace(")", " ")
    for w in BANNED:
        assert w not in norm, (name, w)
    for w in ("cg", "3d"):
        assert f" {w} " not in f" {norm} ", (name, w)
    return len(text)


def params_for(tgt, res, prompt, refs):
    base = {"prompt": prompt, "imageCount": 1, "aspectRatio": "16:9", "autoEnhancePrompt": False,
            "visualReferences": refs}
    if tgt == "nano-banana-3":
        base.update({"resolution": res, "format": "raster"})
    elif tgt == "gpt26":
        base.update({"resolutionTier": res.lower(), "quality": "high", "outputFormat": "png", "lockAspectRatio": True})
    elif tgt == "seedream5pro":
        base.update({"resolution": res})
    return base


def sha(b):
    return hashlib.sha256(b).hexdigest()


def run(names):
    client = OpenArtMCP()
    records = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else []
    done = {r["name"] for r in records}
    handles = {}
    for name in names:
        if name in done:
            print(f"[{name}] done, skip", flush=True)
            continue
        j = JOBS[name]
        prompt = j["prompt"]
        n = audit(name, prompt)
        (PROMPTS / f"{name}.txt").write_text(prompt, encoding="utf-8")
        refs = []
        for i, key in enumerate(j["refs"], 1):
            if key not in handles:
                p = SRC[key]
                assert p.is_file(), p
                up = client.upload(p, label=key)
                handles[key] = up["handle"]
            refs.append({"type": "image", "id": handles[key], "label": f"Image {i}"})
        model = TARGETS[j["tgt"]]
        params = params_for(j["tgt"], j["res"], prompt, refs)
        print(f"[{name}] submit model={model} res={j['res']} refs={j['refs']} chars={n}", flush=True)
        t0 = time.time()
        try:
            gen = client.generate(model, "image2image", params)
        except Exception as e:
            print(f"[{name}] SUBMIT FAIL {e}", flush=True)
            records.append({"name": name, "group": j["grp"], "model": model, "res": j["res"],
                            "refs": j["refs"], "error": str(e)[:500]})
            LOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
            continue
        hid = gen["historyId"]
        print(f"[{name}] historyId={hid}", flush=True)
        res, txt = None, ""
        try:
            res, txt = client.wait_result(hid, max_rounds=40, sleep_s=6)
        except Exception as e:
            print(f"[{name}] WAIT ERROR {e}", flush=True)
        status = str(res.get("status", "")) if isinstance(res, dict) else ""
        print(f"[{name}] status={status} {round(time.time()-t0)}s", flush=True)
        rec = {"name": name, "group": j["grp"], "model": model, "res": j["res"], "refs": j["refs"],
               "historyId": hid, "prompt": prompt, "result": res, "raw_text": txt[:1500]}
        if isinstance(res, dict) and res.get("resources"):
            url = res["resources"][0]["url"]
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=180).read()
            ext = ".png" if ".png" in url.lower() else ".jpg"
            f = OUT / (name + ext)
            f.write_bytes(data)
            rec.update(local_file=str(f), bytes=len(data), sha256=sha(data), source_url=url)
            print(f"[{name}] saved {f.name} {len(data)//1024}KB", flush=True)
        else:
            print(f"[{name}] NO RESOURCE: {txt[:300]}", flush=True)
        records.append(rec)
        LOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    return records


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "precheck":
        for n in ORDER:
            k = audit(n, JOBS[n]["prompt"])
            print(n, JOBS[n]["tgt"], JOBS[n]["res"], JOBS[n]["refs"], k)
    else:
        run(args or ORDER)
