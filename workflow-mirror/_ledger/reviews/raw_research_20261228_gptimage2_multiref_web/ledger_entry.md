### 批次 B-20261228-GPTImage2StyleRefWebResearch-01（2026-12-28 18:41–18:52，0 生成，GPT Image 2 多参考是否含风格参考 · Codex 定向核查）

| 字段 | 值 |
|---|---|
| `batch` | B-20261228-GPTImage2StyleRefWebResearch-01（用户提问：“image2怎么样 你问问codex。image2接受的多参考是否包括风格参考”） |
| `channel` / `model` | **无**（Codex CLI `gpt-6.3-astra --web-search live` 只读检索 58,292 B 报告；总控 WebSearch/WebFetch 抓原始页复核 + OpenArt MCP 只读 `model_list` / `model_form_get` / `account_get`）；未调用任何生成 |
| `count` / `cost` | 0 张 / **0 credits**（余额保持 22,896） |
| `discussion` | `raw_research_20261228_gptimage2_multiref_web/{prompt_shared.md, codex_web_research.md(58,292 B), codex_web_stderr.txt, zongkong_verification.md}`；脚本 `_tools/run_gptimage2_multiref_web_study.py` |
| `official` | ① `Image prompting`（GPT Image 2.5/2.6 指南）“Assign roles to references. Identify each input by number and purpose: subject, style, clothing, or background.” + 独立章节 `Transfer a visual style`；② 官方 Cookbook（固定 commit d310dfa，2026-04-21）“Image 1: product photo… Image 2: style reference…” + “apply Image 2's style to Image 1”（总控 grep Notebook 命中）；③ OpenAI Academy（2026-04-10）“Image 2 is a style reference. Apply image 2's clean, minimal illustration style to image 1…”；④ API Reference `images.edit`：标准编辑上限 16 张、`input_fidelity` 为遗留字段“Omit for GPT Image 2 and later”；`gpt-image-2` 已公告停用 2027-02-10 |
| `params` | 无 `style_reference` / `style_strength` / `style_weight` / `reference_strength` / `strength` 等字段；无逐图权重；无按角色的参考预算表（与 NB Pro 官方“style ≤3”不同）；顺序只有 mask/markup 作用于第 1 张、多轮续编要求上轮图在第 1 位，**“第 1 张权重最高/第 2 张自动当风格图”无官方依据** |
| `platform_probe` | OpenArt `gpt-image-2` / `2.5-flare,sunburst` / `2.6-flare,sunburst` 五款 `visualReferences` 定义一致：1–16 项 flat 列表，项为 `{type:"image",id,label}` 或保存资产 `{type:"character", id:"(character|object|background|style):<id>"}`（style 句柄外层 type 必须写 `character`，正则 `^(character\|object\|background\|style):([A-Za-z0-9_-]+)$`）；普通图 `label` 任意字符串但语义未公开；`autoEnhancePrompt` 默认 false。另核 `grok-imagine-image-2` ≤3 参考、`muse-image-2` ≤10 参考，均无独立风格槽 |
| `cases` | Curious Refuge 2026-09-11（GPT Image 2.5 Sunburst：视觉风格图 + 3D 构图 + 人物设定，最贴近本工作流，成功展示）；Promptslove 2026-09-09（内容 + 风格参考 + 排除）；Krene 2026-11-25（2/2.5/2.6 对照：2.6 有重阴影高对比与原稿细节改动，complexity 越高改动越频）；**302.AI 2026-11-06（2.6 Sunburst 把图 2 未要求的人物保留到背景 = 参考污染）**；Flux Art 2026-07-06（风格图主导，写实产品变卡通，收窄风格职责后 4 中 3）；图叮 AI 2026-04-24（风格补充图构图过强反干扰构图）。全部为公开单组展示/自述，无盲评、无重复实验 |
| `our_workflow` | 现 `ANCHOR_ROLE`（`d1_run_temple_clay_ab.py`，B/F/H 与 F_lock 沿用）已含“职责限定 + 内容排除 + 冲突回退”，与官方写法一致；唯一差别是未用官方字面 `style reference` 且未把风格拆成具体属性词。**结论：模型侧本就有风格参考角色，不必换模型；瓶颈仍在 i2i 低频继承** |
| `proposed_next` | 待批、不擅自动手：G1 0 cr 写入官方字面版 `ANCHOR_ROLE` 候选词（不生成）；G2 同底同锚 A/B 官方字面版 vs 现版（GPT-2.6 Sunburst 1K high ×2，~92 cr）；G3 锚图存 OpenArt Style 资产测 `style:<id>` 句柄（~92 cr + 建引用）；G4 三图=灰模+收窄锚（材质/光向）+独立调色颗粒参考（~92 cr） |
| `approved_by` | **null（只读调研；未执行任何生成或 3D 改动）** |

完整核定 `_ledger/reviews/GPTImage2多参考与风格参考_Codex定向核查_总控核定_v1.md`。零越权：未改 `approved/`、`shots/`、源 3D 工程、既有 16 张与 2 张 F_lock 成图及分数、任何既表/锁/冻结锚与 manifest。
