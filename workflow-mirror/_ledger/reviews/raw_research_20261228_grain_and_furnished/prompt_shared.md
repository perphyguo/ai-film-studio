# 共同事实包：电影颗粒感 与 「陈设型」画面可行性（三方独立只读研究）

## 背景与用户原话（2026-12-28 10:47）
> 「还有一个问题 你知道 电影颗粒感 是什么吗 听说颗粒感能增加电影感 我们目前有颗粒感吗。 还有 现在你有办法生成陈设行的画面看看效果吗 之前gemini做的视频画面就很丰富， 在现有条件下 如何生成陈设行画面 可以和codex gemini讨论一下」

「陈设行」= 「陈设型」（furnished / prop-rich / set-dressed）画面：相比当前 S01 素净留白型廊道，画面里有更多家具、陈设、灯具、屏风、垂幔、器物、植物层次。用户上一轮刚认同「当前院子干干净净本身可能没问题，是整体景观设计风格问题」，本轮想**另看一版陈设型的效果**，而不是立即替换 S01 已有定调。

## 已知项目事实（只读核对，可作为依据）
1. **唯一全局风格锁** `bright02-v2`（`_ledger/style_lock_bright02.json`，用户裁定、不可擅改）：
   - `primary_style`: 亮02 江南素雅青白风（Kodak Vision3 250D）
   - `global_style_head` 原文含：`spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.`
   - `global_style_tail`：`Avoid: dark gloomy grading, muddy brown shadows, 3D CGI rendering, airbrushed plastic doll skin, glossy polyester costumes, garish oversaturated neon pink blossoms, flat studio flash lighting, HDR over-sharpening, text, watermarks, or borders.`
   - `material_rule`：旧而不破，朱漆完整、灰泥完整、金身哑光不斑驳，禁 `dusty / peeling / decay` 作正向触发词。
2. **实测颗粒强度**（2026-12-28，对 1344×756 成图平坦无边缘区做 σ=1.0 高斯高通残差 MAD 稳健标准差，单位 0–255 灰阶）：
   - `AB_D_25d_2img.jpg` = 1.45；`E1_Dbase_detail.jpg` = 1.38；`E2_WM15_detail.jpg` = 2.04；`AB_A_prompt_only.jpg` = 1.56；廊道实景锚 `CROP-S01-Corridor_clean_v2.jpg` = 1.23。
   - 即：提示词层写了 fine organic 35mm film grain，但实际输出的高频颗粒接近 JPEG 量化与微纹理底噪量级，肉眼几乎不可见。此前 `EP01_S04C12P1_特写级柔雾AB_生成端与后期端对照_v1.md` 中，生成端 775 字符强变体句仍只出轻雾弱光晕，而**后期端显式加「细颗粒」**才接近用户参考图的电影感。
3. **S01 场景事实表与 Gate 0**：`EP01_S01_场景事实表_v1.md` 与冻结锚 `Plate-D_EP01_正厅内门反打空景_v1.jpg`、`Plate-Coffin_EP01_偏殿寄柩空景_v1.jpg`、`CROP-S01-Corridor_clean_v2.jpg`；E1/E2/SOP v2.1 已定型「素净留白型布景，丰富感来自材质/光学/表演而非陈设密度」，4 图细节裁片分层未获准启用，4 图 API 需另行批准。
4. **既有资产与历史**：`资产/02_场景/` 中多为早期不兼容方案（小青砖、矮几、壁灯、无垂幔），禁止直接复用为 S01；旧版 Gemini v4.1 视频（用户称「画面很丰富」，含 coffin / 崔莺莺 / 红娘 / 小厮等元素）与 S01 现行事实表存在冲突，仅作风格参照而非事实权威。`approved/`、`shots/`、既有 manifest、风格锁、冻结锚均不得改动。
5. **现有生成通道**：内置 `generate_image`（≤3 图、0 光豆，当前 429 配额锁约至 12-28 11:10）；API `gemini-nano-banana-3`（≤14 图、HIGH thinkingLevel、1K、需用户批准，禁止半批混用通道）；Blender 5.2 + gpt-6.3-astra 可 0 额度程序化建模/渲染白模与 2.5D 底图；本地有 ffmpeg / OpenCV / Pillow 可做后期颗粒与色彩处理。

## 请分别回答的问题（各自独立判断，不得参照其他专家结论）

### Q1｜电影颗粒感
1. 电影颗粒感（film grain）的物理与感知定义是什么？与数字噪点、JPEG 块噪、锐化噪声、纹理普查的区别？
2. 为什么它会被认为「增加电影感」？在哪些画面有效、哪些画面反而有害（尤其 16:9 漫剧、高调亮02、1K 静帧与后续视频逐帧连续性）？
3. 结合上面实测的 1.38–2.04/255 与风格锁原文，判断「我们目前有颗粒感吗」，并给出可执行的补强路径（生成端 vs 后期端；静帧 vs 视频；强度量级与验收量化指标）。

### Q2｜「陈设型」画面在现有条件下如何生成
1. 若用户想**另做一版陈设型样张看效果**（不替换 S01 已冻结的素净留白定调），最小可行路径是什么？给出具体参考图组合、张数、通道、提示词分工与 whether 需要新增白模/锚。
2. 陈设密度上升与既有「单权威锚 + Gate 0 + 场景事实表」体系的冲突点在哪？如何在不污染主线的前提下做**平行分支**？哪些陈设属于「可自由增生」，哪些属于「必须单点权威」？
3. 若要兼顾「白模的一致性」与「陈设型的丰富度」，推荐哪种具体链路（纯文本多参考 / 精细白模 + 陈设提示词 / 2.5D 混合底图 + 陈设层 / Blender 完整搭景再转绘），各自成本、风险与成败关键是什么？
4. 颗粒感与陈设型风格是否互相加强或互相干扰？给出搭配建议。
5. 给出**最小验证方案**（建议 1–3 张图、0–少量额度、明确对照组与打分维度），并标注哪些动作必须先获用户批准。

## 输出要求
- 完整 Markdown 报告作为 stdout 返回；本轮**只读讨论**，禁止调用生图/3D 生成、禁止修改项目文件。
- 明确区分「已事实核实」「工程推断」「待验证假设」；不要虚构本包未提供的数据。
