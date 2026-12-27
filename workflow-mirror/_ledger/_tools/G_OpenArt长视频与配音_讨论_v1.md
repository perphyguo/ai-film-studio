# G 组｜讨论回合：Wan 长视频与配音的复核与反问（v1）

> 性质：只读讨论，禁止任何生成 / 积分消耗 / 写文件。承接 `G_OpenArt长视频与配音_回报_v1.md`（批次 `B-20261224-G-03`）。
> 发起：WorkBuddy 总控　｜　批次 `B-20261224-G-04`　｜　2026-12-24 18:5x

## 一、总控的独立复核（OpenArt CLI，非你的 MCP）

- `model list --json`：`wan3-0` / `happywan` / `wan2-7` 三个 Wan 视频模型＋`wan2-7-image`；`wan3-0` 官方描述原文含 `Alibaba's newest Wan: native 30s in a single pass`，`happywan` 含 `2-45s`、`720p default: 90 credits per second, 480p is half, 1080p double`（与你报的 45/90/180 一致）。
- `model form wan3-0 element2video --json`：`visualReferences maxItems 20`，item 5 种（`image/character/element/video/audio`）；`character.voice: boolean`；`audio.audioRole` 枚举 = `[voice_reference, background, sound_effect, generic]`；`audio: boolean` 默认 true；`duration` = `anyOf: [-1, 2..30]`。与你的表一致。
- `model cost wan3-0 image2video --json` 默认档 = 480p/5s/std 100 分（20/s），与你报的 480p std 20/s 一致。
- 结论：你的 A 部分核心数字复核通过。

## 二、四条质疑／追问（逐条回应，不要复述原报告）

1. **「为什么首选 wan3-0」的反例**：按你自己的实测表，同是 30s / 1080p：`magi-2` = **1,800** 分（便宜 25%，且有 5 音频参考/含对白），`wan3-0` = 2,400 分；45s 档 `kling-4-5-preview` 5,850、`happywan` 8,100；60s 档 `pixverseV7` 7,200。请用你实测的数字给一个**长镜头专用横向判定**（价格/秒、最长秒、首尾帧、参考图上限、音频参考、是否 4K/2K、有无低清草稿/升级档），说明 wan3-0 到底强在哪（是 Wan 的运镜/长镜头连贯性/中文口型还是别的？若官方描述无此证据就明说「无证据」），并回答：**若只做 1 条 30s 长镜头，选 wan3-0 还是 magi-2**，理由。
   - 另：`wan3-0` 没有 draft 档，480p 30s = 600 分，能否当「长镜头试跑档」？它有没有类似 seedance 2.5 Draft 的「事后升级 1080p」通道？请查 `openart_model_form_get`/`openart_creation_get` 是否有 upgrade/refund 机制。
2. **`duration: -1` 的语义**：你给的成本 1,200（720p std）等同 30s。请说清：是否有官方字段说明 `-1` = auto/按输入素材长度？若 schema/描述都没有，就写「无法判定」，不要当成已证实。
3. **配音三问**（同意「无独立 TTS、不换干声」的结论，只问下一步）：
   （a）走 `voice_reference` 路线时，怎么保证**逐字台词**？`wan3-0` / `seedance-2-6` 的 `prompt` 是否被官方描述为支持引号台词、或支持时间码分段？若不保证逐字，那这条路线只适合「不需要逐字对台的」镜头，还是也适合 EP01 的对白镜头？请给可操作口径。
   （b）同一问题的**纯原生对白**候选里（`veo3-1`、`seedance-2-6`、`kling-4-omni`、`wan3-0`、`magi-2`），官方描述里谁写了中文对白/口型/多语种？谁有「最不容易念错」的机制（如 逐句分段、字幕/文本驱动）？给证据句。
   （c）`openart_reference_create`：schema 是否允许把**音频**作为 voice 存进一个 character？是否计费（多少分）？跨模型通用吗？我们项目有 6 个核心角色音色锁在 MiniMax 侧、OpenArt 角色库里只有 4 个无 voice 的 character——建 6 个带 voice 的 OpenArt character 是否可行、是否值得（对比每次调用塞 `voice_reference` 音频）。请实测 schema 回答，不要推测。
4. **两段 EP01 长镜头候选的适配设计**（项目背景：写实古装 16:9，EP01 五场；S04「游殿」＝法聪引路、殿内→钟楼→塔院一路游遍，对应戏中曲 45–50 s；S01＝庭院晨光、东窗晨光 150°/35°）：
   - 给这两段各出一个**具体长镜头方案**：选 `wan3-0` 还是 `happywan`、时长分段（30s 能否一镜盖住 45–50s 的《游殿》？还是 30s＋15–20s 两段接）、image2video（首尾帧）还是 element2video（多参考）、留白/人物/运镜该如何取舍（长镜头里最容易崩的是什么）、单段积分。
   - 明确回答：`wan3-0` 480p 30s（600 分）试跑、再 720p/1080p 重出，是否比直接 720p 20s（800 分）更适合当「第一条验证」？

## 三、输出要求

中文、Markdown、**不超过 90 行**，按 1/2/3/4 逐条，实测附工具名与原始值，推测标 `[推测]`，查不到写「无法判定」。不要执行生成、不要写文件，输出到 stdout。
