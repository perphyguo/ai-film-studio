# MiniMax 如何做脚步声与环境声：官网/官方文档调研汇总 v1

- 调研日期：2026-12-26
- 目的：回答「MiniMax（海螺 AI / H3）官方怎么教做脚步声、环境声」，并对照我方 SCNet LumaCraft 三次原生音频测试，给出下一步可执行写法。
- 口径优先级：MiniMax 官网/开放平台文档/官方 GitHub/官方 HuggingFace 仓库原文 ＞ 官方仓库社区讨论（第三方用户，单独标注）＞ 其他第三方站点（仅参考，不采信为官方说法）。

## 0. 执行说明：Gemini 与 Codex 双路并行调研未能取回结果

按要求同时启动了 Gemini（`agy` 1.6.4，Antigravity CLI）与 Codex（`codex.exe` 0.180.0-alpha.5.1，`gpt-6.3-astra`），使用同一份任务书（`research_minimax_audio/TASK_v1.md`），各试两轮：

| 线路 | 尝试 | 结果 |
|---|---|---|
| Gemini / agy | 第 1 轮 + 第 2 轮（含最小 ping「pong」） | `error: Eligibility check failed: Post "https://daily-cloudcode-pa.googleapis.com/v1internal:loadCodeAssist": Bad Gateway`，无任何报告输出 |
| Codex / gpt-6.3-astra | 第 1 轮（补 `--skip-git-repo-check`）+ 第 2 轮（最小 ping） | `workspace routing discovery timed out` / 反复 `Reconnecting... 1/5…5/5` 后退出，或 45 s 无响应被 timeout，无任何报告输出 |
| Shell 出网自检 | curl / PowerShell 直连与走 `HTTPS_PROXY` | Google（daily-cloudcode-pa）、OpenAI、GitHub raw、HuggingFace 全部超时（`000`）；仅 MiniMax 开放平台（302）与 hf-mirror（200）可通 |

结论：**这两份外部独立报告本轮为空**，日志留在 `research_minimax_audio/gemini/agy_stderr.log`、`research_minimax_audio/codex/codex_stdout.log`。网络恢复后可原样重跑两路做交叉核对。以下全部结论由我直接核对官方原文得出；唯一引用的非官方材料是 HuggingFace 官方仓库讨论区帖子，已单独标注。

---

## 1. 先给结论（官方口径）

1. **MiniMax 没有「脚步声模型」「环境声模型」或独立音效轨。** H3 是音视频联合生成：官方技术博客原文——「**不区分人声、音效、音乐，统一联合建模**」「所有的音频输出都是原生的双声道模式」。所以脚步声、环境声是作为提示词内容写进同一次视频生成的，不是单独调用一个声效接口。
2. **官方控制声音的 API 开关只有 `generate_audio`（布尔，默认 `true`）**；`false` 输出无声视频。**没有** `sound_effect`、`bgm`、`ambience_level`、音量/分轨参数，也没有「只出音效不出人声」的独立开关。想让某类声音突出，官方路径只有提示词写法与（可选的）参考音频/参考视频。
3. **官方教写脚步声与环境声的方式是「结构化提示词 + 声源/质感/时机」**，核心是基础模式的三字段（顺序固定）：
   - `integrated_multimodal_description`：镜头时间线；画面、动作、对白、歌唱、**与镜头同步的现场声（diegetic audio）**都在这里，音效可绑在具体时刻上。
   - `overall_soundscape`：**1–4 句英文一段话**，概括全片环境声、物理动作声、非语言人声；官方点名可写 **wind、rain、traffic、footsteps、fabric movement、impacts、breathing、laughter、panting**。
   - `non_diegetic_music`：**1–3 句英文**写只有观众听见的配乐（乐器、速度、节奏、强弱变化；不写「悲伤/史诗」这类情绪词）；**不要配乐就写 `N/A`**。
4. **带参考素材（参考图/视频/音频）时必须改用六段式**（`subject_definitions` → `summary` → `retention_analysis` → `detailed_description` → `overall_soundscape` → `non_diegetic_music`），并把每段参考音频标成 `<Audio N>` 说明是复制还是参考；否则参考素材可能被无声忽略。
5. **官方强烈建议先过 `H3-Context-IR`**：这是官方托管的提示词理解/扩写服务，输入自然语言+多模态素材，**只返回增强后的结构化提示词（`content.prompt`），不生成视频**。官方开源公告原话：「**H3-Context-IR 对最终输出质量非常重要。因此我们强烈建议将 H3-Context-IR API 接入生成流程。或者，可参考提示词指南搭建自己的上下文处理系统。**」
6. **参考音频不能当「音效轨」用**：最多 3 段、每段 2–15 s、合计 ≤15 s，必须与图片或视频一起传（不能只传音频）；官方定位是参考音色、复用背景音乐、音频编辑等。SCNet LumaCraft 连接器目前只收 `referenceImages`，没有音频参考。
7. **官方没有专门的「脚步声教程」**。关于脚步/环境声的官方文字，只有提示词指南里的规则与示例（见下）；官方示例里出现过 2 次「footsteps」：`light footsteps`（面包师开店）、`wet footsteps`（雨中咖啡馆）。
8. **官方音频产品线侧**：开放平台 API 概览列的是语音合成、声音克隆、声音设计、音乐生成，**没有独立 SFX/音效生成模型**（`speech-2.8` 的 `voice_modify.sound_effects` 只是人声空间效果如 `spacious_echo`，不是脚步声/环境声生成）。音乐生成自 2026-08-20 起也不再面向新付费用户开放 API。

---

## 2. 官方原文摘录

### 2.1 H3 是什么、音频怎么建模

来源：MiniMax 官方博客《MiniMax H3：打破任务和模态的边界》（2026-07-31）
http://www.minimax.cn/blog/minimax-h3 （英文 https://www.minimax.io/blog/minimax-h3 ）

> 「今天，我们正式发布 MiniMax H3。这是一款通用的全模态生成模型，支持对文本、图像、视频、声音组成的多模态上下文的统一理解能力、能够输出具备原生双声道的音视频，最高可支持 15s 2K 分辨率。」

> 「带有联合的音频生成，所有的音频输出都是原生的双声道模式」
> 「文生音频」
> 「**不区分人声、音效、音乐，统一联合建模**」

来源：MiniMax 官方《开放通用智能，MiniMax H3 正式开源》（2026-08-03）
http://www.minimax.cn/news/minimax-h3-open-source

> 「输出时长：4–15 秒」「输出帧率：24 FPS」「**输出音频：32 kHz 立体声**」

> 「音频：最多 3 段。音频必须与图像或视频一同输入，不能作为唯一输入；每段时长须为 2–15 秒，总时长不超过 15 秒」

> 「**H3-Context-IR 对最终输出质量非常重要。因此我们强烈建议将 H3-Context-IR API 接入生成流程。或者，可参考提示词指南搭建自己的上下文处理系统。**」

### 2.2 API：模型与音频开关

来源：开放平台「创建视频生成任务」
https://platform.minimaxi.com/docs/api-reference/video-generation-v2-create

模型可用值：`MiniMax-H3`（768P/2K，4–15 s）、`MiniMax-H3-Highspeed`（480P/768P，4–15 s）、`MiniMax-H3-Lite`（480P/768P，4–15 s）、`MiniMax-H3-Max`（480P/768P，5–15 s）。

> `generate_audio` boolean，默认值 `true`。「控制生成的视频是否包含音频。可选，默认 `true`。`true`：输出有声视频。`false`：输出无声视频。」

其余相关硬限制：提示词最多 7000 字符；参考图 ≤9 张、参考视频 ≤3 段（每段 2–15 s、总 ≤15 s）、参考音频 ≤3 段（每段 2–15 s、总 ≤15 s）；图片/视频与参考音频不可与首尾帧混用。

来源：开放平台指南「视频生成」
https://platform.minimaxi.com/docs/guides/video-generation

> 支持生成方式：「全能参考生成：Prompt + 参考图片、视频或音频——参考角色、动作、镜头、风格、**声音**或剪辑节奏」
> 「创建视频任务时，可通过可选布尔参数 `generate_audio` 控制视频是否包含音频，默认值为 `true`。」

### 2.3 H3-Context-IR：官方推荐的结构化扩写

来源：开放平台「创建 H3-Context-IR 任务」
https://platform.minimaxi.com/docs/api-reference/video-generation-v2-h3-context-ir

> 「本接口只返回增强后的视频提示词，不会创建视频生成任务。」
> 「H3-Context-IR 对文本、图片、音频和视频等多模态上下文进行深度理解，分析素材之间以及素材与目标生成结果之间的关系，并进行复杂逻辑推理。系统会将理解结果转换为结构化表达，**在尽量保持用户原始意图的前提下丰富语义细节**。」
> 「任务成功后，从 `content.prompt` 获取增强提示词。」

接口文档给的返回示例里，增强后正是一套三字段 `integrated_multimodal_description` / `overall_soundscape` / `non_diegetic_music` 的英文提示词。

### 2.4 官方提示词指南：声音三字段的规则

来源：官方 GitHub 仓库 `MiniMax-AI/MiniMax-H3`，`skills/h3-prompt-writing/references/base-en.txt`
https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/base-en.txt
（HuggingFace 同步：`docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md`）

主字段定义原文：

> **integrated_multimodal_description**: Describes visuals, actions, shots, speakers, dialogue, singing, and **diegetic audio** along the timeline.
> **overall_soundscape**: Summarizes **ambient sound, physical action sounds, and non-verbal human sounds** across the entire video.
> **non_diegetic_music**: Describes background music that the characters cannot hear and only the audience can hear.

§4.6 `overall_soundscape` 原文：

> Use 1–4 English sentences in one continuous paragraph to summarize the ambient sound, physical action sounds, and non-verbal human sounds across the full video, such as wind, rain, traffic, **footsteps**, fabric movement, impacts, breathing, laughter, or panting. Dialogue, singing, and diegetic music already belong in the multimodal description and should not be repeated here. Use `N/A` only when the user explicitly requests complete silence throughout the video.
> 示例：`overall_soundscape: Steady rain taps against the café windows while low room ambience continues underneath. The entrance bell rings once, followed by wet footsteps and the soft scrape of a chair.`

§4.7 `non_diegetic_music` 原文：

> Use 1–3 English sentences to describe background music that the characters cannot hear and only the audience can hear. Focus on instrumentation, speed, rhythm, and dynamic changes; **do not use abstract mood words** or explain the emotional function of the score. … Use `N/A` when there is no non-diegetic music.
> 示例：`non_diegetic_music: Sparse piano notes at a slow tempo, joined by sustained low strings that gradually increase in volume before fading out.`

§4.1 主字段原文：

> `integrated_multimodal_description` is the main body of the rewritten prompt. Every detail should correspond to something visible or audible: visual style, initial composition, subject appearance and position, scene and key props, actions and reactions, shot changes, spoken language, and **synchronized diegetic sound**.

官方 T2VA 示例（面包师开店，10 s；注意环境声里明确写出 light footsteps）：

```
integrated_multimodal_description: [Shot 1] Live-action, cinematic, a medium-wide shot frames a baker opening the shutters of a small street bakery before sunrise. The camera pushes in with small amplitude at slow speed as the middle-aged baker with a calm, slightly raspy voice (S1) places a fresh loaf on the wooden counter and says: <d>[English] First batch of the morning.</d> [Shot 2] At 00:05.000, the camera cuts to a close-up of steam rising from the sliced bread while the baker's final words carry over from the previous shot.

overall_soundscape: Wooden shutters scrape open over a quiet street as trays clink softly inside the bakery. The doorbell rings once, followed by light footsteps and the crisp sound of bread being sliced.

non_diegetic_music: A soft acoustic-guitar pattern at a moderate tempo, joined by sparse upright-bass notes and a gentle fade at the end.
```

其他官方要点：
- 全篇用**英文**写三字段；只有对白/歌词/画面可见文字保留原语言，对白写在 `<d>[Language] …</d>` 里并配稳定说话人编号 `(S1)`。
- 第一个镜头 `[Shot 1]` 不带时间戳；后续切镜写 `[Shot 2] At 00:05.000, the camera cuts to …`，时间必须在片长内递增。
- 多镜头、对白重、需要精确卡点时用 `H3-Context-IR` 扩写更稳；官方没有给出任何「音量百分比」「分贝」「几层音轨」写法。

### 2.5 参考模式（六段式）指南里和声音有关的原文

来源：`skills/h3-prompt-writing/references/ref-en.txt`
https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/ref-en.txt

> 「`overall_soundscape` summarizes ambience and physical sounds across the full video. **Dialogue, singing, and sound events synchronized to a particular shot remain in `detailed_description`**.」
> 「`non_diegetic_music` describes background music that the characters cannot hear and that is audible only to the audience.」
> 参考音频标记关系：`fully_copy`（整条音频原样成为成片完整音轨）、`partially_copy`（只复制时间线上的一部分或选定层，可叠加其他声音）、`reference`（不直接复制信号，只参考音色、节奏、音乐风格、对白内容或声音质感）、`weak_reference`（只保留大类或氛围的宽泛相似）。
> 「When reference audio is used, state its copy or reference relationship only in the section that matches the audible layer: **ambience and sound effects belong in `overall_soundscape`**, while audience-only score belongs in `non_diegetic_music`.」

官方 Ref2VA 示例中，`<Audio 1>`＝原视频同期声（背景音乐，`partially_copy`），`<Audio 2>`＝男声音色参考（`reference`，只借音色生成新对白）。整个示例没有「参考一段音效来生成脚步声」的写法；官方对参考音频的公开定位是音色/音乐/节奏/连续性。

### 2.6 音频产品线：没有独立 SFX 模型

来源：开放平台「API 概览」
https://platform.minimax.io/docs/api-reference/api-overview （中文镜像 https://platform.minimax.net.cn/docs/api-reference/api-overview）

> 「语音模型提供**语音合成**、**声音克隆**和**声音设计**，支持 40 种语言和 300 多个系统音色」
> 「音乐生成……此 API 根据音乐描述（提示词）和歌词生成带有人声的歌曲。」

来源：开放平台「音乐生成」
https://platform.minimax.io/docs/guides/music-generation
> 「As of August 20, 2026, the paid APIs (Music Generation and Lyrics Generation) are no longer available to new users … To experience or use music generation capabilities, please visit MiniMax Audio, or use the open-source MiniMax Music 3 model on Hugging Face.」

即：官方没有「输入文本→输出脚步声/环境声 WAV」的独立接口；音效只能靠 H3 音视频联合生成（或用户自备素材）。

---

## 3. 非官方但直接相关的证据（HuggingFace 官方仓库讨论区，用户发帖）

来源：`MiniMaxAI/MiniMax-H3` Discussions #82《Ref2VA environmental audio feels too quiet in dialogue scenes》，2026-08-16 开帖
https://huggingface.co/MiniMaxAI/MiniMax-H3/discussions/82

> 楼主 szczypen（本地跑 H3-Base Ref2VA）：「Sounds directly tied to visible actions work really well for me — **footsteps**, water, impacts, explosions, stuff like that. But **passive environmental sound seems much weaker**. … I mostly get clean dialogue with a very faint generic ambience underneath.」
> 他试过把 traffic、passing cars、engine/tire noise 写进时间线，甚至要求 raw phone audio，仍「very quiet compared to the dialogue」。
> 另一位用户 katarasmz 回复：H3「just focus too much on dialogue and environmental sounds are (barely) hearable only while there's pause between words in dialogue.」
> 帖子里没有人贴出 MiniMax 官方回复；「Context-IR 是否更好」也没有答案。页面仅两条回复。

怎么读这条：**与动作强绑定的声音（脚步、落水、撞击）被官方模型认为相对好出；持续的环境底噪在有对白的镜头里容易被压得很低。** 这是一位本地部署者的体验，不是官方承诺，也没有经过我们复现；但它与我方 S04 文本片「人声出现时只剩对白层、环境残余极低」、单源脚步片「环境底噪/嗡声大、脚步瞬态弱」的现象方向一致。

第三方站点的「一秒四层声音」「把声音写末尾」等说法多为 SEO 站点二次总结，官方指南只要求三字段固定顺序，未规定「末尾」，本报告不采信。

---

## 4. 对照我方三次 SCNet LumaCraft 实测

| 测试 | 写法 | 结果（已落盘） | 用官方口径回看 |
|---|---|---|---|
| S04-C06-P1 文本 6 s | 一整段中文prose，要求「僧人取钥匙开佛殿」对白＋环境；50 光豆 | 20–150 Hz 占 18.3%，12 个 −29～−38 dBFS 低频 thump；ASR 出对白；AudioSep 只分出 speech≈keys 一层 | 有对白时环境被压；与 HF #82 描述同向 |
| S01-C14-P1 多参考 5 s | 中文prose 要求脚步/衣料/步摇/鸟鸣/风铃/钟磬/微风；50 光豆 | 20–150 Hz 0.0%；只有高频脉冲噪底＋低中频嗡声；无脚步 | 未用官方三字段；参考只有 2 张头像，无音频参考 |
| 单源脚步 文本 5 s | 中文prose 只写布履两步，末尾罗列一堆「不要…」；50 光豆 | 96% 能量是 82 Hz 连续嗡声；20–150 Hz 仅 1.4%；两枚中频「嗒」（−25.6/−23.5 dBFS，间隔 1.70 s）；AudioSep 96.6% 能量落在两瞬态 | 未写官方三字段；`overall_soundscape` 缺失；「不要配乐」应写成 `non_diegetic_music: N/A` 而不是口语化负面词 |

**必须说明的边界**：三次都是走 SCNet 客户端内嵌的 `connector-lumacraft`（第三方部署的 MiniMax-H3 托管，不是 MiniMax 官方开放平台），连接器是否接入了 `H3-Context-IR` 扩写、底层是 H3-Base 还是别的 checkpoint 我们不知道；因此三次结果**不能直接等同于「MiniMax 官方 H3 做不好脚步」**。能确定的只是：**在中文字面prose + LumaCraft 连接器这条路径上，三次都没出成可用的脚步/环境层**；而官方指南恰好要求三字段英文结构 + 推荐 Context-IR，我们此前没有按它写。

---

## 5. 按官网写法重写的可执行方案（先不生成，等拍板）

### 5.1 单源脚步 5 s（按官方三段式，建议提交到 LumaCraft 的 `referenceMode: text`）

```
integrated_multimodal_description: [Shot 1] Live-action, cinematic, a low fixed shot frames the grey-blue brick floor of a quiet Song-dynasty courtyard in soft early-morning light. Only the floor and the hem of a long pale robe enter the frame, no face, no hands, no props. The camera holds completely static as a pair of beige cloth-soled shoes steps in from the right edge. At 00:01.600 the left sole presses down onto the old brick with one crisp, dry, close footfall, then at 00:03.100 the right sole lands a second identical footfall, and the feet settle together and stop by 00:04.200.

overall_soundscape: A quiet morning courtyard with very faint air tone. Two close-miked footfalls of cloth-soled shoes on old brick stand out clearly and carry the whole clip: each footfall has a short soft low thud followed by a dry, crisp leather-and-cloth contact texture. No other sound is present.

non_diegetic_music: N/A
```

要点：① 三字段、英文、字段名原样；② 脚步时刻写进主字段（`At 00:01.600` / `00:03.100`），`overall_soundscape` 概括全片并把「Two close-miked footfalls … stand out clearly and carry the whole clip」写成主导声源；③ 无配乐用 `N/A`，不再堆「不要鸟鸣不要风铃」这类负面词。

### 5.2 环境声 5 s（无对白、无人声）

```
integrated_multimodal_description: [Shot 1] Live-action, cinematic, a fixed wide shot of an empty Song-dynasty courtyard at daybreak. Grey brick paving, a wooden corridor with upturned eaves on the left, bamboo leaves moving slightly at the right edge, thin morning mist. The camera stays completely static; no people enter the frame.

overall_soundscape: Gentle morning wind moves through bamboo leaves across the whole clip. Sparrows chirp softly from under the eaves in short, irregular phrases. A distant temple bell tolls once around the middle of the clip, and a small wind chime near the corridor rings once in the breeze. A quiet courtyard room tone holds underneath.

non_diegetic_music: N/A
```

对应我方 S01-C14-P1 「风铃/鸟鸣/钟磬/微风」的环境诉求：按官方规则拆成「环境声写在 `overall_soundscape` 一段话」，不要和人物动作、对白缠在同一句里；若要卡风铃/钟磬在某一秒响，把那一句移到主字段并带 `At 00:0X.XXX`。

### 5.3 使用顺序建议
1. 若能拿到 MiniMax 官方开放平台 API（国内 `platform.minimaxi.com` / 国际 `platform.minimax.io`），先调 `H3-Context-IR` 拿官方扩写后的 `content.prompt`，再把该 prompt 交给 `MiniMax-H3` 生成（这是完整 2K 工作流的前两步）。
2. 若继续走 SCNet LumaCraft（50 光豆/5 s，现余 200）：直接把上面三段式原文提交（connector 不做扩写的话就是原样送 H3-Base）；先跑 5.1 单源脚步验证「三段式是否比中文prose 更能拉出脚步」；环境声一步受「无对白」条件限制，如还同时要人物对白，预期环境会被压。
3. 正片生产仍应按既有结论：对白/画面由视频模型出，脚步、环境声在后期独立铺（AudioSep 分轨已证明无法从生成混音里可靠拆出脚步/鸟鸣）。官方没有任何「拆轨」能力。
4. 不要把钱花在：找 MiniMax「音效 API」（官方没有）、给 prompt 加音量百分比（官方没有该参数）、用参考音频做纯音效（LumaCraft 不收音频参考，官方也要求参考音频必须配图/视频）。

---

## 6. 来源清单（均于 2026-12-26 访问/核对）

| 编号 | 性质 | 标题 | URL |
|---|---|---|---|
| S1 | 官方博客 | MiniMax H3：打破任务和模态的边界（2026-07-31） | http://www.minimax.cn/blog/minimax-h3 |
| S2 | 官方新闻 | 开放通用智能，MiniMax H3 正式开源（2026-08-03） | http://www.minimax.cn/news/minimax-h3-open-source |
| S3 | 官方文档 | 创建视频生成任务（参数、generate_audio、模型档位） | https://platform.minimaxi.com/docs/api-reference/video-generation-v2-create |
| S4 | 官方文档 | 视频生成指南（输入条件、generate_audio、Context-IR） | https://platform.minimaxi.com/docs/guides/video-generation |
| S5 | 官方文档 | 创建 H3-Context-IR 任务（只返回增强提示词） | https://platform.minimaxi.com/docs/api-reference/video-generation-v2-h3-context-ir |
| S6 | 官方仓库 | 视频提示词写作指南 T2VA/I2VA/FL2VA/L2VA（base-en.txt） | https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/base-en.txt |
| S7 | 官方仓库 | 全参考模式输出格式指南（ref-en.txt） | https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/ref-en.txt |
| S8 | 官方文档 | API 概览（语音/音乐能力范围） | https://platform.minimax.io/docs/api-reference/api-overview |
| S9 | 官方文档 | 音乐生成（2026-08-20 起不对新用户开放） | https://platform.minimax.io/docs/guides/music-generation |
| S10 | 官方仓库社区（非官方） | Discussions #82：Ref2VA environmental audio feels too quiet in dialogue scenes | https://huggingface.co/MiniMaxAI/MiniMax-H3/discussions/82 |
| S11 | 官方模型页 | MiniMaxAI/MiniMax-H3（HuggingFace 模型卡） | https://huggingface.co/MiniMaxAI/MiniMax-H3 |

## 7. 留痕
- 阶段目录：`C:/Users/acer/WorkBuddy/2026-12-21-10-59-32/research_minimax_audio/`（`TASK_v1.md` 任务书、`gemini/`、`codex/` 失败日志、`official/` 空下载目录）。
- 本报告：`D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/MiniMax_H3_脚步声与环境声_官方口径调研_v1.md`
- 0 光豆、0 生成、未调用 SCNet、未改任何既有产物。
