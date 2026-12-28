# -*- coding: utf-8 -*-
"""P0-2: F-path structure-reinforced re-test (gpt-image-2-6-sunburst, 2 images, 68 credits).

Same base as F1/F2 (clay_daylight_middle.png), same anchor, same model, same 1K-high params.
Only the prompt changes: the CLAY prompt (2904 chars) gets a GEOMETRY LOCK block with
per-element anchors (five bays / six columns / four leaves per bay / six lanterns / bracket
row / roof outline / tile-end medallions / balustrade / two stone lanterns / eight steps /
censer) and a 50% overlay self-check.  Everything else (role, blueprint, anchor role,
checkable facts, optics) is kept verbatim so the comparison is one-variable only.

Usage:
  py -3.12 d1_run_clay_dedup_f_lock.py precheck
  py -3.12 d1_run_clay_dedup_f_lock.py
"""
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from d1_openart_mcp import OpenArtMCP
from d1_run_temple_clay_ab import audit, CLAY, SRC as SRC_OLD  # noqa: E402

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger/reviews/raw_research_20261228_clay_dedup"
OUT = BASE / "outputs"
PROMPTS = BASE / "prompts"
for d in (OUT, PROMPTS):
    d.mkdir(parents=True, exist_ok=True)
LOG = BASE / "openart_run_log_f_lock.json"

LOCK = """GEOMETRY LOCK - COUNT, KEEP, DO NOT REDRAW
The hall is five bays wide between six round front columns; the centre bay is the widest. Each bay holds four lattice door leaves: keep the diamond lattice of every leaf exactly as drawn in Image 1 - the same diamond size, the same bar count, the same lower carved panel and rosette - do not simplify it into a regular grid, do not re-space it, do not make the paper behind it glow.
Under the eaves keep the six hanging lanterns at their exact positions, spacing and drop heights, the row of bracket sets above them, and the blue-green rosette frieze between the brackets and the doors.
Keep the roof exactly as outlined: one continuous curved ridge with its beasts at both ends, an unbroken eave line with upturned corners, and the row of round tile-end medallions along the eave edge with a row of drip tiles beneath.
Keep the carved stone balustrades left and right of the central staircase with their lotus-bud posts, the two stone lanterns flanking the steps, the eight step treads, the bronze censer with its three legs and incense sticks, and the paving joints.
Small details may be resolved softly by lens and atmosphere, but their rhythm, count and position must stay. Before you finish, check a 50% overlay on Image 1: no double edge on the roofline, eave line, column edges, lantern outlines, balustrade rail, stair nosings or censer rim."""

PROMPT = "\n\n".join([CLAY.split("\n\n")[0], "REFERENCE ROLES",
                      CLAY.split("\n\n")[2], CLAY.split("\n\n")[3],
                      LOCK] + CLAY.split("\n\n")[4:])
# sanity: the rebuild above must keep every block of CLAY exactly once
assert PROMPT.count("SCENE, LIGHT AND MATERIAL HISTORY") == 1
assert PROMPT.count("OPTICS, FILM, FINISH") == 1

SRC = {
    "clay_daylight": SRC_OLD["clay_daylight"],
    "anchor": SRC_OLD["anchor"],
}
JOBS = {
    "F_lock_a": dict(tgt="gpt-image-2-6-sunburst", refs=["clay_daylight", "anchor"]),
    "F_lock_b": dict(tgt="gpt-image-2-6-sunburst", refs=["clay_daylight", "anchor"]),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def params_for(prompt, refs):
    return {"prompt": prompt, "imageCount": 1, "aspectRatio": "16:9", "autoEnhancePrompt": False,
            "visualReferences": refs, "resolutionTier": "1k", "quality": "high",
            "outputFormat": "png", "lockAspectRatio": True}


def run():
    (PROMPTS / "F_lock.txt").write_text(PROMPT, encoding="utf-8")
    client = OpenArtMCP()
    records = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else []
    done = {r["name"] for r in records if r.get("local_file")}
    handles = {}
    for name, j in JOBS.items():
        if name in done:
            print(f"[{name}] done, skip", flush=True)
            continue
        n = audit(name, PROMPT)
        refs = []
        for i, key in enumerate(j["refs"], 1):
            if key not in handles:
                up = client.upload(SRC[key], label=key)
                handles[key] = up["handle"]
                print(f"[{name}] uploaded {key} -> {handles[key]}", flush=True)
            refs.append({"type": "image", "id": handles[key], "label": f"Image {i}"})
        params = params_for(PROMPT, refs)
        print(f"[{name}] submit model={j['tgt']} refs={j['refs']} chars={n}", flush=True)
        t0 = time.time()
        try:
            gen = client.generate(j["tgt"], "image2image", params)
        except Exception as e:
            print(f"[{name}] SUBMIT FAIL {e}", flush=True)
            records.append({"name": name, "model": j["tgt"], "refs": j["refs"], "error": str(e)[:500]})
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
        rec = {"name": name, "model": j["tgt"], "refs": j["refs"], "historyId": hid, "prompt": PROMPT,
               "result": res, "raw_text": txt[:1500]}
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
    if len(sys.argv) > 1 and sys.argv[1] == "precheck":
        print("CLAY chars", len(CLAY), "-> LOCK prompt chars", len(PROMPT), "audit", audit("F_lock", PROMPT))
        print(PROMPT)
    else:
        run()
