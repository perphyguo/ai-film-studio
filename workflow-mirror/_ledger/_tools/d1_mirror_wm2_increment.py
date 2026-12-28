# -*- coding: utf-8 -*-
"""Incrementally mirror this round's new/modified text artifacts into GitHub workflow-mirror.

Keeps canonical Git-blob SHA-256 manifest convention established in f72fb29.
No images/videos/blend/credentials are copied.
"""
import hashlib, shutil, subprocess
from pathlib import Path

SRC = Path("D:/漫剧/03_西厢记/21集_工作流")
REPO = Path("C:/Users/acer/WorkBuddy AI/Claw/ai-film-studio")
DST = REPO / "workflow-mirror"
EXTS = {".md", ".txt", ".json", ".py", ".log"}

FILES = [
    "_ledger/生图路由账本.md",
    "_ledger/reviews/EP01_白模一致性与内容丰富性_Codex与Gemini联合讨论汇总_v1.md",
    "_ledger/reviews/EP01_S01_C03bP1_表演设计与AB测试包_v1.md",
    "_ledger/reviews/EP01_S01_WM2样板_C03bP1_gpt63验收_v1.md",
    "_ledger/reviews/EP01_S01_WM2样板_总控目视验收_v1.md",
    "_ledger/reviews/EP01_S01_WM2样板_锚点对齐补渲_v1.md",
    "_ledger/reviews/EP01_S01_WM2_AB四组_总控评分与定型_v1.md",
    "_ledger/reviews/SOP_场景一致性_单权威锚与硬门禁_v2.md",
    "_ledger/reviews/raw_gemini_s01/WM2_AB_API.json",
    "_ledger/_tools/run_whitemodel_richness_study.py",
    "_ledger/_tools/run_wm2_sample_codex.py",
    "_ledger/_tools/run_wm2_matchanchor_codex.py",
    "_ledger/_tools/d1_run_wm2_ab.py",
]
DIRS = [
    "_ledger/reviews/raw_research_20261227_whitemodel_richness",
    "_ledger/reviews/raw_research_20261227_wm2_sample",
    "_ledger/_tools/c3_wm/wm2",
]


def main():
    rels = [r for r in FILES if (SRC / r).is_file()]
    for d in DIRS:
        for p in sorted((SRC / d).rglob("*")):
            if p.is_file() and p.suffix.lower() in EXTS:
                rels.append(p.relative_to(SRC).as_posix())
    rels = sorted(set(rels))
    for rel in rels:
        t = DST / rel
        t.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SRC / rel, t)
    print("copied", len(rels), "text files")

    # Rebuild manifest from canonical Git index blob bytes (same convention as f72fb29)
    subprocess.run(["git", "add", "-A", "workflow-mirror"], cwd=REPO, check=True)
    lines = [l for l in (DST / "MANIFEST.sha256").read_text(encoding="utf-8").splitlines()
             if l and not l.startswith("#")]
    by_rel = {l.split("  ", 2)[2]: l for l in lines}
    for rel in rels:
        by_rel[rel] = "placeholder  placeholder  " + rel
    out = ["# workflow-mirror text-only SHA-256 manifest (computed on canonical Git blob bytes)",
           "# format: <sha256>  <bytes>  <path-relative-to-workflow-mirror>",
           "# verify: git show HEAD:workflow-mirror/<path> | sha256sum"]
    mismatches = 0
    for rel in sorted(by_rel):
        blob = subprocess.run(["git", "show", ":" + "workflow-mirror/" + rel],
                              cwd=REPO, capture_output=True, check=True).stdout
        digest = hashlib.sha256(blob).hexdigest()
        if by_rel[rel].split("  ", 2)[0] != digest:
            mismatches += 1
        out.append(f"{digest}  {len(blob)}  {rel}")
    (DST / "MANIFEST.sha256").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("manifest entries", len(out) - 3, "updated digests", mismatches)


if __name__ == "__main__":
    main()
