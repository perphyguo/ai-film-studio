# -*- coding: utf-8 -*-
"""v35: positive-statement framing/identity lock + thinkingLevel HIGH + displayName (2K, 4 refs).
Standalone script: does NOT modify the shared nb3_api_gen.py. No upstream files touched.
"""
import re, json, hashlib, sys, time, base64, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(r"D:/漫剧/03_西厢记/21集_工作流")
API_DIR = Path(r"D:/漫剧/03_西厢记/西厢记_红果漫剧/02_制作脚本")
sys.path.insert(0, str(API_DIR))
from nb3_api_gen import load_api_key

v33 = (ROOT / "_ledger/生图会话_开场指令_v33_D1_EP01_S04C12-P1_柔雾修正_红娘锁.md").read_text(encoding="utf-8")
v33_body = re.search(r"~~~~text\n(.*?)\n~~~~", v33, re.S).group(1)
pa, rest = v33_body.split("\n\nIDENTITY & FRAMING LOCK", 1)
atmos = "ATMOSPHERIC VARIANT" + rest.split("\n\nATMOSPHERIC VARIANT", 1)[1]
assert len(pa) == 1741, len(pa)
assert len(atmos) > 700, len(atmos)

POSITIVE_LOCK = """CAMERA & FRAMING LOCK (positive statement; 60mm head-and-shoulders close shot, eye level, static locked-off camera; delete this block to restore the original P-A): Image 1 governs exact framing, scale, standing pose and the single morning light direction from screen left. Frame only the young woman's head, neck and upper chest: crown close to the top edge, her lowered eyes near centre, the spray of white pear blossom at the bottom edge. The maid's head and coral collar appear just behind her right shoulder at screen right, partially overlapped by the young woman and smaller than her head. Visible background is limited to the vermilion column at frame left and the plain shaded whitewashed wall with its earth-red base at frame right; the courtyard beyond is a soft dark celadon-green wash of foliage and shade.

IDENTITY LOCK (positive statement; Image 3 = the young noblewoman, Image 4 = the maid; delete this block to restore the original P-A): The young noblewoman (image 3) has an oval face, long narrow single-lidded eyes with slightly drooping outer corners, a small light-brown mole under her left eye (screen right), a high cloud chignon with a white jade hairpin and pearl-tassel buyao, two fine strands at the temples, and an ivory-white and champagne-gold chest-high ruqun with a sheer silk shawl. The maid (image 4) has a round face with two dimples, bright clear eyes, symmetrical small round double buns on top of her head each tied with a coral-red silk ribbon with short tails, and a coral-orange brocade short jacket with an ivory floral-embroidered V collar trim and a rolled cuff; she stands behind the young woman's right shoulder at screen right with her head lowered. Their faces, hairstyles and costumes are distinct: the high chignon and pearl tassels belong only to the young woman, the double buns and coral ribbons belong only to the maid.

"""

body = pa + "\n\n" + POSITIVE_LOCK + atmos
d = json.loads((ROOT / "_ledger/style_lock_bright02.json").read_text(encoding="utf-8"))
full = body + "\n\n" + d["global_style_head"] + "\n\n" + d["global_style_tail"]
print("P-A", len(pa), "block", len(POSITIVE_LOCK), "atmos", len(atmos))
print("body", len(body), hashlib.sha256(body.encode()).hexdigest()[:16])
print("full", len(full), hashlib.sha256(full.encode()).hexdigest()[:16])

refs = [
    (str(ROOT / "00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/WM-S04-11_莺莺近景.png"),
     "Image 1 T6 white-model blocking: camera framing, scale, pose and morning light"),
    (str(ROOT.parent / "资产/02_场景/普救寺母版_山门至佛殿回廊_EP01_v1_ref1920.jpg"),
     "Image 2 temple gallery master: materials and furnishings only"),
    (str(ROOT / "00_全剧/drafts/C3_场景与道具/face_refs/头像_崔莺莺.jpg"),
     "Image 3 locked portrait of the young noblewoman Yingying"),
    (str(ROOT / "00_全剧/drafts/C3_场景与道具/face_refs/头像_红娘.jpg"),
     "Image 4 locked portrait of the maid Hongniang"),
]

# Write v35 instruction file for traceability
v35_md = f"""# 生图会话 · 开场指令 v35（EP01 D1 · S04-C12-P1 · 肯定句构图锁＋thinkingLevel HIGH＋displayName · 2K 验证 1 张）

用户 2026-12-25 14:11 裁「都做一次看看」＝① 零额度改写 D3 草稿构图锁口径（D3 二批 §10）② 用新口径出 1 张 2K 验证图。承台账 §66 网络调研（Google 官方 Gemini Nano Banana 3 最佳实践）。

- Prompt 正文 {len(body)} 字符（`{hashlib.sha256(body.encode()).hexdigest()[:16]}`）＝D3 二批 P-A 1741 原文＋肯定句 CAMERA & FRAMING LOCK／IDENTITY LOCK＋v33 ATMOSPHERIC VARIANT {len(atmos)} 字符原文；＋head 1392＋tail 243＝**{len(full)} 字符**（`{hashlib.sha256(full.encode()).hexdigest()[:16]}`）。
- 通道：**api** `gemini-nano-banana-3`，`aspectRatio="16:9"`，`imageSize="2K"`（用户 §65 单独批准档位延续），**`thinkingLevel="HIGH"`**，`inlineData.displayName` 逐图绑定；4 图同序，内置 3 图上限不可用。
- 参考图（1-based 标签）：\n""" + "\n".join(f"  - {name}：`{Path(rp).name}`" for rp, name in refs) + f"""
- 落点：`00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_肯定句锁_HIGH_2K_01.jpg`（草稿 `approved_by: null`）。
- 纪律：不改 D3 正文、两锁、approved、资产索引及公共 `nb3_api_gen.py`；不覆盖既有文件；照实回报像素/字节/sha/用量与画面客观情况，并与 v33 1K、v34 2K 对照。

## 正文（逐字，{len(body)} 字符）

~~~~text
{body}
~~~~
"""
(ROOT / "_ledger/生图会话_开场指令_v35_D1_EP01_S04C12-P1_肯定句锁_HIGH.md").write_text(v35_md, encoding="utf-8")

out = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_肯定句锁_displayName_2K_01.jpg"
assert not out.exists()

parts = []
for rp, name in refs:
    data = Path(rp).read_bytes()
    mime = "image/png" if Path(rp).suffix.lower() == ".png" else "image/jpeg"
    parts.append({"inlineData": {"displayName": name, "mimeType": mime, "data": base64.b64encode(data).decode("ascii")}})
parts.append({"text": full})

key = load_api_key()
url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-nano-banana-3:generateContent?key={key}"
payload = {
    "contents": [{"role": "user", "parts": parts}],
    "generationConfig": {
        "responseModalities": ["IMAGE"],
        "thinkingLevel": "HIGH",
        "imageConfig": {"aspectRatio": "16:9", "imageSize": "2K"},
    },
}

def call(pl):
    req = urllib.request.Request(url, data=json.dumps(pl).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))

t0 = time.time()
try:
    res = call(payload)
    high_used = True
except urllib.error.HTTPError as e:
    err = e.read().decode("utf-8", errors="replace")[:600]
    print("HIGH call failed:", e.code, err)
    if "thinkingLevel" in err:
        payload["generationConfig"].pop("thinkingLevel")
        res = call(payload)
        high_used = False
    else:
        raise

img_bytes = None
for c in res.get("candidates", []):
    for p in c.get("content", {}).get("parts", []):
        if "inlineData" in p:
            img_bytes = base64.b64decode(p["inlineData"]["data"])
if img_bytes is None:
    raise RuntimeError("No image: " + json.dumps(res)[:500])

from PIL import Image
import io
im = Image.open(io.BytesIO(img_bytes)).convert("RGB")
im.save(out, quality=94)
b = out.read_bytes()
print("thinkingLevel HIGH used:", high_used, "elapsed", round(time.time() - t0, 2), "s")
print("usage", json.dumps(res.get("usageMetadata", {}), ensure_ascii=False))
print("OUT", im.size, len(b), hashlib.sha256(b).hexdigest())
