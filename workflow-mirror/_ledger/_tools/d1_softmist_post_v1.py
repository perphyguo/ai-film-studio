# -*- coding: utf-8 -*-
"""EP01 D1 柔雾电影感「后期端」对照处理 v1（零生图额度，不改原图）。
仅用于与生成端 v31 对照；不回写 D3、不晋升 approved。
"""
import hashlib
import os
import numpy as np
from PIL import Image, ImageFilter

ROOT = "D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01"
SRC = os.path.join(ROOT, "D1_EP01_S04-C18-P2_首帧_01.jpg")
DST = os.path.join(ROOT, "D1_EP01_S04-C18-P2_首帧_柔雾后期端_01.jpg")

LIFT = 0.045
GAIN = 0.91
DESAT = 0.84
DIFFUSE = 0.14
HALATION = 0.22
VEIL = 0.045
GRAIN = 0.010
SEED = 20261225


def blur(arr, radius):
    im = Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), "RGB")
    return np.asarray(im.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255.0


def stats(x, tag):
    luma = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    sat = np.mean(np.max(x, axis=-1) - np.min(x, axis=-1))
    print(f"{tag}: mean={luma.mean():.4f} p01={np.percentile(luma,1):.4f} "
          f"p99={np.percentile(luma,99):.4f} std={luma.std():.4f} sat={sat:.4f}")
    return luma


def main():
    im = Image.open(SRC).convert("RGB")
    x = np.asarray(im, dtype=np.float32) / 255.0
    luma0 = stats(x, "before")

    # 1) 抬黑 + 高光软滚降（低反差、无纯黑）
    x = LIFT + GAIN * x
    hi = np.clip((x - 0.72) / 0.28, 0.0, 1.0) ** 2
    x = x - 0.06 * hi

    # 2) 轻度去饱和 + 青绿阴影分离
    luma = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    x = luma[..., None] + (x - luma[..., None]) * DESAT
    sh = (1.0 - np.clip(luma, 0, 1)) ** 1.8
    x[..., 0] -= 0.010 * sh
    x[..., 1] += 0.008 * sh
    x[..., 2] += 0.006 * sh

    # 3) 微反差柔化（整体轻扩散，不做主体/背景分离）
    x = (1.0 - DIFFUSE) * x + DIFFUSE * blur(x, 1.1)

    # 4) Black Pro-Mist 式高光晕开（双半径）
    luma = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    bp = np.clip((luma - 0.60) / 0.40, 0.0, 1.0) ** 1.5
    glow = 0.65 * blur(np.repeat(bp[..., None], 3, axis=-1), 16.0) + \
           0.35 * blur(np.repeat(bp[..., None], 3, axis=-1), 40.0)
    x = x + HALATION * glow * np.array([1.0, 0.96, 0.88], dtype=np.float32)

    # 5) 薄雾面纱 + 细颗粒
    x = (1.0 - VEIL) * x + VEIL * np.array([0.72, 0.77, 0.74], dtype=np.float32)
    rng = np.random.default_rng(SEED)
    x = x + rng.normal(0.0, GRAIN, (x.shape[0], x.shape[1], 1)).astype(np.float32)
    x = np.clip(x, 0.0, 1.0)

    luma1 = stats(x, "after ")
    Image.fromarray((x * 255.0 + 0.5).astype(np.uint8), "RGB").save(DST, "JPEG", quality=95, subsampling=0)
    print("rmse", float(np.sqrt(np.mean((x - np.asarray(im, dtype=np.float32) / 255.0) ** 2))))
    print("src", SRC, os.path.getsize(SRC), hashlib.sha256(open(SRC, "rb").read()).hexdigest()[:16])
    print("dst", DST, os.path.getsize(DST), hashlib.sha256(open(DST, "rb").read()).hexdigest()[:16])


if __name__ == "__main__":
    main()
