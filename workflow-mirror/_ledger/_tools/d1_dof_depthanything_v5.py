# -*- coding: utf-8 -*-
"""Zero-generation-credit depth-of-field bokeh, refined final tier.
Depth Anything V2 Small on the generated image itself (nearer = larger inverse depth).
Focus plane = Yingying's face median depth; crisp inside focus_range, smooth progressive
defocus outside; small-radius bleed suppressed so the in-focus subject keeps full sharpness.
"""
from pathlib import Path
import numpy as np, torch, cv2
from PIL import Image, ImageFilter
from transformers import AutoModelForDepthEstimation, AutoImageProcessor

ROOT = Path(r"D:/漫剧/03_西厢记/21集_工作流")
SRC = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_深度硬锁_HIGH_2K_01.jpg"
OUT = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_景深散景_DA2V2_06.jpg"
DEPTH_OUT = ROOT / "00_全剧/drafts/D1_EP01/DEPTH-DA2V2_S04C12P1_近白远黑.png"

FOCUS_RANGE = 0.11
MAX_RADIUS = 26.0
LEVELS = [0.0, 2.0, 5.0, 9.0, 13.0, 17.0, 21.0, 26.0]
STEP = 3.0

im = Image.open(SRC).convert("RGB")
W, H = im.size
model_id = "depth-anything/Depth-Anything-V2-Small-hf"
proc = AutoImageProcessor.from_pretrained(model_id)
net = AutoModelForDepthEstimation.from_pretrained(model_id).eval().cuda()
with torch.no_grad():
    inputs = proc(images=im.resize((512, 288), Image.LANCZOS), return_tensors="pt").to("cuda")
    pred = net(**inputs).predicted_depth
pred = torch.nn.functional.interpolate(pred.unsqueeze(1), size=(288, 512), mode="bicubic", align_corners=False)[0, 0]
d = pred.cpu().numpy().astype(np.float32)
d_full = cv2.resize((d - d.min()) / (d.max() - d.min() + 1e-6), (W, H), interpolation=cv2.INTER_CUBIC)
Image.fromarray((d_full * 255).clip(0, 255).astype(np.uint8)).save(DEPTH_OUT)

S = 1344.0 / W
def med(box):
    x1, y1, x2, y2 = [int(v / S) for v in box]
    return float(np.median(d_full[y1:y2, x1:x2]))
focus = med((570, 120, 780, 320))
print("focus", round(focus, 3), "Hongniang", round(med((850, 110, 1030, 240)), 3),
      "foliage", round(med((1000, 20, 1200, 120)), 3), "column", round(med((200, 100, 340, 600)), 3))

d_sm = cv2.bilateralFilter((d_full * 255).clip(0, 255).astype(np.uint8), 9, 22, 9).astype(np.float32) / 255.0
d_sm = cv2.GaussianBlur(d_sm, (0, 0), 3.0)

far = np.maximum(0.0, (focus - FOCUS_RANGE) - d_sm)
near = np.maximum(0.0, d_sm - (focus + 0.20))
radius = np.clip(far / max(focus - d_sm.min(), 1e-4) * MAX_RADIUS + near / 0.15 * 8.0, 0.0, MAX_RADIUS)
radius[radius < 1.2] = 0.0

acc = np.zeros((H, W, 3), dtype=np.float32)
wsum = np.zeros((H, W), dtype=np.float32)
for s in LEVELS:
    cur = np.asarray(im, dtype=np.float32) if s == 0.0 else np.asarray(im.filter(ImageFilter.GaussianBlur(s)), dtype=np.float32)
    w = np.clip(1.0 - np.abs(radius - s) / STEP, 0.0, 1.0)
    if s == 0.0:
        w = np.maximum(w, (radius == 0.0).astype(np.float32))
    acc += cur * w[..., None]
    wsum += w
assert float(wsum.min()) > 0.2, "weight gap"
out = np.clip(acc / wsum[..., None], 0, 255).astype(np.uint8)
out[radius == 0.0] = np.asarray(im)[radius == 0.0]
Image.fromarray(out).save(OUT, quality=98)
print("radius mean", round(float(radius.mean()), 2), "p10/50/90", np.percentile(radius, [10, 50, 90]).round(1))
print("OUT", OUT.name, Image.open(OUT).size, OUT.stat().st_size)
