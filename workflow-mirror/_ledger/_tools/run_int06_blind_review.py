# -*- coding: utf-8 -*-
"""Independent blind review (Gemini / Antigravity) of the two INT_06 candidate stills (read-only)."""
import subprocess
import time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BDIR = W / "_ledger" / "reviews" / "raw_research_20261229_int06_clay_realism" / "blind"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = (
    "# 角色与执行约束\n"
    "你是 Gemini（Antigravity），本次为独立盲评员（只读、不改任何文件、不生图、不写文件；完整中文报告作为 stdout 返回）。\n"
    "只可看 `_ledger/reviews/raw_research_20261229_int06_clay_realism/blind/IMG_1.png` 与 `blind/IMG_2.png`；"
    "不要读该目录之外的任何文件或目录清单，不要读 `_ledger/` 下任何评审、台账、脚本。\n"
    "请亲自打开两张原图细看，再下结论。严格、诚实、不客套。\n\n"
)


def main():
    shared = (BDIR / "prompt_shared.md").read_text(encoding="utf-8")
    prompt = ROLE + shared
    t0 = time.time()
    out = subprocess.run(
        [AGY, "--mode=plan", "--effort=high", "--dangerously-skip-permissions",
         "--output-format=text", "--print=" + prompt],
        cwd=str(W), capture_output=True, encoding="utf-8", errors="replace",
    )
    (BDIR / "gemini_blind.md").write_text(out.stdout, encoding="utf-8")
    (BDIR / "gemini_blind_stderr.txt").write_text(out.stderr, encoding="utf-8")
    print("EXIT", out.returncode, "SECONDS", round(time.time() - t0, 1), "CHARS", len(out.stdout))
    print("STDERR", out.stderr[:400].replace("\n", " | "))
    print("HEAD", out.stdout[:300].replace("\n", " | "))


if __name__ == "__main__":
    main()
