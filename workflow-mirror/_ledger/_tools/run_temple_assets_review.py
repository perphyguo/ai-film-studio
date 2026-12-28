# -*- coding: utf-8 -*-
"""Run the independent Gemini (Antigravity) review of the gpt-6.3 Pujuesi temple assets."""
import subprocess
import sys
import time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_temple_assets_gpt63"
REV = BASE / "review"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = (
    "# 角色与执行约束\n"
    "你是 Gemini（Antigravity），本次为**独立审查员**（只读、不改任何文件、不生图、不写文件，完整中文报告作为 stdout 返回）。\n"
    "不要读取 `_ledger/reviews/raw_research_20261228_temple_assets_gpt63/review/` 目录（总控审查区），不要猜总控结论。\n"
    "请认真看图（contact sheet + 需要放大的主图），逐条对照原著原文与 21 集剧情需求/既有锚点，严格、具体、给证据。\n\n"
)


def main():
    shared = (REV / "prompt_shared.md").read_text(encoding="utf-8")
    prompt = ROLE + shared
    t0 = time.time()
    out = subprocess.run(
        [AGY, "--mode=plan", "--effort=high", "--dangerously-skip-permissions",
         "--output-format=text", "--print=" + prompt],
        cwd=str(W), capture_output=True, encoding="utf-8", errors="replace",
    )
    (REV / "gemini_review.md").write_text(out.stdout, encoding="utf-8")
    (REV / "gemini_stderr.txt").write_text(out.stderr, encoding="utf-8")
    print("EXIT", out.returncode, "SECONDS", round(time.time() - t0, 1), "CHARS", len(out.stdout))
    print("STDERR", out.stderr[:400].replace("\n", " | "))
    print("HEAD", out.stdout[:300].replace("\n", " | "))


if __name__ == "__main__":
    main()
