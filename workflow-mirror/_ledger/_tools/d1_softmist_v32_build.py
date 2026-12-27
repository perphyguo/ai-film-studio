# -*- coding: utf-8 -*-
"""生成 v32 开场指令（S04-C12-P1 60mm 特写级柔雾 A/B：基线 + 生成端柔雾）。
P-A 直接从 D3 第二批逐字抽取，避免转录误差。
"""
import hashlib
import json
import os

ROOT = "D:/漫剧/03_西厢记/21集_工作流"
D3 = os.path.join(ROOT, "EP01/drafts/D3_提示词包_第二批_v1.md")
STYLE = os.path.join(ROOT, "_ledger/style_lock_bright02.json")
OUT = os.path.join(ROOT, "_ledger/生图会话_开场指令_v32_D1_EP01_S04C12-P1_特写级柔雾AB.md")

lines = open(D3, encoding="utf-8").read().splitlines()
start = next(i for i, l in enumerate(lines) if l.startswith("**S04-C12-P1｜"))
pa_start = next(i for i in range(start, start + 8) if lines[i].strip() == "```text") + 1
pa_end = next(i for i in range(pa_start, pa_start + 30) if lines[i].strip() == "```")
PA = "\n".join(lines[pa_start:pa_end])

VARIANT = (
    "\n\nATMOSPHERIC VARIANT — SOFT MIST, CLOSE-UP (test only; Image 1 still governs framing, pose, "
    "scale and light direction exactly): render the same 60mm head-and-shoulders close-up with a "
    "delicate veil of atmospheric mist between the young woman and the courtyard foliage behind her, "
    "softly diffused low-contrast morning light, lifted warm-grey shadows with no pure black, gentle "
    "Black Pro-Mist halation blooming softly around the sunlit edges of her hair and shawl, very "
    "shallow cinematic depth of field focused sharply on her lowered eyes and eyelashes while the "
    "willow canopy, red wall, columns and the maid at screen right melt into creamy dark celadon-green "
    "bokeh, desaturated celadon-green and warm-ivory palette with naturally luminous skin, fine "
    "organic 35mm film grain."
)

d = json.load(open(STYLE, encoding="utf-8"))
head, tail = d["global_style_head"], d["global_style_tail"]
FULL_A = PA + "\n\n" + head + "\n\n" + tail
FULL_B = PA + VARIANT + "\n\n" + head + "\n\n" + tail

doc = f"""# 生图会话 · 开场指令 v32（EP01 D1 · S04-C12-P1 60mm 近景 · 特写级柔雾 A/B · 2 张）

你是西厢记 21 集工作流的生成执行方。本批做 **2 张** 同镜次对照（用户 2026-12-25 13:3x 裁「2」＝以 `WM-S04-11_莺莺近景` 做特写级 A/B）：
- **A 基线**（不加柔雾句）：`00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_柔雾试验_基线_01.jpg`
- **B 生成端柔雾**（P-A 逐字＋柔雾变体句）：`00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_柔雾试验_生成端_01.jpg`

两张仅差变体句；均为草稿（`approved_by: null`，不进 `approved/`）。**不得改动/覆盖目录里任何已有文件**；本指令不是 D1 正式首帧落定，仅作风格对照，D3 不改。

## 输入（只读）

1. 提示词：下面「A 基线」／「B 生成端柔雾」两节 ~~~~text 代码块内的正文（**逐字**，不改写、不增删、不重排、不缩句）。A 的正文＝D3 第二批 S04-C12-P1 的 P-A 原文；B 的正文＝同一 P-A 原文＋柔雾变体句。
2. 全局头尾：`_ledger/style_lock_bright02.json` 的 `global_style_head` 与 `global_style_tail`（逐字，保持不变）。**顺序＝正文 → 空行 → global_style_head → 空行 → global_style_tail**；不加其它覆盖行、不加 Aspect 行。
3. 参考图（Image 1…3，两张完全相同、按此顺序传入 `ImagePaths`）：
   - Image 1（`WM-S04-11_莺莺近景.png`，`7ad3b27ca788`，60mm 近景；**机位/取景/比例/光的第一权威**）：`D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/WM-S04-11_莺莺近景.png`
   - Image 2（场母版 ref1920；只取材质与陈设，不取构图）：`D:/漫剧/03_西厢记/资产/02_场景/普救寺母版_山门至佛殿回廊_EP01_v1_ref1920.jpg`
   - Image 3（头像_崔莺莺）：`D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/face_refs/头像_崔莺莺.jpg`
4. 画幅：`AspectRatio = "16:9"`。
5. 通道：**有内置就用内置，没有就用 API**。先经 `image-generator` 子代理用内置通道出（2 张）；只有内置返回不可用类报错（5h 冷却／429／quota／503 等）才读 `_ledger/API_回退包_v1.md` 按可用性规则回退（`aspect_ratio="16:9"`、`image_size="1K"`、3 图同序 `ref_images`），并把切换记录追加到 `_ledger/生图路由账本.md`。**不得**为审美/提速提前切换，不升 2K。
6. 产物落点：按上文 A／B 文件名落盘（若内置输出为 png 等其它格式，保留原扩展名也可，回报实际路径）。

## A 基线（逐字，{len(PA)} 字符）

~~~~text
{PA}
~~~~

## B 生成端柔雾（逐字，{len(PA + VARIANT)} 字符）

~~~~text
{PA}{VARIANT}
~~~~

## 纪律

- Prompt 拼接：A＝{len(PA)}＋{len(head)}＋{len(tail)}＋两处空行＝**{len(FULL_A)} 字符**（sha256 前 16 `{hashlib.sha256(FULL_A.encode()).hexdigest()[:16]}`）；B＝{len(PA + VARIANT)}＋{len(head)}＋{len(tail)}＋两处空行＝**{len(FULL_B)} 字符**（sha256 前 16 `{hashlib.sha256(FULL_B.encode()).hexdigest()[:16]}`）。回包给出实测字符数、sha256 前 16、`generate_image` 实际入参键名与 `ImagePaths` 列表（证 3 张、按序）。
- **已知上游冲突（如实记录、不擅改）**：`WM-S04-11` 白模人偶呈背向镜头，而 D3 S04-C12-P1 的 P-A 写「three-quarters toward camera」（正面三分之四）。本对照按既有分工：Image 1 管机位/取景/光，P-A 管人物朝向/妆造/手持；两张必须**人物朝向、构图、姿态一致**，只差雾感/景深/光晕/色调，否则需如实报出。
- 不要自判合格；照实回报画面客观情况：人物朝向与位置大小、背景可见元素与虚化程度、雾感/光晕/黑位/色调、光向、梨花枝与红娘是否在画、有无文字/穿帮、画幅与尺寸。

## 回报

复述批次与 2 张 → 通道（内置/是否切 API）→ 两张实际传参核验（Prompt 字符数/sha、ImagePaths 顺序、A/B 是否只差变体句）→ 两张产物路径/尺寸/字节/sha256 → 用量或报错全文 → 两张客观画面说明与差异。完成后即止。
"""
open(OUT, "w", encoding="utf-8").write(doc)
print("OUT", OUT, len(doc.encode("utf-8")), hashlib.sha256(doc.encode("utf-8")).hexdigest()[:16])
print("PA", len(PA), hashlib.sha256(PA.encode("utf-8")).hexdigest()[:16])
print("FULL_A", len(FULL_A), hashlib.sha256(FULL_A.encode("utf-8")).hexdigest()[:16])
print("FULL_B", len(FULL_B), hashlib.sha256(FULL_B.encode("utf-8")).hexdigest()[:16])
