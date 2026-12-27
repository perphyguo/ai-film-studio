# G 组｜OpenArt 独立调研回报（批次 `B-20261224-G-01`）

> **调研性质**：纯只读核查（0 积分消耗、0 生成调用、0 文件写入）。
> **核查时间**：2026-12-24 15:06（UTC+8）。
> **证据标注约定**：`[MCP实测]` 附工具名与关键原始值；`[推测]` 为基于实测数据的估算或推论；MCP 未返回字段一律标 `无法判定`。

---

## 一、账号、套餐、工作空间与资产库现状（A.1 / A.2 / A.3 / A.7）

### 1. 账号与套餐原始值

| 核查项 | 原始值 / 结论 | 来源与性质 |
|---|---|---|
| 账号 Email / UID | `perphyg@gmail.com` / `uIvCmCBp5VAmNvMfxHto` | `[MCP实测]` `openart_account_get` |
| 订阅计划 | `Pro`（`tier: 3000`, `interval: "year"`） | `[MCP实测]` `openart_account_get`、`openart_plan_show` |
| 剩余积分 | **`23,940` credits** | `[MCP实测]` `openart_account_get` |
| `workspace` 字段 | `openart_account_get` 返回体**无** `workspace` 字段（按工具说明即归属个人账号） | `[MCP实测]` `openart_account_get` |
| 并发上限 / 当前在跑 | 总并发 `32`（图 `16` / 视频 `8`）；当前在跑 `0 / 0 / 0` | `[MCP实测]` `openart_plan_show` |
| 周期额度 / 续期日 / 过期日 | **无法判定**（`openart_plan_show` 仅返回 `interval: "year"` 与 `tier: 3000`，未返回月/年重置日、到期日与积分是否结转） | `[MCP实测]` `openart_plan_show`（字段缺失） |
| 卡片升级与 `upgradeUrl` | `openart_plan_show` 返回 `offer: {"mode": "none"}`，无 `upgradeUrl`；`openart_model_list` 与 `openart_model_cost` 返回 `upgradeUrl: "https://openart.ai/pricing?utm_source=mcp"` | `[MCP实测]` `openart_plan_show`、`openart_model_list` |
| 工作空间列表 | 仅 1 个：`Perphy Guo`（`id: uIvCmCBp5VAmNvMfxHto`, `kind: "personal"`, `isCurrent: true`） | `[MCP实测]` `openart_workspace_list` |

### 2. 现有项目、目录、标签与参考素材结构（A.7）

| 维度 | 实测原始结构 | 对应本剧落位与治理建议 |
|---|---|---|
| **Project** (`openart_project_list`) | 仅 1 个：`Personal Project`（`id: Md7Y2tH9UupCf40TCc0X`, `isDefault: true`, `canGenerate: true`） | 默认唯一可用项目，所有生成须显式传该 `projectId`。 |
| **Folder** (`openart_folder_list`) | 共 2 个：<br>1. `西厢记`（`id: wLyzjZbDSnkvYvcIm8HC`, `resourceCount: 240`）<br>2. `记忆交易`（`id: cySETHx2b3luOFSuuQxX`, `resourceCount: 0`） | 本剧 240 条历史资产（多为 9:16 旧版）均在 `西厢记` 目录；12-19 的 3 条新图误落 `Uncategorized`（`folderId: null`）。建议后续严格传 `folderId`：若保留同目录须配网页端 Label，**更建议**经总控批准后新建隔离目录（如 `西厢记_EP01_16x9`），避免与 240 条 9:16 历史素材混杂。 |
| **Label** (`openart_label_list`) | `[]`（0 个标签） | MCP 不提供创建标签工具（仅网页端可建）。若复用 `西厢记` 目录，需人工在网页端建立 `EP01` / `16x9` / `draft` / `approved` 标签。 |
| **References** (`openart_reference_list`) | 共 5 个（全部 `type: character`, `status: completed`, `hasVoice: false`）：<br>- `张生 (Zhang Sheng)`（4图，2026-11-19）<br>- `崔莺莺 (Cui Yingying)`（4图，2026-11-19）<br>- `红娘 (Hong Niang)`（3图，2026-11-19）<br>- `法本长老 (Master Faben)`（3图，2026-11-19）<br>- `ANNIE`（1图，2026-08-02，非本剧） | 已有 4 位主角 Reference 且**均未绑定声线**；**缺失**：崔老夫人（未建 Reference）、**法聪 / 琴童 / 店小二**（缺口角色）、以及 5 个场景母版（`type: background` 尚为 0）。 |

---

## 二、全部可用模型与工具全量盘点（A.4）

### 1. 类别数量统计（`[MCP实测]` `openart_model_list` + `openart_tool_form_get`）

| 类别 | 数量 | 说明 |
|---|---:|---|
| 纯图像模型（`openart_model_list`） | **24** | 均支持 `text2image` + `image2image` |
| 纯视频模型（`openart_model_list`） | **32** | 覆盖 T2V / I2V / E2V / 编辑与延长 |
| 图+视频双模模型（`openart_model_list`） | **1** | `kling-3-omni`（兼具图像与视频模式） |
| 复合应用 App（`openart_model_list`） | **1** | `smart-shot`（`preview-shot-plan` 出图 + `generate-shot-video` 出片） |
| **模型列表合计** | **58** | （含图像模式共 26 个，含视频模式共 34 个） |
| MCP 独立音频工具（`openart_tool_form_get`） | **6** | `text-to-sfx`、`video-to-sfx`、`video-to-sound`、`text-to-music`、`video-to-music`、`text-to-song`（**无文本配音/TTS/声纹克隆工具**） |
| MCP 独立视频/合规工具（`openart_tool_form_get`） | **7** | `dub-video`、`replace-background`、`relight-video`、`depth-map`、`video-swap`、`resize-video`、`ip-safety-check` |
| 3D 生成模型 | **0** | MCP 未开放（仅在 `openart_creation_list` 的站内筛选枚举中出现 `create-3d-world`，MCP 侧不可调用） |

> **关于「NEW 标记」与「近一个月新增」的实测说明**：
> - `openart_model_list` 返回结构中**不含** `isNew` / `badge` / `releasedAt` 字段，因此**无法判定**网页端精确的「NEW 徽章」与近 30 天准确上架日期。
> - 以下严格按 MCP 列表**原始顺序**与官方 `summary`/`description` 中明确出现 `"newest"` / `"latest"` / `"successor"` 的文案标注最新一代。

### 2. 图像模型全表（24 纯图像 + 1 双模 + 1 App = 26）

| # | 模型名 (`id`) | 类别 | 参考图上限 | 最大分辨率 | 特色能力标签 | 官方最新标注 (`[MCP实测]`文案) | 默认单价 (T2I / I2I) |
|---:|---|---|---:|---|---|---|---|
| 1 | Kling Image 4.0 (`kling-image-4`) | 图像 | 10（图+元素,@提及） | 8K | 2K/4K/8K，单次1-8张，每参考图+2分 | 列表第1位 | 32 / 34 |
| 2 | Kling Image 4.0 Long Image (`kling-image-4-long`) | 图像 | 1-3（电商）/0-2（网页） | 2K | 长图/电商/网页海报 | 列表第2位 | 305 / 282 |
| 3 | Nano Banana 3 (`nano-banana-3`) | 图像 | 14 | 8K | 1K-8K，Google最新图模 | **newest** Nano Banana | 27 / 30 |
| 4 | Muse Image 2 (`muse-image-2`) | 图像 | 10 | 2K | Meta写实人像/场景，超低价8分 | 列表前列 | 8 / 8 |
| 5 | Nano Banana 2.1 (`nano-banana-2-1`) | 图像 | 14 | 4K | 比NB2更快，多主体分离/文字更强 | NB2继任 | 25 / 27 |
| 6 | Nano Banana 2 (`nano-banana-2`) | 图像 | 14 | 4K | 写实人像/文字，本账号12-19已测 | — | 20 / 20 |
| 7 | Nano Banana Pro (`nano-banana-pro`) | 图像 | 14（最多5人一致） | 4K | 长文本/多轮编辑/高一致性（限时活动价） | — | 35 / 35 |
| 8 | Nano Banana 2 Lite (`nano-banana-2-lite`) | 图像 | 仅I2I（上限未在desc写明） | 1K | 极速低价1K草稿 | — | 15 / 15 |
| 9 | GPT Image 2 (`gpt-image-2`) | 图像 | 支持I2I | 4K档 | 综合旗舰，精细小字/多格漫画 | — | 40 / 42 |
| 10 | GPT Image 2.5 Flare (`gpt-image-2-5-flare`) | 图像 | 支持I2I | 2K默认 | 速度版，性价比高 | — | 10 / 12 |
| 11 | GPT Image 2.5 Sunburst (`gpt-image-2-5-sunburst`) | 图像 | 支持I2I | 2K默认 | 质量/精修版，同价更慢 | — | 10 / 12 |
| 12 | GPT Image 2.6 Flare (`gpt-image-2-6-flare`) | 图像 | 16（同系） | 4K | 速度/草稿版，支持输出循环GIF/SVG | **newest** GPT Image | 32 / 34 |
| 13 | GPT Image 2.6 Sunburst (`gpt-image-2-6-sunburst`) | 图像 | 16 | 4K | 质量/精修版，支持 `customWidth`/`customHeight` 及GIF/SVG | **newest** GPT Image | 32 / 34 |
| 14 | Seedream 4.5 (`byte-plus-seedream-4-5`) | 图像 | 支持I2I | 2K默认 | 亚洲审美/二次元插画（限时活动价） | — | 12 / 12 |
| 15 | Seedream 5.5 (`byte-plus-seedream-5-5`) | 图像 | 10（每张计费） | 1K默认 | 原生透明PNG底，低基价 | Seedream最新代 | 9 / 13 |
| 16 | Seedream 5 Pro (`byte-plus-seedream-5-pro`) | 图像 | 10 | 2K | 亚洲古风/插画旗舰（2K价×2） | — | 30 / 30 |
| 17 | Seedream 5 Lite (`byte-plus-seedream-5-lite`) | 图像 | 支持I2I | 2K默认 | 预算档风格化出图 | — | 15 / 15 |
| 18 | Wan 2.7 Image (`wan2-7-image`) | 图像 | 9 | 4K | 阿里人脸精控；**`pro` 15分(4K) / `standard` 6分(2K)，分辨率免费** | — | 15 / 15 |
| 19 | Grok Imagine Image 2.0 (`grok-imagine-image-2`) | 图像 | 3 | 2K | 指令局改、去背景、Smart Resize重构画幅 | — | 26 / 33 |
| 20 | Ideogram 4.5 (`ideogram-4-5`) | 图像 | 5 | 2K | 排版文字专精（1K/2K同价；`very_low` 6分） | **newest** Ideogram | 44 / 44 |
| 21 | FLUX 3 Image (`flux-3-image`) | 图像 | 10（按位Image 1/2） | 4K | 位置参考编辑，参考图不加价，4K≈11×1K | — | 35 / 35 |
| 22 | FLUX 3.1 Image (`flux-3-1-image`) | 图像 | 10（按位Image 1/2） | 4K | `quality`/`fast` 双档，参考图不加价 | **newest** FLUX | 21 / 21 |
| 23 | MiniMax H3 Image (`minimax-h3-image`) | 图像 | 16（按位image 1/2） | 4K | 强机位/布光/摆位服从（本账号11-24主力）；参考图按像素加价 | — | 15 / 16 |
| 24 | Recraft V4.1 (`recraft-v4-1`) | 图像 | 1（I2I限单张） | 2K | 矢量SVG/光栅，`fast`/`quality` 双档 | **newest** Recraft | 20 / 20 |
| 25 | Kling 3 Omni (`kling-3-omni`) | **图+视** | 支持I2I | 1K默认（视频4K） | 图像单价极低（10分） | — | 10 / 10 |
| 26 | Smart Shot (`smart-shot`) | **App** | 3主体URL+1场景URL | 单张宽幅规划表 | 自动出分镜/布光/机位平面图（`preview-shot-plan`） | — | 60（规划图） |

### 3. 视频模型全表（32 纯视频 + 1 双模 + 1 App = 34）

| # | 模型名 (`id`) | 首尾帧 (`endFrame`) | 多参考 (`element2video`) | 参考上限 (图/视/音) | 最大分辨率 | 最长时长 | 原生声音 / 草稿档 | 官方最新标注 | 默认单价 (T2V/I2V/E2V) |
|---:|---|:---:|:---:|---|---|---:|---|---|---|
| 1 | Grok Imagine 1.5 (`grok-imagine-1-5`) | 否 | 否 | 无 | 1080p | 无法判定(默认5s) | 同步声音；无草稿档 | — | 400 / 405 / — |
| 2 | Gemini Omni Flash (`gemini-omni-flash`) | 否 | 是 | 图 | 无法判定 | 无法判定(默认5s) | 原生对白/SFX/音乐 | — | 250 / 250 / 250 |
| 3 | Gemini Omni 1.1 Flash (`gemini-omni-1-1-flash`) | **是** | **是** | 10图+3视(各10s) | 4K | 10s | 有360p低规档 | — | 250 / 250 / 250 |
| 4 | Gemini Omni 1.2 Flash (`gemini-omni-1-2-flash`) | **是** | **是** | 10图+3视(各10s) | 4K | 15s（首尾帧限10s） | **360p低规档仅60分/5s**；原生音 | **newest** Omni | 185 / 185 / 185 |
| 5 | Veo 3.1 (`veo3-1`) | **是** | **是** | 3图（仅fast/normal） | 4K | 8s (4/6/8s) | 原生音；`lite`/`fast`/`normal` | — | 120 / 120 / 320 |
| 6 | MiniMax H3 Max (`fal-h3-max`) | **是** | **是** | 图+视+音(≤15s) | 768P | 15s | 音频参考驱动；480P草稿 | — | 125 / 125 / 125 |
| 7 | MiniMax H3 Max Turbo (`fal-h3-max-turbo`) | **是** | 否 | 无 | 1080P | 15s | 480P极速低价草稿 | — | 75 / 75 / — |
| 8 | Kling 4.0 (`kling-4-omni`) | **是** | **是** | 10图+5视(总30s) | 4K | 30s | 支持1080p/4K HDR；无480p | **newest** Kling | 375 / 375 / 375 |
| 9 | Kling 4.5 Preview (`kling-4-5-preview`) | **是** | 否 | 无 | 1080p | 45s | 480p/1080p | Kling 4.5 预览 | 1300 / 1300 / — (默认10s) |
| 10 | Kling 4.5 Preview Draft (`kling-4-5-preview-draft`) | **是** | 否 | 无 | 480p（14天内可升1080p） | 45s | **官方Draft可升级档** | Kling 4.5 Draft | 350 / 350 / — (默认10s) |
| 11 | Kling 4.0 Flash (`kling-4-flash`) | 否 | **是** | 10图+5视(总20s) | 720p | 20s | 快/低价720p | Kling 4.0 快版 | 250 / 250 / 250 |
| 12 | Kling 3 Omni (`kling-3-omni`) | **是** | **是** | 7图/元素 | 4K | 15s | 可选声(`generateSound`)；`multiShot` | — | 175 / 175 / 175 |
| 13 | Kling 3.0 (`kling-v3`) | **是** | 否 | 无 | 4K | 15s | 同步声；`multiShot` | — | 175 / 175 / — |
| 14 | Seedance 2.0 (`byte-plus-seedance-2`) | **是** | **是** | 图+视+音(≤15s) | 4K | 15s | 原生声/口型；`normal`/`fast` | — | 400 / 400 / 400 |
| 15 | Seedance 2.0 Fast (`byte-plus-seedance-2-fast`) | **是** | **是** | 图+视+音(≤15s) | 4K | 15s | 原生声/口型 | — | 350 / 350 / 350 |
| 16 | Seedance 2.0 Mini (`byte-plus-seedance-2-mini`) | **是** | **是** | 图+视+音(≤15s) | 720p | 15s | 原生声；轻量低价 | — | 200 / 200 / 200 |
| 17 | Seedance 2.5 (`byte-plus-seedance-2-5`) | **是** | **是** | 30图+10视+10音(≤30s) | 1080p（schema含4k） | 30s | 原生声/口型；480p起 | — | 300 / 300 / 300 |
| 18 | Seedance 2.5 Flash (`byte-plus-seedance-2-5-flash`) | **是** | **是** | 10图+5视+5音(≤30s) | 720p | 30s | 原生声/口型（本账号11-25已用） | — | 425 / 425 / 425 |
| 19 | Seedance 2.6 (`byte-plus-seedance-2-6`) | **是** | **是** | 30图+10视+10音(≤30s) | 4K | 30s | 原生声/口型（限时活动价） | Seedance最新代 | 625 / 625 / 625 |
| 20 | Seedance 2.6 Flash (`byte-plus-seedance-2-6-flash`) | **是** | **是** | 10图+5视+5音(≤30s) | 1080p | 30s | 原生声/口型（限时活动价） | Seedance最新快版 | 415 / 415 / 415 |
| 21 | Seedance 2.5 Draft (`byte-plus-seedance-2-5-draft`) | **是** | **是** | 30图+10视+10音(≤30s) | 480p（7天内可升1080p） | 30s | **官方Draft可升级档**；原生声 | — | 300 / 300 / 300 |
| 22 | Wan 2.7 (`wan2-7`) | **是** | **是** | 5图(可附`voiceReference`) | 1080p | 15s（E2V限10s） | 支持角色声线绑定 | — | 125 / 125 / 125 |
| 23 | MiniMax H3 (`minimax-h3`) | **是** | **是** | 9图+3视+3音(≤15s) | 2K | 15s | 原生2K物理写实，音频驱动 | — | 450 / 450 / 450 |
| 24 | MiniMax H3 Swift (`minimax-h3-swift`) | **是** | 否 | 无 | 768p | 15s | **40分/5s极低价草稿**；可选音 | — | 40 / 40 / — |
| 25 | MAGI-2 (`magi-2`) | **是** | **是** | 10图+5视+5音(≤30s) | 1080p | 30s | 固定1080p+原生音(60分/s) | — | 300 / 300 / 300 |
| 26 | Vivix W1 (`vivix-w1`) | **是** | **是** | 8图+4视+4音(≤15s) | 1440p | 15s | **全场最低价25分/5s**；含声轨 | — | 25 / 25 / 40 |
| 27 | Muse Video 2 (`muse-video-2`) | **是** | **是** | 20图+5视+5音 | 720p | 30s | 含音；另有`modifyVideo`/`extendVideo` | — | 325/325/325 (编/延650) |
| 28 | Wan 3.0 (`wan3-0`) | **是** | **是** | 20参考（图/视/音≤15s） | 1080p | 30s | 原生音；`standard`/`prime`(1.75×)；480p起 | **newest** Wan | 100 / 100 / 100 |
| 29 | HappyWan (`happywan`) | **是** | **是** | 50图+10视+10音(总45s) | 4K（仅prime） | 45s | 原生音；`standard`/`prime`；480p起 | — | 450 / 450 / 450 |
| 30 | PixVerse V7 (`pixverseV7`) | 否 | 否 | 无 | 2K | 60s | 可选原生音（同价）；最长60s | **newest** PixVerse | 300 / 300 / — |
| 31 | PixVerse V6 (`pixverseV6`) | **是** | 否 | 无 | 540p起 | 15s | 50分/5s极低价；可选音 | — | 50 / 50 / — |
| 32 | FLUX 3.1 Video (`flux-3-1-video`) | 否 | **是** | 8（图+视+音≤15s） | 4K (`uhd`) | 20s | 必含原生音；`quality`/`fast` | FLUX 3 继任 | 425 / 425 / 475 |
| 33 | FLUX 3 Video (`flux-3-video`) | **是** | 否 | 无 | 1080p (`fhd`) | 20s | 原生音 | — | 600 / 600 / — |
| 34 | Smart Shot (`smart-shot`) | 否 | 3主体+1场景URL | 3+1 URL | 480p默认 | 5s默认 | 一步出规划图+视频 | — | 235 (`generate-shot-video`) |

### 4. MCP 独立工具清单（13 个，`[MCP实测]` `openart_tool_form_get`）

| 类别 | 工具 ID | 核心作用与本项目适配性 | 实测价格（`openart_tool_form_get` check） |
|---|---|---|---|
| **音频 (6)** | `text-to-sfx` | 文生音效/环境底噪，0.5–180s，支持 **WAV** —— **直击 B6 RT/AMB/FOL/SFX 缺口** | 8s WAV = **9 积分**；30s WAV = **33 积分** |
| | `video-to-sfx` | 按视频画面自动对齐拟音/环境音，导出独立 SFX WAV 轨 | 需传真实视频 handle 计价（无法空测） |
| | `video-to-sound` | 视频一次出音乐+音效（输出含分轨） | 需传真实视频 handle 计价 |
| | `text-to-music` | 文生纯器乐 5–360s（按分钟计费），支持 WAV | 60s WAV = **80 积分** |
| | `video-to-music` | 视频分段配乐（≤6min） | 需传真实视频 handle 计价 |
| | `text-to-song` | 文生人声歌曲（10–360s WAV） | 未另测（本项目已有苏诺之音会员） |
| **视频后处理 (6)** | `dub-video` | 视频多语种译制配音+口型（明确**不做脚本新配音**） | 需真实视频计价 |
| | `replace-background` / `relight-video` | 换背景 / 重打光（≤240帧≈8s@30fps，720/1080p） | 需真实视频计价 |
| | `depth-map` / `video-swap` / `resize-video` | 深度图 / 换主体 / AI扩图改比例（如9:16扩16:9，非裁切） | 需真实视频计价 |
| **合规 (1)** | `ip-safety-check` | 检测图/视频版权风险（≤32文件） | 需真实文件 handle 计价 |

---

## 三、重点模型单价差价与 InputSchema 字段实测（A.5）

### 1. 关键积分差价对照（`[MCP实测]` `openart_model_cost`）

> **批量计费规律**：实测 `nano-banana-2`（`imageCount: 4`, 4K = `50×4 = 200`）与 `kling-3-omni`（`videoCount: 4`, 10s pro 无声 = `350×4 = 1,400`）均为**严格线性计费（`unitCredits × quantity`，无批量折扣）**。

#### A) 重点图像模型（均为 `image2image`, `aspectRatio: "16:9"`, `imageCount: 1`）

| 模型 | 1K / 低档 | 2K / 标准档 | 4K / 高档 | 备注与差价规律 |
|---|---:|---:|---:|---|
| `wan2-7-image` | — | **6** (`mode:"standard"`) | **15** (`mode:"pro"`) | 官方注明**分辨率免费**，按 `mode` 封顶一口价，参考图≤9 |
| `muse-image-2` | **8** | **8** | 不支持 | 固定 8 分，参考图≤10 |
| `nano-banana-2` | **20** (默认1:1) | **30** | **50**（4张=200） | 4K 为 2K 的 1.67×，参考图≤14 |
| `nano-banana-3` | **30** (默认1:1) | **38** | **70** | 支持 8K，参考图≤14 |
| `nano-banana-pro` | **35** (默认1:1) | — | **60**（活动价） | 限时活动价，不再叠加其他折扣，参考图≤14 |
| `minimax-h3-image` | 14+参考费 | 15+参考费（默认16） | **41**（含基价+单参考） | **每张参考图按像素额外计费**（1K≈+1分，4K≈+13分/张！） |
| `kling-image-4` | 不支持 | **34** (默认4:3) | **50** | 2K=32 / 4K=48 / 8K=80 + 每参考图 2 分 |
| `flux-3-1-image` | 21 (`quality`) | **28** (`fast`) | 约数倍于1K | 参考图不加价，最多 10 张 |
| `gpt-image-2-6-sunburst` | — | **34** (`medium`) / **35** (`high`) | 支持 | 唯一支持 `customWidth`/`customHeight` 精确像素（如 2688×1536） |

#### B) 重点视频模型（均为 `image2video`, `videoCount: 1`）

| 模型 | 草稿 / 480p / 360p (5s) | 720p / std (5s) | 1080p / pro (5s) | 4K (5s) | 时长 / 音频 / 档位差价实测 |
|---|---:|---:|---:|---:|---|
| `vivix-w1` | — | **25** | **50** | 不支持(最高1440p) | 5分/s(720p)、10分/s(1080p)，含声音；E2V 720p=40 |
| `minimax-h3-swift` | **40** (480p) | 支持768p | 不支持 | 不支持 | 无参考图，支持首尾帧 |
| `gemini-omni-1-2-flash` | **60** (360p) | **185** | **260** | **535** | 360p 仅为 1080p 的 23%，原生声音，**性价比极高** |
| `wan3-0` | **100** (480p std) | — | **400** (std) / **700** (prime) | 不支持 | `prime` 为 `standard` 的 1.75×，480p→1080p 为 4× |
| `kling-3-omni` | — | **175** (`std`, 有声) | **175** (`pro`, 无声) / **200** (`pro`, 有声) | **600** (无声) | 10s `pro` 无声=**350**（严格按秒：35分/s）；开关声音差 25分/5s |
| `kling-4-omni` | — | **375** | **575** | **1,350** | 1080p 比 Kling 3 Omni `pro` 贵 3.29×；HDR 另加 25~40分/s |
| `kling-4-5-preview-draft` / `preview` | **175** (5s) / **350** (10s) | — | **650** (5s) / **1,300** (10s) | 不支持 | **Draft 480p 仅为 1080p 的 27%**，14天内可升级同镜1080p |
| `byte-plus-seedance-2-5-draft` / `2-5` | **300** (480p) | — | **1,605** (有/无声同价) | schema含4k | **480p 仅为 1080p 的 18.7%**，7天内可升级1080p；关声音**不省积分** |
| `byte-plus-seedance-2-6-flash` | — | **415** (活动价) | **1,025** (活动价) | 不支持 | 限时活动价，1080p 比 2.5 便宜 36% |
| `byte-plus-seedance-2-6` | — | **625** (活动价) | **1,535** (活动价) | 支持 | 限时活动价，支持4K |

### 2. InputSchema 核心字段名与取值汇总（`[MCP实测]` `openart_model_form_get`）

| 能力维度 | 典型模型 | 模式 | 精确字段名与合法取值 |
|---|---|---|---|
| **首尾帧** | 全部 21 款双能力视频模型 | 仅 `image2video` | `startFrame`（必填 image 对象）+ `endFrame`（可选 image 对象或 `null`）；均设置 `additionalProperties: false`，**无 `visualReferences` 字段** |
| **多参考图/元素** | 图像模型 & 视频模型 | 图像 `image2image` / 视频 `element2video` | `visualReferences`（数组，含 `image` / `character` handle / 部分支持 `video`、`audio`、`element`）；视频 `element2video` 均设置 `additionalProperties: false`，**无 `startFrame`/`endFrame` 字段** |
| **横屏 16:9** | 图像模型（NB2/NB3/NBPro/Kling4/H3/Wan2.7/FLUX3.1/GPT2.6） | `image2image` | `aspectRatio` 均含 `"16:9"`；仅 `gpt-image-2-6-sunburst` 额外提供 `customWidth`/`customHeight` + `lockAspectRatio` |
| **横屏 16:9** | 视频模型 | `image2video` / `element2video` | `element2video` 普遍提供 `aspectRatio`（含 `"16:9"`）；部分 `image2video`（Kling 3/4、Seedance 2.5/2.6、Wan 2.7/3.0、HappyWan、MiniMax H3）**不暴露 `aspectRatio`**，而是自动继承 `startFrame` 画幅；Gemini Omni 1.1/1.2、Veo 3.1、Seedance 2.0、MAGI-2、Vivix W1、Muse 2 在 `image2video` 中显式支持 `aspectRatio: "16:9"` |
| **音频开关 / 驱动** | Kling 3 Omni / Seedance / Veo / MAGI-2 / Wan 3.0 / HappyWan | `image2video` & `element2video` | 开关字段各异：Kling 3 Omni 用 `generateSound: boolean`；Seedance 2.x / Veo 3.1 / MAGI-2 用 `generateAudio: boolean`；Wan 3.0 / HappyWan 用 `audio: boolean`；Gemini Omni 1.2 / Vivix W1 / Muse 2 为常开无开关。声线驱动：Seedance 2.x / Wan 3.0 / HappyWan / Wan 2.7 的 `element2video` 支持 `visualReferences` 中 `type:"audio"`（含 `audioRole`）或 `character` 的 `voice: true` |

---

## 四、近 30 天历史生成概况（A.6）

> **查询范围**：`openart_creation_find(startDateAt="2026-11-24T00:00:00+08:00", limit=50)`，共翻 2 页（第 2 页 `hasMore: false`），完整覆盖 2026-11-24 至 2026-12-24。

| 统计项 | 实测结果 | 说明 |
|---|---|---|
| 总条数 | **67 条**（35 条视频 + 32 条图像） | 全部 `status: "completed"`；MCP 不返回失败/取消记录，失败次数 **无法判定** |
| 目录归属 | `西厢记` 目录 64 条；`Uncategorized` 3 条 | 12-19 的 3 条横屏/角色试跑未指定 `folderId` |
| 历史积分消耗 | **无法直接判定**（`openart_creation_find` 与 `openart_creation_get` 均无 `credits` 账单字段） | 以下仅作按现价反推估算 `[推测]` |

**按模型与时间线明细（`[MCP实测]`）**：

| 日期（UTC+8） | 模型与模式 | 条数 | 规格特征 | 现价反推估算 `[推测]` |
|---|---|---:|---|---:|
| 2026-11-24 | `minimax-h3-image` (`image2image`) | 29 | 17张 4K（9:16/16:9/1:1 三视图/白模融合）+ 12张 2K（1:1 崔莺莺表情包） | ~1,100–1,400（含4K参考图加价） |
| 2026-11-24~25 | `kling-3-omni` (`image2video`, `pro`, 无声) | 18 | 9:16 竖屏 EP01 镜头，共 126 秒 | ~4,410（按 35 分/s） |
| 2026-11-24~25 | `byte-plus-seedance-2-5-flash` (`element2video`, 720p, 有声) | 5 | 9:16 竖屏 EP01 对白口型（传 `keyframe`图+`mp3`音频，共 46 秒） | ~3,910（按 85 分/s） |
| 2026-12-07 | `kling-3-omni` (`image2video`, `pro`, 无声) | 12 | 9:16 竖屏 EP02/EP03 镜头，共 41 秒 | ~1,435（按 35 分/s） |
| 2026-12-19 | `nano-banana-2` (`text2image`, 1K) | 3 | **1张 16:9 西厢空庭院（1376×768）** + 2张 3:4 人物（红娘/老夫人），落于未分类 | ~60（按 20 分/张） |

> **关键发现**：近 30 天所有视频资产（35 条）与几乎全部白模融合图均为 **9:16 竖屏**（与背景中的 L3-Q7 矛盾吻合）；仅 12-19 刚出现 1 张 `nano-banana-2` 16:9 空庭院试探。且本账号已有成熟的 `MiniMax H3 Image`（灰盒+定妆融合）、`Kling 3 Omni`（无声 I2V）、`Seedance 2.5 Flash`（图+音频口型 E2V）实操先例。

---

## 五、核心能力判断与项目工作流对照（C.1）

### 1. 「首尾帧」与「多参考图」同次叠加核对（关键裁定依据）

- **`[MCP实测]` 穷举结论（21/21 全数核查）**：在 `openart_model_list` 中同时具备 `endFrame: true` 与 `element2video` 的 **全部 21 款视频模型**（Kling 3 Omni / Kling 4.0 / Seedance 2.0–2.6 全系 / Gemini Omni 1.1–1.2 / Veo 3.1 / Wan 2.7–3.0 / HappyWan / MiniMax H3 & H3 Max / MAGI-2 / Vivix W1 / Muse Video 2），其官方 `openart_model_form_get` 的 JSON Schema 均存在**硬互斥**：
  - `image2video` 模式：仅有 `startFrame` + `endFrame`，且 `additionalProperties: false`，**禁止传 `visualReferences`**；
  - `element2video` 模式：仅有 `visualReferences`，且 `additionalProperties: false`，**禁止传 `startFrame` / `endFrame`**。
- **对本项目 D4 冲突与 B0 口径的直接裁定**：
  1. **「可灵开首尾帧不能叠加参考图」并非可灵独有缺陷，而是 OpenArt MCP 全平台 21 款视频模型的统一接口边界。** 不必为寻找「单次调用同时带首尾帧+多参考图」的模型继续内耗。
  2. **§11.1 + B0 分级口径与 OpenArt 实际完全契合**：
     - **D1 静帧阶段（`image2image`）**：承担全部多参考融合（「1 张灰盒结构静帧 + 多张 C2 定妆卡」），推荐 `nano-banana-2` / `nano-banana-3`（≤14 参考不加价）、`wan2-7-image`（≤9 参考，4K 一口价 15 分）或账号已验证的 `minimax-h3-image`（≤16 参考，注意高分辨率参考图加价）。F1 尾帧用同一模型以 F0 首帧作首张参考图做局部重绘。
     - **D4 视频阶段按镜头类型分流**：
       - **F0+F1 强动作/起止锁死镜（无口型）**：走 `image2video`（传 `startFrame`+`endFrame`），角色脸与服化已锁死在 F0/F1 中，无需再叠参考图。
       - **对白口型镜（需接 E3 配音音频）**：走 `element2video`（如本账号 11-25 已跑通的 `Seedance 2.5 Flash` 或 `Seedance 2.5 Draft` / `Wan 3.0`，将 F0 首帧图 + E3 干声 MP3/WAV 放入 `visualReferences`），但该路线**无法强制锁 `endFrame`**。

### 2. 16:9 / 原生声音 / 低规格草稿档 / 缺口覆盖核对

| 需求项 | 实测可用模型 / 工具 (`[MCP实测]`) | 缺口与限制 |
|---|---|---|
| **横屏 16:9（目标 2688×1536）** | 所有主流图像模型（NB2/NB3/Wan2.7/Kling4/H3/FLUX3.1/GPT2.6）均原生支持 `16:9`；视频模型均支持 `16:9` 或继承 `16:9` 首帧。 | 精确 `2688×1536` 像素仅 `gpt-image-2-6-sunburst` 支持 `customWidth`/`customHeight`；其余模型按档位输出（如 NB2 1K 为 `1376×768`，2K 需单张实测或后期无损微调）。 |
| **低规格草稿档** | **可原镜无损升级**：`kling-4-5-preview-draft`（480p 175分/5s，14天升1080p）、`byte-plus-seedance-2-5-draft`（480p 300分/5s，7天升1080p）。<br>**超低价试跑档**：`vivix-w1`（720p 25分/5s）、`minimax-h3-swift`（480p 40分/5s）、`pixverseV6`（540p 50分/5s）、`gemini-omni-1-2-flash`（360p **60分/5s**）、`wan3-0`（480p 100分/5s）。 | `Draft` 升级有 7–14 天窗口期，且 `kling-4-5-preview-draft` 不支持多参考/口型。 |
| **原生声音与 B6 五层声** | 独立音效工具 `text-to-sfx`（8s WAV=9分，30s WAV=33分）与 `video-to-sfx` 可直接生产 **RT / AMB / FOL / SFX** 四层 WAV 资产。 | **E3 配音（文本生成台词干声）OpenArt MCP 无法完成**：6 个音频工具与 `dub-video` 均明确不支持从脚本生成新配音。 |

---

## 六、本月 23,940 积分的三条候选路线（C.2）

> 余额基准：`23,940` credits（`[MCP实测]`）。由于 `openart_plan_show` 未暴露续期/过期时间，**建议先人工去网页端账单页确认积分是否月底清零**，再在以下三条路线中择一批准。

| 维度 | 路线 1：零/极低成本不越界验证线（推荐基线） | 路线 2：EP01 资产补齐 + 16:9 单场草稿闭环线 | 路线 3：EP01 完整成片冲刺线（仅在确认积分即将过期时启用） |
|---|---|---|---|
| **核心目的** | **严格遵守 `A0` 零付费/最小边界**，先解除 L3-Q7、D1、B6 技术不确定性，不铺开 D4 批量烧分 | 补齐 EP01 全部缺失前置资产（3角色+B6四层声+EP01全D1首尾帧），并用低价草稿档跑通 16:9 视频样片验证 | 若月底积分清零、避免浪费，直接把 EP01 从 D1 到 D4（含对白口型与非对白动作）全流程出片 |
| **选用模型与工具** | - 图：`wan2-7-image`(pro 4K=15分) + `nano-banana-2`(2K=30分) + `gpt-image-2-6-sunburst`(2688×1536=35分) 横屏 A/B 各 2 张<br>- 声：`text-to-sfx` 8s/30s WAV 样板 4 条<br>- 视（可选）：`gemini-omni-1-2-flash` 360p(60分) 或 `kling-3-omni` pro 5s(175分) 首尾帧单镜验 2 条 | - 补3角定妆（法聪/琴童/店小二）：`wan2-7-image`(15分) + `nano-banana-2`(30分) ~30张<br>- B6四层声音实物（RT/AMB/FOL/SFX）：`text-to-sfx` ~30条 WAV<br>- EP01 D1 首帧+F1尾帧（按 ~25镜×2抽卡≈50张）：`nano-banana-2` 2K(30分) / `wan2-7-image` 4K(15分)<br>- D4 样片验证（8镜）：`gemini-omni-1-2-flash` 360p/1080p + `kling-3-omni` pro(175分) + `seedance-2-5-draft` 480p(300分) | - 包含路线 2 全部图像与 B6 声音资产<br>- EP01 全集 D4（假设 ~20 镜、每镜 5–8s、含 1.8× 重抽率）：<br>  · 非对白/F0+F1 镜（14镜）：`kling-3-omni` pro 无声（175–280分/条）或 `gemini-omni-1-2-flash` 1080p（260–410分/条）<br>  · 对白口型镜（6镜，接外部E3配音）：`seedance-2-5-draft` 480p 选优（300–480分）+ 升级 1080p，或 `seedance-2-6-flash` 720p/1080p（415–1,025分） |
| **单次与总量估算** `[推测]` | - 纯只读/零消费：**0 分**<br>- 最小技术验证包（6图+4音+2草稿视）：**~450–650 分**（占余额 2–3%） | - 3角色定妆：~700 分<br>- B6 四层音（30条）：~500 分<br>- EP01 D1/F1 静帧（50张）：~1,200–1,800 分<br>- D4 8镜草稿+精样：~2,000–2,600 分<br>- **合计：~4,400–5,600 分**（占余额 18–23%） | - 前置图+音：~2,500–3,000 分<br>- D4 非对白 14镜×1.8抽：~6,500–9,000 分<br>- D4 口型 6镜×1.8抽（含精版）：~6,000–8,500 分<br>- 留余量给 `video-to-sfx`/返工：~2,000–3,000 分<br>- **合计：~17,000–23,500 分**（吃满余额 71–98%） |
| **对应关卡与缺口** | L3-Q7（16:9像素实测）、D1（§11.1灰盒+C2验证）、D4（首尾帧互斥实证）、B6（音效工具验质） | C1/C2（补法聪/琴童/店小二）、B6（补齐 RT/AMB/FOL/SFX 实物）、D1（解挂 EP01 首尾帧）、D4（EP01 工艺定型） | 完整打通 EP01 的 C1/C2 → B6 → D1 → D4（仍需外部完成 E3 配音） |
| **风险与前置条件** | **不越界或微越界**：若严格守 `A0` 零付费则停在 0 分；若批 500 分试跑需先由总控裁定 L3-Q7 画幅锁，并明确此为「技术探针」而非 D4 正式立项。 | **越界提示**：突破 `A0` 零付费与 D4 不做边界，**必须前置**：1) 修订 `A0_立项卡_v3.md`；2) 裁定 L3-Q7 锁死 16:9 并清除 `Vertical 9:16`；3) 补齐 A4 验收单与 C5 审批；4) 仅限 EP01 范围。 | **高返工风险**：若 E3 配音尚未产出、D1 仍挂起、A4/C5 验收单缺失就硬烧 2 万分，大概率产出大量废片（重蹈 11-24 竖屏返工覆辙）。**严禁在 E3 配音和 A4/C5 就位前直接跑 D4 批量。** |

---

## 七、一句话建议（C.4）

**若只批准一件事，先做：由人工核查 OpenArt 网页端积分过期日并同步裁定 L3-Q7（锁死 16:9、清理 `style_lock_bright02.json` 中的 `Vertical 9:16`）与 D4 接口口径（采用「D1 静帧多参考融合 + D4 首尾帧/口型分流」），在零积分消耗下彻底扫清前置矛盾后再决定是否动用积分。**
