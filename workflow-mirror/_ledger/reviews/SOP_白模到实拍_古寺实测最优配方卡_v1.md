---
approved_by: null
version: v1
date: 2026-12-29
---

# 配方卡 · 白模 → 实拍（古寺 3D 资产实测最优路线）

> 来源：把 2026-12-28 三份裁定里散落的「做法」压成一页，供复用。三份原文（均未改动）：
> ① `白模到实拍_三方联网调研汇总_总控裁定_v1.md`（方法论、§4 可执行蓝图、提示词骨架）
> ② `白模到实拍_全方法实测16张_总控评分与裁定_v1.md`（A–H 八组 16 张实测与分数、§9 勘误）
> ③ `白模到实拍_P0去重复与结构加固复验_总控裁定_v1.md`（3D 去重复、F 路结构加固、材质 bug 修复）
> 原始产物：`raw_research_20261228_temple_clay_ab/`（16 张＋锚＋白模底＋盲评）、`raw_research_20261228_clay_dedup/`（去重复底＋F_lock 2 张）。

## 0 一句话配方

**中性灰白模（单太阳＋物理天空，关掉一切自发光）定几何与光向 → 真实古建实拍照片定材质/光/介质 → 「可核对的物理事实」提示词 → `gpt-image-2-6-sunburst` image2image（1K high、`autoEnhancePrompt:false`）→ 每方案 ≥2 seeds → 50% 叠图验收 → 后期只做克制颗粒。**

- 实拍分（三方盲评均值，4.0 为门槛）：**F 路 4.03–4.07**（白模路线唯一过线）；代价是结构被重画（低频相关 0.70–0.78、边缘 0.24–0.25）。
- **不是白模路线但最像实拍**：E 路「实拍照片作底 + 编辑」**4.47–4.93**（几何 0 漂移，但建筑形态就是那张真殿，不能复刻自定场景）。

## 1 实测分数一览（16 张，同灰模/同锚/同提示词的变量对照）

| 组 | 做法 | 模型 | 三方均值 | 结构（lp／edge） | 判 |
|---|---|---|---:|---|---|
| **E** | 实拍照片作底 + 编辑（换季/加人/加烟） | NB3 | **4.47–4.93** | 相位 (0,0)、edge 0.93 | 唯一三方都当「几乎实拍」；不可复刻自定场景 |
| **F** | 灰白模 + 实拍锚 | **gpt-image-2-6-sunburst** | **4.03–4.07** | lp 0.70–0.78 ／ edge 0.24–0.25 | **白模最优**；实拍感 4.0，结构漂 |
| **G** | 灰白模 + 实拍锚 | **byte-plus-seedream-5-pro** | 3.73–3.77 | lp 0.89–0.90 ／ edge 0.42–0.47 | 光比最像真实相机；结构明显比 F 稳；实拍差半步 |
| A | 灰白模单图 + 新提示词 | nano-banana-3 | 3.33–3.53 | lp 0.88–0.89 ／ edge 0.65–0.69 | NB3 天花板；加锚无增量（B 3.30–3.33） |
| C/H | 材料分区 + 锚（1K／2K） | NB3 | 3.07–3.10 ／ 2.83–2.90 | — | **证据失效**（底图材质替换 bug，见下）；2K 不升反降 |
| D | 彩色 Cycles 成图 + 实拍锚 | NB3 | 2.13–2.50 | 相位偏 7–8 px | **确认失败**：彩色 CG 源会把 CG 先验带进来 |

> 勘误（16 张报告 §9）：`CLAY_PARTITION` 底因共享网格槽位 bug，2,752/2,787 物体被刷成墙色，C/H 结论须在修正后的 `dedup_partition_middle.png` 上重测（未做）。A/B/F/G 不受影响。
> F 路结构加固（`F_lock`）：提示词从 2,904 字加到 4,298 字逐件锁 + 50% 叠图自检，lp 0.751/0.711，与旧 F 均值 0.740 持平——**加锁到边际，结构漂移不是措辞问题**。

## 2 配方步骤（F 路，可直接照做）

1. **白模底（3D 端，0 credits）**：单一 Principled BSDF，`Base Color #B8B8B8`、`Roughness 0.80–0.95`、`Specular IOR Level 0.15–0.30`、Metallic 0；**只用一盏 Sun**（角直径 0.5°–1.5°、高度 25–40°、方位 50–80°）＋ Nishita/物理天空；**关掉全部灯笼/石灯/格扇透光/彩色灯/补光**；AO 靠自然 GI（要叠 ≤25%）；Cycles 32–64 spp + OIDN；AgX 中性/Low，曝光 0，直方图 10–90%；16:9 PNG sRGB，2560×1440（最低 2048×1152）。实测底：`CLAY_DAYLIGHT`（lum 0.397、暗部 2.2%、p99 0.859、饱和 0.054）。
2. **资产清理**：卡通资产（纸片树、锯齿远山、圆眼脊兽、苔球）先删/换；重复构件做去重复（`temple_clay_dedup.py`：瓦当 278→6 变体＋自转 ±20°、斗栱 30→5、望柱 16→5、灯笼 16→4、石灯 6→4、槅扇逐间歪斜、松簇/杏叶逐簇抖动；0 credits、约 81 s/底；**尚未经图像模型验证**）。
3. **实拍锚（0 credits，人工挑）**：真实古寺外景，自然光、**光向/天气与白模太阳同向**，裁成与白模**完全同比例同尺寸**（16:9，如 3648×2052）；无人物占主体、无现代设施、无 HDR/滤镜/AI 增强；**须自有或可商用授权**（实测用的是 Wikimedia Commons 南禅寺 CC BY-SA 3.0，仅作验证）。
4. **提示词**：以 `prompts/` 里 F 组原文为母本（如 `raw_research_20261228_temple_clay_ab/prompts/F1_gpt26_clay_anchor_a.txt`，约 2,904 字；加锁版 `raw_research_20261228_clay_dedup/prompts/F_lock.txt` 4,298 字）。结构：`REFERENCE ROLES`（Image 1 = spatial/architectural blueprint，灰色是几何占位；Image 2 = 只给材料/光/介质；冲突保 Image 1；50% 叠图无重影）→ `SCENE, LIGHT AND MATERIAL HISTORY`（可核对的单一太阳方向、明暗、每种材质的「经历」：瓦、木、石、铜、灯、枝叶）→ 末尾光学行（35mm 胶片、老球面定焦、T4、高光滚降、自然暗部、轻色散、有机颗粒、轻光晕、未修片）。**不要写** `ignore clay / no CGI / 3D render` 否定句（改正面替换句）；**删** `hyperrealistic / 8k / masterpiece / cinematic lighting / unreal engine` 等空词。
5. **通道参数**：`gpt-image-2-6-sunburst` `image2image`，**1K high**（1792×1008），`16:9`，`autoEnhancePrompt:false`，`imageCount:1`；每方案 2 seeds 起；**实测成本 34–46 credits/张**（16 张批记 34/张；P0 实测 46/张，差 12 未核实）。
6. **验收（先写死再看图）**：50% 叠图无重影、相位 (0,0)（F 可容忍 ±1）；低频相关 ≥0.85（F 达不到）、关键点人工核（柱/阶/炉/灯挂点/槅扇分间）；三方盲评 ≥4.0 且无一方 <3.5；p99 ≥0.93、暗部 ≥12%、饱和 ≤0.33（F 只过饱和项 0.23–0.24）。
7. **后期**：只做克制（L1 颗粒/halation/色散），不救底；F_lock 尚未叠颗粒实测。

**G 路（要结构稳些）**：同底同锚同提示词，模型换 `byte-plus-seedream-5-pro`（1K，约 30 credits/张）→ 3.73–3.77，lp 0.89–0.90，光比/暗部最健康（暗部 22.7–26.5%、p99 0.90–0.91）。
**E 路（要绝对实拍、且场景不必复刻）**：直接拿真实古建照片作底，用编辑模型只做局部增改（换季/加人/加烟），4.47–4.93；风险点是人物投影方向/长度须与太阳一致（E2 曾被指出僧影偏短）。

## 3 已停用 / 已知无效

- 彩色 Cycles 成图（带 AgX/自发光/灯笼）作 Image 1 → 必出 CG 味（D 组 2.13–2.50）；**正式停用**。
- 在 NB3 上「加实拍锚」（B vs A 无增量）；NB3 上 2K（H 2.87 更差）；提示词继续加锁想拉回结构（F_lock 无收益）。
- 白模保留重复构件（瓦当/斗栱/望柱/栏杆/格扇阵列）→ 14/14 张都被至少一方点名，是共同天花板；先做 3D 去重复，再进模型。

## 4 未做 / 下一步（均需另批）

| 项 | 作用 | 预估 |
|---|---|---:|
| 去重复底（`dedup_daylight_middle.png`）+ 锚 → GPT-2.6 或 NB3 各 2 张 | 验证去重复是否降「印花/阵列」感 | ~92 / ~60 credits |
| 真分区底（`dedup_partition_middle.png`）+ 锚 → NB3 2 张 | 补回 C 路被 bug 作废的对比 | ~60 credits |
| F_lock_a/b 补三方盲评；F_lock 叠 L1 颗粒 | 给加固版可比实拍分、看后期增量 | 0 |
| 结构回贴：GPT 出实拍材质 + 底图结构约束再合成 | 破解「4.0 实拍 vs 保结构」跷跷板 | 视方案 |
| E 路可用性：实拍底试加悬灯/石灯/人物近景 | 若主镜头不必严格复刻场景，E 路最像实拍 | ~60 credits |
| SDXL/FLUX Depth+IP-Adapter 后备 | 三家证据级别最高，需下权重数 GB | 另批 |

## 5 文件索引

- 白模底：`raw_research_20261228_temple_clay_ab/bases/clay_daylight_middle.png`（及 `dedup/` 下 `dedup_daylight_middle.png`、`dedup_partition_middle.png`）
- 锚：`.../inputs/anchor_nanchan_16x9.jpg`（CC BY-SA 3.0，仅验证）
- 成图：`.../temple_clay_ab/outputs/{A1…H2}`、`.../clay_dedup/outputs/F_lock_{a,b}.png`；联板 `CONTACT_clayAB_part1/2.jpg`、`CONTACT_P0_F_lock_vs_F_old.jpg`
- 提示词：`.../temple_clay_ab/prompts/*.txt`（16 份）、`.../clay_dedup/prompts/F_lock.txt`
- 脚本：`_ledger/_tools/d1_run_temple_clay_ab.py`、`d1_eval_temple_clay_ab.py`、`d1_run_clay_dedup_f_lock.py`、`d1_eval_clay_dedup_f_lock.py`；白模 `reviews/raw_research_20261228_temple_clay_ab/temple_clay_bases.py`、`reviews/raw_research_20261228_clay_dedup/temple_clay_dedup.py`
- 台账：`B-20261228-Temple3D-ClayAB-01`、`B-20261228-Temple3D-ClayDedup-Lock-01`、`B-20261228-WhiteModelRealismWebResearch-01`
- 本卡不替代上述裁定；冲突以裁定为准。
