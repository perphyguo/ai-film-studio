# -*- coding: utf-8 -*-
"""v37: single-variable DOF/shallow-focus variant of v36.
Only the ATMOSPHERIC VARIANT block is replaced by an optical DEPTH OF FIELD LOCK;
P-A, positive framing/identity lock, Image 1-5 order, 2K and thinkingConfig HIGH are byte-identical to v36.
Does NOT modify shared nb3_api_gen.py or any upstream file.
"""
import re, json, hashlib, sys, time, base64, urllib.request, urllib.error, io
from pathlib import Path

ROOT = Path(r"D:/漫剧/03_西厢记/21集_工作流")
API_DIR = Path(r"D:/漫剧/03_西厢记/西厢记_红果漫剧/02_制作脚本")
sys.path.insert(0, str(API_DIR))
from nb3_api_gen import load_api_key

v36 = (ROOT / "_ledger/生图会话_开场指令_v36_D1_EP01_S04C12-P1_深度硬锁_HIGH.md").read_text(encoding="utf-8")
v36_body = re.search(r"~~~~text\n(.*?)\n~~~~", v36, re.S).group(1)
prefix = v36_body.split("\n\nATMOSPHERIC VARIANT", 1)[0]
assert prefix.endswith("belong only to the maid."), len(prefix)

DOF_LOCK = """DEPTH OF FIELD LOCK — SHALLOW FOCUS (optical lens setting; delete this block to restore the original P-A): 60mm f/1.4 prime lens, focus plane locked at the young woman's lowered eyes, approximately 1.6 m from the camera, with a razor-thin plane of critical focus covering only her eyes, eyelashes, the white jade hairpin and the front petals of the white pear blossom she holds. The maid standing one step behind her right shoulder sits about two stops behind the focus plane: render her double buns, coral ribbons, dimples and floral collar as a smooth, even, creamy defocus with soft circular bokeh, her features dissolved into soft tonal patches while her identity and coral-orange silhouette remain clearly readable. The vermilion column at frame left, the shaded whitewashed wall at frame right and the courtyard foliage beyond fall progressively further out of focus into a deep celadon-green wash of large soft bokeh, leaves and tiles dissolved into colour and tone. Use Image 5's near-white depth values as the sharp focus plane and its darker depth values as progressively stronger defocus. Add a delicate veil of atmospheric mist between the young woman and the courtyard, gentle Black Pro-Mist quarter-stop halation blooming around the sunlit edges of her hair and shawl, lifted warm-grey shadows, low micro-contrast, desaturated celadon-green shadows with warm-neutral luminous skin, and fine organic 35mm film grain."""

body = prefix + "\n\n" + DOF_LOCK
d = json.loads((ROOT / "_ledger/style_lock_bright02.json").read_text(encoding="utf-8"))
full = body + "\n\n" + d["global_style_head"] + "\n\n" + d["global_style_tail"]
print("prefix", len(prefix), "dof", len(DOF_LOCK), "body", len(body), hashlib.sha256(body.encode()).hexdigest()[:16])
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

v37_md = f"""# 生图会话 · 开场指令 v37（EP01 D1 · S04-C12-P1 · 景深虚化单变量验证 · 2K 1 张）

用户 14:24 回复「2 然后我想看看 生成图深度变焦的效果 你能把后面的红娘和背景都深度模糊吗」。
- ① 零额度：D3 二批 §10.3 已写入「深度图 Image 5＋HIGH」标准口径。
- ② 新额度：v36 单变量变体，仅替换柔雾段（773 字符）为光学景深锁（{len(DOF_LOCK)} 字符）；P-A 1741、肯定句 CAMERA/IDENTITY＋Image 5 深度绑定 2153、5 图同序＋displayName、2K、`thinkingConfig.thinkingLevel="HIGH"` 全部逐字沿用。
- Prompt 正文 {len(body)} 字符（`{hashlib.sha256(body.encode()).hexdigest()[:16]}`）；全文 **{len(full)} 字符**（`{hashlib.sha256(full.encode()).hexdigest()[:16]}`）。
- 落点：`00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_景深虚化_HIGH_2K_01.jpg`（草稿 `approved_by: null`）。
- 纪律：不改 D3 正文、两锁、approved、资产索引及公共 `nb3_api_gen.py`；不覆盖既有文件。

## 正文（逐字，{len(body)} 字符）

~~~~text
{body}
~~~~
"""
(ROOT / "_ledger/生图会话_开场指令_v37_D1_EP01_S04C12-P1_景深虚化_HIGH.md").write_text(v37_md, encoding="utf-8")

out = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_景深虚化_HIGH_2K_01.jpg"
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
im = Image.open(io.BytesIO(img_bytes)).convert("RGB")
im.save(out, quality=94)
b = out.read_bytes()
print("thinkingConfig HIGH used:", high_used, "elapsed", round(time.time() - t0, 2), "s")
print("usage", json.dumps(res.get("usageMetadata", {}), ensure_ascii=False))
print("OUT", im.size, len(b), hashlib.sha256(b).hexdigest())
