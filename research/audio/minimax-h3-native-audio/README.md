# MiniMax H3 原生音频：官方提示词写法与 SCNet LumaCraft 通道边界

来源：《西厢记》21 集工作流 `_ledger/`（2026-12-26 迁入）。只收录文本：方法文档、调研、试验落裁；不含媒体文件、密钥、一次性 quoteRef 令牌（提交参数与报价原件留在本地工作流 `_ledger/reviews/`）。

## 文件

| 文件 | 内容 |
|---|---|
| `SOP_MiniMax_H3_native_audio_v1.md` | 可执行 SOP：官方 6 条硬口径、三字段（基础）/ 六段式（参考）写法、可复用的脚步与环境声英文模板、LumaCraft 五次实测边界表、正片后期铺层口径、B6 五层声轨 ↔ 生成字段映射 |
| `MiniMax_H3_official_audio_research_v1.md` | 官方口径调研（2026-12-26）：官网 / 开放平台文档 / 官方 GitHub / HuggingFace 原文摘录与链接、非官方社区证据单列、对照实测、来源清单 |
| `Public_cases_ambient_footsteps_v1.md` | 网上公开案例汇编（2026-12-26）：A 类 6 项带 dB 测量真跑、B 类 3 项中式/古风真跑、C 类社区负面证据与本地 audio-only 玩法、D 类 3 个提示词库；与我方五轮实测交叉印证 |
| `experiments/drop_record_threefield_5s_v1.md` | 实测 4：官方英文三字段 5 s（50 光豆）——干净地板 + 3 枚短瞬态（SNR +20～+23 dB），无 60–200 Hz 闷响体 |
| `experiments/drop_record_threefield_heavythud_10s_v2.md` | 实测 5：三段式重低频 10 s（100 光豆）——100–200 Hz 闷响体补上，60–100 Hz 仅 2.6–4.6%、无余振；3 枚事件中 2 枚对位 |

前三次实测（S04 6 s 文本、S01 5 s 多参考、单源脚步 5 s）的落裁记录与全部提交收据留在本地工作流 `_ledger/reviews/`，未入库。

## 结论摘要（截至 2026-12-26）

- 官方没有独立脚步声/环境声模型或 API；唯一音频开关是 `generate_audio`；无音量/分轨参数；脚步声等靠「提示词三字段 + `H3-Context-IR` 扩写」。
- SCNet LumaCraft（第三方托管的 H3，非官方开放平台）：中文 prose 三次均未出可用脚步/环境层（累计 160 光豆）；官方英文三字段 5 s 出干净地板与短瞬态但无低频体（50 光豆）；加 `slow, heavy` + `heavy low thud / deep resonant thud` 延长到 10 s 后补上 **100–200 Hz 低中频闷响体**（事件本体 60–200 Hz 占 36 / 76 / 60%，SNR +30 dB 以上，占混音能量 76.4%），但 **60–100 Hz 仅 2.6–4.6%、20–60 Hz 几乎为零、无 40–120 ms 余振**，事件时刻与数量不可控（要求 2 枚实际 3 枚，其中 1 枚早于可见落点 0.35–0.7 s）。
- 公开案例交叉印证：Raydance 结构化 `quiet room` −70 dB vs 不写声音 −29 dB、OmniaKey 三字段 −18.7 dB vs 纯文字 −43.4 dB（三字段是硬门槛）；时间码非硬卡点（OmniaKey 7.00→7.25 s）；有对白时环境声被压低（HF #82）；全网无 60–100 Hz 沉底或长余振的量化案例。
- 正片口径：对白/画面走视频模型；脚步、环境、60–100 Hz 沉底与长余振走后期独立铺层；生成混音拆不出独立层（AudioSep 相关 0.992–0.998）。

## 对照本地工作流

- SOP：`_ledger/SOP_MiniMax_H3_原生音频_提示词写法与通道边界_v1.md`
- 调研：`_ledger/reviews/MiniMax_H3_脚步声与环境声_官方口径调研_v1.md`
- 公开案例汇编：`_ledger/reviews/MiniMax_H3_环境音_公开案例汇编_v1.md`
- 落裁与收据：`_ledger/reviews/SCNET_LumaCraft_*_落裁记录_v1.md`、`SCNET_LumaCraft_create_video_提交参数_*.json`
- 原始抓取与双路失败日志：`_ledger/reviews/raw_research_20261226_minimax_audio/`（未入库）
- 分析工具：`_ledger/_tools/audio_sep/`（`analyze_native_clip.py`、`analyze_heavythud_detail.py`、`build_heavythud_stems.py`）、`_ledger/_tools/c3_wm/`（`scnet_agent.py`、`scnet_poll_luma.py`）
