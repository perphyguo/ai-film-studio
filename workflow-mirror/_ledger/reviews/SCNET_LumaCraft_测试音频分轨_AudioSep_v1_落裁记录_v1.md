# SCNET LumaCraft 测试音频分轨（AudioSep 零样本分离）落裁记录 v1

- 时间：2026-12-26 07:52–08:4x（GMT+8）
- 通道：本机 CPU 推理（零额度：0 光豆 / 0 光币 / 0 次 SCNet 或 MaaS 调用 / 0 生成）。
- 触发：用户问「你能把各个音轨都提取出来吗 包括脚步声 鸟鸣声」。
- 对象：两条测试片的原生音轨 —— `EP01/drafts/平台测试_SCNET_LumaCraft_S04-C06-P1_音频验证_v1/audio_v1.wav`、`EP01/drafts/平台测试_SCNET_LumaCraft_S01-C14-P1_多参考_v1/audio_v1.wav`（均为单条 AAC-LC 32 kHz 立体声混音，无原生分轨）。

## 1. 方法
1. `ffprobe` 复核：两 MP4 各仅 1 条音频流（AAC-LC，stereo 32000 Hz，184,454 / 174,581 bps；容器 6.592 s / 5.184 s）→ 源文件不存在分轨。
2. 试 Demucs 4.1.0 `htdemucs`（装于 `_ledger/_tools/audio_sep/pylibs`，CPU；首次模型缓存损坏 84,119,964 B vs 远端 84,141,911 B，已重下并改名校验通过）→ **不适用**：S04 全塞 `vocals`（−36.1 dBFS）；S01 `vocals`＝原混音、`other` 造出 −32.8 dBFS 的 150–500 Hz 能量（原混音该频段 0.0%）→ 判幻觉层，产物删除、仅留此记录。
3. 采用 **AudioSep**（Audio-AGI/AudioSep，`audiosep_base_4M_steps.ckpt` 1.26 GB + CLAP `music_speech_audioset_epoch_15_esc_89.98.pt` 2.35 GB，经 hf-mirror 下载；环境 `pylibs2`：torch 2.10.0+cpu / torchaudio 2.10.0 / torchvision 0.25.0 / librosa 1.0.1 / huggingface_hub 1.33.0 / transformers 5.9；代码两处补丁：`factory.py` CLAP `strict=False`、hub 降级；推理脚本 `_ledger/_tools/audio_sep/audiosep_run.py`，组装 `build_stems_deliverable.py`）。32 kHz 单声道、CPU，模型加载 13–16 s，单查询 4–6 s。10 个文本查询（S01 6＋5 替代词复测，S04 6）共 17 条分轨。

## 2. 核心发现（指标见 `EP01/drafts/SCNET_LumaCraft_测试音频分轨_v1/分轨指标_v1.json`）
- **S01-C14-P1 多参考 5 s**（mix rms −32.1 dBFS）：6 个查询只分得出 **2 层**——
  - 高频层：footsteps / birds / cloth / wind 四查询结果两两相关 0.996–0.999（同一层），rms −36.3～−36.4 dBFS，频段 1.5–4k 79–81%、4–9k 19–20%，为 3–8 kHz 连续脉冲噪声（包络周期 0.16/0.24 s）；替代词 wood_steps / sparrows / rustle / jingle 与对应基础轨相关 0.982–1.000。
  - 低中频层：chimes 与 bell 相关 0.922（同一层），rms −34.3 / −36.0 dBFS，150–1500 Hz 占 99.9%，主导峰 328/332/352/391/660 Hz 持续嗡声；temple_bell 与 chimes 相关 0.998。
  - 原混音 20–150 Hz 仅 −38.4 dB（相对总能量）→ 无脚步撞击低频；→ **该片无可分离的脚步，也无鸟鸣**。
- **S04-C06-P1 文生 6 s**（mix rms −36.1 dBFS）：speech rms −36.2（corr 1.000，残差 −68.6 dB）、keys rms −36.3（corr 0.998），speech~keys 0.998 → 只有「对白+钥匙」整体一层；footsteps −68.4（−32.3 dB）、birds −67.4（−31.3）、chimes −68.3（−32.2）、bell −63.0（−26.9）→ 均不存在（泄漏残差）。

## 3. 产物
`EP01/drafts/SCNET_LumaCraft_测试音频分轨_v1/`：
- `原混音/`（2 份 mono32k 原混音）、`分轨_S01-C14-P1_多参考/`（01_脚步/02_鸟鸣/03_衣料摩擦/04_微风/05_风铃/06_钟磬）、`分轨_S04-C06-P1_文本/`（01_人声/02_钥匙串/03_脚步/04_鸟鸣/05_风铃/06_钟磬）
- `图表/` 两张分轨频谱对照 PNG；`分轨指标_v1.json`；`SHA256_v1.txt`；`分轨说明_v1.md`；`_audiosep_out/`（原始查询输出含 5 条替代词）；`输入/`（原 wav 拷贝）
- 文件名 01_脚步 / 02_鸟鸣 等**仅代表所用查询词**，实为模型最接近成分（S01 实为同一高频层，S04 为泄漏残差），说明 v1 §3 已写明。

## 4. 边界
仅分析草稿，不进 EP01 正片；`approved/`、`shots/`、D1/D2/D3、B0、两锁、manifest 未改；未切换 SCNet 会话、未发任何 MCP 生成调用。台账 §83；路由账本 `B-20261226-02`。
