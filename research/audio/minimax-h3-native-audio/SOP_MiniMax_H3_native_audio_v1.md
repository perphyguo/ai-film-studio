# SOP · MiniMax H3 原生音频：官方提示词写法与 SCNet LumaCraft 通道边界 v1

> 状态：生效（方法沉淀，不是新裁定；不改任何已通过上游产物）｜日期：2026-12-26｜起草：WorkBuddy
> 依据：
> - 官方口径调研：`_ledger/reviews/MiniMax_H3_脚步声与环境声_官方口径调研_v1.md`（2026-12-26）
> - 实测 4 次＋重低频复测（均在 `EP01/drafts/平台测试_SCNET_LumaCraft_*`，`approved_by: null`）与对应落裁记录
> - 适用对象：任何走 MiniMax-H3 系（含 SCNet 客户端 `connector-lumacraft`）要「视频＋原生音频」一步出的镜头；以及 B6 声音设计里 `overall_soundscape` / `non_diegetic_music` 两个生成字段的落笔。

---

## 1. 先记住 6 条硬口径（决定不要做什么）

| # | 口径 | 出处 |
|---|---|---|
| 1 | **没有**独立的脚步声/环境声/SFX 模型或 API。H3 是音视频联合生成，「不区分人声、音效、音乐，统一联合建模」，输出原生 32 kHz 立体声、24 fps、4–15 s。开放平台语音线只有 TTS/声音克隆/声音设计，`speech-2.8` 的 `voice_modify.sound_effects` 只是人声空间效果 | 官方博客 / 开源公告 / API 概览 |
| 2 | 唯一与音频有关的参数是 `generate_audio`（boolean，默认 `true`）；**没有**音量、分贝、轨数、「只出音效不出人声」之类参数 | 开放平台「创建视频生成任务」 |
| 3 | 参考音频最多 3 段、每段 2–15 s、合计 ≤15 s，**必须与图像或视频同时输入**（不能只传音频）；官方定位是音色 / 复用背景音乐 / 音频编辑 / 节奏连续性，**不是音效轨** | 开源公告 / 指南 |
| 4 | SCNet LumaCraft 连接器目前只收 `referenceImages`，**不收音频参考**；`referenceMode` 仅 text / keyframes / multi_reference | `get_status` / `limits` 实查 |
| 5 | 官方推荐先过 `H3-Context-IR`（只返回增强后的 `content.prompt`，不生成视频）。LumaCraft / SCNet 是否接了这层扩写未知；我们提交的三段式是原样进 H3-Base 级别 | 官方公告 + 实测 |
| 6 | 提示词上限 7000 字符；参考图 ≤9 张、参考视频 ≤3 段（每段 2–15 s、总 ≤15 s） | 开放平台文档 |

**不要花的钱**：找 MiniMax「音效 API」；在 prompt 里写音量百分比 / dB / 层数；用参考音频做纯音效；用口语化负面词（「不要配乐」「不要鸟鸣」）代替字段规则。

---

## 2. 基础模式（文生 / 首尾帧 / 无参考素材）：三字段，固定顺序，英文

```
integrated_multimodal_description: [Shot 1] …
overall_soundscape: …
non_diegetic_music: …
```

| 字段 | 写什么（官方原义） | 我方落笔规则 |
|---|---|---|
| `integrated_multimodal_description` | 全片主文：画面风格、构图、主体、道具、动作反应、切镜、说话人，以及**与镜头同步的现场声（diegetic audio）** | 镜头时间线 + 卡点音效绑时刻：`At 00:01.800 …`、`At 00:03.100 …`；首镜 `[Shot 1]` 不带时间戳；后续切镜 `[Shot 2] At 00:05.000, the camera cuts to …`，时间递增且片长内；对白写 `<d>[Chinese] …</d>` 并给稳定说话人编号 `(S1)` |
| `overall_soundscape` | **1–4 句英文一段话**，概括全片环境声、物理动作声、非语言人声（wind、rain、traffic、**footsteps**、fabric movement、impacts、breathing、laughter、panting）；对白 / 唱 / 画内音乐不在这里重复 | 只写全片贯穿的声；要主推某声源就写 `stand out clearly and carry the whole clip` / `is the loudest and most prominent part`；不堆否定句 |
| `non_diegetic_music` | **1–3 句英文**，只写乐器、速度、节奏、力度变化；**不写情绪词**；没有配乐写 `N/A`；完全无声才用 `overall_soundscape: N/A` | 本集不铺配乐 → 直接 `non_diegetic_music: N/A`（这就是「不要配乐」的正确写法，不花字） |

要点：
- 全篇英文；只有对白 / 歌词 / 画面可见文字保留原语言。
- 官方没有「把声音写在末尾」或「一秒四层」的规则；顺序就是三字段固定顺序。
- 官方示例里 `footsteps` 只出现 2 次（`light footsteps`、`wet footsteps`），**没有专门的脚步声教程**。

---

## 3. 参考模式（带参考图 / 视频 / 音频）：六段式

`subject_definitions` → `summary` → `retention_analysis` → `detailed_description` → `overall_soundscape` → `non_diegetic_music`

- 带参考素材时必须用六段式，否则参考可能被无声忽略。
- 每段参考音频标 `<Audio N>` 并写关系：`fully_copy`（整条成片音轨）/ `partially_copy`（复制某段或某层，可叠加）/ `reference`（只借音色、节奏、风格、质感）/ `weak_reference`（只保留大类氛围）。
- 声音归属：**卡在某个镜头的音效与对白留在 `detailed_description`**；贯穿全片的环境与物理声写 `overall_soundscape`；观众独听的配乐写 `non_diegetic_music`。参考音频的关系声明也写进它所属的那一层。

---

## 4. 可直接复用的模板

### 4.1 脚步 · 重低频三段式（10 s，已实测，LumaCraft 原文 1377 字符）

```
integrated_multimodal_description: [Shot 1] Live-action, cinematic, a low fixed shot frames the grey-blue brick floor of a quiet Song-dynasty courtyard in soft early-morning light. Only the floor and the hem of a long pale robe enter the frame, no face, no hands, no props. The camera holds completely static. From the right edge, a pair of beige cloth-soled shoes slides slowly into frame; at 00:01.800 the leading left shoe lifts and hangs in the air, then lowers slowly and at 00:02.600 the left sole presses down heavily onto the old brick in one slow, heavy footfall with a deep resonant low thud. At 00:05.200 the right shoe lifts and hangs, then lowers slowly and at 00:06.000 the right sole lands in a second identical slow, heavy footfall with a deep resonant low thud; the feet settle together and stand still by 00:07.600 until the end of the clip.

overall_soundscape: A quiet morning courtyard with a very faint, low room tone. Two slow, heavy, close-miked footfalls of cloth-soled shoes on old brick stand out clearly and carry the whole clip: each footfall lands with a heavy low thud, a deep resonant thud with real weight and a warm low-frequency ring that rolls off smoothly, followed by a soft, brief cloth-and-leather contact texture. The deep thud is the loudest and most prominent part of each footfall. No other sound is present.

non_diegetic_music: N/A
```

变体：5 s 轻脚版把 `slow, heavy / heavy low thud / deep resonant thud` 换回 `crisp, dry / short soft low thud / dry, crisp leather-and-cloth contact texture`，落点写 `00:01.600`、`00:03.100`（提交参数见 `_ledger/reviews/SCNET_LumaCraft_create_video_提交参数_三段式脚步_5s_v1.json`）。
画面外事实：LumaCraft 上两版都是 3 枚事件而不是 2 枚，模型按自己的画面节奏发声；落点写 `At …` 只能给「节奏倾向」，不能当硬卡点。

### 4.2 环境声 · 无对白（5 s）

```
integrated_multimodal_description: [Shot 1] Live-action, cinematic, a fixed wide shot of an empty Song-dynasty courtyard at daybreak. Grey brick paving, a wooden corridor with upturned eaves on the left, bamboo leaves moving slightly at the right edge, thin morning mist. The camera stays completely static; no people enter the frame.

overall_soundscape: Gentle morning wind moves through bamboo leaves across the whole clip. Sparrows chirp softly from under the eaves in short, irregular phrases. A distant temple bell tolls once around the middle of the clip, and a small wind chime near the corridor rings once in the breeze. A quiet courtyard room tone holds underneath.

non_diegetic_music: N/A
```

要卡某一秒响（风铃 / 钟磬）就把那一句移到主字段并带 `At 00:0X.XXX`；同时有人物对白时，按第 5 节预期环境会被压得很低。

---

## 5. SCNet LumaCraft 通道边界（实测截至 2026-12-26，累计 250 光豆）

| 测试 | 写法 / 时长 | 花费 | 结果 | 判读 |
|---|---|---|---|---|
| S04-C06-P1 文本（含对白） | 中文整段 prose / 6 s | 60 | 20–150 Hz 占整轨 18.3%，12 枚低频 thump（−29～−38 dBFS）；ASR 出对白；AudioSep 仅 speech≈keys 一层 | 有对白时环境被压（与 HF #82 同向） |
| S01-C14-P1 多参考 | 中文 prose + 2 张头像参考 / 5 s | 50 | 20–150 Hz 0.0%，只有高频脉冲噪底＋低中频嗡声，无脚步 | 未用三段式，参考图拉不动声 |
| 单源脚步 文本 | 中文 prose＋末尾否定堆 / 5 s | 50 | 96% 能量为 82 Hz 嗡声；2 枚中频「嗒」（−25.6 / −23.5 dBFS） | 三段式前的最差基线 |
| 三段式脚步 v1 | 英文三字段 / 5 s | 50 | 地板干净（−60 dBFS），3 枚短瞬态（−31.2～−34.0，SNR +20～+23），体心 567–1151 Hz，63/125 Hz 仅 +0.8～+3.4 dB | 干净但无低频体 |
| **三段式重低频 v2** | 英文三字段＋slow/heavy＋heavy low thud / 10 s | 100 | 见下 | **100–200 Hz 闷响体补上；60–100 Hz 浅；余振短** |

**v2 关键数（口径：`EP01/drafts/平台测试_SCNET_LumaCraft_三段式脚步_重低频_10s_v2/`）**
- 整轨 rms −50.8 dBFS、peak −21.7；事件 3 枚 t=3.252 / 4.333 / 8.045，峰 −22.8 / −23.8 / −21.7，SNR +32.7 / +30.1 / +33.6 dB，占混音能量 76.4%。
- 20–200 Hz 绝对峰 −30.6 / −30.1 / −26.5 dBFS（v1 为 −52～−54）；低带−中带峰值差 −4.7 / −2.5 / −1.1 dB；体心 261 / 235 / 218 Hz。
- 事件本体占比：60–200 Hz 合计 36.1 / 76.3 / 59.6%，其中 100–200 Hz 33.4 / 73.5 / 55.0%，**60–100 Hz 仅 2.6 / 2.8 / 4.6%**，20–60 Hz ≈0；峰→−10 dB 衰减 4 / 1 / 10 ms（**无 40–120 ms 余振**）。
- 对位：e2＝右脚落定 ✔；e3＝并步站定中段 ✔（非新落步）；**e1 早于左脚可见放平 0.35–0.7 s ✘**。
- ASR：VAD 0 段，无台词。AudioSep 8 查询：footsteps / wood_steps / thud / knock / speech 五轨两两相关 0.992–0.998（同一门控副本，无独立低频层）。

**通道结论**
1. **稳出**：官方三段式 + `slow, heavy` + `heavy low thud / deep resonant thud` + 10 s → `100–200 Hz 实心低中频闷响脚步`，SNR +30 dB 以上、主导混音，**可切单发素材**（e2/e3 对位可用，e1 当纯素材）。
2. **不稳 / 不出**：60–100 Hz 沉底、20–60 Hz、长余振；事件数量与时刻；有对白镜头的环境层。
3. **计价与流程**：`get_quote` 实测 keyframes 文生 5 s＝50、10 s＝100 光豆（按秒线性）；每日额度 300；先报价→报用户批→`create_video`→轮询，约 3 分钟出片。提交前必须带 `referenceImages: []`（文生模式缺它会挂起）。
4. **不要指望拆轨**：AudioSep 在生成混音上拆不出独立脚步/环境层；生成结果只能整段当素材或参考。

---

## 6. 正片落地口径

1. **对白 / 画面**：走视频模型（含原生音频，但别把环境层与低频层压在它身上）。
2. **后期独立铺**：脚步 FOL、环境 AMB / 房间底噪 RT、60–100 Hz 沉底与长余振一律后期独立轨；可拿生成的三枚事件做节奏参考或单发素材底。
3. **B6 五层声轨 ↔ 生成字段映射**（B6 草稿已使用这些字段名，模板层面是否统一改写由用户另行裁定，本 SOP 不改 B6）：

| B6 层 | 生成字段 |
|---|---|
| RT 房间底噪 | `overall_soundscape` |
| AMB 环境声 | `overall_soundscape` |
| FOL 拟音（脚步等） | 全片概括入 `overall_soundscape`；卡点短句入 `integrated_multimodal_description`（参考模式入 `detailed_description`） |
| SFX 效果音（角门「呀」等） | `integrated_multimodal_description`（参考模式入 `detailed_description`），带 `At …` |
| MUS 配乐 | `non_diegetic_music`；不用就写 `N/A` |

4. **分析 / 复算工具**（`_ledger/_tools/audio_sep/`）：`analyze_native_clip.py`（电平 / 频带 / 瞬态）、`analyze_heavythud_detail.py`（逐事件分频＋1/3 倍频，含 v1 同口径复算）、`build_heavythud_stems.py`（AudioSep 8 查询＋指标＋频谱对照）。AudioSep 离线三变量：`HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1`，`PYTHONPATH=_ledger/_tools/audio_sep/pylibs2`。
5. **提交 / 轮询工具**（`_ledger/_tools/c3_wm/`）：`scnet_agent.py --mcp`（主会话 `01a2adb1…`，不换会话）、`scnet_poll_luma.py <requestRef> <outdir> 25 15`。

---

## 7. 尚未验证（下一步可选，均需用户批）

- MiniMax 官方开放平台直连（`platform.minimaxi.com`）：先 `H3-Context-IR` 拿官方扩写，再交 `MiniMax-H3` / `Highspeed` / `Max`——需要 API Key，未测。
- SCNet MaaS 的 Seedance 2.5 / 2.0（`generate_audio: true`，4–30 s）——需要 API Key，未测；三字段写法可借，底层不是 H3，效果未知。
- LumaCraft 第三次调参（`sub-bass thud`、`deep wooden floor resonance`、`low bass thump`，50 光豆）——未跑，待批；余 50 光豆（次日重置 300）。

---

## 8. 留痕

- 调研报告：`_ledger/reviews/MiniMax_H3_脚步声与环境声_官方口径调研_v1.md`（7 节：官方结论 / 原文摘录 / 非官方证据 / 对照实测 / 可执行方案 / 来源清单 / 留痕）
- 原始抓取与双路失败日志：`_ledger/reviews/raw_research_20261226_minimax_audio/`（自 WorkBuddy 临时工作区复制入项目；`official/` 为空，官方原文以摘录形式在报告 §2）
- 四次实测落裁：`_ledger/reviews/SCNET_LumaCraft_EP01_S04-C06-P1_音频测试_v1_落裁记录_v1.md`、`…_S01-C14-P1_多参考音频测试_v1_落裁记录_v1.md`、`…_单源脚步_文本5s_v1_落裁记录_v1.md`、`…_三段式脚步_5s_v1_落裁记录_v1.md`、`…_三段式脚步_重低频_10s_v2_落裁记录_v1.md`
- 台账 §87；路由账本 `B-20261226-06`；提交参数 JSON ×4 在 `_ledger/reviews/`
