# -*- coding: utf-8 -*-
"""v34: user-approved 2K API re-render of S04-C12-P1 with 4 ref images (same prompt as v33).
Zero changes to D3, style locks, approved/, or existing drafts.
"""
import re, json, hashlib, sys, time
from pathlib import Path

ROOT = Path(r"D:/漫剧/03_西厢记/21集_工作流")
API_SCRIPT_DIR = Path(r"D:/漫剧/03_西厢记/西厢记_红果漫剧/02_制作脚本")
sys.path.insert(0, str(API_SCRIPT_DIR))
from nb3_api_gen import generate_nb3_image

v33 = (ROOT / "_ledger/生图会话_开场指令_v33_D1_EP01_S04C12-P1_柔雾修正_红娘锁.md").read_text(encoding="utf-8")
body = re.search(r"~~~~text\n(.*?)\n~~~~", v33, re.S).group(1)
d = json.loads((ROOT / "_ledger/style_lock_bright02.json").read_text(encoding="utf-8"))
full = body + "\n\n" + d["global_style_head"] + "\n\n" + d["global_style_tail"]
print("body", len(body), hashlib.sha256(body.encode()).hexdigest()[:16])
print("full", len(full), hashlib.sha256(full.encode()).hexdigest()[:16])
assert len(full) == 5355, f"unexpected prompt length {len(full)}"
assert hashlib.sha256(full.encode()).hexdigest()[:16] == "eff32c05c92e4541"

refs = [
    str(ROOT / "00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/WM-S04-11_莺莺近景.png"),
    str(ROOT.parent / "资产/02_场景/普救寺母版_山门至佛殿回廊_EP01_v1_ref1920.jpg"),
    str(ROOT / "00_全剧/drafts/C3_场景与道具/face_refs/头像_崔莺莺.jpg"),
    str(ROOT / "00_全剧/drafts/C3_场景与道具/face_refs/头像_红娘.jpg"),
]
for r in refs:
    assert Path(r).exists(), r
    print("ref", hashlib.sha256(Path(r).read_bytes()).hexdigest()[:12], Path(r).name)

v34_md = """# 生图会话 · 开场指令 v34（EP01 D1 · S04-C12-P1 60mm 近景 · 红娘形象锁 · 用户单独批准 2K 档重出 1 张）

用户 2026-12-25 14:01 回复「1」＝单独批准 API `image_size="2K"` 升档重出 1 张（承 v33 修正图红娘脸在 1K 档缩略观感偏软的分辨率诊断，台账 §64 后记）。**不升档即违 `API_回退包_v1.md` §34，本批系用户单独裁定的 2K 例外。**

## 输入（只读，与 v33 完全相同）

1. Prompt 正文：下面 ~~~~text 块逐字＝D3 第二批 S04-C12-P1 P-A 原文（1741）＋IDENTITY & FRAMING LOCK（1200）＋ATMOSPHERIC VARIANT（775）＝3716 字符；＋`global_style_head`（1392）＋`global_style_tail`（243）＋两处空行＝**5355 字符**（sha256 前 16 `eff32c05c92e4541`），与 v33 `B-20261225-08-API` 逐字一致。
2. 参考图 4 图按序（4 图≥内置 `ImagePaths` 上限 3 张，v33 已实测 `maxItems: got 4, want 3`，按可用性规则直接走 API）：
   - Image 1：`WM-S04-11_莺莺近景.png`（`7ad3b27ca788`，机位/取景/光第一权威）
   - Image 2：`资产/02_场景/普救寺母版_山门至佛殿回廊_EP01_v1_ref1920.jpg`（`b9c57391…`，材质陈设）
   - Image 3：`face_refs/头像_崔莺莺.jpg`（`7674e8dd…`，莺莺形象锁）
   - Image 4：`face_refs/头像_红娘.jpg`（`4dc919b4…`，红娘形象锁）
3. 通道与档位：**api**，`gemini-nano-banana-3`，`aspect_ratio="16:9"`，`image_size="2K"`（用户单独批准），`responseModalities=["IMAGE"]`。
4. 落点：`00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_柔雾修正_红娘锁_2K_01.jpg`（草稿，`approved_by: null`，不进 `approved/`；v33 1K 图及所有既有文件原样留存）。
5. 纪律：不改 D3、两锁、approved、资产索引；不覆盖任何已有文件；产出方不自判合格，照实回报像素、字节、sha256、用量与画面客观情况，并与 v33 1K 图逐项比较红娘脸清晰度/形象锁/景别/柔雾。

## 正文（逐字，3716 字符，同 v33）

~~~~text
""" + body + """
~~~~
"""
(ROOT / "_ledger/生图会话_开场指令_v34_D1_EP01_S04C12-P1_2K重出.md").write_text(v34_md, encoding="utf-8")

out = str(ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_柔雾修正_红娘锁_2K_01.jpg")
assert not Path(out).exists(), "output already exists"

t0 = time.time()
res = generate_nb3_image(
    prompt=full, out_path=out,
    aspect_ratio="16:9", image_size="2K",
    model="gemini-nano-banana-3", ref_images=refs, max_retries=3,
)
print("elapsed", round(time.time() - t0, 2), "s")
print(json.dumps(res, ensure_ascii=False, indent=2))
if res.get("ok"):
    b = Path(out).read_bytes()
    print("OUT sha256", hashlib.sha256(b).hexdigest(), "bytes", len(b))
    from PIL import Image
    im = Image.open(out)
    print("OUT size", im.size, im.mode)
