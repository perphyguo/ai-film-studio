# -*- coding: utf-8 -*-
"""WM2 A/B/C/D minimal 4-shot test on one unified API channel (user approved 2026-12-27).

Channel discipline: all 4 groups use gemini-nano-banana-3 API with identical
generationConfig (16:9, 1K, thinkingLevel=HIGH) and displayName + "Image N"
interleaved binding. No builtin/API mixing within this batch.
Zero changes to approved/, shots/, frozen anchors or existing ledger.
"""
import base64, hashlib, json, os, sys, time, urllib.error, urllib.request
from pathlib import Path
from PIL import Image

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
sys.path.insert(0, r"D:\漫剧\03_西厢记\西厢记_红果漫剧\02_制作脚本")
import nb3_api_gen

D1 = W / "00_全剧" / "drafts" / "D1_EP01"
RENDER = W / "00_全剧" / "drafts" / "C3_场景与道具" / "renders_WM2_S01-C03b-P1"
OUT = D1 / "AB_WM2_C03bP1"
OUT.mkdir(parents=True, exist_ok=True)
LOG = W / "_ledger" / "reviews" / "raw_gemini_s01" / "WM2_AB_API.json"
LOCK = json.load(open(W / "_ledger" / "style_lock_bright02.json", encoding="utf-8"))

CROP_CORRIDOR = D1 / "CROP-S01-Corridor_clean_v2.jpg"
CARD = D1 / "联卡_红娘_欢郎_v1.jpg"
WM2_PURE = RENDER / "WM2_C03b_P1_pose1_matchanchor_pure.png"
WM2_25D = RENDER / "WM2_C03b_P1_25D_hybrid_matchanchor.png"
DETAIL = D1 / "CROP-WM2-C03b_costume_details_v1.png"


def build_detail_crop():
    """De-composed costume/material detail strip: no faces, no full pose, no room."""
    if DETAIL.exists():
        return
    im = Image.open(CARD).convert("RGB")
    # Card 1886x1024: Hongniang left half, Huanlang right half, white divider between
    hn = im.crop((190, 520, 620, 1020)).resize((580, 500), Image.Resampling.LANCZOS)
    hl = im.crop((1240, 520, 1670, 1020)).resize((580, 500), Image.Resampling.LANCZOS)
    strip = Image.new("RGB", (1200, 500), (222, 222, 222))
    strip.paste(hn, (0, 0))
    strip.paste(hl, (620, 0))
    strip.save(DETAIL)


BODY = """One camera setup in the covered veranda immediately outside the matriarch's main hall, morning. Reproduce the veranda's vermilion timber columns, pale square stone paving, deep corridor perspective and single warm morning light with clean transparent high-key shadows, no frontal fill, no second key light, no candles or lamps.

In the foreground left third, the young maid Hongniang (coral-orange short jacket with ivory embroidered collar trim, ivory pleated skirt, twin hair buns tied with red ribbons) leans forward about twenty degrees beside a low wooden stool, both hands gently steadying the shoulder and smoothing the crossed collar of the boy servant Huanlang (deep bamboo-green fine short robe with dark teal edging, narrow sleeves, one small tight topknot, about thirteen). Huanlang sits on the low wooden stool, chin lifted, head turned up to meet Hongniang's gaze with a shy pleased smile; one hand rests on a linen bundle beside the stool, and a sprig of white pear blossom lies near the bundle. A vermilion veranda column frames the left-centre foreground for depth without covering their hands.

FRAMING LOCK: horizontal 16:9, 28mm, locked camera, high-key luminous daylight with crisp real contact shadows under the stool, shoes, hem and hands. The hall doorway behind them stays empty. Exactly two people, both outside the hall, neither looking into the lens. The interaction must read clearly even in a silent thumbnail: a maid leaning in to adjust a seated boy's collar while he looks up at her.

AUTHORITY PRIORITY: (1) corridor architecture / camera axis / light-direction authority = the corridor architecture reference; (2) frozen S01 scene fact table + bright02 style lock = physical fact authority; (3) identity and costume colour = the two-person character card only, never its stiff frontal posing; (4) words = moment and action.

VISIBLE HARD RULES: horizontal 16:9 live-action Tang-era Chinese historical film still; one warm morning sun from upper left with shadows falling to the lower right, clean transparent warm-gray shadows; no mannequin, no colour-coded puppet, no 3D white-model wall; no golden swags, no four-panel floral screen, no striped woven rug, no earth-red dado, no tea table, no celadon teacup, no wax seal, no kraft envelope, no candles or open flames; no text, no calligraphy, no subtitles, no captions, no watermark, no borders.

Moment: the two are freshly named in the matriarch's voice-over — Hongniang whispers a fond instruction while smoothing Huanlang's collar, Huanlang looks up at her with a small shy smile, one hand on the linen bundle.

"""

ROLES = {
    "A": """REFERENCE ROLES (2 images):
Image 1 = corridor architecture, square stone paving, vermilion column depth, deep corridor perspective and the single warm morning light from upper left; reproduce its architecture and light, not its empty state.
Image 2 = identity and costume colour of Hongniang (LEFT half) and Huanlang (RIGHT half) ONLY; never copy its stiff frontal posing or composition.

""",
    "B": """REFERENCE ROLES (3 images):
Image 1 = 3D performance blocking authority: Hongniang's forward lean, exact hand-to-shoulder and hand-to-collar contact, Huanlang's seated posture and upward gaze, the low wooden stool, linen bundle, white pear blossom and real contact shadows. Treat its grey clay surface as neutral blocking only; do not reproduce 3D rendering, plastic skin or clay shading.
Image 2 = corridor architecture, square stone paving, vermilion column depth and morning light authority; reproduce its real photographic materials and light.
Image 3 = identity and costume colour of Hongniang (LEFT half) and Huanlang (RIGHT half) ONLY; never copy its stiff frontal posing or composition.

""",
    "C": """REFERENCE ROLES (4 images):
Image 1 = 3D performance blocking authority: Hongniang's forward lean, exact hand-to-shoulder and hand-to-collar contact, Huanlang's seated posture and upward gaze, the low wooden stool, linen bundle, white pear blossom and real contact shadows. Treat its grey clay surface as neutral blocking only; do not reproduce 3D rendering, plastic skin or clay shading.
Image 2 = corridor architecture, square stone paving, vermilion column depth and morning light authority; reproduce its real photographic materials and light.
Image 3 = identity and costume colour of Hongniang (LEFT half) and Huanlang (RIGHT half) ONLY; never copy its stiff frontal posing or composition.
Image 4 = de-composed costume embroidery, fabric weave, collar piping and sash detail crops ONLY; never copy its crop layout, figure placement or pose.

""",
    "D": """REFERENCE ROLES (2 images):
Image 1 = 2.5D hybrid layout authority: keep its real photographic corridor, square stone paving, vermilion columns and morning light, plus the blocked interaction of Hongniang leaning in to adjust seated Huanlang's collar, the low wooden stool, linen bundle, white pear blossom and contact shadows. Replace the grey clay figures with fully realized live-action Tang-era people.
Image 2 = identity and costume colour of Hongniang (LEFT half) and Huanlang (RIGHT half) ONLY; never copy its stiff frontal posing or composition.

""",
}

REFS = {
    "A": [(CROP_CORRIDOR, "Image 1: corridor architecture and morning light authority"),
          (CARD, "Image 2: Hongniang and Huanlang identity and costume colour only")],
    "B": [(WM2_PURE, "Image 1: 3D performance blocking and contact authority, grey clay ignored"),
          (CROP_CORRIDOR, "Image 2: corridor architecture and morning light authority"),
          (CARD, "Image 3: Hongniang and Huanlang identity and costume colour only")],
    "C": [(WM2_PURE, "Image 1: 3D performance blocking and contact authority, grey clay ignored"),
          (CROP_CORRIDOR, "Image 2: corridor architecture and morning light authority"),
          (CARD, "Image 3: Hongniang and Huanlang identity and costume colour only"),
          (DETAIL, "Image 4: de-composed costume embroidery and fabric detail only")],
    "D": [(WM2_25D, "Image 1: 2.5D hybrid layout, photographic corridor plus blocked interaction"),
          (CARD, "Image 2: Hongniang and Huanlang identity and costume colour only")],
}


def gen_one(group, prompt, refs):
    out = OUT / f"AB_{group}_{ {'A':'prompt_only','B':'wm2_3img','C':'wm2_4img','D':'25d_2img'}[group] }.jpg"
    assert not out.exists(), out
    key = nb3_api_gen.load_api_key()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-nano-banana-3:generateContent?key={key}"
    parts = []
    for p, disp in refs:
        data = Path(p).read_bytes()
        mime = "image/png" if Path(p).suffix.lower() == ".png" else "image/jpeg"
        parts.append({"inlineData": {"mimeType": mime, "displayName": disp,
                                     "data": base64.b64encode(data).decode("ascii")}})
    parts.append({"text": prompt})
    cfg = {"responseModalities": ["IMAGE"],
           "imageConfig": {"aspectRatio": "16:9", "imageSize": "1K"},
           "thinkingConfig": {"thinkingLevel": "HIGH"}}
    body = json.dumps({"contents": [{"role": "user", "parts": parts}], "generationConfig": cfg}).encode("utf-8")
    last_err = None
    used_cfg = "HIGH"
    for attempt in range(1, 4):
        try:
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=180) as resp:
                res = json.loads(resp.read().decode("utf-8"))
            for c in res.get("candidates", []):
                for pt in c.get("content", {}).get("parts", []):
                    if "inlineData" in pt:
                        raw = base64.b64decode(pt["inlineData"]["data"])
                        from io import BytesIO
                        Image.open(BytesIO(raw)).convert("RGB").save(out, quality=94)
                        return {"group": group, "ok": True, "path": str(out),
                                "bytes": out.stat().st_size, "usage": res.get("usageMetadata", {}),
                                "thinking": used_cfg, "ref_count": len(refs),
                                "refs": [str(p) for p, _ in refs], "display_names": [d for _, d in refs],
                                "prompt_chars": len(prompt), "prompt_sha16": hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16]}
            raise RuntimeError("No image in response: " + json.dumps(res)[:400])
        except urllib.error.HTTPError as e:
            err = e.read().decode("utf-8", errors="replace")[:400]
            last_err = f"HTTP {e.code}: {err}"
            if e.code == 400 and "thinkingConfig" in err and used_cfg == "HIGH":
                cfg.pop("thinkingConfig")
                body = json.dumps({"contents": [{"role": "user", "parts": parts}], "generationConfig": cfg}).encode("utf-8")
                used_cfg = "DEFAULT"
                continue
            if e.code in (429, 500, 503) and attempt < 3:
                time.sleep(120)
                continue
            break
        except Exception as e:
            last_err = str(e)
            if attempt < 3:
                time.sleep(30)
                continue
            break
    return {"group": group, "ok": False, "error": last_err, "ref_count": len(refs),
            "prompt_chars": len(prompt), "prompt_sha16": hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16]}


def main():
    build_detail_crop()
    style = LOCK["global_style_head"] + "\n\n" + LOCK["global_style_tail"]
    jobs = {}
    for g in ("A", "B", "C", "D"):
        p = ROLES[g] + BODY + style
        jobs[g] = p
        print("JOB", g, "chars", len(p), "sha16", hashlib.sha256(p.encode("utf-8")).hexdigest()[:16],
              "refs", len(REFS[g]), flush=True)
    t0 = time.time()
    results = []
    for g in ("A", "B", "C", "D"):
        r = gen_one(g, jobs[g], REFS[g])
        results.append(r)
        print("RESULT", g, "OK" if r["ok"] else "FAIL", r.get("error", ""), r.get("usage", {}), flush=True)
    out = {"elapsed_s": round(time.time() - t0, 1), "channel": "api",
           "model": "gemini-nano-banana-3", "generationConfig": "16:9 1K thinkingLevel=HIGH",
           "chained_binding": "inlineData.displayName + 'Image N' interleaved",
           "user_approval": "2026-12-27 整批统一 API 立即跑 A/B/C/D",
           "detail_crop": str(DETAIL), "results": results}
    LOG.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("DONE", LOG, "elapsed", out["elapsed_s"], flush=True)


if __name__ == "__main__":
    main()
