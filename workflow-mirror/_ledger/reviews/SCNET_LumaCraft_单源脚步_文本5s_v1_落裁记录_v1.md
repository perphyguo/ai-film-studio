# SCNET LumaCraft 单源脚步测试（keyframes 文生 5 s）落裁记录 v1

- 时间：2026-12-26 11:27–11:45（GMT+8）
- 触发：用户对「下一步只让它单测一个声源（布履踩青砖两声脚步）再用 AudioSep 验证」答「需要跑」。
- 通道：SCNet 客户端 CLI → 主会话 `01a2adb1…`（未换会话）→ `connector-lumacraft`；`get_quote`（generation_mode=keyframes、5 s、0 参考图、16:9、light_beans）= **50 光豆**，`quoteExpiresInSeconds 600`；`create_video` requestId `wb_ep01_single_footsteps_20261226`、referenceMode `text`、referenceImages `[]`、durationSeconds 5、16:9。
- 结果：`requestRef 808e9956-24c4-4009-b454-8f29e3ce54f3`；11:29:52 提交（UTC 03:29:52）→ reviewing → in_progress 69% → finalizing 99% → **11:31:37 completed**（约 1 分 45 秒）；余额 250→**200 光豆**；`activeJob: null`、`lastCompletedJob` 即本任务。
- 产物（`EP01/drafts/平台测试_SCNET_LumaCraft_单源脚步_5s_v1/`，`approved_by: null`）：
  - `LUMACRAFT_EP01_单源脚步_文本_原生音频测试_5s_v1.mp4` 796,826 B，`d2dd611e…`；H.264 1344×768/24 fps/124 帧/5.184 s；AAC-LC 32 kHz 立体声 176,972 bps（单条混音）
  - `audio_v1.wav`、`ffprobe_v1.json`、`frame_01..05_s1fps.jpg`、`contact_5s_v1.jpg`、`analysis_v1.json`、`spectrum_wave_low_v1.png`、`分轨_AudioSep/`（8 条查询轨）、`分轨指标_v1.json`、`图表/单源脚步_分轨频谱对照_v1.png`、`分析说明_v1.md`、`SHA256_v1.txt`、`_audiosep_out/`
- 提示词（45 字级别）：清晨崔府正厅内景，28mm 固定低机位，画面只拍青砖地面与一双米色布履：布履自右侧缓步入画，沿青砖地面前行两步（左脚、右脚各落一步）后站定，镜头不动。同期声音只有脚步：布履布底踩青砖的两声清晰轻脚步，一声、紧接着半步后第二声，无拖尾。不要人声、不要旁白、不要台词、不要鸟鸣、不要风铃、不要钟磬、不要风声、不要环境底噪、不要配乐、不要字幕。16:9，5秒。
- 验收（工具复算＋目检；人耳以用户为准）：
  - 画面：1 s 空青砖地，2 s 一只米色布鞋黑裤脚入画，3 s 踩步中，4–5 s 双脚站定；固定机位；无人物全身/无脸。
  - 原生音轨：rms −38.8 dBFS / peak −23.5；无 ≥0.2 s 静音；频段 20–150 Hz **1.4%**、150–500 Hz **74.5%**、500–1500 Hz 20.3%、1.5–4 kHz 3.7%；持续声 = 82 Hz 谐波列（82/164/248/330/371/441/496/660/742/783/992 Hz…）全程连续；瞬态仅 t=2.03 s（−25.6 dBFS，+7 dB）与 t=3.735 s（−23.5 dBFS，+9–10 dB），间隔 1.70 s，约 10–20 ms，±30 ms 窗合计占全片能量 3.6%。
  - ASR：faster-whisper base/small，VAD 过滤后无语音段 → 无台词（无 VAD 时输出「我认识你」「字幕by索兰娅」等，no_speech_prob≈0.55，判静音幻觉）。
  - AudioSep：footsteps 轨 −57.8 dBFS（−19.0 vs mix）、corr 0.170、**96.6% 能量在两次瞬态窗内**，主频 328/379 与 277/363 Hz、质心约 700–780 Hz、无低频撞击；wood_steps 同（相关 0.988）；speech/cloth/birds/chimes/wind 全塌缩为同一对瞬态（彼此 0.97–0.996）；bell 轨 −49.1 dBFS（−10.3，corr 0.576，150–500 Hz 84.9%，g 0.175）只覆盖部分嗡声。
- 判定：**单源脚步未生成成功** —— 96% 能量为持续 82 Hz 谐波嗡声，脚步只剩两枚中频短「嗒」（非厚实低频脚步），且非单一声源（嗡声为主体）。与 S04 文本 6 s（12 个低频 thump、20–150 Hz 18.3%）、S01 多参考 5 s（20–150 Hz 0.0%、高频噪底＋低中频嗡声）合看：该通道三次都未稳定产出 50–200 Hz 低频脚步撞击。
- 留痕：`_ledger/reviews/SCNET_LumaCraft_create_video_提交参数_单源脚步_5s_v1.json`；`_ledger/_tools/audio_sep/` 新增 `analyze_native_clip.py`、`build_footsteps_case.py`；台账 §84；路由账本 `B-20261226-03`。未改 `approved/`、`shots/`、D1/D2/D3、B0、两锁、manifest。
- 待用户定：是否再跑一版（如带人物/动作用的完整镜头＋「重步踩青石板、低沉厚实」或 keyframes 首帧引导；现余 200 光豆）；或就此定「正片脚步/环境层走后期自备音效」。
