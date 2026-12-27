# -*- coding: utf-8 -*-
"""EP01 D1 柔雾电影感「后期端」强档对照 v2（零生图额度，不改原图）。
在 v1 全局柔雾基础上，加入主体保护蒙版 + 背景选择性虚化，模拟浅景深。
"""
import hashlib
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = "D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01"
SRC = os.path.join(ROOT, "D1_EP01_S04-C18-P2_首帧_01.jpg")
DST = os.path.join(ROOT, "D1_EP01_S04-C18-P2_首帧_柔雾后期端_02.jpg")

LIFT = 0.070
GAIN = 0.87
DESAT = 0.74
DIFFUSE = 0.22
HALATION = 0.36
VEIL = 0.075
GRAIN = 0.011
BG_BLUR = 7.0
SEED = 20261225


def blur_rgb(arr, radius):
    im = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), "RGB")
    return np.asarray(im.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255.0


def subject_mask(w, h):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    # 基于当前首帧莺莺的近似轮廓（发髻＋背部＋披帛），羽化后作保护蒙版
    d.ellipse((420, 15, 620, 310), fill=255)
    d.ellipse((435, 250, 865, 800), fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(38)), dtype=np.float32) / 255.0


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
    hi = np.clip((x - 0.70) / 0.30, 0.0, 1.0) ** 2
    x = x - 0.08 * hi

    luma = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    x = luma[..., None] + (x - luma[..., None]) * DESAT
    sh = (1.0 - np.clip(luma, 0, 1)) ** 1.8
    x[..., 0] -= 0.014 * sh
    x[..., 1] += 0.011 * sh
    x[..., 2] += 0.008 * sh

    x = (1.0 - DIFFUSE) * x + DIFFUSE * blur_rgb(x, 1.4)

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
