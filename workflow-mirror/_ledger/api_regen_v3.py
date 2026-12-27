#!/usr/bin/env python3
# B-20261221-03：用户 18:16 一次性授权后的 API 重出执行器（总控执行层专用）
# 凭据由 nb3_api_gen.py 自行从环境变量 / .env.gemini 读取；本文件不含也不打印任何密钥值。
# 用法：python api_regen_v3.py  （须用带 Pillow 的 Python 3.12）
import importlib.util
import json
from pathlib import Path

SCRIPT = Path(r"D:\漫剧\03_西厢记\西厢记_红果漫剧\02_制作脚本\nb3_api_gen.py")
ROOT = Path(r"D:\漫剧\03_西厢记\21集_工作流")
DRAFTS = ROOT / "00_全剧" / "drafts"
OLD = Path(r"D:\漫剧\03_西厢记\西厢记_10集重编\角色设定图")

spec = importlib.util.spec_from_file_location("nb3", SCRIPT)
nb3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nb3)

JOBS = [
    {"name": "杜将军", "ref": OLD / "杜确_定妆_v01.jpg"},
    {"name": "郑恒",   "ref": OLD / "郑恒_定妆_v01.jpg"},
]

for j in JOBS:
    n = j["name"]
    prompt = (DRAFTS / f"上二下三图生图-{n}.md").read_text(encoding="utf-8")
    out = DRAFTS / f"上二下三图生图-{n}.jpg"
    r = nb3.generate_nb3_image(
        prompt, str(out),
        aspect_ratio="2:3",
        image_size="2K",
        model="gemini-nano-banana-3",
        ref_images=[str(j["ref"])],
    )
    # 只打印状态/尺寸用量，不打印任何凭据或报错里可能带的 key 串
    print(json.dumps({
        "role": n,
        "ok": r.get("ok"),
        "path": r.get("path"),
        "bytes": r.get("size"),
        "usage": r.get("usage"),
        "error": (r.get("error") or "")[:200],
    }, ensure_ascii=False), flush=True)
