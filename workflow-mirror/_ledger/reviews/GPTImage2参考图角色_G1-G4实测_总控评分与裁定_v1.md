# GPT Image 2.6 参考图角色 G1–G4 实测：官方字面 / 保存 Style 资产 / 三图分工 —— 总控评分与裁定 v1

日期：2026-12-28 18:56–19:20　执行：总控（三图生成 + 指标 + 盲评集）, Codex / Gemini 独立盲评
上游：`_ledger/reviews/GPTImage2多参考与风格参考_Codex定向核查_总控核定_v1.md`（本报告即其 §6 待批的 G1–G4）
底图与锚图：`raw_research_20261228_temple_clay_ab/bases/clay_daylight_middle.png`（纯灰 `CLAY_DAYLIGHT`）+ `inputs/anchor_nanchan_16x9.jpg`（南禅寺，CC BY-SA 3.0, Zeus1234，仅方法验证）
模型与参数：`gpt-image-2-6-sunburst` / `image2image` / 1K / high / 16:9 / png / `autoEnhancePrompt: false` / `lockAspectRatio: true`，与 F1/F2、F_lock 完全一致
台账：`_ledger/生图路由账本.md` 批次 `B-20261228-GPTImage2RoleAB-01`
产物目录：`_ledger/reviews/raw_research_20261228_gpt26_role_ab/`

---

## 1 结论摘要

1. **G1（0 cr）完成**：官方字面版候选提示词已写成文件（`prompts/G2_official.txt`，3,241 字，sha256 `7982e3b70ad3`），与现行 `CLAY`（2,904 字）只差角色措辞一处（见 §2 的 diff），禁词审计通过（render / blender / cycles / white model / game engine / unreal / plastic / cgi / 3D / CG 均未出现）。
2. **G2：把 `ANCHOR_ROLE` 换成 OpenAI 官方字面写法（"Image 2 is a style reference. Apply Image 2's photographic style to Image 1 while keeping the same layout and every object of Image 1."）几乎不起作用。**
   lp 0.760 / 0.704，对照 F_lock（同底同锚同模型，2,904→4,298 字的旧结构锁版）0.751 / 0.711；盲评三方均分 **3.17**（F_lock 3.08，同轮同集）。改称呼不改结果。
3. **G3：OpenArt 保存式 Style 资产（`style:<id>`）确实能当参考图用**——`inputImages` 回执显示第 2 张就是保存资产内的原图，不是被忽略；但**结果与"直接上传同一张照片"没有可测差异**（lp 0.720 / 0.748 对 G2 0.760 / 0.704；盲评 3.33 对 3.17）。平台层"命名风格资产"是资产管理便利，不是新的风格通道。
4. **G4：三图分工（灰模管几何 / 收窄锚只管材质与光向 / 独立风格图只管调色-反差-颗粒）是本次唯一在三位评审那里同时排第一的方案**：三方均分 **3.75**（G3 3.33、G2 3.17、F_lock 3.08），Codex 单张给到 **4.5**（B08 = `G4_three_b`）。**但只有 2 个 seed / 组**，组内差异和评审间差异都大于组间差异；而且 3 图组的结构保真反而更不稳（G4_a lp 0.524，是本集最低）。这一条只能算"方向性信号"，不能当定论。

---

## 2 G1：官方字面版候选提示词（0 生成）

- 文件：`prompts/G2_official.txt`（候选全文）、`prompts/G1_notes.txt`（依据与口径）、`prompts/G1_diff_CLAY_vs_official.txt`（与现行 CLAY 的统一 diff）
- 官方依据（Codex 定向核查已核，原报告 §7）：`Assign roles to references. Identify each input by number and purpose: subject, style, clothing, or background.`；`Image 2 is a style reference. Apply image 2's … style to image 1, while keeping the same layout and objects.`

真正改动的只有两块（其余 ROLE / BLUEPRINT / FACTS / FINISH 逐字保留）：

```
-REFERENCE ROLES
+REFERENCE ROLES (assigned by number)
+Identify each input by number and purpose: Image 1 is the subject and the layout; Image 2 is a style reference, not a subject.
-Image 2 is a photographic reference for real material appearance, outdoor sunlight behavior, atmospheric depth and film tonal response only. Do not copy the architecture, camera angle or layout of Image 2. If the references conflict, always keep the geometry and composition of Image 1. Overlaid at 50% on Image 1 there must be no double edges on the roofline, columns, stairs or railings.
+Image 2 is a style reference. Its style is the photographic look of real material and light: real material appearance, outdoor sunlight behavior, atmospheric depth and film tonal response. Apply Image 2's photographic style to Image 1 while keeping the same layout and every object of Image 1. Do not copy the architecture, camera angle or layout of Image 2; its building is not a subject here. If the references conflict, always keep the geometry and composition of Image 1. Overlaid at 50% on Image 1 there must be no double edges on the roofline, columns, stairs or railings.
```

三要素（职责限定 / 内容排除 / 冲突回退 + 50% 叠图自查）都保留，只换角色词与句式。

---

## 3 执行与记账

| 项 | 值 |
|---|---|
| 新生成 | 6 张，全部 `COMPLETED`，1792×1008 PNG，串行 6 分 27 秒 |
| 逐张耗时 | 51–65 s |
| 实测扣费 | G2 46+46，G3 46+46，G4 50+50 = **284 credits**（2 图 46/张，3 图 50/张，多一张参考 +4） |
| 余额 | 22,896 → **22,612** |
| 新建资产 | OpenArt Style `Nanchan Anchor Film Look`，句柄 `style:KlI96sYIXS38r7ZPVHB9`，状态 completed，1 张图（= 南禅寺锚图），**免费**；建完留在账号里，如不想保留可在 OpenArt 侧删除 |
| 通道 | 单一通道全批 `gpt-image-2-6-sunburst`，未中途换道；`autoEnhancePrompt: false` 全批未改 |
| 越权检查 | 未改 `approved/`、`shots/`、源 3D 工程、上轮 16 张与 F_lock 2 张成图、任何既有表/锁/冻结锚/manifest；6 张新图 `approved_by: null` |

回执核验（`openart_run_log.json` 的 `result.inputImages`）：
- G2：2 张（灰模 + 锚图）
- G3：2 张，第 2 张 URL 为保存资产解析出的原图 → **保存资产没有落空**
- G4：`inputImages` 2 张 + `moreInputImages` 1 张 = 3 张（灰模 + 锚图 + `style_ref_jinci_cand12.jpg`）

---

## 4 指标（`metrics_role_ab.json`、`tone_compare.json`）

参照：lp_corr、edge_corr、相位、方向一致、边缘 NCC 均对 `clay_daylight_middle.png`（同一纯灰底）。目标：lp ≥ 0.85。

| 图 | 组 | lp | edge | 相位 | 方向 | 边缘NCC | 饱和 | 暗部<0.08 | p99 | 局部反差 | 均值亮度 | R−B |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| F1 | 旧 CLAY 2904 | 0.780 | 0.243 | (−1,−2) | 0.675 | 0.481 | 0.226 | 7.2% | 0.766 | 0.0664 | 0.271 | 0.067 |
| F2 | 旧 CLAY 2904 | 0.701 | 0.246 | (1,−1) | 0.733 | 0.460 | 0.244 | 5.8% | 0.810 | 0.0671 | — | — |
| F_lock_a | 旧 LOCK 4298 | 0.751 | 0.258 | (0,−1) | 0.754 | 0.464 | 0.201 | 2.7% | 0.824 | 0.0702 | 0.304 | 0.065 |
| F_lock_b | 旧 LOCK 4298 | 0.711 | 0.304 | (0,−1) | 0.705 | 0.577 | 0.240 | 8.9% | 0.784 | 0.0689 | 0.268 | 0.068 |
| **G2_a** | 官方字面 | 0.760 | 0.258 | (1,−1) | 0.706 | 0.487 | 0.191 | 3.2% | 0.842 | 0.0694 | 0.302 | 0.061 |
| **G2_b** | 官方字面 | 0.704 | 0.261 | (0,−1) | 0.741 | 0.482 | 0.233 | 6.5% | 0.810 | 0.0689 | 0.277 | 0.067 |
| **G3_a** | 保存 Style 资产 | 0.720 | 0.276 | (0,0) | 0.719 | 0.445 | 0.212 | 1.7% | 0.769 | 0.0627 | 0.289 | 0.063 |
| **G3_b** | 保存 Style 资产 | 0.748 | 0.286 | (0,−1) | 0.744 | 0.541 | 0.197 | 3.0% | 0.779 | 0.0663 | 0.285 | 0.057 |
| **G4_a** | 三图分工 | **0.524** | 0.149 | (2,−1) | 0.587 | 0.321 | 0.267 | 4.5% | 0.790 | 0.0701 | 0.286 | 0.088 |
| **G4_b** | 三图分工 | 0.683 | 0.303 | (1,−1) | 0.756 | 0.544 | 0.262 | 0.6% | 0.807 | 0.0684 | 0.303 | 0.090 |

参考行（同法测得）：纯灰底 sat 0.054 / R−B −0.018；南禅寺锚图 sat 0.283 / R−B −0.027 / 均值亮 0.437；第三张（晋祠木雕，下文 cand12）sat **0.496** / R−B **0.189** / 均值亮 0.497。

读法：

- **lp 一列**：G2（0.760/0.704）≈ G3（0.720/0.748）≈ F_lock（0.751/0.711）≈ F（0.780/0.701）。六张里五张落在 0.68–0.76 这条旧带上，**没有一张接近 0.85**。换角色词、换保存资产都不动这个数。
- **唯一掉队的 G4_a（0.524，edge 0.149）**：`overlay50` 与差图显示左侧前景石灯被放大并右移、踏跺略加宽、铜炉略放大，整体亮部更亮。三图时结构锁变松，而且松得因 seed 而异（G4_b 0.683 正常）。
- **色调**：G4 两张饱和 0.262–0.267、R−B 0.088–0.090，都高于 G2（0.191–0.233 / 0.061–0.067）、G3（0.197–0.212 / 0.057–0.063）、F_lock（0.201–0.240 / 0.065–0.068）。方向与第三张（cand12：0.496 / 0.189）一致 → **第三张确实把调色往自己那边拉了，拉幅约 +0.03–0.06 饱和**。

---

## 5 三方盲评（`judge_scores.json`、`blind_key.json`、`judge/*.md`）

盲评集：8 张（本轮 6 张 + 上轮 F_lock 2 张作对照），随机编号 B01–B08，seed 20261228，同一份评分标准（1–5，0.5 一档，4.0 = 实拍门槛）。三位评审互不可见、不看 key/指标：Codex（gpt-6.3-astra, effort high, read-only）、Gemini（Antigravity, effort high）、总控。

| 盲号 | 实际 | Codex | Gemini | 总控 | 均值 |
|---|---|---:|---:|---:|---:|
| B01 | G2_official_a | 3.5 | 3.0 | 3.5 | 3.33 |
| B02 | G4_three_a | 4.0 | 3.5 | 3.5 | 3.67 |
| B03 | F_lock_b | 4.0 | 2.5 | 3.5 | 3.33 |
| B04 | G2_official_b | 3.0 | 3.0 | 3.0 | 3.00 |
| B05 | G3_styleasset_a | 3.5 | 3.5 | 3.5 | 3.50 |
| B06 | F_lock_a | 3.0 | 2.5 | 3.0 | 2.83 |
| B07 | G3_styleasset_b | 3.5 | 3.0 | 3.0 | 3.17 |
| B08 | G4_three_b | **4.5** | 3.5 | 3.5 | **3.83** |
| | **本集均值** | 3.625 | 3.063 | 3.313 | 3.33 |

按组（三方均分 / Codex / Gemini / 总控）：

| 组 | 三方均分 | Codex | Gemini | 总控 | 位次（三方 / Codex / Gemini / 总控） |
|---|---:|---:|---:|---:|---|
| **G4 三图** | **3.75** | 4.25 | 3.50 | 3.50 | **1 / 1 / 1 / 1** |
| G3 保存 Style | 3.33 | 3.50 | 3.25 | 3.25 | 2 / 2 / 2 / 2 |
| G2 官方字面 | 3.17 | 3.25 | 3.00 | 3.25 | 3 / 4 / 3 / 2（并列） |
| F_lock 旧结构锁 | 3.08 | 3.50 | 2.50 | 3.25 | 4 / 2 / 4 / 2（并列） |

必须同时读出来的四条：

1. **排序一致但不显著**：三位评审各自把 G4 排第一；但每组只 2 张，组内差（G4 3.67 vs 3.83；F_lock 2.83 vs 3.33）接近甚至大于组间差；Gemini 整场给分偏低（全批最高 3.5），Codex 给分偏高（最高 4.5），跨评审尺度差约 0.5。
2. **4.0 门槛**：整集 8 张里，Codex 给 3 张 ≥4.0（B02 4.0、B03 4.0、B08 4.5），Gemini 0 张，总控 0 张。Gemini 结论原话："这一批尚未真正跨进「实拍（4.0+）」门槛"。
3. **评委的理由与指标不一致**：Gemini 给 G4_b 3.5 的理由是"香烟分层、瓦缝阶角青苔、柔和远山雾气"；Codex 给 4.5 的理由是"瓦沟积垢、石阶磨损、柱漆脱落、铜锈与远山空气透视各自老化"。两张 G4 的共同点是**更软、更暖、烟更明显**，恰好是上一轮评委扣 NB3 分的反面——评审对"柔/暖/有介质"的好感度，可能大于对"清晰/细节密"的好感度。这一点若不控制，后续容易被"柔化+加烟"骗分。
4. **跨轮不可比**：上轮 16 张矩阵里 F 组（CLAY 2904）三方均分 4.03–4.07；本轮 F_lock 只有 3.08。二者提示词不同（LOCK 比 CLAY 多了结构锁段）、盲评集构成不同（上轮 16 张含 D 组全彩等大量明显 CG，本轮 8 张全是 GPT-2.6 且彼此相近），且评审尺度随集漂移。**不能据此说"结构锁让实拍感掉了近 1 分"**，要说得准，得把 F1/F2/F_lock 放同一集重评一次。

---

## 6 角色泄漏分析（用户最关心的问题：第三张会不会抢主体）

| 问题 | 证据 | 结论 |
|---|---|---|
| 第三张有没有把它的**主体**带进来？ | 第三张 = 晋祠木雕龙首斗拱（`inputs/style_ref_jinci_cand12.jpg`，CC BY 2.0, xiquinhosilva，1920×1178）。G4 两张在 100% 放大下逐处核对屋脊/檐口/斗拱/格扇：**没有出现龙首、盘龙、木雕兽头**，屋顶兽吻仍是灰模自带的脊兽轮廓 | **没有抢主体**（本次 2/2） |
| 有没有抢**调色**？ | 见 §4：G4 饱和 0.262–0.267（G2 0.191–0.233、F_lock 0.201–0.240），R−B 0.088–0.090（其余 0.057–0.068），方向与 cand12（0.496 / 0.189）一致；且 G4_a 柱身朱漆明显更艳、地面更亮 | **抢了调色**，约 +0.03–0.06 饱和；正合"风格参考"本意，但说明它比锚图更有话语权 |
| 有没有抢**结构**？ | G4_a lp 0.524（本集最低），前景石灯位移放大；G4_b 0.683 正常 | **两 seed 一稳一飘**，三图时结构更吃 seed |
| 保存式 Style 资产与上传图有无差别？ | G3 的 `inputImages` 2 张（灰模 + 资产内原图）；lp、饱和、盲评与 G2 差在噪声内（3.33 vs 3.17，差 0.17 ≈ 半个评委档位） | **功能等价**；`style:<id>` 只是管理便利，不构成"官方风格槽" |

补充：G4 的第三张选的是"暖、艳、有强主体"的实拍（因为它同时带一个强主体才测得出抢不抢主体）；它把画面往高饱和拉的方向与我们的目标（低饱和、自然影调）相反，所以**它不是一个可以直接进生产的风格参考**，只完成了"角色分工机制"这一项验证。

---

## 7 裁定

1. **当前不要为"风格参考"换模型、也不要为"官方字面写法"改提示词**：G2/G3 证明两者都不改变 i2i 的低频继承，lp 依旧 0.70–0.76。
2. **三图分工可以列为"待复验候选"，不作为既定管线**：本轮三评审一致把它排第一，但它同时带来两件代价——调色被第三张拉走、结构锁因 seed 而飘（G4_a 0.524）。若继续，必须配 50% 叠图逐张验收（叠图人工否决权优于 lp 数字）。
3. **风格图的选择标准（若继续 G4 路线）**：自摄/自有版权、低饱和、无强主体（不要建筑、不要雕塑、不要人物特写）、带真实胶片颗粒与讨喜的影调；不要再用他人的古建照片。
4. **结构保真仍是硬约束**：三图组与两图组的 lp 都没到 0.85；G4_a 掉到 0.524 说明"多图=更稳"不成立。若走 G4，结构加固词（F_lock 的 GEOMETRY LOCK 段，4,298 字版）应合并进三图提示词再测。
5. **盲评方法本身要修订**：同轮无 F1/F2 基准、每组仅 2 seed、Codex 与 Gemini 尺度差 0.5；下一轮盲评应固定"锚定样张"（把上轮 F1 放进去做标尺）并把每组扩到 ≥3 seed，否则 0.3–0.6 的差读不出。
6. **未做的**：`CLAY_OVERCAST` 阴天锚未跑；去重灰模底（`dedup_daylight_middle.png`）至今**从未进过模型**；SDXL/FLUX 本地路线未动（缺权重）；4K/8K 未测。上轮遗留的 `S05-C07-P3` 12.5″ 超 D4 指引仍待 D4 裁定；07-乙1 陈设结论不变。

---

## 8 待批（未动手）

| 选项 | 内容 | 成本 |
|---|---|---|
| H1 | 0 cr 盲评基准校准：把 F1、F2、F_lock 与 G2–G4 共 10 张放同一集重评（三位评审） | 0 |
| H2 | G4 合并 LOCK 结构锁段后复验：3 图 + GEOMETRY LOCK（2,904→4,298 字榜），2 张 | ~100 cr |
| H3 | 换一张自有/低饱和无强主体风格图，G4 复验 2 张 | ~100 cr |
| H4 | 三图 = 去重灰模底 + 窄锚 + 现有 `character` 句柄（张生/莺莺/红娘）植人 2 张 | ~100 cr |
| H5 | 去重灰模底首进模型（两图，G2 提示词），2 张 | ~92 cr |
| 暂缓 | SDXL/FLUX Depth+IP-Adapter（需另下多 GB 权重） | 另批 |

---

## 9 产物清单

- `_ledger/_tools/d1_run_gpt26_role_ab.py`（G1 提示词组装 + G2/G3/G4 提交，含禁词审计与余额快照）
- `_ledger/_tools/d1_eval_gpt26_role_ab.py`（指标 + 50% 叠图 + 差图 + 对照联系表）
- `_ledger/_tools/run_gpt26_role_ab_blind_judge.py`（Codex / Gemini 盲评）
- `raw_research_20261228_gpt26_role_ab/prompts/`：`G2_official.txt`、`G3_styleasset.txt`、`G4_three.txt`、`G1_notes.txt`、`G1_diff_CLAY_vs_official.txt`
- 输出：`outputs/{G2_official,G3_styleasset,G4_three}_{a,b}.png` + `_prev.jpg` + `_overlay50.jpg` + `_diffx4.jpg`
- 对照：`CONTACT_role_ab.jpg`（F1 / F_lock_a / G2 / G3 / G4 八格）、`cmp/crops100_pct_B02_B05_B06_B08.jpg`、`cmp/G4_three_a_roofzoom.jpg`
- 数据：`metrics_role_ab.json`、`tone_compare.json`、`judge_scores.json`、`blind_key.json`、`openart_run_log.json`、`style_asset.json`
- 盲评：`blind/B01–B08.jpg`、`judge/prompt_shared.md`、`judge/codex_blind_report.md`、`judge/gemini_blind_report.md`
- 输入：`inputs/style_ref_jinci_cand12.jpg`、`inputs/style_ref_meta.json`（Wikimedia Commons《Jinci Temple 74148-Taiyuan》，CC BY 2.0，xiquinhosilva；仅方法验证，不进生产）

零越权：未改 `approved/`、`shots/`、源 3D 工程 `temple_scene.blend`、既有 16 张矩阵与 F_lock 2 张成图、任何既有表/锁/冻结锚与 manifest。
