# -*- coding: utf-8 -*-
"""E1 + E2 minimal detail-prompt pilot (user approved 2026-12-28 07:10).

E1: single-variable vs D (same 2 refs, same API config) -> only detail prompt upgraded.
E2: WM1.5 minimal white-model background + corridor anchor + card (3 refs) with same detail prompt.
Unified API channel gemini-nano-banana-3, 16:9, 1K, thinkingLevel=HIGH,
inlineData.displayName + 'Image N' interleaved. 0 builtin/API mixing.
"""
import base64, hashlib, json, sys, time, urllib.error, urllib.request
from io import BytesIO
from pathlib import Path
from PIL import Image

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
sys.path.insert(0, r"D:\漫剧\03_西厢记\西厢记_红果漫剧\02_制作脚本")
import nb3_api_gen

D1 = W / "00_全剧" / "drafts" / "D1_EP01"
RENDER = W / "00_全剧" / "drafts" / "C3_场景与道具" / "renders_WM2_S01-C03b-P1"
OUT = D1 / "E1E2_SimpleWM_Detail"
OUT.mkdir(parents=True, exist_ok=True)
LOG = W / "_ledger" / "reviews" / "raw_gemini_s01" / "E1E2_detail_API.json"
LOCK = json.load(open(W / "_ledger" / "style_lock_bright02.json", encoding="utf-8"))

CARD = D1 / "联卡_红娘_欢郎_v1.jpg"
CROP_CORRIDOR = D1 / "CROP-S01-Corridor_clean_v2.jpg"
WM2_25D = RENDER / "WM2_C03b_P1_25D_hybrid_matchanchor.png"
WM15 = RENDER / "WM1_5_C03b_P1_simple_bg_matchanchor.png"

ROLES_25D = """REFERENCE ROLES (2 images):
Image 1 = 2.5D spatial authority: keep its photographic corridor, doorway, pale flagstones, intact vermilion columns, upper-left morning light and the blocked interaction (Hongniang leaning to adjust seated Huanlang's collar, low stool, linen bundle, pear blossom, contact shadows). Translate every matte-grey blocking volume into live-action materials: figures → sunlit skin, hair and woven silk/linen; stool → aged cedar; bundle → coarse ramie; twig → living pear blossom. Never retain clay surfaces.
Image 2 = identity, age proportion, hairstyle and costume colour of Hongniang (LEFT) and Huanlang (RIGHT) ONLY; never copy its stiff frontal stance.

"""

ROLES_SIMPLE_WM = """REFERENCE ROLES (3 images):
Image 1 = minimal 3D spatial and performance blocking ONLY: preserve camera framing, column-to-figure relation, Hongniang's forward lean, exact hand-to-shoulder and hand-to-collar contact, Huanlang's seated posture and upward gaze, stool, bundle, blossom placement and shadow direction. Translate every matte-grey volume into live-action materials: figures → sunlit skin, hair and woven silk/linen; stool → aged cedar; bundle → coarse ramie; twig → living pear blossom. Never retain clay surfaces or box walls.
Image 2 = corridor architecture, doorway/wall layout, pale flagstones, intact vermilion lacquer and upper-left morning sunlight authority; reproduce its real architecture and materials, not its empty state.
Image 3 = identity, age proportion, hairstyle and costume colour of Hongniang (LEFT) and Huanlang (RIGHT) ONLY; never copy its stiff frontal stance.

"""

BODY_DETAIL = """MOMENT & ACTION: In the covered morning veranda outside the matriarch's hall, freshly named in voice-over, Hongniang (coral-orange woven jacket, ivory pleated ramie skirt, twin buns with crimson ribbons) leans forward about twenty degrees beside a low cedar stool, both hands steadying the shoulder and smoothing the crossed collar of thirteen-year-old Huanlang (deep bamboo-green cotton-linen short robe, dark teal piping, one small tight topknot) while whispering a fond reminder. He sits comfortably, chin lifted to meet her gaze with a shy pleased smile, one hand resting on a linen bundle. Exactly two people, outside the hall, never looking into the lens; the interaction must read clearly even in a small silent thumbnail.

SURFACE-BOUND DETAILS (enrich only existing objects and surfaces; never change their inventory, positions or silhouettes):
- Craft & textiles: fine ivory vine embroidery follows Hongniang's crossed collar; Huanlang's teal piping is softly worn at the shoulder with a hairline of ivory inner under-collar showing.
- Physical response: her fingertips draw subtle radial creases at his collar; his palm presses a slight dent into the coarse unbleached ramie bundle knotted with visible cross-weave; a freshly snapped white pear blossom sprig rests beside it with dark twigs and half-open petals.
- Wood & existing architecture: the low stool shows mortised apron rails, grain along each member's long axis and a softly burnished edge. The existing columns keep intact matte vermilion lacquer over faint wood grain, aged gently without peeling; the existing flagstones show subtle tone variation and clean hairline joints.
- Optics & depth: one warm morning sun from upper left casts crisp warm-gray contact shadows under stool, shoes, hem and fingers; 28mm optics softly ease the foreground column edge while hands and faces stay sharp and the empty hall doorway recedes softly.
- Bounded autonomy: freely enrich micro-scale organic textures—fabric weave, collar creases, loose hair wisps, blossom density, stone grain—while strictly preserving the locked architecture, column position, empty doorway and light direction.

FRAMING & AUTHORITY LOCK: single warm morning sun from upper left, shadows to lower right; doorway behind stays empty. Priority: (1) corridor architecture and light; (2) S01 fact table and bright02 style lock; (3) character card for identity and colour only; (4) words for performance and craft.

GUARDRAILS: No clay or 3D white-model surfaces, no mannequin, no added windows or architectural fixtures; no golden swags, no four-panel floral screen, no striped woven rug, no earth-red dado, no tea table, no celadon teacup, no candles. Keep the corridor columns, doorway, flagstones, camera axis, two-figure interaction and upper-left morning light identical to the corridor architecture reference.

"""

REFS = {
    "E1": [(WM2_25D, "Image 1: 2.5D hybrid spatial and blocking authority, grey clay ignored"),
           (CARD, "Image 2: Hongniang and Huanlang identity and costume colour only")],
    "E2": [(WM15, "Image 1: minimal 3D spatial and performance blocking only, grey clay ignored"),
           (CROP_CORRIDOR, "Image 2: corridor architecture and morning light authority"),
           (CARD, "Image 3: Hongniang and Huanlang identity and costume colour only")],
}
ROLES = {"E1": ROLES_25D, "E2": ROLES_SIMPLE_WM}
NAMES = {"E1": "E1_Dbase_detail.jpg", "E2": "E2_WM15_detail.jpg"}


def gen_one(group, prompt, refs):
    out = OUT / NAMES[group]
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
    style = LOCK["global_style_head"] + "\n\n" + LOCK["global_style_tail"]
    jobs = {}
    for g in ("E1", "E2"):
        body_only = ROLES[g] + BODY_DETAIL
        low = body_only.lower()
        for w in LOCK["banned_ai_gloss_words"]:
            assert w not in low, (g, "banned gloss", w)
        assert "dusty" not in low, (g, "banned dusty")
        for t in LOCK["banned_body_tokens_L1"]:
            assert t not in body_only, (g, "banned L1", t)
        p = body_only + style
        assert all(Path(r).is_file() for r, _ in REFS[g])
        jobs[g] = p
        print("JOB", g, "chars", len(p), "sha16", hashlib.sha256(p.encode("utf-8")).hexdigest()[:16],
              "refs", len(REFS[g]), flush=True)
    assert jobs["E1"].split(BODY_DETAIL)[0] != jobs["E2"].split(BODY_DETAIL)[0]
    t0 = time.time()
    results = []
    for g in ("E1", "E2"):
        r = gen_one(g, jobs[g], REFS[g])
        results.append(r)
        print("RESULT", g, "OK" if r["ok"] else "FAIL", r.get("error", ""), r.get("usage", {}), flush=True)
    out = {"elapsed_s": round(time.time() - t0, 1), "channel": "api",
           "model": "gemini-nano-banana-3", "generationConfig": "16:9 1K thinkingLevel=HIGH",
           "chained_binding": "inlineData.displayName + 'Image N' interleaved",
           "user_approval": "2026-12-28 07:10 E1 E2都做",
           "results": results}
    LOG.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("DONE", LOG, "elapsed", out["elapsed_s"], flush=True)


if __name__ == "__main__":
    main()
