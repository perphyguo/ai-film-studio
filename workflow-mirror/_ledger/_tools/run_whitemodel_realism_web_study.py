# -*- coding: utf-8 -*-
"""Independent online research: detailed white model -> image model => photoreal not animation."""
import subprocess
import sys
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
BASE = W / "_ledger" / "reviews" / "raw_research_20261228_whitemodel_realism_web"
SHARED = (BASE / "prompt_shared.md").read_text(encoding="utf-8")
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"
AGY = r"C:\Users\acer\AppData\Local\agy\bin\agy.exe"

ROLE = {
    "codex": (
        "# 角色与执行约束\n"
        "你是 Codex（gpt-6.3-astra）。请使用你内置的联网搜索（web search）独立检索中英文资料，"
        "重点是：Blender/CG 白模或灰模/clay render 作为条件图输入图像生成模型后，如何得到实拍电影质感而不落入 CG/动画感；"
        "包括模型对比（nano-banana / Gemini image / GPT-Image / Seedream / Flux Kontext / Midjourney / SD+ControlNet / Krea 等）、"
        "白模渲染设置（AO、素模材质、真实日光、分辨率）、参考图策略、提示词写法、后期、以及「白模+实拍参考」双图路线。"
        "请优先引用官方文档/技术博客/论文/可核实的社区帖子，给 URL 与日期；查不到就明确说未找到，不要编造。\n"
        "只读调研，不得写项目文件、不得调用任何生图或 3D 生成。把完整中文报告作为 stdout 返回。\n\n"
    ),
    "gemini": (
        "# 角色与执行约束\n"
        "你是 Gemini（Antigravity）。请使用你的网页搜索/浏览工具独立检索中英文资料（官方文档、教程、论坛、视频摘要均可），"
        "主题同下：详尽白模（clay/白模渲染/灰模）→ 图像生成模型，如何避免动画感、拿到实拍角色；"
        "重点覆盖：nano-banana / Gemini 图像系列的参考图机制与提示词实测、3D 白模+深度/线稿/材质ID 的条件控制、"
        "真实摄影锚图（style reference / material anchor）的用法、常见失败模式与修复、后期介质的作用与上限。"
        "每条关键结论给 URL 与出处性质；查不到就说未找到，不要编造。\n"
        "只读调研，不得写项目文件、不得生图。把完整中文报告作为 stdout 返回。\n\n"
    ),
}


def main(agent):
    prompt = ROLE[agent] + SHARED
    if agent == "codex":
        cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "high",
               "--web-search", "live", "-s", "read-only", "--skip-git-repo-check", "-"]
        out = subprocess.run(cmd, input=prompt, cwd=str(W), capture_output=True,
                             encoding="utf-8", errors="replace", timeout=3600)
    else:
        cmd = [AGY, "--mode=plan", "--effort=high", "--dangerously-skip-permissions",
               "--output-format=text", "--print=" + prompt]
        out = subprocess.run(cmd, cwd=str(W), capture_output=True,
                             encoding="utf-8", errors="replace", timeout=3600)
    report = BASE / f"{agent}_web_research.md"
    report.write_text(out.stdout, encoding="utf-8")
    (BASE / f"{agent}_web_stderr.txt").write_text(out.stderr, encoding="utf-8")
    print(agent, "EXIT", out.returncode, "CHARS", len(out.stdout))
    print("STDERR", out.stderr[-300:].replace("\n", " | "))
    print("HEAD", out.stdout[:220].replace("\n", " | "))


if __name__ == "__main__":
    main(sys.argv[1])
