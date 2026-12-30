# -*- coding: utf-8 -*-
"""白模静帧「像素指纹」工具 · 零渲染零额度

为什么：Blender 存 PNG 会把 Date／Time／RenderTime 写进文件头；同机位重渲像素逐字节相同、
文件 sha 仍会变（见判档 §13）。本工具只按画面像素算指纹（宽度×高度＋RGB 原始字节的 sha256），
画面不变则指纹永不变，文档引用一律用像素指纹（前 12 位）。

用法：
  python pixel_fp.py            # 计算 T6／T4 全部静帧，写 _ledger/白模静帧像素指纹_v1.md 与 json
  python pixel_fp.py --check    # 只校验：当前静帧像素指纹与已登记 json 是否一致；不一致退出 3
"""
import argparse
import hashlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
R = os.path.join(ROOT, "00_全剧", "drafts", "C3_场景与道具")
SETS = [
    ("T6", os.path.join(R, "renders_T6_EP01_山门至廊下"), "renders_T6_EP01_山门至廊下"),
    ("T4", os.path.join(R, "renders_T4_EP01_S01逐镜白模"), "renders_T4_EP01_S01逐镜白模"),
]
MD = os.path.join(ROOT, "_ledger", "白模静帧像素指纹_v1.md")
JS = os.path.join(ROOT, "_ledger", "像素指纹_EP01_v1.json")


def pixel_sha(path):
    from PIL import Image
    im = Image.open(path)
    w, h = im.size
    rgb = im.convert("RGB").tobytes()
    hsh = hashlib.sha256()
    hsh.update(("%dx%d:" % (w, h)).encode("ascii"))
    hsh.update(rgb)
    return hsh.hexdigest(), w, h


def collect():
    out = []
    for tag, d, rel in SETS:
        for fn in sorted(os.listdir(d)):
            if not fn.lower().endswith(".png"):
                continue
            if fn.startswith("DEPTH-"):
                continue
            p = os.path.join(d, fn)
            pf, w, h = pixel_sha(p)
            fs = hashlib.sha256(open(p, "rb").read()).hexdigest()
            out.append(dict(set=tag, file=rel + "/" + fn, name=fn, w=w, h=h,
                            pixel_sha256=pf, file_sha256=fs))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    rows = collect()
    if a.check:
        old = {r["file"]: r for r in json.load(io.open(JS, encoding="utf-8"))["rows"]}
        bad = []
        for r in rows:
            o = old.get(r["file"])
            if not o or o["pixel_sha256"] != r["pixel_sha256"]:
                bad.append((r["name"], (o or {}).get("pixel_sha256", "-")[:12], r["pixel_sha256"][:12]))
        print("checked", len(rows), "stills; mismatch", len(bad), "->", "PASS" if not bad else "FAIL")
        for b in bad:
            print("MISMATCH", *b)
        return 0 if not bad else 3
    doc = dict(rule="像素指纹 = sha256(宽度x高度: + RGB 原始像素字节)，忽略 PNG 内嵌元数据；文档引用取前 12 位",
               rows=rows)
    with io.open(JS, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    L = ["# 白模静帧像素指纹登记 v1（2026-12-30 09:3x 立）", "",
         "- 口径：**像素指纹** = `sha256(宽x高: + RGB 原始像素字节)` 前 12 位，**只看画面内容**，不看 PNG 内嵌的 Date／Time／RenderTime；同机位重渲像素相同 → 指纹不变（文件 sha 会变，另列仅作文件完整性对照）。",
         "- 工具：`_ledger/_tools/c3_wm/pixel_fp.py`（`--check` 校验）；机读表：`_ledger/像素指纹_EP01_v1.json`。",
         "- 文档引用：D3 提示词包、判档、登记里的白模静帧编号一律用**像素指纹**；今后重渲任一静帧先跑 `pixel_fp.py --check`，PASS 即无需改任何引用。", ""]
    for tag in ("T6", "T4"):
        sub = [r for r in rows if r["set"] == tag]
        L += ["## %s（%d 张）" % (tag, len(sub)), "",
              "| 静帧 | 尺寸 | **像素指纹** | 文件 sha256 前12（对照，重渲会变） |", "|---|---|---|---|"]
        for r in sub:
            L.append("| `%s` | %dx%d | `%s` | `%s` |" % (r["name"], r["w"], r["h"],
                                                       r["pixel_sha256"][:12], r["file_sha256"][:12]))
        L.append("")
    with io.open(MD, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    print("wrote", len(rows), "rows ->", MD)
    return 0


if __name__ == "__main__":
    sys.exit(main())
