# G 组复核回应：Wan 长视频与配音追问（v1）

## 1. 「首选 wan3-0」反例核查与长镜头横向判定

| 模型 | 1080p 单价/s（实测） | 最长 | 首尾帧 | 参考图 / 音频参考 | 最高分辨率 | Draft 事后升 1080p（`openart_model_list`） |
|---|---|---|---|---|---|---|
| `magi-2` | **60/s**（30s=1,800） | 30s | 是(i2v) | 图10/视5/音5（30s） | 1080p | 无 |
| `wan3-0` | **80/s**（std 30s=2,400；480p 20/s=600） | 30s | 是(i2v) | 共20项（含音≤15s） | 1080p | 无 |
| `pixverseV7` | **120/s**（60s=7,200） | 60s | **否** | 无 | 2K（205/s） | 无 |
| `kling-4-5-preview` | **130/s**（45s=5,850） | 45s | 是(i2v) | 无 | 1080p | **有**（`kling-4-5-preview-draft` 480p 45s=1,575，14天内升） |
| `happywan` | **180/s**（std 45s=8,100） | 45s | 是(i2v) | 70项（图50/视10/音10，45s） | 4K（prime） | 无 |
| `seedance-2-5`/`2-6` | **321/s** / **306/s**（30s=9,625/9,190） | 30s | 是(i2v) | 50项（图30/视10/音10，30s） | 1080p / 4K | `2-5` **有**（`2-5-draft` 480p 30s=1,810，7天内升）；`2-6` 无 |

- **`wan3-0` 强在哪**：关于运镜、古装写实、中文口型更强，OpenArt 官方描述**均无证据**。实测仅有的优势为：① 明写 `native 30s in a single pass (no stitching)` 保连贯；② 相比 `magi-2` 多了 `480p/720p` 低价档与 `prime`（1.75×）精修档，且 `element2video` 显式带 `audioRole` 与 `character.voice`；③ 满足用户点名测阿里 Wan 的诉求。
- **只做 1 条 30s / 1080p 选 `wan3-0` 还是 `magi-2`**：若一步到位直出 1080p 且看重性价比，**反选 `magi-2`**（1,800 分比 `wan3-0` 省 25%，官方亦标 `long-shot stability` 且音频参考上限 30s > `wan3-0` 的 15s）；仅在需要 720p 折中省分或绑定角色 `voice: true` 时选 `wan3-0`。
- **`wan3-0` 480p 试跑与升级/退款**：核 `openart_model_list`、`openart_model_form_get`、`openart_creation_get`、`openart_generate_video` schema，**无 Draft 升级通道、无退款机制**（升级仅存于上述两款 `-draft` 模型通过结果 `suggestedActions` 触发）。`wan3-0` 480p 仅能测动线/prompt 逻辑，重跑 1080p 为全新生成、**无法锁同一成片**（跨分辨率同 `seed` 亦不保证同构图 `[推测]`）。

## 2. `duration: -1` 的语义

- 经 `openart_model_form_get(wan3-0, image2video/element2video)` 与 `openart_model_list` 核查：schema 仅列 `anyOf: [{const: -1}, {minimum: 2, maximum: 30}]`，**无任何文字解释 `-1` 含义**。
- 结论：**语义无法判定**（仅实测 `openart_model_cost` 在 `720p/std/duration:-1` 报 `totalCredits: 1200`＝30s 满额价，是否自动定长**未证实**，生产一律显式填 `2..30` 整数）。

## 3. 配音三问

- **(a) `voice_reference` 逐字台词可控性**：核 `wan3-0` / `happywan` / `byte-plus-seedance-2-6` 的 `openart_model_form_get` 与 `openart_model_list`，均无引号台词语法或时间码逐句驱动说明，仅提示 `say in the prompt which subject speaks with it`。因此**无法保证逐字零错**。可操作口径：EP01 核心唱词/精准台词镜头**仍以 MiniMax 干声为主音轨**（后期对轨或切非口型景别）；`voice_reference` 仅适用于**短句/非核心台词**或验证原生口型，不能替代严密对台词管线 `[推测]`。
- **(b) 纯原生对白候选的官方证据**（`openart_model_list` 原文）：`veo3-1`（仅 `native audio`）、`kling-4-omni`（未提音频/对白）、`wan3-0`（仅 `output audio track` / `audio is how a subject gets a voice`）、`magi-2`（`native dialogue, sound effects and music`）、`byte-plus-seedance-2-6`（`synchronized audio`，同族 `seedance-2` 写 `lip-synced dialogue; the pick for a spoken voice`）。**五者均未提中文/多语种准确率，也无逐句分段或字幕驱动防念错机制，谁最不易念错「无法判定」**。
- **(c) `openart_reference_create` 存音色实测**：读 `openart_reference_create.json` 与 `openart_reference_update.json` schema——创建/更新**免费**（`"Free"`），但参数仅有 `name`、`type`、`mainImage`、`angles`(≤3 图)、`projectId`（update 仅增 `backgroundStory`），**MCP 侧完全不支持写入音频/voice**（`character.voice: boolean` 在 `wan3-0`/`happywan`/`seedance-2-6`/`wan2-7` 均有效，说明跨模型通用，但写入只能在 Web UI `[推测]`，且调用时仍受单模型音频时长上限约束）。结论：**不值得为配音专门在 Web 端重建 6 个带 voice 角色**；直接在调用 `element2video` 时按需传入 MiniMax 干声 `audioRole: "voice_reference"` 更可控、无跨端维护成本。

## 4. EP01 两段长镜头适配设计与首测策略

- **S04《游殿》（45–50s，殿内→钟楼→塔院，法聪引路）**：
  - **方案**：**不建议用单条 `happywan` 45s 强撑**（1080p std 8,100 分、返工一次耗余额 1/3，且单镜跨三场景极易崩脸/空间错乱 `[推测]`）。改用 **`wan3-0` `element2video` 两段接**：① 30s（殿内起行→钟楼）+ ② 20s（出廊→塔院），1080p std 为 `2,400 + 1,600 = 4,000` 积分（720p std 共 `2,000` 积分）。
  - **取舍**：必选 `element2video` 喂法聪/张生多角度图+三处场景图（≤20 项够用）；长镜最易崩**过门洞/转身后的脸型衣饰漂移与动线错位**，建议**背影/侧身跟拍为主**、弱化正脸近景，借门框/廊柱遮挡做 30s→20s 隐形接点。
- **S01（庭院晨光、东窗晨光 150°/35°）**：
  - **方案**：选 **`wan3-0` `image2video`（首尾帧）**，单段 **15–20s**，1080p std `1,200–1,600` 积分（720p std `600–800`）。
  - **取舍**：优先锁首尾帧统一 150°/35° 晨光方向与建筑构图，**重留白、人物不入画或仅远景缓行**；最易崩**长推镜下窗格/檐角变形与色温漂移**，仅给单一匀速慢推/慢摇指令。
- **第一条验证选「480p 30s（600 分）」还是「720p 20s（800 分）」**：**选直接跑 720p 20s（800 分）**。因 `wan3-0` **无同片升高清通道**，480p 试跑既不能沉淀为成片，又因低清糊化无法判定写实古装人脸/衣纹/晨光是否漂移；多花 200 分跑 720p 20s 才具备真实质检价值且通过即可入粗剪。
