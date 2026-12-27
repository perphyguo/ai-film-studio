# EP01 S01-C03b-P1 表演与叙事设计 + 四组最小 A/B 测试包 v1

日期：2026-12-27｜性质：**0 额度设计文档**，`approved_by: null`，未改任何受保护目录、冻结锚或既有提示词包。
依据：`EP01_白模一致性与内容丰富性_Codex与Gemini联合讨论汇总_v1.md` §5–§7；`EP01_S01_场景事实表_v1.md`；`D3_提示词包_S01重构_v2.md` §1.2。

## 1 新增门禁：表演与叙事验收字段

> 「白模越准确，越要保证它所准确表达的内容本身值得拍。」——Codex 报告 §6

| 字段 | S01-C03b-P1 定稿值 |
|---|---|
| 本镜具体事件 | 老夫人画外介绍红娘与欢郎时，廊下两人并非呆候，而是有生活气息的短暂互动：红娘替欢郎整理衣领并低语叮咛，欢郎坐/靠矮木凳仰头回望回应 |
| 主动人物 | 红娘（俯身、双手扶肩与衣领、低语带笑） |
| 回应人物 | 欢郎（坐/靠凳、抬头回望、略扬唇角、手按身旁麻布包袱） |
| 身体动作 | 红娘上身前倾约 20–25°，双肘微屈、双手落在欢郎肩与领口；欢郎重心坐稳木凳、脊背微挺、下巴抬起 15–20° 看向红娘 |
| 视线 | 红娘视线落在欢郎衣领/眼；欢郎视线回望红娘；**两人均不看镜头** |
| 接触 | 红娘双手 ↔ 欢郎肩/衣领；欢郎臀/腿 ↔ 木凳；包袱 ↔ 地面/凳脚旁 |
| 情绪变化 | 画外 VO 提到两人名字时，从「安静等候」转为「被点名后的亲昵叮咛与少年不好意思的笑」 |
| 允许自由发挥细节 | 袖口自然垂坠、衣领折痕、麻布包袱褶皱、白梨花枝花簇疏密、砖缝与窗格光斑的边缘柔度、廊柱前景虚实 |
| 静音无字幕缩略图判据 | 缩到 320×180 且静音无字幕时，一眼能读出「年长侍女正俯身给坐着的少年整理衣领、少年仰头回望并带笑」；若只读出「两人各站一处等门」，判不合格 |

## 2 四组共用硬事实与禁区

- **场景**：崔寓正厅门外廊下（外景/半室外），非寺内大回廊；朱红廊柱、浅色大方石砖、深木门框与敞开双扇、白墙、单晨光自右上斜射（az150°/alt35°），透明暖灰阴影、高调曝光。
- **人物**：红娘 1.56 m（珊瑚橘短襦＋象牙白领＋象牙长裙＋双丫髻）；欢郎 1.50 m、约 13 岁少年（深竹青交领短褐＋深青细边＋扁小紧实小髻，非缩小版成人）。
- **中尺度道具**：矮木凳、麻布包袱、白梨花枝；廊柱前景纵深。
- **离厅黑名单**：NO golden swags、NO four-panel floral screen、NO striped woven rug、NO earth-red dado、NO tea table、NO celadon teacup、NO wax seal、NO kraft envelope、NO candles or open flames。
- **叙事红线**：正厅门内必须空；本镜只有红娘与欢郎两人（莺莺正脸留给 C14）；不得出现文字/字幕/水印；不得立正/证件照站姿/两人分离呆立。

## 3 四组最小 A/B 输入矩阵

四组共用**同一生动剧情目标**，只改变参考图与特写策略。所有组 16:9、1K（或 1344×756 对齐）、单帧首帧，不投视频额度。

| 组 | 参考输入 | 验证目标 | 通道 |
|---|---|---|---|
| A | `CROP-S01-Corridor_clean_v2.jpg` + `联卡_红娘_欢郎_v1.jpg`（2 图） | 仅改肯定句互动 Prompt，修 Prompt 单独能解决多少 | 待定（见 §5） |
| B | `WM2_C03b_P1_pose1_pure.png` + `CROP-S01-Corridor_clean_v2.jpg` + `联卡_红娘_欢郎_v1.jpg`（3 图） | GPT-6.3 精细光影互动素模的净收益 | 待定 |
| C | B 组 3 图 + 去构图化细节裁片（4 图） | 设想 B「白模定框架 + 细节图定细节」净增益还是劫持 | API（`gemini-nano-banana-3`，`thinkingLevel=HIGH`） |
| D | `WM2_C03b_P1_25D_hybrid_pose1.png` + `联卡_红娘_欢郎_v1.jpg`（2 图） | 2.5D 混合底图能否消除跨图冲突并兼容 ≤3 图通道 | 待定 |

### A 组肯定句互动 Prompt 草案（替换 D3 v2 §1.2 的防守型措辞）

> One camera setup in the covered veranda immediately outside the matriarch's main hall, morning. Image 1 fixes the vermilion timber columns, pale square stone paving, deep corridor perspective and the single warm morning sun raking from upper left with shadows falling to the lower right (verified against the authoritative corridor crop; solar azimuth 285°, altitude 35°); reproduce its architecture and light, not its empty state. Image 2 supplies identity and costume colour only, never its stiff frontal posing.
>
> In the foreground left third, the young maid Hongniang (coral-orange short jacket with ivory collar trim, ivory skirt, twin hair buns tied with red ribbons) leans forward about twenty degrees beside a low wooden stool, both hands gently steadying the shoulder and smoothing the collar of the boy servant Huanlang (deep bamboo-green fine short robe with dark teal edging, narrow sleeves, one small tight topknot, about thirteen). Huanlang sits / leans on the low stool, chin lifted, head turned up to meet Hongniang's gaze with a shy pleased smile; one hand rests on a linen bundle beside the stool. A sprig of white pear blossom lies near the bundle. A vermilion veranda column frames one side of the foreground for depth without covering their hands.
>
> FRAMING LOCK: horizontal 16:9, 28mm, locked camera aligned with Image 1's corridor axis, warm transparent high-key daylight with crisp contact shadows under the stool, feet and hands. The hall doorway behind them stays empty. Exactly two people, both outside the hall. Their interaction reads clearly even in a small silent thumbnail: a maid leaning in to adjust a seated boy's collar while he looks up at her. Neither looks into the lens.
>
> AUTHORITY PRIORITY: (1) Image 1 = camera / architecture / light-direction authority; (2) frozen S01 scene fact table + bright02 style lock = physical fact authority; (3) Image 2 = identity / colour reference only; (4) words = moment and action. No golden swags, no four-panel floral screen, no striped woven rug, no earth-red dado, no tea table, no celadon teacup, no candles or open flames, no text, no subtitles, no watermark.
>
> Horizontal 16:9 live-action Tang-era Chinese historical cinema film still, shot on 35mm daylight colour negative film lab scan (Kodak Vision3 250D aesthetic), luminous theatrical period film look, not 3D render, not digital illustration, no colour-coded puppet, no white-model wall.

## 4 评分表（5 维 × 5 分 = 25）

| 维度 | 1 分 | 3 分 | 5 分 |
|---|---|---|---|
| 一致性 | 串场/建筑或光向冲突 | 基本同源但有 1 处偏差 | 廊柱/方砖/门框/光向与锚完全一致 |
| 姿态生动 | 呆立分离 | 有互动但接触或视线虚 | 俯身—扶领—仰头回望闭环清晰、重心可信 |
| 生活细节 | 空荡 | 有 1–2 件道具 | 木凳/包袱/梨花/衣领细节自然且服务于动作 |
| 光向阴影 | 光向错误或平光 | 方向对但接触阴影弱 | 右上单晨光、透明暖灰影、凳脚/手/足接触影落实 |
| 身份稳定 | 服色/年龄漂移 | 一人接近联卡 | 红娘 1.56 m 双丫髻珊瑚橘、欢郎 1.50 m 少年竹青短褐均与联卡一致 |

**否决红线（任一触发即淘汰）**：正厅内陈设串入廊下 / 门内有人在 / 第三人物或莺莺正脸入画 / 光向反了 / 文字水印 / 明显 3D 白模墙或色码假人外观。

**晋级判据**：单组 ≥21/25 且 0 否决红线。
**定型判据**：D 组 ≥21 且与 C 组差 ≤1 → 定型 D；C 组需总分 ≥22 且「姿态生动 + 生活细节」较 B/D 合计高 ≥1.5 才批准关键主镜启用 4 图 API 路线。

## 5 通道纪律与当前状态

- 内置 `image-generator` 硬上限 3 图；API `gemini-nano-banana-3` 支持 ≤14 图与 `thinkingLevel=HIGH`。
- **禁止半批跨通道混用**（同一轮 A/B 不得部分走内置、部分走 API）。
- 截至 2026-12-27 22:30，内置配额锁约至 **12-28 11:10**，故当前只有两条合规选择：
  1. **整批统一 API**（A/B/C/D 全部走 API，立即执行，消耗少量 API 额度）；
  2. **等内置恢复**（12-28 11:10 后先跑 ≤3 图的 A/B/D，再单独统一 API 跑 C）。
- 执行前须由用户明确选择其一；本包不自行发起任何生成。
