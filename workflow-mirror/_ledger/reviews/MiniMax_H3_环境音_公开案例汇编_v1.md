# MiniMax H3 环境音 / 脚步声：网上公开案例汇编 v1

> 状态：资料汇编（不是新裁定；不改任何已通过上游产物）｜日期：2026-12-26｜起草：WorkBuddy
> 触发：用户在完成五轮 SCNet LumaCraft 原生音频实测后问「你能找一下网上别人用 minimax 生成环境音的案例吗」，随后确认整理入工作流并同步 GitHub。
> 口径：只收录**公开可查、能追溯到原文/原片**的案例；按「真跑＋量化」＞「真跑＋中文/古风场景」＞「社区体验与负面证据」＞「提示词/成片库」分层。第三方 SEO 站的「一秒四层声音」「声音写末尾」等无实测说法不采信。
> 配套文档：`_ledger/reviews/MiniMax_H3_脚步声与环境声_官方口径调研_v1.md`（官方口径）、`_ledger/SOP_MiniMax_H3_原生音频_提示词写法与通道边界_v1.md`（可执行 SOP）、`_ledger/reviews/SCNET_LumaCraft_*_落裁记录_v1.md`（我方五轮实测）。

---

## 0. 一句话结论

网上真跑过的人**一致把环境声/脚步声当成「三字段提示词 + 画面动作绑定」的结果，而不是独立音效接口**；三字段与 `H3-Context-IR` 是硬门槛，字段留白模型就会自己编声轨。但与《西厢记》需求对照，**没有任何公开案例给出 60–100 Hz 沉底、20–60 Hz 或 40–120 ms 长余振的量化证据**；别人做出来的「好环境声」基本是中高频氛围（风、鸟、水、室内底噪）＋与可见动作绑定的中频动作声。这与我方 v2「100–200 Hz 补上、60–100 Hz 仅 2.6–4.6%、无余振」的结论不矛盾。

---

## 1. A 类：真跑过、且带音频测量（最有参考价值）

| 来源 | 设置 / 场景 | 实测数值与结论 |
|---|---|---|
| **OmniaKey**（2026-10-29 发；10-28 跑 7 条）[原文](https://omniakey.com/zh/blog/minimax-h3-prompt-guide) | 768P `minimax-h3`、16:9、每条 30–50 s；同一面包店写「纯文字」vs「官方三字段」 | 三字段音轨平均 **−18.7 dB**，纯文字 **−43.4 dB**；三字段切镜 **5.00 s** 准时，纯文字跑偏到 **6.54 s**。港口三镜头 `overall_soundscape` 写浪拍木桩／缆绳吱呀／海鸥：3.50 s 切点准、7.00 s 晚到 **7.25 s**，音轨均值 **−39.4 dB**；拉面店两说话人切点 3.92 s（要求 4.00）；郁金香首尾帧音轨均值 **−26.0 dB**；狐狸雪地两个声音字段都写 `N/A` 仍 **−57.8 dB / 峰 −38.2 dB**（接近而非绝对静音）。作者自注：每条只跑一次，是单样本。 |
| **Raydance**（2026-10-26，本地开源权重 H3-Base，RTX 5090）[原文](https://www.raydance.ai/blog/minimax-h3-video-with-sound) | 同图同 seed 三种声音写法；0.98 MP、turbo v1.1=1.0、8 steps euler/simple、5 s 约 90 s；`ffmpeg volumedetect` | 结构化写 `quiet room` → **−70 dB**（安静如要求）；纯文字**不写声音** → **−29 dB**（模型自己编音轨）；对白＋吉他 → **−20 dB**。示例 `overall_soundscape` 写 `Her heels tapping on tiles, the skirt swishing, her laughter, a kettle quietly ticking.`。作者结论：one-line prose 会导致「动作乱、声音随机」，三字段是解药。 |
| **Lightloom / h3video.net**（铁匠铺 8 s）[原文](https://h3video.net/) | 三字段完整原文＋交付文件波形实测（「audio copied without re-encoding」） | 三击落在 **2.1 / 3.0 / 4.0 s**（间隔 **0.95 s**），高出炉火环境声约 **22 dB**；淬火 **4.8 s**，第三字段要求的配乐在 **6.2 s** 退出。`overall_soundscape` 原文：`Coals breathe with a low roar under the constant hiss of a bellows. Hammer strikes ring in a clear three-beat rhythm with a metallic decay after each blow, then the quench erupts into a sharp violent hiss that falls away into dripping water and settling steam.` |
| **minimax-h3ai.video**（2026-09-15 发，09-03 测）[原文](https://minimax-h3ai.video/blog/minimax-h3-native-audio) | 7 条 MiniMax 官方 showcase 片、**2,340 个 0.5 s 窗**，`ffmpeg -af astats=metadata=1:reset=24` 量最安静窗（floor） | **6/7 全片从不安静**；吸血鬼恐怖片是唯一留白者，地板 **−53.7 dB**、4 次低潮（开场约 1.6 s 及 8.5 / 10.0 / 13.9 s）；时尚片地板 **−25.5 dB**（15 s 全在 16.8 dB 带内）、犯罪片标题 **−27.9 dB**、其余 4 条 **−18～−44 dB**。结论：H3 默认「铺满环境声」，动态留白要靠提示词写，且作者明确未做「同场景写/不写声音register」的对照实验。 |
| **SeedRouter**（2026-10-04，480p、5 s、seed 42，同一面包店 4 变体）[原文](https://seedrouter.ai/zh-TW/blog/minimax-h3-prompt-guide) | A 一般提示词／B 官方三字段／C 带定时切镜的一般提示词／D 关闭 `prompt_enhancement` | A、B 结果接近，C 切镜落在约 3 s；**D（关闭改写）音轨平均比另三段低约 20 dB**，且门铃先响、台词晚到约 3.5 s。作者提示：服务做改写时一句清楚的话也够；**关闭改写或跑开源权重（无 Context-IR）时必须自己按三字段写**。另跑 3 s 大提琴参考片、6 s 滑冰者参考片，用 `skates scraping the ice, distant chatter, no music` 等取出环境声与脚步。 |
| **KovAPI**（中文实测页，多个成片案例）[原文](https://kovapi.com/zh/model/minimax-h3) | 同一面包店「一句话」vs「三段式」 | 一句话版台词和切镜都有，但**没有配乐、音效对不上**；按三段式写后**木吉他、门铃、切面包的声音都照提示词出来**。另测：中文台词镜头两次都被自动加中文字幕（写了「无字幕」也去不掉）；中文招牌需放进英文双引号才读对。 |

---

## 2. B 类：中式／古风／漫剧真跑案例（与《西厢记》最贴近）

### 2.1 阿里云开发者社区《问道无极》第 3、4 集（2026-11-07）[原文](https://developer.aliyun.com/article/1780365)
- **真实生产**：3D 国漫《问道无极》第 3、4 集，768P、每集约 2.5 分钟、视频费用约 76 元/集；同剧前两集用 Seedance 2.5，作者称 H3 单价约其 1/3、质感接近且自带声音。
- **声音写法**（中文六模块：规格＋素材分工＋主体动作＋镜头语言＋质感＋声音，再经 `H3-Context-IR` 扩成带时间码英文分镜）：
  - 「月下回眸」古装庭院：`声音：轻微风声，树叶沙沙作响。`
  - 「山间日出」：`声音：微风，鸟鸣，山林里的轻响，不要背景音乐。`
  - 首尾帧昼夜转场：`声音：微风声，由白天的鸟鸣渐渐变成夜里的虫鸣。`
  - 多模态参考（锁定人设＋走廊步态）：`声音：空旷走廊的脚步回声。`
  - 15 s 连续打斗（一次生成、内部分镜）：`声音：蹄声、撞击声、碎石声、少年喘息，不要背景音乐。`（Context-IR 增强约 0.3 元、生成 7.5 元，一次成功）
- **要点**：中文直写可行，但他们实际依赖 `H3-Context-IR` 把中文扩成英文结构化分镜；「声音一定要交代，不写模型会自己补」。与 S01-C14-P1「风铃/鸟鸣/钟磬/微风」几乎同题。

### 2.2 网易／数艺社：MiniMax Agent 装官方 `h3-prompt-writing` 技能包三组实测（2026-09-07）[原文](https://www.163.com/dy/article/L67JA0PK05340TH8.html)
- 在 MiniMax Agent 里安装官方开源 `h3-prompt-writing` Skill，把一句话扩成 H3 规范提示词，再粘到海螺 AI 网页生成；三组都真跑出片：
  - 沙漠乌龟（日落/沙漠/乌龟缓步）：`风声、干草摩擦声、龟的轻柔脚步声、偶尔的石子移动声`。
  - 毛毡霸王龙打高尔夫：`球杆敲击声、鸟鸣和微风声`。
  - 足球运动员冲刺：`脚步声、呼吸声、观众欢呼声`＋电贝斯/定音鼓配乐。
- **要点**：**环境声与脚步并列写进同一段声音描述**，不堆否定句；「一句话→官方技能扩写→原样送入生成」是绕开 Context-IR 直连的低成本办法。

### 2.3 海螺 AI 社区公开作品：马绍尔群岛海滩（五层声音写法）[原片页](https://hailuoai.video/zh-Intl/generate/ai-video/384640934103867396)
- 逐字声音分层：`Ambient audio: Soft crashing of waves, tropical birds chirping faintly in the distance`；`Footstep Foley: Barely audible crunch of footsteps in dry sand`；`Music bed: Light orchestral or piano score, uplifting and inspiring but restrained`；`Wind FX: Occasional soft gusts, subtle enough not to compete with her voice`；`Voiceover: Clear, warm, steady-paced…`。
- **重要口径校正**：该页标注模型为 **I2V 1.0-Director / 720P**，**不是 H3**。它不能作为 H3 能力的证据，只作为海螺平台「对白镜头要让人物说话时脚步声几乎听不见」的分层约定样本。

---

## 3. C 类：社区负面证据与一条本地限定玩法

- **HuggingFace 官方仓库 Discussion #82**（2026-08-16，用户 szczypen 本地跑 H3-Base Ref2VA）[原帖](https://huggingface.co/MiniMaxAI/MiniMax-H3/discussions/82)：原话「Sounds directly tied to visible actions work really well for me — **footsteps**, water, impacts, explosions… But **passive environmental sound seems much weaker**」，有对白时只剩「干净对白＋极淡通用底噪」；另一位用户 katarasmz 补充环境声只在词句间隙勉强听得到。无 MiniMax 官方回复。与 HF #82 同向的还有我方 S04-C06-P1（含对白 6 s，环境被压）。
- **Reddit 32×32「audio-only」玩法**（经 sentinel-team.org 归档快照查得，[帖1](https://reddit.sentinel-team.org/posts/1vhj6mz/snapshots/2026-08-07T09%3A25%3A01.785214Z)、[帖2](https://reddit.sentinel-team.org/posts/1wcffhb/snapshots/2026-09-11T22%3A22%3A35.332031Z)）：ComfyUI 里断开图像加载、把宽高设 32×32，只取原生音轨；RTX 5090 接近实时出声，≤45 s 稳定、60 s 对白开始胡言；再把选中的音频作为参考传回正式生成。**仅适用于本地开源 H3-Base 权重，SCNet LumaCraft 连接器没有这个入口**；归档来源与社区口述，可信度低于 A 类，仅作思路参考。

---

## 4. D 类：可直接翻的成片＋提示词库

1. `AtlasCloudAI/awesome-minimax-h3-prompts`（[GitHub](https://github.com/AtlasCloudAI/awesome-minimax-h3-prompts)）：81 stars / 12 forks，20 种语言，收录官方 showcase 提示词与真实预览，CC BY 4.0。
2. `ostris/minimax_h3_1k`（[HuggingFace](https://huggingface.co/datasets/ostris/minimax_h3_1k)）：3,000 条本地 H3 实跑 5 s 片（768 base、30 steps），每条附完整三字段 prompt，含大量 `overall_soundscape` 脚步／鸟鸣／风声实例；[合集视频](https://youtu.be/akkwj9d943Y)。
3. `minimaxh3.cc/prompts`（[链接](https://minimaxh3.cc/prompts)）：10 套官方格式骨架与成例。

---

## 5. 与我方五轮 SCNet LumaCraft 实测的交叉印证

| 网上证据 | 我方对应 | 判读 |
|---|---|---|
| Raydance −70 / −29 dB、OmniaKey −18.7 / −43.4 dB：声音字段留白＝模型乱配或音量骤降 | 中文 prose 三轮（S04 6 s 含对白、S01 5 s 多参考、单源脚步 5 s）均失败；改英文三字段后地板回 −60 dBFS、事件 SNR +20～+23 dB | **三字段是硬门槛**，两次独立复现 |
| OmniaKey 7.00→7.25 s、HF #82 有对白压环境、SeedRouter 关改写后 −20 dB | v1 要求 1.600/3.100 却出 1.285/2.460/3.645；v2 要求 2.600/6.000 却出 3.252/4.333/8.045（6.0 s 无声、e1 早 0.35–0.7 s） | **时间码是节奏倾向，不是硬卡点**；对白镜头环境让位 |
| 阿里云《问道无极》古风庭院「风声/树叶沙沙/鸟鸣/虫鸣」、网易三组「环境＋脚步并列」 | S01-C14-P1 诉求「风铃/鸟鸣/钟磬/微风」+ 脚步；AudioSep 证明生成混音拆不出独立层 | 中文直写可用但依赖 Context-IR；正片脚步/环境仍走后期独立铺 |
| 全网 A/B 类**没有**低频沉底或长余振的量化案例；Lightloom 22 dB 是「锤击 vs 炉火」，非 60–100 Hz | v2 100–200 Hz 补上（本体 33–74%），60–100 Hz 仅 2.6–4.6%，20–60 Hz ≈0，峰→−10 dB 2–5 ms | 我方缺口与全网公开水平一致，非个别通道失真 |

**给出可执行口径（沿用 SOP §6，不新增生成）**：对白/画面走视频模型；脚步、环境、60–100 Hz 沉底与长余振走后期独立轨；三字段只负责让模型给出「对位的动作声倾向」与可用单发素材（v2 的 3.252 / 4.333 / 8.045 s 三枚事件 SNR +30 dB 以上、可直接切用）。

---

## 6. 来源清单（均于 2026-12-26 核对）

| 类别 | 来源 | URL |
|---|---|---|
| A | OmniaKey《MiniMax H3 提示词怎么写：结构、示例和实测成片》 | https://omniakey.com/zh/blog/minimax-h3-prompt-guide |
| A | Raydance《MiniMax H3 on Raydance: video and sound in one pass》 | https://www.raydance.ai/blog/minimax-h3-video-with-sound |
| A | Lightloom / H3 Video Generator（铁匠铺） | https://h3video.net/ |
| A | minimax-h3ai.video《MiniMax H3 Native Audio (2026): Measured, Not Claimed》 | https://minimax-h3ai.video/blog/minimax-h3-native-audio |
| A | SeedRouter《MiniMax H3 提示词指南：官方三段式结构写法与真实片段实测》 | https://seedrouter.ai/zh-TW/blog/minimax-h3-prompt-guide |
| A | KovAPI《MiniMax H3 API：480P–1080P 带声视频、首尾帧与参考视频》 | https://kovapi.com/zh/model/minimax-h3 |
| B | 阿里云开发者社区《MiniMax H3 提示词实战：一条公式、11 个场景模板与真实参数》（《问道无极》） | https://developer.aliyun.com/article/1780365 |
| B | 网易／数艺社《提示词写半小时不如一句话，MiniMax 把 H3 的活儿打包成了技能》 | https://www.163.com/dy/article/L67JA0PK05340TH8.html |
| B（非 H3） | 海螺 AI 社区公开作品（马绍尔群岛海滩，I2V 1.0-Director） | https://hailuoai.video/zh-Intl/generate/ai-video/384640934103867396 |
| C | HuggingFace `MiniMaxAI/MiniMax-H3` Discussions #82 | https://huggingface.co/MiniMaxAI/MiniMax-H3/discussions/82 |
| C | Reddit 32×32 audio-only 归档快照 | https://reddit.sentinel-team.org/posts/1vhj6mz/snapshots/2026-08-07T09%3A25%3A01.785214Z |
| D | AtlasCloudAI/awesome-minimax-h3-prompts | https://github.com/AtlasCloudAI/awesome-minimax-h3-prompts |
| D | ostris/minimax_h3_1k | https://huggingface.co/datasets/ostris/minimax_h3_1k |
| D | minimaxh3.cc/prompts | https://minimaxh3.cc/prompts |

---

## 7. 留痕

- 0 生成、0 光豆、未调用 SCNet、未改 `approved/` / `shots/` / D1/D2/D3 / B0 / 两锁 / manifest。
- GitHub 同步：`perphyguo/ai-film-studio` 分支 `research/minimax-h3-native-audio` → `research/audio/minimax-h3-native-audio/Public_cases_ambient_footsteps_v1.md` 与 `README.md` 索引更新。
- 台账 §88（路由账本 `B-20261226-07` 零额度附记）。
