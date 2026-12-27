# G 组｜OpenArt 长视频（阿里 Wan 族）与配音能力调研（v1）

> 批次 `B-20261224-G-03`　｜　发起：WorkBuddy 总控　｜　2026-12-24 18:4x
> 性质：**只读调研**。禁止任何 `openart_generate_*` / `*_batch` / `openart_run_*_tool` / `openart_*_create|delete|update|select|star|rate` / `openart_upgrade_*`；禁止消耗积分；禁止写文件。
> 会话纪律：全新干净会话；只用 `openart` MCP 与你自己的已有调研结论（见下）；不要读项目文件。
> 权限参数由总控加：`--settings '{"permissions":{"allow":["mcp(openart/*)","mcp(openart)"]}}'`。

## 背景（用户提出的两个问题）

1. **长视频**：我们主力视频生成用的是**开源的 MiniMax，单条最长 12 秒**。用户问：OpenArt 里有没有阿里最新出的 Wan 模型，能不能**设计几段长视频**用阿里 Wan 来做——这是 MiniMax 做不到的。（上一轮调研曾说 `wan3-0` 是「Alibaba's newest Wan」，`happywan` 是「长单次输出 2–45s」。）
2. **配音**：我们目前配音也靠 MiniMax。用户问：**OpenArt 里的配音有没有比 MiniMax 更强的**，可以考虑替换。

## 已知（上一轮 `B-20261224-G-01` 的结论，可直接引用，但请你重新实测关键数字）

- 账号 Pro，23,940 积分；模型 58 个；`openart_tool_form_get` 查到 6 个音频工具（`text-to-sfx`、`video-to-sfx`、`video-to-sound`、`text-to-music`、`video-to-music`、`text-to-song`）＋7 个视频/合规工具. 上一轮结论：**没有文本配音（TTS）、没有声纹克隆**；`dub-video` 说不做脚本新配音；`text-to-song` 是唱歌不是说话。
- `wan3-0` 描述：native 30s single pass、480p/720p/1080p、output audio track、references 支持 video 与 audio、"audio is how a subject gets a voice"、`mode` standard/prime（prime 1.75×）。
- `happywan` 描述：2–45s、480p/720p/1080p/4K（4K 仅 prime）、audio 免费、references 50 图+10 视频+10 音频。
- `minimax-h3`：5–15s、native 2K；`minimax-h3-swift`：2–15s 480p/768p。

## 任务 A｜阿里 Wan 族：长视频能力逐项核实

1. 用 `openart_model_list` 确认 Wan 家族全部成员与官方描述，判断**哪个是「阿里最新」**、哪个是「最长单次输出」。
2. 用 `openart_model_form_get` 对下列逐个取 `image2video` 与 `element2video` 的 jsonSchema，报出：`duration` 合法范围（注意 `wan3-0` 是 `anyOf: [-1, 2–30]`，请查清 `-1` 的含义或注明「无法判定」）、`resolution` 枚举、`mode` 枚举、`aspectRatio` 枚举、`audio` 布尔、`promptExtend`/`autoEnhancePrompt` 等、`visualReferences` 的 `maxItems` 与每个 item 的 `type` 枚举及 `audioRole`/`voice` 之类字段名与取值：
   - `wan3-0`（image2video / element2video）
   - `happywan`（image2video / element2video）
   - `wan2-7`（image2video / element2video）
   - **对照**：`minimax-h3`、`minimax-h3-swift`、`pixverseV7`、`kling-4-5-preview`、`byte-plus-seedance-2-6`、`magi-2`（只要有 image2video 即可）
3. 用 `openart_model_cost` 取**真实积分单价**（务必报 `config`）：至少填满这两张表——
   - `wan3-0 image2video`：{480p, 720p, 1080p} × {standard, prime} × duration {5, 15, 30}（9–18 个点；可挑关键点）；
   - `happywan image2video`：{480p, 720p, 1080p} × {standard, prime} × duration {15, 30, 45}；
   - 再加 `minimax-h3` 1080p/2K 10s、`pixverseV7` 1080p 30s 作横向对照。
   报出每点的 totalCredits；说明是否按秒线性、prime 倍率、audio 开关是否加价。
4. 回答：**在「12 秒硬上限」之外，OpenArt 能给多长的单次直出**？列一张按最长时长排序的候选表（模型、最长秒数、最高分辨率、是否带首尾帧、是否支持参考图/音频参考、是否原生音轨、该最长规格的价格）。

## 任务 B｜配音：OpenArt 到底有没有能打的

1. 重新用 `openart_tool_form_get`（不带参数列表全部工具，或逐个）**穷举全部音频/语音相关工具**，确认有没有上一轮漏掉的 TTS、旁白、声线克隆、角色配音工具；逐个报 `id`、能否从**文本剧本**出新干声、`notFor` 原文关键句。
2. 对 `dub-video` 取完整 schema：它要什么输入（源视频 handle？目标语言？能否给自定义台本？），输出是"译制配音+口型"还是也能当"按台本重配"用；`text-to-song` 能否输出说白（大概率不行，给出证据）；`video-to-sound` / `video-to-sfx` 能否产出角色对白（还是只产 BGM/音效）。
3. 核视频模型的「audio 参考＝给角色声音」这条路：`wan3-0`、`happywan`、`minimax-h3`、`byte-plus-seedance-2-6` 的 `element2video` 里，`visualReferences` 的 `audio` item 长什么样（字段、`audioRole` 枚举值、时长上限）、`character` item 是否有 `voice: true`；如果喂一段我们已有的 MiniMax 干声，能否让生成视频里的角色用同一把声音说话并自动对上口型。
4. 给结论：**相对 MiniMax 配音，OpenArt 里是否存在"更强"的配音选项？** 如果不存在，明确说「不存在独立 TTS，OpenArt 在这件事上弱于 MiniMax」；如果存在更强的路径（例如某视频模型的原生对白比 MiniMax 更自然），给出实测证据与代价。不要为了迎合问题而编造强项。
5. 如果成立，设计 **两条可行配音路线** 并比较：(甲) MiniMax 出干声 → 喂 OpenArt 视频模型 audio reference 出口型；(乙) 用某视频模型原生对白直接出声。比较：音色一致性（我们已有 6 位核心角色的参考音色锁）、可控性（台词逐字）、口型质量、单分钟积分成本、返工风险。

## 任务 C｜「几段长视频」的可行性设计建议

1. 基于 A 的时长/价格/能力，给出 **3 类最适合做长镜头（≥15s，甚至 30–45s）的镜头类型**（例如：庭院/回廊一镜穿行、人物自门外入内并落座、法事/游殿式连续行动），每类说明：用哪个 Wan 模型、几秒、什么分辨率/档位、单条估算积分、需要注意的一致性风险（长镜头里脸/服饰漂移、光线漂移、参考图是否够用）。
2. 给出一个**最低成本长镜头验证包**（1–2 条，≤1,500 积分），写清模型、参数、验收看什么。
3. 明确：`element2video`（带多参考/音频参考）能不能同时用首尾帧——延续上一轮「全平台硬互斥」结论，若 Wan 3.0/HappyWan 也是硬互斥，请直接说，并说明长镜头该选「首尾帧」还是「参考图」路线。

## 输出要求

中文、Markdown、表格优先，**不超过 150 行**。每条实测结论附工具名＋关键原始值；推测标 `[推测]`；MCP 未返回写「无法判定」。结尾给一句话结论：**Wan 长视频值不值得试、OpenArt 配音值不值得换**。
