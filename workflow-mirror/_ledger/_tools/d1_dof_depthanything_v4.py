# -*- coding: utf-8 -*-
"""Zero-generation-credit depth-of-field bokeh using Depth Anything V2 Small on the generated image itself.
Focus plane = Yingying's face depth; every pixel's blur radius is proportional to |depth - focus|.
Replaces the misaligned white-model depth map. Reversible experiment; no upstream file touched.
"""
from pathlib import Path
import numpy as np, torch, cv2
from PIL import Image, ImageFilter
from transformers import AutoModelForDepthEstimation, AutoImageProcessor

ROOT = Path(r"D:/漫剧/03_西厢记/21集_工作流")
SRC = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_深度硬锁_HIGH_2K_01.jpg"
OUT = ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_景深散景_DA2V2_04.jpg"
DEPTH_OUT = ROOT / "00_全剧/drafts/D1_EP01/DEPTH-DA2V2_S04C12P1_近白远黑.png"

im = Image.open(SRC).convert("RGB")
W, H = im.size
small = im.resize((512, 288), Image.LANCZOS)

model_id = "depth-anything/Depth-Anything-V2-Small-hf"
proc = AutoImageProcessor.from_pretrained(model_id)
net = AutoModelForDepthEstimation.from_pretrained(model_id).eval().cuda()
with torch.no_grad():
    inputs = proc(images=small, return_tensors="pt").to("cuda")
    pred = net(**inputs).predicted_depth
pred = torch.nn.functional.interpolate(pred.unsqueeze(1), size=(288, 512), mode="bicubic", align_corners=False)[0, 0]
d = pred.cpu().numpy().astype(np.float32)
d = (d - d.min()) / (d.max() - d.min() + 1e-6)
# Depth Anything V2 predicts relative inverse depth: larger = closer.
d_full = cv2.resize(d, (W, H), interpolation=cv2.INTER_CUBIC)
Image.fromarray((d_full * 255).clip(0, 255).astype(np.uint8)).save(DEPTH_OUT)

# Diagnostics at 1344x756 coordinates
S = 1344.0 / W
def roi_stat(name, box):
    x1, y1, x2, y2 = [int(v / S) for v in box]
    s = d_full[y1:y2, x1:x2]
    print(name, "mean", round(float(s.mean()), 3), "p50", round(float(np.median(s)), 3))
    return float(np.median(s))

m_yy = roi_stat("莺莺脸", (570, 120, 780, 320))
roi_stat("莺莺胸", (500, 330, 820, 600))
m_hn = roi_stat("红娘脸", (850, 110, 1030, 240))
roi_stat("背景树", (1000, 20, 1200, 120))
roi_stat("左廊柱", (200, 100, 340, 600))
roi_stat("右白墙", (1120, 100, 1320, 500))
assert m_yy > m_hn, "Depth orientation unexpected: Yingying should be closer (larger inverse depth)"

# Focus on Yingying's face/upper body, smooth depth inside regions while preserving silhouette edges
focus = m_yy
d_u8 = (d_full * 255).clip(0, 255).astype(np.uint8)
d_sm = cv2.bilateralFilter(d_u8, 9, 22, 9).astype(np.float32) / 255.0
d_sm = cv2.GaussianBlur(d_sm, (0, 0), 3.0)

# Only defocus pixels farther than focus (nearer foreground column stays sharp); add small near-defocus
focus_range = 0.11
far = np.maximum(0.0, (focus - focus_range) - d_sm)
near = np.maximum(0.0, d_sm - (focus + 0.20))
radius = np.clip(far / max(focus - d_sm.min(), 1e-4) * 24.0 + near / 0.15 * 8.0, 0.0, 24.0)

levels = [0.0, 2.0, 5.0, 9.0, 14.0, 19.0, 26.0]
acc = np.zeros((H, W, 3), dtype=np.float32)
wsum = np.zeros((H, W), dtype=np.float32)
step = 2.0
for s in levels:
    cur = np.asarray(im, dtype=np.float32) if s == 0.0 else np.asarray(im.filter(ImageFilter.GaussianBlur(s)), dtype=np.float32)
    w = np.clip(1.0 - np.abs(radius - s) / step, 0.0, 1.0)
    if s == 0.0:
        w = np.maximum(w, (radius <= 0.8).astype(np.float32))
    acc += cur * w[..., None]
    wsum += w
out = np.clip(acc / np.maximum(wsum[..., None], 1e-5), 0, 255).astype(np.uint8)
Image.fromarray(out).save(OUT, quality=98)
print("focus", round(focus, 3), "radius mean", round(float(radius.mean()), 2), "p10/50/90", np.percentile(radius, [10, 50, 90]).round(1))
print("OUT", OUT.name, Image.open(OUT).size, OUT.stat().st_size, "DEPTH", DEPTH_OUT.name)
