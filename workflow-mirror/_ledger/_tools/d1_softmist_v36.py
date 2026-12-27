# -*- coding: utf-8 -*-
"""v36: local Blender depth map as Image 5 (hard framing/distance lock) + thinkingConfig.thinkingLevel HIGH.
2K, 5 refs, standalone script. Does NOT modify shared nb3_api_gen.py or any upstream file.
"""
import re, json, hashlib, sys, time, base64, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(r"D:/漫剧/03_西厢记/21集_工作流")
API_DIR = Path(r"D:/漫剧/03_西厢记/西厢记_红果漫剧/02_制作脚本")
sys.path.insert(0, str(API_DIR))
from nb3_api_gen import load_api_key

v35 = (ROOT / "_ledger/生图会话_开场指令_v35_D1_EP01_S04C12-P1_肯定句锁_HIGH.md").read_text(encoding="utf-8")
v35_body = re.search(r"~~~~text\n(.*?)\n~~~~", v35, re.S).group(1)
pa = v35_body.split("\n\nCAMERA & FRAMING LOCK", 1)[0]
atmos = "ATMOSPHERIC VARIANT" + v35_body.split("\n\nATMOSPHERIC VARIANT", 1)[1]
assert len(pa) == 1741, len(pa)
assert len(atmos) == 773, len(atmos)

DEPTH_BIND = "Image 5 is the exact camera-space depth and spatial composition map of this shot, near surfaces in white and far surfaces in black; match its near-far layering, the left vermilion column and right wall positions, and the two figures' exact scale, screen positions and overlap. "

POSITIVE_LOCK = """CAMERA & FRAMING LOCK (positive statement; 60mm head-and-shoulders close shot, eye level, static locked-off camera; delete this block to restore the original P-A): Image 1 governs exact framing, scale, standing pose and the single morning light direction from screen left. """ + DEPTH_BIND + """Frame only the young woman's head, neck and upper chest: crown close to the top edge, her lowered eyes near centre, the spray of white pear blossom at the bottom edge. The maid's head and coral collar appear just behind her right shoulder at screen right, partially overlapped by the young woman and smaller than her head. Visible background is limited to the vermilion column at frame left and the plain shaded whitewashed wall with its earth-red base at frame right; the courtyard beyond is a soft dark celadon-green wash of foliage and shade.

IDENTITY LOCK (positive statement; Image 3 = the young noblewoman, Image 4 = the maid; delete this block to restore the original P-A): The young noblewoman (image 3) has an oval face, long narrow single-lidded eyes with slightly drooping outer corners, a small light-brown mole under her left eye (screen right), a high cloud chignon with a white jade hairpin and pearl-tassel buyao, two fine strands at the temples, and an ivory-white and champagne-gold chest-high ruqun with a sheer silk shawl. The maid (image 4) has a round face with two dimples, bright clear eyes, symmetrical small round double buns on top of her head each tied with a coral-red silk ribbon with short tails, and a coral-orange brocade short jacket with an ivory floral-embroidered V collar trim and a rolled cuff; she stands behind the young woman's right shoulder at screen right with her head lowered. Their faces, hairstyles and costumes are distinct: the high chignon and pearl tassels belong only to the young woman, the double buns and coral ribbons belong only to the maid.

"""

body = pa + "\n\n" + POSITIVE_LOCK + atmos
d = json.loads((ROOT / "_ledger/style_lock_bright02.json").read_text(encoding="utf-8"))
full = body + "\n\n" + d["global_style_head"] + "\n\n" + d["global_style_tail"]
print("block", len(POSITIVE_LOCK), "body", len(body), hashlib.sha256(body.encode()).hexdigest()[:16])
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
    (str(ROOT / "00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/DEPTH-S04-11_莺莺近景_近白远黑.png"),
     "Image 5 exact camera-space depth and composition map, near white far black"),
]

v36_md = f"""# 生图会话 · 开场指令 v36（EP01 D1 · S04-C12-P1 · 白模深度图硬锁＋thinkingConfig HIGH · 2K 验证 1 张）

用户 14:16 回复「2」＝再测 `thinkingConfig`＋白模深度图硬锁（新额度）。承台账 §67、§66。

- 深度图：`DEPTH-S04-11_莺莺近景_近白远黑.png`（本地 Blender 5.2.2 由 T6 v2 同机位渲染，0 额度，近白远黑 0.5–25 m，脚本 `_tools/c3_wm/C3_T6_depth_S04-11.py`）。
- Prompt 正文 {len(body)} 字符（`{hashlib.sha256(body.encode()).hexdigest()[:16]}`）＝P-A 1741＋肯定句 CAMERA/IDENTITY LOCK（含 Image 5 深度绑定句）{len(POSITIVE_LOCK)}＋v33 柔雾段 773；全文 **{len(full)} 字符**（`{hashlib.sha256(full.encode()).hexdigest()[:16]}`）。
- 通道：api `gemini-nano-banana-3`，`aspectRatio="16:9"`，`imageSize="2K"`，`generationConfig.thinkingConfig.thinkingLevel="HIGH"`，5 图同序＋`inlineData.displayName`。
- 落点：`00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_深度硬锁_HIGH_2K_01.jpg`（草稿 `approved_by: null`；若 HIGH 未生效则更名）。
- 纪律：不改 D3 正文、两锁、approved、资产索引及公共 `nb3_api_gen.py`；不覆盖既有文件。

## 正文（逐字，{len(body)} 字符）

~~~~text
{body}
~~~~
"""
(ROOT / "_ledger/生图会话_开场指令_v36_D1_EP01_S04C12-P1_深度硬锁_HIGH.md").write_text(v36_md, encoding="utf-8")

out = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_深度硬锁_HIGH_2K_01.jpg"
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
        "thinkingConfig": {"thinkingLevel": "HIGH"},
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
    print("thinkingConfig HIGH failed:", e.code, err)
    if "thinking" in err.lower():
        payload["generationConfig"].pop("thinkingConfig")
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
print("thinkingConfig HIGH used:", high_used, "elapsed", round(time.time() - t0, 2), "s")
print("usage", json.dumps(res.get("usageMetadata", {}), ensure_ascii=False))
print("OUT", im.size, len(b), hashlib.sha256(b).hexdigest())
