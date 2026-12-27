#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mirror the local EP01 workflow's text-only artifacts into the GitHub repo.

Boundary (approved by user 2026-12-27): text mirror only.
Included: .md/.txt/.json/.yaml/.yml/.html/.py/.log/.ass/.srt/.csv
Excluded: images/video/audio, vendored third-party source & Python envs,
          model weights, .workbuddy internal data, credentials.
No file under approved/ or shots/ is modified; source tree is read-only.
"""
from __future__ import annotations

import hashlib
import os
import shutil
from collections import Counter, defaultdict
from pathlib import Path

SRC = Path("D:/漫剧/03_西厢记/21集_工作流")
REPO = Path("C:/Users/acer/WorkBuddy AI/Claw/ai-film-studio")
DST = REPO / "workflow-mirror"

EXTS = {".md", ".txt", ".json", ".yaml", ".yml", ".html", ".py", ".log", ".ass", ".srt", ".csv"}
EXCLUDE_DIR_NAMES = {
    "pylibs", "pylibs2", "site-packages", "_assets", "AudioSep-main",
    "NVIDIA Corporation", ".workbuddy", "__pycache__", ".git", "outputs", "models",
}
EXCLUDE_FILES = {".env", ".gitignore"}


def excluded(path: Path) -> bool:
    parts = path.parts
    if any(part in EXCLUDE_FILES for part in parts):
        return True
    return any(
        part in EXCLUDE_DIR_NAMES or part.endswith(".dist-info")
        for part in parts
    )


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    if DST.exists():
        shutil.rmtree(DST)
    DST.mkdir(parents=True)

    records = []
    for dp, dn, fn in os.walk(SRC):
        d = Path(dp)
        dn[:] = [x for x in dn if not excluded(d / x)]
        for name in sorted(fn):
            p = d / name
            if p.is_symlink() or excluded(p):
                continue
            if p.suffix.lower() not in EXTS:
                continue
            rel = p.relative_to(SRC).as_posix()
            target = DST / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
            data = target.read_bytes()
            records.append((rel, len(data), hashlib.sha256(data).hexdigest()))

    records.sort(key=lambda r: r[0])

    # SHA-256 manifest for integrity and traceability
    manifest = DST / "MANIFEST.sha256"
    with manifest.open("w", encoding="utf-8", newline="\n") as f:
        f.write("# workflow-mirror text-only SHA-256 manifest\n")
        f.write("# format: <sha256>  <bytes>  <path-relative-to-workflow-mirror>\n")
        for rel, size, digest in records:
            f.write(f"{digest}  {size}  {rel}\n")

    # Category breakdown
    by_top = Counter()
    by_ext = Counter()
    bytes_by_top = defaultdict(int)
    for rel, size, _ in records:
        top = rel.split("/")[0] if "/" in rel else "(root)"
        by_top[top] += 1
        bytes_by_top[top] += size
        by_ext[Path(rel).suffix.lower()] += 1

    lines = [
        "# 本地《西厢记》21集工作流 · 纯文本全量镜像",
        "",
        "本目录按本地工作流原始相对路径 1:1 镜像全部文本类产物，供版本追溯与方法复用。",
        "",
        "## 边界",
        "",
        "- 来源：`D:/漫剧/03_西厢记/21集_工作流/`（只读复制，未改动任何原件）。",
        f"- 收录：{len(records)} 个文本文件，总计 {sum(s for _, s, _ in records)/1e6:.2f} MB；扩展名："
        + "、".join(f"`{k}` {v}" for k, v in sorted(by_ext.items())) + "。",
        "- 排除：图片、视频、音频、模型权重、Python 虚拟环境与第三方 vendored 源码（AudioSep-main）、"
        "`.workbuddy/` 内部数据、凭据与密钥。",
        "- 完整性：`MANIFEST.sha256` 逐文件记录 SHA-256 与字节数。",
        "- 审批状态：镜像仅作记录；本地 `approved/` 与 `shots/` 未改动，草稿仍为 `approved_by: null`。",
        "",
        "## 目录分布",
        "",
        "| 顶层目录 | 文件数 | 体积 (MB) | 主要内容 |",
        "| --- | ---: | ---: | --- |",
    ]
    descriptions = {
        "_ledger": "路由账本、开场指令、盲判、调研、SOP、审计原始回包、工具脚本",
        "00_全剧": "全剧级总纲、剧本原著、跨集资产总表、白模预演日志与 SHA 清单",
        "EP01": "EP01 各阶段纸面文稿、分镜、提示词包、字幕与样片说明",
        "EP02": "EP02 纸面文稿",
        "EP03": "EP03 纸面文稿",
        "EP04": "EP04 纸面文稿",
        "EP05": "EP05 纸面文稿",
        "EP06": "EP06 纸面文稿",
        "EP07": "EP07 纸面文稿",
        "EP08": "EP08 纸面文稿",
        "EP09": "EP09 纸面文稿",
        "EP10": "EP10 纸面文稿",
        "EP11": "EP11 纸面文稿",
        "EP12": "EP12 纸面文稿",
        "EP13": "EP13 纸面文稿",
        "EP14": "EP14 纸面文稿",
        "EP15": "EP15 纸面文稿",
        "EP16": "EP16 纸面文稿",
        "EP17": "EP17 纸面文稿",
        "EP18": "EP18 纸面文稿",
        "EP19": "EP19 纸面文稿",
        "EP20": "EP20 纸面文稿",
        "EP21": "EP21 纸面文稿",
        "_archive": "历史归档与作废记录",
        "(root)": "`manifest.yaml`、`ASSET_INDEX.yaml` 资产总索引",
    }
    for top, cnt in sorted(by_top.items()):
        lines.append(f"| `{top}` | {cnt} | {bytes_by_top[top]/1e6:.2f} | {descriptions.get(top, '工作流文本')} |")

    lines += [
        "",
        "## 关键入口",
        "",
        "- `_ledger/生图路由账本.md`：逐批次生成账本（含 Gate 0 / P0 / Gate B 批次与审批状态）。",
        "- `_ledger/reviews/SOP_场景一致性_单权威锚与硬门禁_v1.md`：场景一致性 SOP 本地原件"
        "（精炼版另见 `docs/scene-consistency/`）。",
        "- `_ledger/SOP_MiniMax_H3_原生音频_提示词写法与通道边界_v1.md`：原生音频 SOP 本地原件"
        "（精炼版另见 `research/audio/minimax-h3-native-audio/`）。",
        "- `_ledger/reviews/`：全部总控初验、双盲判、调研汇总与原始回包日志。",
        "- `_ledger/生图会话_开场指令_*`：逐批次会话开场指令原件。",
        "- `_ledger/_tools/`：可复跑编译、审计、字幕与路由工具脚本（不含第三方依赖）。",
        "",
    ]
    (DST / "README.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")

    # Top-level index under docs/
    idx = REPO / "docs" / "WORKFLOW_MIRROR_INDEX.md"
    idx.parent.mkdir(parents=True, exist_ok=True)
    idx.write_text(
        "# 本地工作流全量文本镜像 · 索引\n\n"
        "本地《西厢记》21集工作流已按原目录镜像至 [`workflow-mirror/`](../workflow-mirror/README.md)。\n\n"
        f"- 文件数：{len(records)}；体积：{sum(s for _, s, _ in records)/1e6:.2f} MB；"
        "逐文件 SHA-256：`workflow-mirror/MANIFEST.sha256`。\n"
        "- 已提炼的精炼方法与结论仍在 `docs/scene-consistency/` 与 `research/audio/minimax-h3-native-audio/`。\n"
        "- 边界：仅文本；不含媒体、第三方依赖、模型权重与凭据。\n",
        encoding="utf-8", newline="\n",
    )
    print(f"MIRRORED {len(records)} files, {sum(s for _, s, _ in records)/1e6:.2f} MB")
    for top, cnt in sorted(by_top.items()):
        print(f"  {top}: {cnt}")


if __name__ == "__main__":
    main()
