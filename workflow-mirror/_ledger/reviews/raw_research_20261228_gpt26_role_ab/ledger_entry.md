### 批次 B-20261228-GPTImage2RoleAB-01（2026-12-28 18:56–19:20，6 生成，GPT Image 2.6 参考图角色 G1–G4）

| 字段 | 值 |
|---|---|
| `batch` | B-20261228-GPTImage2RoleAB-01（用户指令："这几项都做吧"，即上批待批的 G1–G4） |
| `channel` / `model` | 单一通道 `gpt-image-2-6-sunburst` / `image2image` / 1K / high / 16:9 / png / `autoEnhancePrompt: false` / `lockAspectRatio: true`；全批未换道，未改参 |
| `count` / `cost` | 6 张（G2 ×2、G3 ×2、G4 ×2）；G2 46+46、G3 46+46、G4 50+50 = **284 credits**；余额 22,896 → **22,612**；串行 6 分 27 秒，单张 51–65 s；另建 OpenArt Style 资产 1 个（免费） |
| `inputs` | 底图 `raw_research_20261228_temple_clay_ab/bases/clay_daylight_middle.png`（纯灰 `CLAY_DAYLIGHT`，与 F/F_lock 同底）；锚图 `inputs/anchor_nanchan_16x9.jpg`（CC BY-SA 3.0, Zeus1234，仅方法验证）；第三张 `raw_research_20261228_gpt26_role_ab/inputs/style_ref_jinci_cand12.jpg`（Wikimedia Commons《Jinci Temple 74148-Taiyuan》，CC BY 2.0, xiquinhosilva，仅方法验证） |
| `prompts` | G1 = 官方字面候选词 `prompts/G2_official.txt`（3,241 字，sha256 `7982e3b70ad3`，禁词审计通过；与现行 CLAY 2,904 字只差 REFERENCE ROLES 与 Image 2 角色句，见 `G1_diff_CLAY_vs_official.txt`）；G3 = 3,269 字（`G3_styleasset.txt`，唯一区别是 `@Nanchan Anchor Film Look` 提及）；G4 = 3,697 字（`G4_three.txt`：Image 1 主体/布局、Image 2 只给材质与太阳方向、Image 3 只给调色反差颗粒，含冲突优先级与 50% 叠图自查） |
| `asset` | OpenArt Style `Nanchan Anchor Film Look`（`style:KlI96sYIXS38r7ZPVHB9`，completed，1 张图 = 锚图），留在账号内；G3 的 `inputImages` 回执显示第 2 张解析为该资产原图，**保存资产没有落空** |
| `metrics` | lp（对灰模底，目标 ≥0.85）：G2 0.760/0.704、G3 0.720/0.748、G4 **0.524**/0.683；对照 F_lock 0.751/0.711、F1/F2 0.780/0.701 → 六张五张仍在 0.68–0.76 旧带，无一达 0.85。G4_a 为本集最低（前景石灯位移放大，相位 (2,−1)，edge 0.149）。色调：G4 饱和 0.262–0.267、R−B 0.088–0.090，均高于 G2 0.191–0.233、G3 0.197–0.212、F_lock 0.201–0.240（第三张 cand12 为 0.496/0.189）→ 第三张把调色拉向自己 |
| `blind` | 8 张（G2/G3/G4 六张 + F_lock 两张对照）随机编号 B01–B08，三方互不可见：Codex 3.625、Gemini 3.063、总控 3.313，全集 3.33。按组三方均分：**G4 3.75**（4.25/3.50/3.50）、G3 3.33、G2 3.17、F_lock 3.08；三位评审各自都把 G4 排第一；最高单张 B08=`G4_three_b`（Codex 4.5 / Gemini 3.5 / 总控 3.5，均值 3.83）；≥4.0 者仅 Codex 给 3 张、Gemini 与总控 0 张 |
| `leak` | 第三张主体（木雕龙首）**未进入**屋顶/斗拱/格扇（100% 放大逐处核对，0/2 泄漏）；抢的是调色（见 `metrics`）；三图时结构锁变松且因 seed 而异（G4_a 0.524 vs G4_b 0.683） |
| `caveats` | 每组仅 2 seed；评审间尺度差约 0.5；跨轮不可比（上轮 F 组 4.03–4.07，本轮 F_lock 仅 3.08，提示词、盲评集构成与评审尺度都不同）；评审似乎偏好"更软、更暖、烟更明显"，G4 两张恰好如此，需防"柔化+加烟"骗分 |
| `discussion` | `_ledger/reviews/GPTImage2参考图角色_G1-G4实测_总控评分与裁定_v1.md`；产物 `raw_research_20261228_gpt26_role_ab/{prompts,outputs,blind,judge,cmp}/`、`metrics_role_ab.json`、`tone_compare.json`、`judge_scores.json`、`blind_key.json`、`openart_run_log.json`、`style_asset.json`；脚本 `_tools/d1_run_gpt26_role_ab.py`、`_tools/d1_eval_gpt26_role_ab.py`、`_tools/run_gpt26_role_ab_blind_judge.py` |
| `verdict` | ① 官方字面写法（G2）与保存 Style 资产（G3）均无增益，不为"风格参考"换词换模型；② 三图分工（G4）是本次唯一三评审同时排第一的方案，但仅方向性信号，且有"调色被拉走 + 结构吃 seed"两项代价；③ 风格图只可用自有/低饱和/无强主体素材，并配 50% 叠图逐张否决权；④ 盲评方法需加锚定样张与 ≥3 seed |
| `proposed_next` | 待批、不擅自动手：H1 0 cr 盲评基准校准（F1/F2/F_lock/G2–G4 共 10 张同集重评）；H2 G4 合并 GEOMETRY LOCK 段复验 2 张（~100 cr）；H3 换低饱和无强主体风格图复验 2 张（~100 cr）；H4 三图=去重灰模底+窄锚+现有 character 句柄植入人物 2 张（~100 cr）；H5 去重灰模底首进模型 2 张（~92 cr） |
| `approved_by` | **null（方法验证成图，未进生产；6 张新图 `approved_by: null`）** |

完整报告 `_ledger/reviews/GPTImage2参考图角色_G1-G4实测_总控评分与裁定_v1.md`。零越权：未改 `approved/`、`shots/`、源 3D 工程 `temple_scene.blend`、既有 16 张矩阵与 F_lock 2 张成图及分数、任何既有表/锁/冻结锚与 manifest。
