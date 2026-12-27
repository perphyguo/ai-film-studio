# -*- coding: utf-8 -*-
"""生成 v33 修正版开场指令：S04-C12-P1，4 图（补红娘头像锁）＋身份与构图锁＋柔雾变体。
P-A 仍自 D3 第二批逐字抽取；追加块可整段删除复原。
"""
import hashlib
import json
import os

ROOT = "D:/漫剧/03_西厢记/21集_工作流"
D3 = os.path.join(ROOT, "EP01/drafts/D3_提示词包_第二批_v1.md")
STYLE = os.path.join(ROOT, "_ledger/style_lock_bright02.json")
OUT = os.path.join(ROOT, "_ledger/生图会话_开场指令_v33_D1_EP01_S04C12-P1_柔雾修正_红娘锁.md")

lines = open(D3, encoding="utf-8").read().splitlines()
start = next(i for i, l in enumerate(lines) if l.startswith("**S04-C12-P1｜"))
pa_start = next(i for i in range(start, start + 8) if lines[i].strip() == "```text") + 1
pa_end = next(i for i in range(pa_start, pa_start + 30) if lines[i].strip() == "```")
PA = "\n".join(lines[pa_start:pa_end])

LOCK = (
    "\n\nIDENTITY & FRAMING LOCK (Image 1 governs framing, scale and light exactly; "
    "delete this block to restore the original P-A):\n"
    "Identity — the maid behind the young woman's shoulder at screen right (face & costume: image 4) "
    "is the seventeen-year-old servant girl: round face with two dimples, bright clear eyes, "
    "symmetrical small round double buns on top of her head each tied with a coral-red silk ribbon "
    "with short tails, coral-orange brocade short jacket with an ivory floral-embroidered V collar "
    "trim and a rolled cuff, head lowered, no high chignon, no gold hairpins, no pearl tassels. "
    "The young noblewoman (face: image 3) keeps her high cloud chignon, white jade hairpin and "
    "pearl-tassel buyao; the two women must read as two distinct faces and costumes.\n"
    "Framing — head-and-shoulders close shot only, 60mm equivalent: the young woman's crown close "
    "to the top of frame, her chest and the spray of white pear blossom at the bottom edge, her "
    "face at centre; the maid's head and coral collar just behind her right shoulder at screen "
    "right, large and half out of focus. No ceiling beams, no full-length or half-body pull-back, "
    "no wide gallery view, no lattice windows, no newly added courtyard archway."
)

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
BODY = PA + LOCK + VARIANT
FULL = BODY + "\n\n" + head + "\n\n" + tail

doc = f"""# 生图会话 · 开场指令 v33（EP01 D1 · S04-C12-P1 60mm 近景 · 柔雾修正版 · 1 张）

你是西厢记 21 集工作流的生成执行方。本批只做 **1 张** 修正图（用户 2026-12-25 13:4x 指出 v32 红娘未绑形象锁、景别退远，13:5x 裁「出修正看看效果」）：
产物落 `00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_柔雾修正_红娘锁_01.jpg`（草稿，`approved_by: null`，不进 `approved/`）。不得改动/覆盖目录里任何已有文件。本图仅作风格与形象对照，D3 不改。

## 输入（只读）

1. 提示词：下面 ~~~~text 代码块内的正文（**逐字**，不改写、不增删、不重排、不缩句）＝D3 第二批 S04-C12-P1 的 P-A 原文（{len(PA)} 字符）＋「IDENTITY & FRAMING LOCK」块（{len(LOCK)} 字符）＋「ATMOSPHERIC VARIANT」块（{len(VARIANT)} 字符）。**
2. 全局头尾：`_ledger/style_lock_bright02.json` 的 `global_style_head` 与 `global_style_tail`（逐字，保持不变）。**顺序＝正文 → 空行 → global_style_head → 空行 → global_style_tail**；不加其它覆盖行、不加 Aspect 行。
3. 参考图（Image 1…4，**4 图按序传入 `ImagePaths`**）：
   - Image 1（`WM-S04-11_莺莺近景.png`，`7ad3b27ca788`，60mm 近景；**机位/取景/比例/光的第一权威**）：`D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/WM-S04-11_莺莺近景.png`
   - Image 2（场母版 ref1920；只取材质与陈设，不取构图）：`D:/漫剧/03_西厢记/资产/02_场景/普救寺母版_山门至佛殿回廊_EP01_v1_ref1920.jpg`
   - Image 3（头像_崔莺莺，莺莺形象锁）：`D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/face_refs/头像_崔莺莺.jpg`
   - Image 4（头像_红娘，`4dc919b43e9c339a`，**红娘形象锁，本轮新增**）：`D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/face_refs/头像_红娘.jpg`
4. 画幅：`AspectRatio = "16:9"`。
5. 通道：**有内置就用内置，没有就用 API**。先经 `image-generator` 子代理用内置通道出（1 张即止）；只有内置返回不可用类报错（5h 冷却／429／quota／503 等）才读 `_ledger/API_回退包_v1.md` 按可用性规则回退（`aspect_ratio="16:9"`、`image_size="1K"`、4 图同序 `ref_images`），并把切换记录追加到 `_ledger/生图路由账本.md`。**不得**为审美/提速提前切换，不升 2K。
6. 产物落点：按上文文件名落盘（若内置输出为 png 等其它格式，保留原扩展名也可，回报实际路径）。

## 正文（逐字，{len(BODY)} 字符）

~~~~text
{BODY}
~~~~

## 纪律

- `Prompt` 必须逐字＝上面正文（{len(BODY)}）＋`global_style_head`（{len(head)}）＋`global_style_tail`（{len(tail)}）＋两处空行＝**{len(FULL)} 字符**（sha256 前 16 `{hashlib.sha256(FULL.encode()).hexdigest()[:16]}`）；回包给出实测字符数、sha256 前 16、`generate_image` 实际入参键名与 `ImagePaths` 列表（证 **4 图、按序**，尤其 Image 4 必须为 `头像_红娘.jpg`）。
- 硬约束：① 红娘必须用 Image 4 的圆脸、双丫髻红丝带、珊瑚橘红织锦短襦＋白花领缘，不得出现高髻/金簪/珍珠步摇，不得与莺莺串脸；② 景别锁死为头肩近景（承 v32 A 基线与 `WM-S04-11`），不得退成半身中近景、不得露廊顶横梁/全身/木格窗；③ 柔雾只作用于空气感、光质、景深与调色，不改姿态、光向与构图。
- 不要自判合格；照实回报画面客观情况：两位人物各自位置/大小/朝向/五官服饰是否合各自锁、景别与背景元素、雾感/虚化/光晕/黑位/色调、光向、梨花枝、有无文字/穿帮、画幅与尺寸；并与 v32 A 基线、B 生成端逐项比较是否改善。

## 回报

复述批次与 1 张 → 通道（内置/是否切 API）→ 实际传参核验（Prompt 字符数/sha、ImagePaths 4 图顺序）→ 产物路径/尺寸/字节/sha256 → 用量或报错全文 → 客观画面说明与 A/B 对比。完成后即止。
"""
open(OUT, "w", encoding="utf-8").write(doc)
print("OUT", OUT, len(doc.encode("utf-8")), hashlib.sha256(doc.encode("utf-8")).hexdigest()[:16])
print("PA", len(PA), hashlib.sha256(PA.encode()).hexdigest()[:16])
print("LOCK", len(LOCK), "VARIANT", len(VARIANT))
print("BODY", len(BODY), hashlib.sha256(BODY.encode()).hexdigest()[:16])
print("FULL", len(FULL), hashlib.sha256(FULL.encode()).hexdigest()[:16])
