# OpenArt 长视频（阿里 Wan 族）与配音能力只读调研报告（v1）

> 实测基线：`openart_model_list` 返回共 58 模型、当前余额 `balance: 23940` 积分；`openart_tool_form_get` 覆盖全部 13 个工具；全程零生成、零扣分。所有价格均对应所列 `config`（`videoCount: 1`），其他配置价格不同。

## 任务 A｜阿里 Wan 族与长视频能力核实

### A.1 Wan 家族全成员（`openart_model_list`）
- **`wan3-0`（Wan 3.0，阿里最新）**：官方描述 `"Alibaba's newest Wan: native 30s in a single pass"`，480p/720p/1080p，原生音轨，支持图/视/音参考。
- **`happywan`（HappyWan，阿里最长单次输出）**：官方描述 `"Alibaba's all-in-one video model with the longest single-pass output here: 2-45s"`，480p–4K（4K 仅 prime），原生音轨免费，支持 50 图+10 视频+10 音频参考。
- **`wan2-7`（Wan 2.7，旧代中档）**：i2v 2–15s / e2v 2–10s，720p/1080p，定位廉价稳镜短片；**`wan2-7-image`** 仅为生图模型。

### A.2 Schema 关键参数核实（`openart_model_form_get`）
| 模型 | 模式 | `duration` | `resolution` | `mode` | `aspectRatio` | `audio` / 扩写 | `visualReferences`（`maxItems` / `type` / 音色字段） |
|---|---|---|---|---|---|---|---|
| `wan3-0` | i2v / e2v | `anyOf: [-1, 2..30]`* | 480p/720p/1080p | standard/prime | i2v 无；e2v 6 项含 adaptive | `audio`(默认 true)、`promptExtend`(true)、e2v 增 `autoEnhancePrompt`(false) | e2v `maxItems: 20`；`image\|character\|element\|video\|audio`；`character.voice: bool`；`audio.audioRole: [voice_reference, background, sound_effect, generic]`；音频≤15s |
| `happywan` | i2v / e2v | `2..45` | 480p/720p/1080p/4k(仅prime,含sdr/hdr) | standard/prime | i2v 无；e2v 7 项含 21:9/adaptive | `audio`(true)、e2v 增 `autoEnhancePrompt`(false) | e2v `maxItems: 70`（50图+10视+10音）；`type`/`voice`/`audioRole` 同 `wan3-0`；音频合计≤45s |
| `wan2-7` | i2v / e2v | i2v `2..15`；e2v `2..10` | 720p/1080p | 无 | e2v 5 项 | 无 `audio`；`enablePromptExpansion`(i2v true/e2v false) | e2v `maxItems: 5`；`image\|character\|element\|video`（无独立 `audio` 项，但图/元/视带 `voiceReference:{url,name,duration,source}`，`character.voice: bool`） |
| `minimax-h3` | i2v / e2v | `5..15` | `768P` / `2K` | 无 | e2v 6 项 | 无 `audio`；e2v 有 `autoEnhancePrompt` | e2v 无 `maxItems`（描述 9图+3视+3音，音频≤15s）；宽泛对象无 `audioRole`，`character` 无 `voice` |
| `minimax-h3-swift` | 仅 i2v | `2..15` | 480p/768p | 无 | 无 | `generateAudio`(true)、`enhancePrompt`(true) | 无 `element2video` |
| `pixverseV7` | 仅 i2v | `3..60` | 480p/720p/1080p/2k | 无 | 无 | `generateAudio`(false) | 无 `endFrame`，无 `element2video` |
| `kling-4-5-preview` | 仅 i2v | `3..45` | 480p/1080p | 无 | 无 | 无 `audio` 字段 | 有 `endFrame`，无 `element2video` |
| `byte-plus-seedance-2-6` | i2v / e2v | `4..30` | 720p/1080p/4k | 无 | e2v 7 项含 adaptive | `generateAudio`(true)、e2v 有 `autoEnhancePrompt` | e2v `maxItems: 50`（30图+10视+10音，音频≤30s）；`type`/`voice`/`audioRole` 同 `wan3-0` |
| `magi-2` | i2v / e2v | `4..30` | `1080p` | 无 | i2v/e2v 均 6 项 | `generateAudio`(true)、e2v 有 `autoEnhancePrompt` | e2v 无 `maxItems`（描述 10图+5视+5音，音频≤30s）；宽泛对象无 `audioRole`/`voice` |

> *注：`wan3-0` `duration: -1` 在 schema 中无文字说明，语义**无法判定**；实测 `openart_model_cost`（`720p/standard/duration:-1`）返回 `totalCredits: 1200`（等同 30s 满额），`[推测]` 为自动时长并按 30s 上限预估扣费。

### A.3 真实积分单价实测（`openart_model_cost`，`videoCount: 1`）
**`wan3-0 image2video`**（严格按秒线性；`prime` 精确 **1.75×**；`audio: false` 与 `true` 同价，实测 720p/std/15s 均为 600；无视频参考的 `element2video` 同价）：
| 分辨率 | std 5s / 15s / 30s（单价） | prime 5s / 15s / 30s（单价） |
|---|---|---|
| `480p` | 100 / 300 / 600（20/s） | 175 / 525 / 1,050（35/s） |
| `720p` | 200 / 600 / 1,200（40/s） | 350 / 1,050 / 2,100（70/s） |
| `1080p` | 400 / 1,200 / 2,400（80/s） | 700 / 2,100 / 4,200（140/s） |

**`happywan image2video`**（严格按秒线性；`prime` 在 720p/1080p 精确 **1.5×**、480p 为 **1.44×**；`audio: false` 同价；同档为 `wan3-0` 的 **2.25×**；参考视频按输入秒另计）：
| 分辨率 | std 15s / 30s / 45s（单价） | prime 15s / 30s / 45s（单价） |
|---|---|---|
| `480p` | 675 / 1,350 / 2,025（45/s） | 975 / 1,950 / 2,925（65/s） |
| `720p` | 1,350 / 2,700 / 4,050（90/s） | 2,025 / 4,050 / 6,075（135/s） |
| `1080p` | 2,700 / 5,400 / 8,100（180/s） | 4,050 / 8,100 / 12,150（270/s） |
| `4k`（仅 prime） | —（standard 拒绝） | 45s SDR = **13,050**（290/s）；HDR = **15,075**（335/s） |

**横向对照**（`openart_model_cost` `image2video`）：`minimax-h3` 无 1080p 档，`768P/10s = 600`（60/s）、`2K/10s = 900`（90/s）、`2K/15s = 1,350`；`pixverseV7` `1080p/30s/generateAudio:true = 3,600`（120/s）；`wan3-0` 1080p std 30s（2,400）显著低于 `pixverseV7`（3,600）与 `seedance-2-6`（9,190），仅略高于 `magi-2`（1,800）。

### A.4 突破 12s 上限的单次直出候选表（按最长时长降序）
| 模型 | 最长 | 最高分辨率 | 首尾帧 | 参考图/音频参考 | 原生音轨 | 最长规格实测价（`config`） |
|---|---|---|---|---|---|---|
| `pixverseV7` | **60s** | 2k | 否 | 均否 | 可选免费 | 2k/60s/audio:true = **12,300**（1080p/60s = 7,200） |
| `happywan` | **45s** | 4k(prime) | 是(i2v) | 图50/视10/音10(45s) | 免费 | 4k prime SDR/45s = **13,050**（1080p std/45s = 8,100） |
| `kling-4-5-preview` | **45s** | 1080p | 是(i2v) | 均否 | 无法判定 | 1080p/45s = **5,850** |
| `wan3-0` | **30s** | 1080p | 是(i2v) | 共20项(含音≤15s) | 免费 | 1080p prime/30s = **4,200**（1080p std/30s = 2,400） |
| `byte-plus-seedance-2-6` | **30s** | 4k | 是(i2v) | 图30/视10/音10(30s) | 有 | 4k/30s/audio:true = **15,105**（1080p = 9,190，限时活动价） |
| `kling-4-omni` | **30s** | 4k | 是(i2v) | 图10/视5（无音频） | 无法判定 | 4k SDR/30s = **8,100**（1080p SDR/30s = 3,450） |
| `magi-2` | **30s** | 1080p | 是(i2v) | 图10/视5/音5(30s) | 含对白免费 | 1080p/30s/audio:true = **1,800** |
| `muse-video-2` | **30s*** | 720p | 是(i2v) | 图20/视5/音5 | 常开 | 720p/30s = **1,950**（*另支持 `extendVideo` 续接） |
| `flux-3-1-video` | **20s** | 4k(`uhd`) | 否 | 共8项(含音≤15s) | 常开 | uhd quality/20s = **5,800** |
| `wan2-7` | **15s** | 1080p | 是(i2v) | 5项(图/视+voiceRef) | 无法判定 | 1080p/15s = **525**（e2v 上限 10s） |

## 任务 B｜配音：OpenArt 到底有没有能打的

### B.1 全部音频/语音工具穷举（`openart_tool_form_get` + `openart_run_audio/video_tool` schema）
共 7 个音频/语音相关工具（其余 6 个为换背景/重打光/深度图/换脸换装/改画幅/IP 合规），**确认无任何独立 TTS、旁白、声纹克隆或角色配音工具**：
| 工具 `id` | 剧本出新干声 | `notFor` 原文关键句与 Schema 证据 |
|---|---|---|
| `dub-video` | **否** | `"new speech from a script"`；必填仅 `video`(≤3分、须已有可听人声)+`targetLanguages`(24语种含 `zh_cn`)+`lipsync`(默认true)，**无台本/音色字段**，只能译制不能按新剧本重配 |
| `text-to-song` | **否** | `"speech or a voice-over"`；`prompt`+带 `[Verse]/[Chorus]` 的 `lyrics`，只出带唱腔 WAV 歌曲，不能出说白 |
| `video-to-sound` / `video-to-sfx` | **否** | `"Speech: a voice-over from a script, or translating what is said (dub-video)."`；Sonilo 仅出配乐/Foley 音效，靠 `keepSpeech` 保留原声，不产角色对白 |
| `video-to-music` / `text-to-music` / `text-to-sfx` | **否** | 均明确列 `"speech or a voice-over"` 于 `notFor`，仅做纯器乐或独立音效 |

### B.2 视频模型「音频参考＝给角色声音」与核心结论
- **实测机制**（`openart_model_form_get` `element2video`）：`wan3-0`（音频≤15s）、`happywan`（合计≤45s）、`byte-plus-seedance-2-6`（合计≤30s）均支持 `visualReferences` 传入 `type: "audio"` + `audioRole: "voice_reference"`，也支持角色库 `character` 设 `voice: true`（计入音频限额）；`minimax-h3` 虽支持 ≤15s 音频参考但 schema 无 `audioRole` 与 `character.voice`。喂入已有 MiniMax 干声后，模型会按该音色合成对白并驱动口型，但属**参考音色重新生成**而非逐帧严密对轨，`[推测]` 存在中文多音字念错、语速漂移与重抽风险。
- **明确结论**：**OpenArt 不存在独立 TTS，纯配音能力明确弱于 MiniMax，绝不应用 OpenArt 替换 MiniMax 干声生产**。它仅在「省去后期对口型、拍一体化有声镜头」上有补充价值，但代价是按高昂视频单价为音频重抽买单。

### B.3 两条可行配音路线对比
| 维度 | 路线 (甲) MiniMax 干声 → 喂视频模型 `voice_reference` 出口型 | 路线 (乙) 视频模型原生对白直出（不喂干声） |
|---|---|---|
| 音色一致性（6 角色锁） | **高**：直接复用 6 位角色已有 MiniMax 干声作为参考锁 | **低**：跨镜头音色/年龄感易漂移，难锁 6 角色 |
| 台词逐字可控性 | **中**：台词仍靠 prompt 驱动重读，`[推测]` 偶发吞字/断句偏差 | **中低**：需同时猜音色与念白，语调/重音最难控 |
| 口型质量 | **高**（原生音画同步，官方标 `seedance-2`/`muse-video-2` 强项） | **高**（原生同步，但若念错词须整条视频重出） |
| 单分钟积分成本（实测折算） | 1080p 下：`magi-2` **3,600**/分；`wan3-0` std **4,800**/分；`happywan` std **10,800**/分；`seedance-2` **12,000**/分；`seedance-2-6` **18,380**/分 | 同左（均不因参考音频加价；唯重抽率更高导致实付更高） |
| 返工风险 | **中高**：画面/口型/念白任一不合格均需整条视频重付 | **高**：再叠加音色不符的返工风险 |

## 任务 C｜「几段长视频」的可行性设计与低成本验证包

### C.1 3 类最适合用 Wan 做长镜头（15–45s）的场景
| 镜头类型 | 推荐模型与模式 | 时长 / 分辨率 / 档位 | 单条实测估算 | 主要一致性风险与对策 |
|---|---|---|---|---|
| ① 庭院/回廊一镜穿行（空镜/远景调度） | `wan3-0` `image2video`（首尾帧） | 20–30s / 720p–1080p / `standard` | 800–2,400 积分（720p 20s=800；1080p 30s=2,400） | 中段建筑透视、廊柱数量与光线漂移；首尾帧须统一时段光色 |
| ② 人物自门外入内并落座（单/双人连续行动） | `wan3-0` `element2video`（图+可选音色） | 15–20s / 1080p / `standard` | 1,200–1,600 积分（或 720p prime 15s=1,050） | 转身/门框遮挡后脸型与衣饰漂移；给正侧背多图（≤20 项） |
| ③ 法事/游殿式超长连续调度（必超 30s） | `happywan` `element2video` | 35–45s / 720p / `standard` | 3,150–4,050 积分（1080p 45s=8,100 慎用） | 单条极贵返工痛、后段群像人脸糊与色调偏移；prompt 按秒分段写节拍 |

### C.2 最低成本长镜头验证包（2 条，实测总计 **1,400 积分** ≤ 1,500）
1. **验证 1（长运镜首尾帧，800 积分）**：`wan3-0` `image2video`，`config: {resolution:"720p", mode:"standard", duration:20, audio:true}` + 首尾帧图。验收：20s 全程无跳切、建筑几何与光影连续性、环境音效贴合度。
2. **验证 2（人物参考+MiniMax 音色对白，600 积分）**：`wan3-0` `element2video`，`config: {resolution:"720p", mode:"standard", duration:15, aspectRatio:"16:9", audio:true}` + 1 角色多角度图 + 1 场景图 + 1 段 ≤15s MiniMax 干声（`audioRole:"voice_reference"`）。验收：15s 内脸/服饰稳定性、6 角色音色保真度、中文口型同步与是否念错吞字。

### C.3 `element2video` 与首尾帧互斥确认
经 `openart_model_form_get` 实测，`wan3-0`、`happywan`、`wan2-7` **均延续全平台硬互斥**（`image2video` 有 `startFrame`/`endFrame` 无 `visualReferences`；`element2video` 有 `visualReferences` 无首尾帧，且均设 `additionalProperties: false`）。长镜头选型：**锁构图/空间穿越/无近景主角选 `image2video` 首尾帧；主角长段表演/跨景运动/需锁脸与音色选 `element2video` 多参考**。

---

**一句话结论**：**Wan 长视频值得试**（首选 `wan3-0` 15–30s 补齐 MiniMax 12s 上限短板，1080p std 80 积分/秒性价比极高，45s 超长镜头再按需用 `happywan`）；**OpenArt 配音绝对不值得换**（无独立 TTS 与声纹克隆，继续用 MiniMax 产干声，仅在需要原生对口型长镜头时把 MiniMax 干声喂给 `wan3-0` 做 `voice_reference`）。
