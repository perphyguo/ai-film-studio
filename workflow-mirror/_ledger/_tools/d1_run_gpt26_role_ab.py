# -*- coding: utf-8 -*-
"""G1-G4: GPT Image 2.6 Sunburst reference-role experiments (single channel: gpt-image-2-6-sunburst 1K high).

G1  candidate prompt text only (0 credits)         -> prompts/G1_G2_official_literal.txt + prompts/notes
G2  official-literal ANCHOR_ROLE vs current (2 img) -> G2_official_a / _b
G3  anchor saved as OpenArt Style asset, used as saved reference (2 img) -> G3_styleasset_a / _b
G4  three images: gray model + narrowed material/sun anchor + independent style ref (2 img) -> G4_three_a / _b

Same gray base (clay_ab/bases/clay_daylight_middle.png) and same anchor as F1/F2 and F_lock, so the
numbers line up with F (CLAY 2904) and F_lock (LOCK 4298).

Usage:
  py -3.12 d1_run_gpt26_role_ab.py precheck
  py -3.12 d1_run_gpt26_role_ab.py asset
  py -3.12 d1_run_gpt26_role_ab.py run G2|G3|G4|all
"""
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from d1_openart_mcp import OpenArtMCP  # noqa: E402
from d1_run_temple_clay_ab import audit, ROLE, BLUEPRINT, FACTS, FINISH, SRC as SRC_OLD  # noqa: E402

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
AB = W / "_ledger/reviews/raw_research_20261228_temple_clay_ab"
BASE = W / "_ledger/reviews/raw_research_20261228_gpt26_role_ab"
INP, OUT, PROMPTS = BASE / "inputs", BASE / "outputs", BASE / "prompts"
for d in (INP, OUT, PROMPTS):
    d.mkdir(parents=True, exist_ok=True)
LOG = BASE / "openart_run_log.json"
ASSET_JSON = BASE / "style_asset.json"

SRC = {
    "clay_daylight": SRC_OLD["clay_daylight"],
    "anchor": SRC_OLD["anchor"],
    "style_ref": INP / "style_ref_jinci_cand12.jpg",
}
STYLE_ASSET_NAME = "Nanchan Anchor Film Look"

# ------------------------------------------------------------------ G1/G2: official-literal role wording
# OpenAI prompt guide: "Identify each input by number and purpose: subject, style, clothing, or background."
ROLES_OFFICIAL = ("REFERENCE ROLES (assigned by number)\n"
                  "Identify each input by number and purpose: Image 1 is the subject and the layout; "
                  "Image 2 is a style reference, not a subject.")

ANCHOR_OFFICIAL = ("Image 2 is a style reference. Its style is the photographic look of real material and light: "
                   "real material appearance, outdoor sunlight behavior, atmospheric depth and film tonal response. "
                   "Apply Image 2's photographic style to Image 1 while keeping the same layout and every object of "
                   "Image 1. Do not copy the architecture, camera angle or layout of Image 2; its building is not a "
                   "subject here. If the references conflict, always keep the geometry and composition of Image 1. "
                   "Overlaid at 50% on Image 1 there must be no double edges on the roofline, columns, stairs or railings.")

G2_PROMPT = "\n\n".join([ROLE, ROLES_OFFICIAL, BLUEPRINT, ANCHOR_OFFICIAL, FACTS, FINISH])

ROLES_OFFICIAL_G3 = ("REFERENCE ROLES (assigned by number)\n"
                     "Identify each input by number and purpose: Image 1 is the subject and the layout; "
                     f"Image 2 (@{STYLE_ASSET_NAME}) is a style reference, not a subject.")
G3_PROMPT = "\n\n".join([ROLE, ROLES_OFFICIAL_G3, BLUEPRINT, ANCHOR_OFFICIAL, FACTS, FINISH])

# ------------------------------------------------------------------ G4: three images, narrowed roles
ROLES_THREE = (
    "REFERENCE ROLES (three inputs, assigned by number)\n"
    "Image 1 is the subject and the layout: the temple courtyard, its camera position, framing, perspective, field "
    "of view, horizon, the roofline, the row of hanging lanterns, the columns, the carved stone balustrades and "
    "posts, the central staircase, the bronze incense burner, the stone lanterns and the paving, each in its exact "
    "place. The uniform gray surfaces in Image 1 are a temporary placeholder for geometry only - replace every "
    "surface with authentic real-world material photographed at full scale.\n"
    "Image 2 is a material and sun-direction reference only: take from it the real appearance of weathered material "
    "(gray clay tiles with moss in the joints, aged dark timber, flaking mineral paint, worn pale stone, oxidized dark "
    "bronze) and the direction and hardness of outdoor sunlight; dress the surfaces of Image 1 in those materials "
    "with their own true colour, and light them with the same sun direction. Do not take its building, its carved "
    "ornaments, its camera angle or its framing.\n"
    "Image 3 is a style reference. Apply Image 3's photographic style to Image 1 while keeping the same layout and "
    "every object of Image 1; its style here is colour grading, tonal contrast, highlight roll-off, shadow density, "
    "softness of light and fine grain. Do not take its subject, its carved ornament, its architecture, its people, "
    "its framing or its objects.")

CONFLICT_THREE = ("Where the references conflict: geometry, layout and composition always come from Image 1; "
                  "material appearance and sun direction come from Image 2; colour grade, contrast and grain come "
                  "from Image 3. Overlaid at 50% on Image 1 there must be no double edges on the roofline, columns, "
                  "stairs or railings.")

G4_PROMPT = "\n\n".join([ROLE, ROLES_THREE, CONFLICT_THREE, FACTS, FINISH])

PROMPTS_MAP = {"G2_official": G2_PROMPT, "G3_styleasset": G3_PROMPT, "G4_three": G4_PROMPT}

JOBS = {
    "G2_official_a": dict(grp="G2", model="gpt-image-2-6-sunburst", prompt=G2_PROMPT, refs=["clay_daylight", "anchor"]),
    "G2_official_b": dict(grp="G2", model="gpt-image-2-6-sunburst", prompt=G2_PROMPT, refs=["clay_daylight", "anchor"]),
    "G3_styleasset_a": dict(grp="G3", model="gpt-image-2-6-sunburst", prompt=G3_PROMPT, refs=["clay_daylight", "@style"]),
    "G3_styleasset_b": dict(grp="G3", model="gpt-image-2-6-sunburst", prompt=G3_PROMPT, refs=["clay_daylight", "@style"]),
    "G4_three_a": dict(grp="G4", model="gpt-image-2-6-sunburst", prompt=G4_PROMPT,
                       refs=["clay_daylight", "anchor", "style_ref"]),
    "G4_three_b": dict(grp="G4", model="gpt-image-2-6-sunburst", prompt=G4_PROMPT,
                       refs=["clay_daylight", "anchor", "style_ref"]),
}


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def credits(client):
    try:
        r = client.call("openart_account_get", {})
        p = r.get("payload") or {}
        return p.get("credits") if isinstance(p, dict) else None
    except Exception:
        return None


def precheck():
    for tag, text in PROMPTS_MAP.items():
        n = audit(tag, text)
        (PROMPTS / f"{tag}.txt").write_text(text, encoding="utf-8")
        print(f"[{tag}] chars={n} sha256={sha(text)[:12]} blocks={len(text.split(chr(10)*2))}")
    # diffs for the record
    (PROMPTS / "G1_notes.txt").write_text(
        "G1: official-literal candidate role block (0 credits, no generation)\n"
        "source wording (OpenAI, Image prompting guide): \"Assign roles to references. Identify each input by number\n"
        "and purpose: subject, style, clothing, or background.\"\n"
        "source example (OpenAI Academy / Cookbook): \"Image 1 is ... Image 2 is a style reference. Apply image 2's\n"
        "style to image 1, while keeping the same layout and objects.\"\n"
        "what changed vs F/F_lock ANCHOR_ROLE: role vocabulary only. Image 2 is now called a 'style reference' and its\n"
        "style is defined as the photographic look of real material and light (material appearance, outdoor sunlight\n"
        "behavior, atmospheric depth, film tonal response). The content exclusions (no architecture, no camera angle,\n"
        "no layout) and the conflict rule (keep Image 1) and the 50% overlay check are kept.\n"
        "what did NOT change: ROLE, BLUEPRINT, FACTS, FINISH are verbatim from the CLAY prompt (2904 chars).\n",
        encoding="utf-8")
    for k in ("G2_official", "G3_styleasset", "G4_three"):
        txt = PROMPTS_MAP[k]
        for bad in ("render", "blender", "cycles", "white model", "game engine", "unreal", "plastic", "cgi"):
            assert bad not in txt.lower(), (k, bad)


def make_asset():
    """Upload the anchor and save it as an OpenArt Style reference (free)."""
    if ASSET_JSON.exists():
        info = json.loads(ASSET_JSON.read_text(encoding="utf-8"))
        if info.get("handle"):
            print("asset exists:", info["handle"], flush=True)
            return info
    client = OpenArtMCP()
    up = client.upload(SRC["anchor"], label="Nanchan anchor (style source)")
    print("uploaded anchor ->", up["handle"], flush=True)
    r = client.call("openart_reference_create", {"type": "style", "name": STYLE_ASSET_NAME,
                                                 "mainImage": up["handle"]}, timeout=300)
    print("create payload:", json.dumps(r.get("payload"), ensure_ascii=False)[:600], flush=True)
    print("create texts:", (r.get("texts") or [""])[0][:400], flush=True)
    info = {"name": STYLE_ASSET_NAME, "upload": up["handle"], "handle": None, "created": r.get("payload")}
    for attempt in range(20):
        f = client.call("openart_reference_find", {"type": "style", "query": STYLE_ASSET_NAME, "limit": 5})
        p = f.get("payload") or {}
        items = p.get("references") or p.get("items") or p.get("results") or []
        for it in items:
            if isinstance(it, dict) and (it.get("name") or "").strip().lower() == STYLE_ASSET_NAME.lower():
                info["handle"] = it.get("handle") or ("style:" + str(it.get("id")))
                info["found"] = it
                break
        if info["handle"]:
            break
        time.sleep(6)
    ASSET_JSON.write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    print("asset handle:", info["handle"], flush=True)
    return info


def params_for(prompt, refs):
    return {"prompt": prompt, "imageCount": 1, "aspectRatio": "16:9", "autoEnhancePrompt": False,
            "visualReferences": refs, "resolutionTier": "1k", "quality": "high",
            "outputFormat": "png", "lockAspectRatio": True}


def run(which):
    client = OpenArtMCP()
    records = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else []
    done = {r["name"] for r in records if r.get("local_file")}
    handles, asset = {}, None
    if any(j["grp"] in which and "@style" in j["refs"] for j in JOBS.values()):
        asset = json.loads(ASSET_JSON.read_text(encoding="utf-8"))
        assert asset.get("handle"), "style asset missing; run 'asset' first"
    for name, j in JOBS.items():
        if j["grp"] not in which:
            continue
        if name in done:
            print(f"[{name}] done, skip", flush=True)
            continue
        audit(name, j["prompt"])
        refs = []
        for i, key in enumerate(j["refs"], 1):
            if key == "@style":
                refs.append({"type": "character", "id": asset["handle"]})
            else:
                if key not in handles:
                    up = client.upload(SRC[key], label=key)
                    handles[key] = up["handle"]
                    print(f"[{name}] uploaded {key} -> {handles[key]}", flush=True)
                refs.append({"type": "image", "id": handles[key], "label": f"Image {i}"})
        c_before = credits(client)
        params = params_for(j["prompt"], refs)
        print(f"[{name}] submit model={j['model']} refs={j['refs']} credits_before={c_before}", flush=True)
        t0 = time.time()
        try:
            gen = client.generate(j["model"], "image2image", params)
        except Exception as e:
            print(f"[{name}] SUBMIT FAIL {e}", flush=True)
            records.append({"name": name, "group": j["grp"], "model": j["model"], "refs": j["refs"],
                            "error": str(e)[:500]})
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
        c_after = credits(client)
        print(f"[{name}] status={status} {round(time.time()-t0)}s credits_after={c_after}", flush=True)
        rec = {"name": name, "group": j["grp"], "model": j["model"], "refs": j["refs"], "historyId": hid,
               "prompt": j["prompt"], "credits_before": c_before, "credits_after": c_after,
               "result": res, "raw_text": (txt or "")[:1500]}
        if isinstance(res, dict) and res.get("resources"):
            url = res["resources"][0]["url"]
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=180).read()
            ext = ".png" if ".png" in url.lower() else ".jpg"
            f = OUT / (name + ext)
            f.write_bytes(data)
            rec.update(local_file=str(f), bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), source_url=url)
            print(f"[{name}] saved {f.name} {len(data)//1024}KB", flush=True)
        else:
            print(f"[{name}] NO RESOURCE: {(txt or '')[:300]}", flush=True)
        records.append(rec)
        LOG.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "precheck"
    if mode == "precheck":
        precheck()
    elif mode == "asset":
        precheck()
        make_asset()
    elif mode == "run":
        which = set(sys.argv[2:]) or {"G2", "G3", "G4"}
        if "all" in which:
            which = {"G2", "G3", "G4"}
        run(which)
    else:
        raise SystemExit("unknown mode " + mode)
