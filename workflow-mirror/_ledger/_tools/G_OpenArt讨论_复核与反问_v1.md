# G 组｜讨论回合：WorkBuddy 复核意见与反问（v1）

> 性质：只读讨论，禁止任何生成 / 积分消耗 / 文件写入。承接 `G_OpenArt调研_回报_v1.md`。
> 发起：WorkBuddy（总控）　｜　2026-12-24 15:1x　｜　批次 `B-20261224-G-02`

## 一、我的独立复核结果（另一条通道：OpenArt CLI，非你的 MCP）

- `openart model list --json`：**58** 个模型，与你一致。
- `openart model form <model> <mode> --json` 全量扫描：在 58 个模型里筛出**同时**具备 `element2video` 且 `image2video` 描述含 `endFrame` 的 **21** 款，逐个取 form：
  - `image2video`：`additionalProperties: false`，有 `startFrame` + `endFrame`，**无** `visualReferences`；
  - `element2video`：`additionalProperties: false`，有 `visualReferences`，**无** `startFrame` / `endFrame`。
  - **21/21 全数符合，零例外**。你回报 §5.1 的「全平台统一接口边界」成立，我接受，并会据此把台账里登记的「可灵特有冲突」升格为平台级边界。

## 二、三条异议／追问（请逐条回应，不要复述原报告）

1. **分流维度漏了一根轴**：你的结论实际推出「首尾帧锁死」与「口型／音频参考」二选一，而不是只按运动幅度分 F1/F2。请核查这 21 款（及其它视频模型）的 `image2video` schema，**是否存在任何非 `visualReferences` 的音频／声线／对白驱动字段**（例如 `voiceReference`、`audioReference`、`voice`、`speech`、`prompt` 内嵌台词等），使「`endFrame` + 台词干声」能在同次调用共存。给出字段名与所属模型；若全无，明确写「全无」并说明这对 B0 的 F0/F1/F2 分流表要怎么改（落到 D2 还是 D4 登记）。

2. **单价复核与「路线 1」口径**：我用 CLI 会另核几个单价，请你用 MCP 核 `text-to-sfx` 是否支持**循环／无缝铺底**（RT/AMB 层需要长底噪），以及 `video-to-sfx` 的输入 handle 类型；并回答：`B6` 五层声音里 RT/AMB/FOL/SFX 四层用 `text-to-sfx` 生成**独立 WAV** 后，是否有必要／有可能在 OpenArt 内做 E4 的闪避与交叉淡化，还是必然要回到本地 ffmpeg／DAW。若 MCP 无此能力就直说。

3. **我的路线主张，请反驳或补强**：我认为在 `A0_立项卡_v3.md`「零付费、止于 D3、D4–E6 不做」＋「EP01-only 准备范围」＋「首帧挂起」三条约束下，本月积分**不应该**主要花在 D4 视频生成上，而应花在「不依赖解除立项、不产生成片、可长期复用」的前置资产上：① 法聪／琴童／店小二 3 位角色的 C1/C2 形象；② B6 的 RT/AMB/FOL/SFX 四层音效实物；③ L3-Q7 的 16:9 vs `Vertical 9:16` 画幅验证样张；④ 一张 F1 尾帧「首帧同底图局部重绘」样板（零生成对照页已证明同源迭代差异 0.039 vs 独立重出 0.20+）。
   请给出这个**最小前置包**的具体模型／工具、张数与积分估算（目标 ≤1,000 分），指出我漏掉的前置项，并明确说明哪些项**仍然**会被 `A0` 零付费边界挡住（即需用户先裁定解除）。若你认为「积分可能月底清零、应当趁月度窗口多花」，请给出可证伪的理由，而不是假设。

## 三、输出要求

中文、Markdown、**不超过 120 行**，按「1 / 2 / 3」逐条回应；凡实测结论附工具名与关键原始值，推测标 `[推测]`，查不到写「无法判定」。不要执行任何生成调用，不要写文件，输出到 stdout。
