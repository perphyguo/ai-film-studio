# -*- coding: utf-8 -*-
"""S04-C12-P1 60mm 特写级柔雾「后期端」强档（零额度，基于 A 基线）。
主体保护蒙版覆盖莺莺头肩与双手，背景（廊柱/庭院/红娘）选择性虚化模拟长焦浅景深。
"""
import hashlib
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = "D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01"
SRC = os.path.join(ROOT, "D1_EP01_S04-C12-P1_首帧_柔雾试验_基线_01.jpg")
DST = os.path.join(ROOT, "D1_EP01_S04-C12-P1_首帧_柔雾试验_后期端_01.jpg")

LIFT, GAIN, DESAT, DIFFUSE, HALATION, VEIL, GRAIN, BG_BLUR, SEED = \
    0.070, 0.87, 0.72, 0.18, 0.36, 0.070, 0.011, 9.0, 20261225


def blur_rgb(arr, radius):
    im = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), "RGB")
    return np.asarray(im.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255.0


def subject_mask(w, h):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.ellipse((610, 25, 865, 330), fill=255)
    d.ellipse((455, 250, 1025, 810), fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(36)), dtype=np.float32) / 255.0


def stats(x, tag):
    luma = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    sat = np.mean(np.max(x, axis=-1) - np.min(x, axis=-1))
    print(f"{tag}: mean={luma.mean():.4f} p01={np.percentile(luma,1):.4f} "
          f"p99={np.percentile(luma,99):.4f} std={luma.std():.4f} sat={sat:.4f}")


def main():
    im = Image.open(SRC).convert("RGB")
    w, h = im.size
    x0 = np.asarray(im, dtype=np.float32) / 255.0
    stats(x0, "before")

    mask = subject_mask(w, h)[..., None]
    x = mask * x0 + (1.0 - mask) * blur_rgb(x0, BG_BLUR)
    x = LIFT + GAIN * x
    x = x - 0.08 * (np.clip((x - 0.70) / 0.30, 0.0, 1.0) ** 2)

    luma = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    x = luma[..., None] + (x - luma[..., None]) * DESAT
    sh = (1.0 - np.clip(luma, 0, 1)) ** 1.8
    x[..., 0] -= 0.018 * sh
    x[..., 1] += 0.012 * sh
    x[..., 2] += 0.008 * sh

    x = (1.0 - DIFFUSE) * x + DIFFUSE * blur_rgb(x, 1.3)
    luma = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    bp = np.clip((luma - 0.56) / 0.44, 0.0, 1.0) ** 1.4
    bp3 = np.repeat(bp[..., None], 3, axis=-1)
    glow = 0.60 * blur_rgb(bp3, 18.0) + 0.40 * blur_rgb(bp3, 46.0)
    x = x + HALATION * glow * np.array([1.0, 0.96, 0.88], dtype=np.float32)

    x = (1.0 - VEIL) * x + VEIL * np.array([0.70, 0.76, 0.73], dtype=np.float32)
    rng = np.random.default_rng(SEED)
    x = np.clip(x + rng.normal(0.0, GRAIN, (h, w, 1)).astype(np.float32), 0.0, 1.0)

    stats(x, "after ")
    Image.fromarray((x * 255.0 + 0.5).astype(np.uint8), "RGB").save(DST, "JPEG", quality=95, subsampling=0)
    print("rmse", float(np.sqrt(np.mean((x - x0) ** 2))))
    print("dst", DST, os.path.getsize(DST), hashlib.sha256(open(DST, "rb").read()).hexdigest()[:16])


if __name__ == "__main__":
    main()
