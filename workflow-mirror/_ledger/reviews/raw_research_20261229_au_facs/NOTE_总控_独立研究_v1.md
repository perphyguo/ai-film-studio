# 总控独立研究笔记：AU / FACS 能否、如何融入本剧工作流（v1）

> 写作时点：2026-12-29 10:52 前后，**在 Codex 与 Gemini 回报到达之前成稿**（保持三路独立；之后的对照与裁定另文 `REVIEW_AU_FACS_三路合研_v1.md`）。
> 性质：调研稿，0 生成、0 付费、0 改 `approved/`。所有价格/许可/版本均为 2026-12-29 抓取，可能有变。

---

## 0. 先答「知道吗」

知道。**FACS**＝Facial Action Coding System（面部动作编码系统），Ekman & Friesen 1978 初版，Ekman、Friesen & Hager 2002 修订；**AU**＝Action Unit（动作单元），把面部动作拆成「哪块肌肉在动、强度几档、什么时候起止」的描述性编码。它**不是情绪分类器**——编码结果只是一串 AU（如 `AU1B+AU4B+AU15A`），情绪是后来才解释的 [1][2][3]。也要防一个歧义词：本行的「AU」在古装剧表里也常被看成「安庆」之类，但和「FACS」连写，基本只有这一种所指。

## 1. 事实层（总控已核实）

| 项 | 事实 | 来源 |
|---|---|---|
| 版本 | 1978 初版；**2002 修订版是现行唯一应拿来打分的版本**（PEG 原话：the 2002 manual is the current version, and it is the only one that should be used for scoring today） | [2] |
| 手册与考试价格 | FACS Manual **$350**（527 页 PDF＋197 页 Investigator's Guide＋示例照片视频）；FACS Final Test **$50**（34 题视频考）；官方称自学约 **50–100 小时**；另有 Erika Rosenberg 的 5 天工作坊；**EMFACS 只发给通过 Final Test 的人** | [2] |
| AU 数量 | 文献常引「**44 个 AU**」：Sensors 2022 表列 1–28（含 8、19、21）、29–39、41–46 共 44 个**面部**动作（含眼睑 41–46）；**头 51–58（8 个）、眼球 61–64（4 个）另计**；另有 Action Descriptor（AD，如 50 Speech、80 Swallow、82 Shoulder shrug、84/85 摇头点头…）与可见性码 70–74；编号有跳号（无 3、47–49、59、60…）。CMU 页把 51–58/61–64 与上面并列为「FACS」一览 | [1][4][5] |
| AU vs AD | AU＝单块或一组肌肉的收缩/放松；AD 是「可能动用多组肌肉的整体动作」（如下颌前伸），肌肉基础不明确、描述精度低于 AU | [1] |
| 强度 | 字母 **A–E**：A Trace（痕）/B Slight（轻）/C Marked·pronounced（明显）/D Severe·extreme（重）/E Maximum（此人极限），如 `AU1A`…`AU1E`；单侧记 `R`/`L`，不对称记 `A`，M 前缀为修饰/复合码。2002 版起 AU25/26/27、AU41/42/43 也按强度计 | [1][5] |
| 情绪原型（不是定义） | Happiness 6+12；Sadness 1+4+15；Surprise 1+2+5B+26；Fear 1+2+4+5+7+20+26；Anger 4+5+7+23；Disgust 9+15+17；Contempt R12A+R14A。PEG：EMFACS 产出的仍是 FACS 码，"data have to be interpreted into emotion categories"；原型表在手册 Table 10-2 | [1][2] |
| 笑的两类 | Pan-Am 笑＝颧大肌单独（12，可自愿）；Duchenne 笑＝颧大肌＋眼轮匝肌眶部（12+6）。**对「红娘捂嘴偷笑」「莺莺不露齿」这是关键一对** | [1] |
| 可靠 AU（BP4D 12-AU 协议，2024–2026 SOTA 均值 F1） | AU6 79–80、AU10 84–85、AU12 **88–90**、AU7 79–80、AU14 64–69、AU17 65、AU4 62–63、AU1 62–63、AU15 55–57、AU24 55–59、AU23 ~53、AU2 50–52 → **颊/唇拉/眼周收紧类可靠；眉内/外、嘴角下压、唇紧类弱** | [6] |
| 可靠 AU（DISFA test，SOTA） | AU25 97.6、AU12 81.7、AU1 76.4、AU4 74.2、AU26 69.6、AU2 66.1、AU6 58.5、AU9 57.2 | [7] |
| OpenFace 2.2.0（2018） | 输出 **17 个 AU 强度（0–5）**：01/02/04/05/06/07/09/10/12/14/15/17/20/23/25/26/45；**18 个 AU 出现**（另加 28）。官方文档自注：单人、有表情变化的视频最准；`FaceLandmarkImg`／`VidMulti` 较不准 | [8] |
| OpenFace 许可 | **学术/非营利·非商业研究专用**（Copyright.txt 原文 "ACADEMIC OR NON-PROFIT ORGANIZATION NONCOMMERCIAL RESEARCH USE ONLY"）；商用须经 CMU Flintbox 另行授权 | [9][10] |
| OpenFace 3.0（FG 2025） | CMU MultiComp 重写：单一轻量多任务（关键点＋AU＋注视＋情绪），29.4M 参数、CPU 实时、`pip install openface-test`；Noldus 对比文：3.0 只出 **8 个 AU**（2.2 出 16 个），许可仍学术非商业 | [11][12][13] |
| LibreFace / pyAFAR | LibreFace（2024）与 LibreFace 2.0（2026）：17 个 AU（12 强度＋5 状态）；pyAFAR：14 个（Noldus 文） | [12] |
| FaceReader 10（Noldus，商用） | **20 个 AU 含强度**；Noldus 自测 F1：FaceReader 88 vs OpenFace 3 81 vs OpenFace 2.2 61（**厂商自测，非独立**） | [12] |
| py-feat | 开源 Python 工具箱；`Detectorv1`（模块化，XGBoost AU 分类器＋ResMaskNet 情绪等）；`Detectorv2`（单一多任务：AU＋情绪＋valence/arousal＋注视＋头姿＋478 点 MediaPipe 网格＋**52 个 MediaPipe/ARKit blendshape**）。**代码 MIT（含商用）**，但**预训练权重另有条款**（v1/v2/Live 三份 notice，"permissions that remain unresolved"） | [14][15] |
| ARKit | `ARFaceAnchor.BlendShapeLocation`：52 个 blendshape，0–1；按眼/嘴/下颌/眉颊鼻/舌分组（如 browInnerUp、browOuterUpL/R、browDownL/R、cheekSquint、eyeBlink、eyeSquint、mouthSmile、mouthFrown、mouthPucker、mouthFunnel、jawOpen、noseSneer…）。**是 blendshape 不是 FACS**：近似对应但非 1:1（browInnerUp≈AU1、browOuterUp≈AU2、browDown≈AU4、cheekSquint≈AU6、eyeBlink≈AU45、eyeSquint≈AU7/44、mouthSmile≈AU12、mouthFrown≈AU15、mouthPucker≈AU18、noseSneer≈AU9、jawOpen≈AU26…；无独立对应 AU17/23/24/25 等） | [16] |
| AU 控图的生成式工具 | 研究阶段已有：**MagicFace**（arXiv:2501.02260，2025-01；SD＋AU 变化量条件做**静帧**表情编辑，代码 github weimengting/MagicFace）；同类 2025「Blendshape-Guided Diffusion」。**均为研究代码、要 GPU、只做静帧编辑**；**没查到任何公开证据表明闭源视频模型（MiniMax H3、可灵、即梦、Veo、Sora）能解析提示词里的 AU 编号** | [17][18] |
| FACS 不编码什么 | 肌肉动作之外的东西：**泪水/含泪、脸红、出汗、妆容、头面遮挡、目光落点以外的「神情」**——眼周湿润、眼眶红只能另用摄影/化装/美术语言写；「眼波流转」的韵味在节奏不在 AU | [1]（推断，基于其定义） |

## 2. 总控判断（先给结论）

1. **AU/FACS 在本剧的正确落点是「记法＋验收」，不是「控制通道」。** 现行管线的痛点是「表情对不对、稳不稳只靠形容词＋肉眼」，AU 恰好补的是**词**：把「克制」「眼里压着话」翻成 `AU4B+AU7A+AU24A（禁 AU6+AU12，禁露齿）` 这种可核对的东西。
2. **零成本三处立即可做**：B2 表演设计加「面部 AU 简记」一列；D3 提示词包加「表情（中文可拍）」一行（**只写翻译后的中文，不写编号**）；盲判加「表情三查」（目标 AU 到没到档／禁现 AU 有没有／首尾帧漂没漂）。
3. **现在不装工具。** OpenFace 非商业许可（商用要谈）、py-feat 权重条款未清、OpenFace 3 只出 8 个 AU、古装妆＋小脸＋戏曲程式三重域外——检测器只配当「旁证」，不配进正式链路。真要用，也只在近景/特写上抽 3 帧，且先用已过镜头校准。
4. **最大风险是「把工具当审美」**：FACS 是描述系统，不是情绪标准；把原型组合（如 1+4+15＝悲）当公式套在「克制的闺秀」上，会逼出夸张的苦相，和我们要的「眼里压着话」正相反。**强度档要压得低（克制类默认 B 档以内）**，这恰是 FACS 的字母档能帮我们锁的东西。

## 3. 《FACS 表情简记卡 v0》（总控版，未认证）

**主卡 12 码（面部）**

| 码 | 中文 | 肌肉动作一句话 | 可拍中文（写提示词用） | 常见误读 |
|---|---|---|---|---|
| AU1 | 眉内抬 | 内侧额肌，只抬眉头那一截 | 「眉心微抬」「内眉轻轻上挑」 | 与 AU2 混；单 1 不悲伤，1+4 才是悲的眉形 |
| AU2 | 眉外抬 | 外侧额肌，抬眉梢 | 「眉梢抬高」「挑眉」 | 单 2 是疑问/俏皮，不是惊讶全部 |
| AU4 | 皱眉压眉 | 皱眉肌＋降眉间肌，双眉下压、眉心起竖纹 | 「眉头微蹙」「眉心轻轻一压」 | 当「生气」；其实 4 只是专注/不悦/痛苦共用 |
| AU5 | 上睑抬 | 上睑提肌，瞪眼露上白 | 「眼睑微抬」「目光一轮」 | 当「惊讶」；惊要 5+26（+1、2） |
| AU6 | 颊抬 | 眼轮匝肌眶部，卧蚕鼓起、外眼角细纹 | 「眼角带笑」「颊上轻轻一提」 | 当「笑」；6 单独是「真笑用的眼」 |
| AU7 | 眼睑收紧 | 眼轮匝肌睑部，下睑上推、眼裂变窄 | 「眼睑略紧」「目光一凝」 | 与 44 眯眼混；7 是收紧不是眯 |
| AU12 | 嘴角上拉 | 颧大肌，嘴角向上向外拉 | 「嘴角微扬」「唇角一牵」 | 当「开心」；12 单出是礼貌笑（Pan-Am） |
| AU15 | 嘴角下压 | 降口角肌，嘴角往下垂 | 「嘴角微垂」「唇角往下一沉」 | 当「不屑」；15 也见于克制的悲、委屈 |
| AU17 | 颏抬 | 颏肌，下唇上推、下巴起皱 | 「下唇轻轻一抿」「颏部一收」 | 当「倔」；也见于忍泪 |
| AU23 | 唇收紧 | 口轮匝肌，唇变薄、口裂收窄 | 「双唇抿紧」「唇线收紧」 | 与 24 混；23 是收窄，24 是上下相压 |
| AU24 | 唇压紧 | 口轮匝肌，上下唇压在一起 | 「抿唇」「唇压住不说话」 | 当「生气」；24 是「把话咽回去」最像的一码 |
| AU25 | 双唇微启 | 降下唇肌或口轮匝肌放松，唇间露缝 | 「唇微启」「欲言又止」 | 当「说话」；无语音的微启才是情感信号 |

**副卡（头眼 6 码，表演/运镜最常用）**：AU51/52 头左/右转 · AU53/54 头抬/低 · AU55/56 头歪 · AU61/62 眼左/右转 · AU63/64 眼上/下看 · AU45 眨眼（瞬目，短）；AU43 闭眼（放松闭）；AU69 目光看向对方。**AU26 下颌下垂（微张口）** 作惊讶/看呆必备补码。

**用卡三条规矩**：① 记法只写「编号＋强度档」；② 进提示词只写「翻译后的中文」，编号永不进提示词；③ 禁现比必现更重要——写卡时必须同时写「不许出现的码」。

## 4. 六个本剧情境编码（总控版，示例）

| 情境 | AU 组合（强度档） | 必现 | 禁现 | 可直接进提示词的中文（一句） |
|---|---|---|---|---|
| 莺莺「压着话的克制」（对老夫人/对张生） | AU4A + AU7A + AU24A（+AU23A，+AU1A） | 眉心轻压、眼睑略紧、抿唇 | **AU6+AU12 同显**；露齿；AU5 瞪眼 | 「眉心微蹙，眼睑略紧，双唇轻轻抿住，目光平静不躲，唇角不扬」 |
| 莺莺「临去秋波那一转」 | AU51/52（回眸转）＋AU61/62（目光流转）＋AU45（慢眨一次）＋AU12A（唇微扬不露齿） | 头先转、眼后随，定格一瞬 | AU6 明显；露齿；挑眉 | 「走到门口微微回头，眼波一转落到对方身上，随即垂目，唇边一丝几乎看不见的笑」 |
| 红娘「捂嘴偷笑」 | AU6B+AU12B＋AU24A（手掩/唇压）＋AU43/45（眼弯） | 眼先笑、颊先起 | 出声大张口的笑（AU26 大） | 「眼睛先弯起来，颊上鼓起，抬手掩住嘴，只从指缝漏出一点笑」 |
| 张生「看呆」 | AU5B + AU25A + AU26A + AU63/64 定住 +（AU53A 头微抬） | 上睑抬、唇微启、目光不走 | 皱眉（AU4）；眯眼（AU7） | 「目光定住不移，眼睑微微抬起，唇半张着忘了合上」 |
| 老夫人「不怒自威」 | AU4A + AU7A + AU24A ＋ AU64（目光下压）＋ AU58（下颌微收/头微后） | 不抬眉、不扬唇 | AU1/AU2 抬眉；AU12 笑 | 「眉不抬，目光沉沉地压下来，嘴唇抿成一条线，下颌微微一收」 |
| 莺莺「强忍的泪」 | AU1B + AU4A + AU15A + AU17A + AU24A ＋ AU45（眨得频/慢） | 内眉轻抬、嘴角下压、下唇上推 | 大睁眼（AU5B 以上）；AU6/AU12 | 「内眉轻轻一抬，眉心压着，嘴角往下沉，下唇微微一抿，眼眶泛红」（**泪光/红眼眶不是 AU，另写摄影/化装**） |

注：强度档为总控拟定（克制类全在 A–B），未由认证编码员复核，属「草案」。

## 5. 融入方案（总控版，待三路对照后定稿）

| 环节 | 加什么 | 成本 | 收益 | 风险 |
|---|---|---|---|---|
| B2 表演设计 | 每条 beat 的「可拍行为」后加 `面部：AU…（档）｜禁：AU…` | 0 | 把形容词逼成肌肉动作；与现有铁律「情绪是动作」同向 | 写得过细会僵化表演 |
| B7/D2 分镜与转换表 | 只在近景/特写行带「表情锚」四字，不另起栏 | 0 | 保证近景/特写不漏表情设计 | 中远景写 AU 无意义 |
| D3 提示词包 | 「表情」一行，中文动词短语＋一句禁现；**不写 AU 编号** | 0 | 让图像模型拿到具体可拍描述；减少「甜笑过头」 | 模型不一定照做，仍需抽卡 |
| 首帧静帧 | 出图后按「表情三查」勾一遍再进 H3 | 0 | 首帧表情定调，后段 i2v 才有好底子 | 无 |
| 图生视频（H3） | 运动描述里带 1 句表情稳态约束（「表情克制不变」「始终不露齿」） | 0 | 打「漂/笑过头」两个高频失败 | 模型响应弱，勿指望 |
| 盲判/看片 | 「表情三查」三格：目标到档？禁现出现？首尾漂移？ | 0 | 把「表情不对」从感觉变成可勾项 | 主观性仍在，需两人一致才算过 |
| 可选工具 | py-feat/OpenFace 抽 3 帧跑 AU 强度作旁证 | 装包＋许可澄清；CPU 可跑 | 对 4/12/6/25 等可靠 AU 有参考值 | 许可（OpenFace 非商业；py-feat 权重条款）；古装妆/小脸/侧脸域外；**只作旁证** |
| 表情锚图 | 每角 4–6 张「AU 状态锚」静帧（如 莺莺：平静/压话/秋波/忍泪/浅笑/侧目） | 生图成本（需批） | 锁脸的「表情带」上下限 | 需批；会新增角色资产 |
| 3D 面部/ARKit | 本剧不做（无面部骨、4 GB 卡） | — | — | 参照即可；若将来做，用 ARKit 52 blendshape 而非直接 AU |

## 6. 反对意见与不确定

1. **控制通道不存在**：闭源图像/视频模型基本不吃 AU 编号，只能翻译成中文。AU 的价值在「说清楚」和「核对」，不在「控制」。
2. **AU 检测在古装写实/戏曲妆容上无验证**：所有基准都是西方人、自然表情、正面脸；我们的「古装妆＋小脸＋侧脸＋运动模糊」全在域外。**不装**是最稳的。
3. **许可不干净**：OpenFace 非商业；py-feat 代码 MIT 但权重条款未清。商用项目别直接跑进正式链路。
4. **FACS 不编码泪、红眼眶、妆、气色**：本剧很多「眼里压着话」的镜头靠的是**化装＋摄影＋表演**，AU 只能覆盖肌肉那一半。
5. **戏曲程式≠FACS**：水袖、低眉、眼波、圆场是程式，AU 只能记其肌肉底子；程式的美在节奏与分寸，别让 AU 把程式拆成零件丢掉韵味。
6. **强度档会「逼出夸张」**：若把「克制」写成 1+4+15 全套 C 档，出来的会是一个苦脸。克制＝B 档以内＋禁现（6/12）更重要。
7. **未核实项**：py-feat 的 AU 列表与 v2 权重商用许可原文；Noldus 对比数据是厂商自测；「44 AU」统计口径各文献略有出入；简记卡未由认证编码员校对。

## 7. 来源（总控，2026-12-29 抓取）

[1] en.wikipedia.org/wiki/Facial_Action_Coding_System（百科，交叉核对用）
[2] paulekman.com/facial-action-coding-system/（官方：价格 $350/$50、2002 为现行版、EMFACS 限制、Table 10-2）
[3] paulekman.com FAQ 同页（EMFACS 说明）
[4] pmc.ncbi.nlm.nih.gov/articles/PMC8963098/table/sensors-22-01358-t0A3/（Sensors 2022，44 AU 表）
[5] cs.cmu.edu/~face/facs.htm（CMU FACS 一览）
[6] paperswithcode.co/benchmark/bp4d?task=facial-action-unit-detection（BP4D 12-AU 榜单，2026 快照）
[7] wizwand.com/sota/facial-action-unit-detection-on-disfa-test
[8] github.com/TadasBaltrusaitis/OpenFace/wiki/Output-Format（17 强度＋18 出现）
[9] github.com/TadasBaltrusaitis/OpenFace（README：商业授权 Flintbox）
[10] raw.githubusercontent.com/TadasBaltrusaitis/OpenFace/master/Copyright.txt（非商业原文）
[11] huggingface.co/papers/2506.02891（OpenFace 3.0）
[12] m.toutiao.com/article/7708982023909622287（Noldus FaceReader 10 vs 开源对比，厂商稿）
[13] docsaid.org/zh-hant/blog/papers/face-analysis/openface3（OpenFace 3 摘要，许可转述）
[14] github.com/cosanlab/py-feat（README：MIT 代码、权重另附、Detectorv1/v2）
[15] py-feat.org（v1/v2 功能表）
[16] developer.apple.com/documentation/arkit/arfaceanchor/blendshapelocation（ARKit blendshapes）
[17] arxiv.org/abs/2501.02260（MagicFace，2025-01）
[18] scholar.google.com 收录同文；github.com/weimengting/MagicFace

—— 总控独立研究到此。Codex／Gemini 回报到后另作 `REVIEW_AU_FACS_三路合研_v1.md`（对照、分歧、裁定、定稿方案）。

---

## 对照后补记（2026-12-29 10:50 后，Codex／Gemini 回报到后）

原文保留不改，以下为总控在两路回报与复核之后的更正，均已并入 `REVIEW_AU_FACS_三路合研_v1.md`：

1. **AU 数量口径（原文 §1「44 个」）——错，改**：2002 口径为 **32 个非中性 AU**（上脸 9 含 43/45/46；下脸 18；其他 5＝8、21、31、38、39）＋AD 9＋头 51–58＋眼 61–66＋辅助码 17。总控复核 Girard 公开数据表（73 行＝33 AU 含中性 0＋23 AD＋17 SC）确认；「44」是 1978 旧口径；41/42/44 已并入 43 与 7 的强度档（41→43B、42→43D、44→7E）。原引 Sensors 2022 表与 CMU 页属混用旧口径的二手表。
2. **强度写法（原文 §3 表）**：只写 **A–E**；「0.5–5」是 OpenFace/DISFA 机器分，不换算成档；AU45/46 不用五级强度。
3. **AU31** 是 AU（咬紧下颌），不是 AD；AD 为 19、29、30、32–37。
4. **py-feat（原文 §1 表「权重条款未清」）**：改为——代码 MIT，**默认多任务权重限非商业研究**（两路一致）。
5. **OpenFace 2.x 无 AU24 输出**（总控原文误以为 24 在其中）；本剧最该盯的「抿唇」恰是它缺的。
6. **H3**：H3-Base 权重已于 2026-08-03 以 Community License 开放（FL2VA/Ref2VA，4–15 s，24 fps，32 kHz），总控复核官网属实；但无 AU 数值接口、33B 也非本机可跑，结论不变。
7. **简记卡 v0 → v1**：主码删 2、17、23（2 并入 1 的误读提醒、17 转备用、23 并入 24），补 51/61/64 为第 10–12 码；定稿见 `CARD_FACS表情简记卡_v1.md`。
