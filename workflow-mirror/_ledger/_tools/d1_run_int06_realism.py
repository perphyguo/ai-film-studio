# -*- coding: utf-8 -*-
"""INT-06 莺莺闺房: clay white-model + real interior anchor + 莺莺 + 红娘 -> realistic still (gpt-image-2-6-sunburst, 1K high, 16:9).

4 visual references:
  Image 1  neutral gray clay render of INT_06 (pujuesi_interiors_P3.blend)  -> geometry / camera / light direction blueprint
  Image 2  real photo anchor (Mukden Palace bedroom, Wikimedia CC BY-SA 4.0, cropped 16:9) -> material / daylight / film response only
  Image 3  崔莺莺 portrait (face_refs/头像_崔莺莺.jpg)
  Image 4  红娘 portrait (face_refs/头像_红娘.jpg)

Usage: python d1_run_int06_realism.py [precheck|run]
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

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261229_int06_clay_realism"
OUT = BASE / "outputs"
PROMPTS = BASE / "prompts"
LOG = BASE / "openart_run_log.json"
for d in (OUT, PROMPTS):
    d.mkdir(parents=True, exist_ok=True)

SRC = {
    "clay": BASE / "bases" / "clay_INT06_daylight.png",
    "anchor": BASE / "inputs" / "anchor_mukden_16x9_raw.png",
    "yingying": W / "00_全剧" / "drafts" / "C3_场景与道具" / "face_refs" / "头像_崔莺莺.jpg",
    "hongniang": W / "00_全剧" / "drafts" / "C3_场景与道具" / "face_refs" / "头像_红娘.jpg",
}

PROMPT = """Create a convincing live-action location photograph of a young noblewoman's bedchamber in a Tang-era Chinese temple residence, as if shot on an actual filming location for a historical feature film. 16:9 widescreen.

REFERENCE ROLES

Image 1 is the spatial and architectural blueprint: keep its exact camera position, framing, perspective, field of view, the ceiling beams and rafters, the walls, the folding screen at the far left, the long desk in the left foreground with its books, scroll, brush pot and candlestick, the round mirror stand and the chair behind the desk, the hanging scroll on the back wall, the canopy bed with its gathered bed curtains at the right, the small side table with the tall vase beside it, and the large lattice window on the right wall with its wooden lattice pattern - all in their exact places. The uniform gray surfaces in Image 1 are a temporary placeholder for geometry only - replace every surface with authentic real-world material photographed at full scale. Keep the same wide, straight interior perspective.

Image 2 is a photographic reference for real material appearance (aged red lacquer over wood, matte white lime plaster, woven silk, dark aged wood), daylight behaviour on interior surfaces, and film tonal response only. Do not copy its furniture, lantern, lattice design, camera angle or layout. If the references conflict, always keep the geometry and composition of Image 1. Overlaid at 50% on Image 1 there must be no double edges on the ceiling beams, walls, window lattice, canopy bed frame or desk.

Image 3 is the young noblewoman, Cui Yingying: a refined young woman of about twenty, oval face, fair skin, calm dark eyes, black hair in a tall neat topknot bun with a gold filigree hairpin set with pale green jade, jade-green side pins and a long pearl tassel hanging at one side; she wears an ivory cream silk robe with pale gold floral embroidery along the lapels and a white crossed inner collar. Keep her face, hairstyle, hair ornaments and costume exactly as in Image 3. Place her seated on the chair behind the desk at the left of the frame, body turned three-quarters toward the right window, head lowered, eyes on an open thread-bound book lying on the desk, one hand resting on the page, the other hand resting on the desk edge; her wide sleeves fall over the desk edge; her figure is in scale with the furniture.

Image 4 is the maidservant Hongniang: a lively young woman of about eighteen, rounder smiling face, black hair in two round side buns wrapped with red silk ribbons, small gold and red flower pins, long red tassel earrings, wearing a coral-red silk jacket with a cream embroidered floral collar band and frog buttons over a white inner collar. Keep her face, hairstyle, ribbons and costume exactly as in Image 4. Place her standing just to the right of the desk, between the desk and the canopy bed, leaning slightly toward the seated lady in three-quarter profile, holding a small celadon cup on a saucer with both hands, as if speaking to her; her figure is in scale with the room.
Both figures are lit by the same window light as the room, cast real soft shadows, and are the only two people present.

SCENE, LIGHT AND MATERIAL HISTORY (checkable facts)
Early morning in spring. Soft daylight enters through the large east lattice window on the right; the light falls from right to left across the canopy bed, the floor and the right end of the desk; the left side of the room and the corners stay in gentle shade, filled by bounced light from the pale walls. The paper of the lattice is oiled off-white paper glowing softly, not blown out; no lamps, no candles, no artificial light anywhere; the candlestick on the desk is unlit.
Ceiling: dark aged timber beams and rafters, matte, worn, dust in the joints, slight uneven tone.
Walls: matte off-white lime plaster with faint mottled patina, thin hairline cracks near the timber joints, dusty corners, never peeling or broken.
Timbers and window: dark aged hardwood with worn vermilion lacquer on the canopy bed frame and window lattice, faded and dry with fine cracks, dull sheen, dust in the carving grooves.
Window paper: translucent oiled paper with visible fibre, faint creases and a soft luminous even glow; the dark wooden lattice silhouettes against it.
Curtains and bedding: faded crimson woven silk damask bed curtains hanging in soft folds from the canopy; a pale rose quilt and pillows with soft creases on the bed; a red patterned wool rug with worn edges on the floor.
Desk and objects: dark walnut desk with worn edges and faint cup rings; blue-cloth thread-bound books stacked at the left end; an open hand-written book, a brush on a rest, a celadon brush pot with brushes; a brass candlestick, unlit; a small bronze incense burner; a tall celadon vase with flowering plum twigs on the side table.
Folding screen at far left: aged dark wood frame with faded painted silk panels.
Hanging scroll on the back wall: aged silk mounting with a muted ink landscape, matte, no readable text.
The round mirror on its stand reflects softly.
No modern objects, no electric light, no readable text, no watermark, no extra furniture, no extra windows, no lanterns.

OPTICS, FILM, FINISH
Shot on location on 35mm motion-picture film with a wide spherical prime lens at T4, natural optical falloff, gentle highlight roll-off, lifted natural shadows with real black depth, subtle edge chromatic aberration, fine organic film grain and soft halation on the bright window edges. Unretouched camera plate, documentary-grade."""

JOBS = {
    "INT06_real_a": dict(tgt="gpt-image-2-6-sunburst", refs=["clay", "anchor", "yingying", "hongniang"]),
    "INT06_real_b": dict(tgt="gpt-image-2-6-sunburst", refs=["clay", "anchor", "yingying", "hongniang"]),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def params_for(refs):
    return {"prompt": PROMPT, "imageCount": 1, "aspectRatio": "16:9", "autoEnhancePrompt": False,
            "visualReferences": refs, "resolutionTier": "1k", "quality": "high",
            "outputFormat": "png", "lockAspectRatio": True}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "precheck"
    (PROMPTS / "INT06_real.txt").write_text(PROMPT, encoding="utf-8")
    print("prompt chars", len(PROMPT), flush=True)
    for k, p in SRC.items():
        assert p.is_file(), p
        print("ref", k, p.name, round(p.stat().st_size / 1e3, 1), "KB", flush=True)
    if mode == "precheck":
        return
    client = OpenArtMCP()
    acc = client.call("openart_account_get", {})
    print("balance before", json.dumps(acc["payload"], ensure_ascii=False)[:200], flush=True)
    records = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else []
    done = {r["name"] for r in records if r.get("local_file")}
    handles = {}
    for name, j in JOBS.items():
        if name in done:
            print(f"[{name}] done, skip", flush=True)
            continue
        refs = []
        for i, key in enumerate(j["refs"], 1):
            if key not in handles:
                up = client.upload(SRC[key], label=key)
                handles[key] = up["handle"]
                print(f"[{name}] uploaded {key} -> {handles[key]}", flush=True)
            refs.append({"type": "image", "id": handles[key], "label": f"Image {i}"})
        params = params_for(refs)
        print(f"[{name}] submit model={j['tgt']} refs={j['refs']}", flush=True)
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
        print(f"[{name}] status={status} {round(time.time() - t0)}s", flush=True)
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
    acc = client.call("openart_account_get", {})
    print("balance after", json.dumps(acc["payload"], ensure_ascii=False)[:200], flush=True)


if __name__ == "__main__":
    main()
