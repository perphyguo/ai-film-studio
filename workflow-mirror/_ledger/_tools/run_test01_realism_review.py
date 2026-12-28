# -*- coding: utf-8 -*-
"""Independent Gemini (Antigravity) realism review of TEST-01 still (read-only)."""
import subprocess
import time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
REV = W / "_ledger" / "reviews" / "raw_research_20261228_film_still_test01" / "review"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = (
    "# 角色与执行约束\n"
    "你是 Gemini（Antigravity），本次为独立评审员（只读、不改任何文件、不生图、不写文件；完整中文报告作为 stdout 返回）。\n"
    "只可看 `_ledger/reviews/raw_research_20261228_film_still_test01/codex/renders/`、`.../logs/` 里的图，"
    "以及 `_ledger/reviews/raw_research_20261228_temple_assets_gpt63/out/renders/INT_07_张生书院_七弦夜窗.png`。\n"
    "不要读 `review/` 目录、不要读 `codex/NOTES*`、`codex/*.py`、`TEST01_结案简报*`、`_ledger/生图路由账本.md`。\n"
    "请亲自打开原图与 100% 裁切细看，再下结论。严格、诚实、不客套。\n\n"
)


def main():
    shared = (REV / "prompt_gemini_realism.md").read_text(encoding="utf-8")
    prompt = ROLE + shared
    t0 = time.time()
    out = subprocess.run(
        [AGY, "--mode=plan", "--effort=high", "--dangerously-skip-permissions",
         "--output-format=text", "--print=" + prompt],
        cwd=str(W), capture_output=True, encoding="utf-8", errors="replace",
    )
    (REV / "gemini_realism.md").write_text(out.stdout, encoding="utf-8")
    (REV / "gemini_realism_stderr.txt").write_text(out.stderr, encoding="utf-8")
    print("EXIT", out.returncode, "SECONDS", round(time.time() - t0, 1), "CHARS", len(out.stdout))
    print("STDERR", out.stderr[:400].replace("\n", " | "))
    print("HEAD", out.stdout[:300].replace("\n", " | "))


if __name__ == "__main__":
    main()
