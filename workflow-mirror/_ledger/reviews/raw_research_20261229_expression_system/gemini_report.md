# 《西厢记》21 集工作流「表情提示词与表演控制系统（X-FES v1）」落地方案

> **设计角色**：Gemini（Antigravity · 落地与戏味设计员）｜**基准日期**：2026-12-29｜**作业模式**：只读设计（0 工程代码、0 渲染、0 API 调用、0 生图、未改任何项目文件及 `approved/`）  
> **证据标注约定**：文中凡涉及外部事实与模型行为判断，严格区分 **【已核实】**（一手论文/官方文档/已读项目实证）、**【推断】**（由已核实事实推演至本剧管线）与 **【工程经验/无公开对照证据】**（业内实践或经验归纳，尚无闭源模型严格消融实验背书）。

---

## 一、结论先行

1. **这套系统是什么**：本方案交付一套面向古装写实短剧的**双层隔离式「西厢表情编译系统（X-FES v1）」**——内层用「FACS 简记卡扩展码＋A–E 档＋24fps 帧位＋禁现＋遮挡 NA」精确锁死表演意图，外层编译为「古装戏曲写实中文母稿＋可直接嵌入 D3/H3 的英文可见动作句」，并用可执行的盲判表兜底。
2. **本系统明确不用什么**：**永不在任何图像/视频提示词里写裸 AU 编号**；不照搬知乎 60 条情绪标签和狗血爆发词；不安装带非商用许可地雷的 OpenFace/py-feat/LibreFace 机检权重；不在 4 GB 显存下建 3D 面部骨骼；绝不改动 [style_lock_bright02.json](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/style_lock_bright02.json)、`approved/` 人物正本锁、双围栏 `~~~~text` 与参考位 1–4 分工。
3. **三个最关键落点（零成本立即可开用）**：
   - **B2 表演设计**：仅对每集 5–8 个近景/特写关键镜加挂一行「表情锚」（接在既有四列表「承载它的可拍行为」之后），把「情绪是动作不是形容词」细化到眉眼、头眼先后与克制上限；
   - **D3 提示词包**：`P-A` 首帧只写**预备态（≤B 档）**，`P-B` 尾帧只改**单一表情/视线相位**，`P-C`/H3 视频只演**1 个主动作（最多 2 拍）的起→峰→落**；
   - **盲判与复盘**：在既有 5 维 25 分表之外挂载独立的「表情 6 维 12 分表＋6 条否决红线＋失败四因归位」，遮挡记 `NA` 不记 0。
4. **最大风险**：① 闭源图像模型与 MiniMax H3 **并无公开证据证明其能严格按文本档位（如 A 档 vs B 档）缩放面部振幅**，首帧一旦给满、图生视频就会继续放大滑向甜笑/苦相；② 过度拆解五官动作容易把戏演僵，或因在提示词里堆砌英文否定词触发“粉红大象效应”，反而诱发模型画出禁现表情。
5. **对任务书前提的三处直接纠偏（先说破，再落地）**：
   - **纠偏 ①（系统定性）**：本剧缺的不是“更丰富的表情形容词大全”，而是**「防过演编译器」**。AI 模型天生倾向高外显峰值表演，本系统的第一职责是「压档、写禁现、分头眼先后、借身体承载」，而不是把一张脸写满 5 个部位的细节。
   - **纠偏 ②（知乎五段公式与 bright02 锁冲突）**：知乎文章的 `角色设定 + 表情提示词 + 场景情绪 + 镜头景别 + 光影风格` 五段式**不可照搬进 D3**。本剧光影与影调已被 [style_lock_bright02.json](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/style_lock_bright02.json) 锁死为高调青白昼光（Kodak Vision3 250D），若把“场景情绪”（如“阴沉绝望氛围”“暗黑压抑光影”）写进表情段，会直接冲撞全局风格锁。本系统只吸收其**「表情拆部位＋身体反应＋失败四因定位」**的思路。
   - **纠偏 ③（A1 说话镜的下脸控制权必须让渡）**：EP01 有 32 条 A1 说话镜走 `element2video`（干声驱动口型）或 H3 原生音频。A1 镜的表情锚**只能锁“开口前一刻的预备态”和“说话时的上脸（眉/眼/视线）＋头姿”**，下脸口型必须无条件让渡给干声，严禁在 A1 的 `P-C` 中写与发音冲突的唇部指令（如持续 `24B` 抿唇）。

---

## 二、A 总架构：双层隔离与全管线数据流

### A1. 系统定位与边界

- **系统名称**：《西厢记》表情编译与表演控制系统（**X-FES v1**，Xixiang Facial Expression System）。
- **解决什么问题**：
  1. 消除 B2→D3 环节因「眼里压着话」「克制悲伤」等形容词造成的下游误译；
  2. 遏制首帧给满导致的图生视频「甜笑滑坡」「苦相垮脸」「动作过猛」；
  3. 补齐“戏曲身段＋头眼不同步＋身体微动承载”的中文戏味母稿与英文可拍句式库；
  4. 为近景/特写建立可量化、可归因、可复盘的人工盲判标准。
- **明确不解决什么问题**：
  1. 不解决远景/全景/大中景像素不足引起的人脸糊化（归 [A2_人物卡_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/approved/A2_人物卡_v2.md) §3 景别可辨度表）；
  2. 不解决参考图/头像卡缺失导致的跨镜换脸（归 C2 定妆与 `face_refs/`）；
  3. 不替代 3D 面捕或模型底层身份一致性极限（MiniMax H3 自身的重绘漂移只能通过 F1 首尾帧约束＋低振幅降概率，无法靠文案 100% 根治）。

### A2. 双层严格隔离原则（防火墙）

| 层级 | 所在关卡 | 合法内容 | 绝对禁止 |
|---|---|---|---|
| **内层：编码与裁决层** | B2 表情锚、D2 尾帧规划、盲判对照表 | 扩展 CARD 码（如 `1A+4A→24B→64`）、强度档 `A–E`、24fps 帧位、禁现码、遮挡 `72(NA)`、生理附加轨（`WET/BREATH-H`）、角色天花板 | 严禁被任何脚本或人工复制到 `~~~~text` 提示词围栏内 |
| **外层：提示词编译层** | D3 `P-A`、`P-B`、`P-C`、H3 三字段/六段式 | 可见面部几何变化与物理动作短语（中→英定译）、头眼先后次序、身体承载微动、视线落点、正向防越界收口句（如 `lips closed flat, teeth not visible`） | 严禁出现 `AU` 编号、`FACS` 字样、`A/B/C` 档位字母、抽象情绪形容词（`sad/angry/restrained`）、高戏剧副词（`extremely/intensely`） |

### A3. 全管线数据流图（A3 → 盲判 → E5）

| 管线节点 | 读入字段 | 写入 / 新增字段 | 负责角色 | 成本 |
|---|---|---|---|---|
| **A3 剧本** | 原著折次、对白、科介 | *只读，不改*（铁律：不新增原著没有的动作） | 文学 Agent | 零成本 |
| **B1 节拍表** | A3 场次与情绪转折 | *只读，不改*（标出情绪转折点） | 导演/分镜 | 零成本 |
| **B2 表演设计** | A3 动作＋A2 角色习惯＋X-FES 表情库 | 在既有四列表外，仅对**近景/特写关键镜（每集 5–8 镜）**增挂「四轨并行表 / 表情锚行」＋中文母稿 | 表演设计员 | **零成本** |
| **B7 分镜 / D2 转换表** | B2 表情锚＋B4 景别＋B0 F/A 分级 | 在 D2 片段表标 `F1/F2 × A0/A1`；F1 写死**「尾帧相对首帧只改哪一处表情/视线」**；中远景标 `EXP-NA` | 分镜/统筹 | **零成本** |
| **D3 提示词包** | D2 分档＋X-FES 英文句库＋`bright02` 锁 | 将表情锚编译进 `P-A`（预备态 ≤B）、`P-B`（单一改点）、`P-C`/H3（起→峰→落）；**绝对不动风格头尾与双围栏** | 提示词编译员 | **零成本** |
| **D1 首/尾帧** | `P-A`（+白模/母版/头像）、`P-B`（以 F0 首帧作唯一底图） | 产出写实首帧（预备态）、F1 局部重绘尾帧（差异均值 ≤0.10） | 生图通道 | **需图额度**（或内置免费配额） |
| **D4 / D6 图生视频** | D1 帧＋`P-C`/H3 三字段/六段式（A1 挂 E3 干声 WAV） | 产出 24fps 4–15s 成片（含原生音频或干声对口型） | 视频通道（H3 等） | **需视频额度** |
| **盲判与复盘** | 成片/首尾帧＋盲判表（二轮法：先盲看戏，后对锚） | 打分（6 维 12 分＋红线）＋**失败四因归位**→回指对应层返工 | 独立复核 Agent / 导演 | **零成本** |
| **E5 字幕** | 过审成片＋A3 台词 | 后期贴字（与表情系统解耦，提示词恒带 `no text, no subtitles`） | 后期 | 零成本 |

---

## 三、B 描述语法、码表扩展与 A–E 强度对照表

### B1. 统一表情描述语法（8 槽位标准句式）

在 B2 中，每个入选的近景/特写镜头统一填写如下 1 行结构化锚（兼顾 [CARD_FACS表情简记卡_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261229_au_facs/CARD_FACS表情简记卡_v1.md) 的简洁度与戏曲四轨要求）：

```text
表情锚：[条目ID·剧情状态]｜主动作(五官+头眼)｜身体承载｜视线目标｜时序(24fps 起→峰→落)｜强度上限｜禁现｜遮挡与附加轨
```

- **铁律约束**：
  1. **主 AU ≤3 个**，一镜只演 **1 个主情绪动作**（4–8 s 内最多 2 拍，绝不塞 3 个转折）；
  2. **左右口径**：编码一律按**角色自身左右**（`L/R`），视线目标另注明**画面方向**（如 `画左外 / screen left`），防止正反打写反；
  3. **身体承载边界**：只取 A3 剧本与 [A2_人物卡_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/approved/A2_人物卡_v2.md) 中**已有或物理必然伴随的微动**（如攥紧已有书卷、手不离茶盏、呼吸一沉、肩微收、举稳花枝），严禁凭空编造原文没有的道具或大调度（守住 B2 硬条件）。

### B2. 与 CARD v1（12+4 码）的对应与谨慎扩展

本系统**完整继承** `CARD v1` 的 12 主码（`1, 4, 5, 6, 7, 12, 15, 24, 25, 51/52, 61/62, 64`）与 4 备用码（`17, 26, 43, 45`），继续执行 **23 并入 24、废 41/42/44、72 记下脸遮挡 NA**【已核实】[1][3]。

结合《西厢记》21 集剧本（见 [A3_21集分集戏剧设计表_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/A3_21集分集戏剧设计表_v1.md)）与 A2 人物可拍行为，**审慎增补 5 个 2002 FACS 标准码＋5 个非 FACS 附加生理标记**（总计仍保持在 21 码以内，轻便易记）：

| 类别 | 增补码 | 标准名（2002 FACS） | 增补理由（本剧刚需场景） | 判据与防误用 |
|---|---|---|---|---|
| 头眼补齐 | **54** | 低头（Head Down） | 莺莺“粉颈低垂”、法聪低头不接话、红娘避锋芒；与 64（只垂眼不低头）形成戏曲层次 | 仅下颌向胸口轻收 5°–15°，非鞠躬 |
| 头眼补齐 | **53** | 仰头/抬颌（Head Up） | 老夫人放盏后抬眼、张生抬下巴示意苔痕、郑恒倨傲微抬下巴、欢郎仰头看红娘 | 下巴微抬 5°–10° 即可，禁傲慢仰天 |
| 头眼补齐 | **63** | 抬眼（Eyes Up） | 搭配 `54+63` 构成闺秀经典「低头抬眼」——“看人时不躲但也停不长” | **63≠AU5**；眼球上移而上睑不高挑，不翻白眼 |
| 下脸补齐 | **14** | 收紧口角/酒窝肌（Dimpler） | 红娘梨涡压笑、郑恒轻蔑/假笑敷衍；单侧 `L14/R14` 比 `AU12` 更克制，**极不易滑向露齿甜笑** | 口角向内轻收成微凹，不斜上拉嘴角 |
| 压怒补齐 | **31** | 咬紧牙关（Jaw Clencher） | 老夫人拷红压嗓震怒、杜将军阵前凛然、张生压低音量顶上（A2 明写激愤不吼） | 颊侧咬肌略绷紧、下颌线变硬，双唇仍合 |
| 非 FACS 附加轨 | **WET / TEAR / BREATH-H / BREATH-S / BLINK-0** | 眼眶湿润 / 单泪滑落 / 屏息短停 / 气息沉落 / 零眨眼定视 | FACS 明确不编码眼泪与呼吸【已核实】[1]；而莺莺“落泪不带哭腔、靠气息抖”、老夫人“气息一沉”、张生“看呆不眨眼”全是核心戏眼 | **只写进「遮挡与附加轨」栏**，绝不伪装成 AU 编号；`TEAR` 全剧限极少数高潮镜（如 EP16 长亭） |

> *说明：EP01 之后若出现极个别“皱鼻嫌弃/惊骇抽气”镜，可临时备注 `9`（皱鼻）或 `38`（鼻翼微张），但不纳入常规高频主表，防止写稿膨胀。*

### B3. 强度 A–E 到中文母稿与英文 D3/H3 句式的逐档对照表

> **诚实声明**：FACS 官方的 A–E 五级序数定义（Trace / Slight / Marked / Severe / Maximum）为【已核实】[1][3]；下表中对应的中英文提示词句式为面向文生图/图生视频模型的**【工程经验/无公开对照证据】**，其实际振幅控制力须经 F 节试点验证。

| 档位 | FACS 含义 | 本剧适用边界 | 中文母稿定译句式（直接抄进 B2） | 英文 D3 / H3 定译句式（直接抄进 P-A/P-B/P-C） | 典型视觉锚点（盲判看什么） |
|---|---|---|---|---|---|
| **A 档（痕）** | Trace：刚过可辨门槛 | **首帧默认态**；莺莺日常、老夫人威仪、郑恒藏心事 | 「似有若无地动了一下」「眉心微不可察地一聚」「嘴角只起一星半点」「眼尾略收一线」 | `barely perceptible shift at the corners of her lips` / `the faintest hint of tension between her brows` / `a hairline tightening of the lower lids` | 静止帧需近看方觉，动态中是一闪即收的“气口”，无明显皮肤折痕 |
| **B 档（轻）** | Slight：清晰可见但收敛 | **本剧克制类天花板（默认上限）**；绝大多数近景/特写峰顶 | 「眉头内端轻轻抬起」「嘴角微微一扬随即抿住」「下眼睑稍稍收紧」「双唇轻轻合压」「唇间自然分开一线」 | `the inner corners of her brows lift slightly` / `her lips press gently together, holding back words` / `her lower eyelids tighten softly, holding a steady gaze` / `his lips part by a narrow slit` | 动作可读、观众一眼懂意图，但**不破坏五官原轮廓、不露齿、不出深沟壑** |
| **C 档（明显）** | Marked：明确外显 | **仅限高潮/外放角色受控开放**（红娘拷红/痛骂、张生赖婚失措/草桥惊醒、老夫人拷红震怒、莺莺长亭忍泪） | 「两眉清楚地拧起」「眼睑睁开半度、停住呼吸」「唇线压得紧直」「眼尾笑意藏不住、双颊轻提」 | `her brows draw clearly inward with a shallow vertical crease` / `her lips press firmly into a flat, taut line` / `her cheeks lift clearly with dimples showing as she suppresses a laugh` | 明显肌群位移，有浅纹/颊提，但**仍守住古装端方与人物面部骨相，不扭曲变形** |
| **D 档（强）** | Severe：剧烈收缩 | **本剧原则禁用**（仅草桥梦魇闪回远/瞬态极端特例，须导演单批） | *本剧禁写常驻 D 档* | *禁止写入常规提示词* | 额纹/法令纹极深、露大块上眼白、大笑露全排牙——**一旦出现即判过演** |
| **E 档（极）** | Maximum：解剖极限 | **全剧绝对禁用**（无任何角色、无任何场次允许） | *全剧禁用* | *全剧禁用* | 嘶吼、五官挤皱变形、青筋暴起——**触发一票否决红线** |

### B4. 禁用副词与危险表达黑名单（落地知乎“别堆极度/强烈”并适配古装写实）

| 禁区类别 | 中文禁用词（B2 拦截） | 英文禁用词（D3 / H3 拦截） | 为什么危险（模型行为与戏味风险） | 正确替代写法 |
|---|---|---|---|---|
| **夸张副词** | 极度、强烈、非常、极其、剧烈、疯狂、彻底、忍不住大哭/暴怒 | `extremely, intensely, deeply, dramatically, overwhelmingly, wildly, desperately` | 【工程经验】直接把图像/视频扩散模型推向 D–E 档过演，且常诱发五官扭曲 | 删副词，改写“动作起落＋停顿”（如“停了一息才垂眼”） |
| **情绪形容词** | 悲伤、哀怨、喜悦、甜美、妩媚、凶狠、威严、委屈、羞涩、惊恐 | `sad, sorrowful, sweet smile, radiant smile, charming, fierce, furious, shy, terrified, restrained emotion` | 违反 B2 硬条件；写 `sweet/warm smile` 极易触发露齿甜笑；写 `sad` 易出苦相八字眉 | 拆成具体肌群＋视线＋身体微动（如 `lips closed flat, gaze lowered to her sleeve`） |
| **二次元/网文生理幻觉词** | 瞳孔地震、瞳孔微缩、脸色惨白/煞白、青筋暴起、冷汗直冒、眼冒星光、嘴角勾起邪魅弧度 | `pupils shrinking, pale as a sheet, veins bulging, cold sweat dripping, smirking wickedly, sparkling eyes` | 古装写实镜头下，中近景根本看不清瞳孔缩放；写 `pale` 破坏 `bright02` 肤色锁；写 `smirk` 滑向反派油腻脸 | 改写可见大结构：如把“瞳孔微缩”改为“上眼皮忽抬、整个人定住不眨眼、呼吸一停” |
| **跨界调色/氛围词** | 阴暗压抑的氛围、绝望冷色调、凄凉昏暗、眼神失去高光（死鱼眼） | `dark gloomy atmosphere, cold desaturated grief, lifeless hollow eyes, dramatic moody shadow` | **直接冲撞 [style_lock_bright02.json](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/style_lock_bright02.json)** 的高调明亮昼光锁 | 气氛交由景别与静默承托，面部只写“眼睑微垂、目光落空、静止不动” |

---

## 四、C 完整表情库（38 条全剧实战表）＋ 知乎 60 条逐组取舍

### C1. 《西厢记》EP01–EP21 核心表情库（38 条 · 全 7 列可直接抄用）

> **使用说明**：
> - 档位标 `[≤B]` 为克制类，默认绝不越 B 档；标 `[准C]` 为戏剧高潮/特定性格允许短促触及 C 档，但**首帧 `P-A` 仍压在 ≤B 预备态**。
> - 时序帧位按 24fps、典型 4–6 s（96–144 帧）标定，实拍按 D2 片段时长等比伸缩；`P-A` 取箭头前半段预备态，`P-B` 取箭头落点单处变化，`P-C/H3` 演完整过程。
> - 配角（法本/法聪/欢郎/店小二/琴童）一并入库，覆盖全 21 集。

#### 组一：崔莺莺（9 条 · 闺门旦核心：发乎情、止乎礼，戏在眼波与气息）

| 条目名（档位·场次） | 内部编码（CARD 码＋强度＋时序） | B2 中文母稿（可直接抄） | D3 P-A / P-B 英文首尾帧动作句 | D3 P-C / H3 英文视频动作句 | 身体承载与视线目标 | 禁现 |
|---|---|---|---|---|---|---|
| **Y01 · 临去秋波那一转** `[≤B]`（EP01 S04-C18） | `61小→51小→12A→64`｜f0–23 步未停/24–47 眼先转/48–71 头微回停/72–95 唇痕即收垂目 | 她脚步未停，眼珠先向左寻到他，头随后只转过一点，目光停了短短一瞬，嘴角似有若无地动了一下，便垂眼继续走。 | **P-A**: Back three-quarters to camera, head turned toward corridor corner, eyes lowered.<br>**P-B**: Head turned slightly back over her right shoulder, eyes resting briefly on the camera side, lips closed with a barely perceptible softening at the corners. | She keeps walking; her eyes shift sideways first, then her head turns gently back over her shoulder to meet the camera side for one quiet beat; the corners of her closed lips soften almost imperceptibly, then she lowers her gaze and turns away. | **身**：步态稳、肩不晃，步摇珠串微摆落定，手稳执花枝。<br>**视**：廊角→画左外（张生）→地面。 | 禁 `12≥C`、`6≥B`、露齿 `25`、`46` 眨单眼、停步回身直视 |
| **Y02 · 眼里压着话** `[≤B]`（EP01/EP03/EP08） | `1A+4A→24B→64`（可加 `7A`）｜f0–23 正视/24–47 眉微聚/48–71 抿唇停/72–95 垂目 | 她正视他片刻，两眉内端轻轻抬起又向中间略收，双唇轻轻压住，把刚到嘴边的话咽回，目光慢慢落回袖口。 | **P-A**: Calm frontal-three-quarter gaze, brows relaxed, lips loosely closed.<br>**P-B**: Inner ends of her brows lift slightly and draw gently inward, lips pressed softly together, eyes lowered toward her sleeve. | She holds her gaze steadily for a beat; the inner corners of her brows rise slightly and knit gently, her lips press softly together as if holding back words, and after a quiet pause her eyes drop toward her sleeve. | **身**：背挺直、下巴微收，双手在身前交叠不动，轻微吸气停顿。<br>**视**：对方眼→自己袖口。 | 禁 `12≥B`、`6≥B`、`15≥C`、`25` 持续张口、晃头 |
| **Y03 · 烧香隔墙听诗** `[≤B]`（EP03 酬韵） | `54A+64→45→62小`＋`BREATH-H`｜f0–35 垂目静听/36–47 轻眨/48–95 目光放低偏墙外 | 听见墙外吟声，她不回头找人，先把手里三炷香举稳，轻轻眨了一下眼，目光放低一线望向粉墙方向，像在听而不是在看。 | **P-A**: Chin slightly tucked, eyes lowered toward the incense in her hands, face still.<br>**P-B**: Eyes shifted quietly sideways and slightly low toward the garden wall off-frame, head barely turned, lips softly closed. | Hearing the voice beyond the wall, she steadies the incense sticks in her hands without turning her body; she blinks once slowly and lets her lowered gaze drift slightly sideways toward the wall, listening rather than looking. | **身**：举稳香炷停一息、肩背丝毫不转。<br>**视**：香尖→画外墙侧低处（不看镜头）。 | 禁急转头 `51/52`、`5≥C` 瞪眼、`12≥B` 欣喜笑、张望寻人 |
| **Y04 · 兵围自请献身** `[≤B]`（EP05 法堂） | `4A+7A→24B→54A+63`｜f0–23 静立/24–59 眉睑微收/60–95 抬眼平视老夫人 | 她没有哭，只把背挺得比平时更直，眉心略收、下眼睑轻轻绷住，双唇合平，低着一点下巴抬眼迎上母亲的目光。 | **P-A**: Upright posture, chin slightly lowered, gaze down, face composed and dry-eyed.<br>**P-B**: Chin still slightly tucked, eyes raised steadily to meet the matriarch off-frame, brows faintly drawn, lips pressed flat. | Standing straighter than usual, she lets a faint line settle between her brows and softly tightens her lower eyelids; her lips close flat and she raises only her gaze to meet the matriarch steadily, completely dry-eyed. | **身**：肩背立直、双手交叠收于袖内、呼吸稳而不急。<br>**视**：地面→老夫人正眼（不闪躲）。 | 禁落泪 `TEAR`、`15≥B` 哭相、发抖、扑跪痛哭 |
| **Y05 · 扶病入厅强撑** `[≤B]`（EP08 宴席） | `43B(轻垂睑)+1A→45(慢)→64`＋`BREATH-S`｜f0–35 眼睑略沉/36–59 慢眨/60–119 垂目合礼 | 她神色清淡，上眼皮比平日略垂半分，两眉内端浮起一丝倦意，慢眨了一次眼，仍稳稳按礼数把下巴收端正。 | **P-A**: Upper eyelids sitting half a shade heavier, pale quiet composure, lips lightly closed.<br>**P-B**: One slow blink completed, gaze lowered politely toward the table, inner brows carrying the faintest trace of weariness. | Her upper eyelids rest slightly heavier than usual with the faintest lift at the inner brows; she blinks once slowly, exhales softly without parting her lips, and lowers her gaze with composed courtesy. | **身**：扶袖缓步、手指轻搭披帛、气息浅而匀。<br>**视**：厅内席面→案前地面。 | 禁面色惨白病态妆、歪头瘫软、`15≥C` 苦瓜脸、喘气张口 |
| **Y06 · 赖婚反转忍泪** `[≤B/局部WET]`（EP08 兄妹礼） | `1B+4A→7A+24B→64`＋`WET`＋`BREATH-H`｜f0–23 听闻僵住/24–59 眉抬眼湿/60–95 压唇垂目 | 她眉头内端轻轻提起，眼眶渐湿却不落泪，下眼睑微微收紧，双唇压住一口气，停了一瞬才垂下目光，粉颈微垂。 | **P-A**: Eyes fixed quietly ahead, a faint sheen beginning along the lower lid, lips closed.<br>**P-B**: Inner brows lifted slightly, lower lids gently tightened around glistening eyes, lips pressed together, gaze dropped downward. | The inner ends of her eyebrows lift gently as a quiet sheen gathers in her eyes; her lower eyelids tighten slightly and her lips press together to hold a breath; after a stillness, she lowers her gaze without letting a tear fall. | **身**：粉颈微垂、手在袖中轻攥衣襟、肩线微顿后归平。<br>**视**：老夫人/张生方向→案下（粉颈低垂）。 | 禁 `15≥C` 撇嘴、嚎啕 `27`、满脸泪痕、`12`、持续闭眼 `43E` |
| **Y07 · 假怒赖简训人** `[准C·仅上脸]`（EP12 花园） | `4B+7B+62(看红娘)→24B→51小`｜f0–23 凝视红娘/24–71 眉睑绷紧发话（A1让下脸）/72–95 收袖转目 | 她当面发落张生，眼神却只落在红娘脸上不看张生，两眉清楚地压下、下眼睑收紧，话说完才把双唇抿平、慢慢把袖口收回来。 | **P-A**: Gaze fixed strictly on Hongniang off-frame (not on Zhang Sheng), brows slightly lowered, lips closed flat.<br>**P-B**: Brows drawn more clearly together, lower lids taut, lips pressed shut after speaking, sleeve drawn back slowly. | Keeping her eyes strictly on Hongniang rather than Zhang Sheng, her brows knit clearly and her lower eyelids tighten in stern reprimand; once the line ends, she presses her lips flat and slowly draws her sleeve back to her side. | **身**：立定不近前、说完才缓收袖口（A2 可拍行为②）。<br>**视**：全程看红娘，**刻意避开张生**。 | 禁瞪眼咆哮 `5D+27`、指鼻子骂、看张生笑场 `12≥B` |
| **Y08 · 私会托身微赧与忧** `[≤B]`（EP14 西厢夜） | `54B+64→1A+24A→63小(抬眼一瞬)→64`｜f0–35 低眉/36–71 抬眼看他一瞬/72–119 复垂目 | 她下巴微低、垂眼看着灯影，两眉内端掠过一丝担忧，极轻地抬眼看了他一瞬，又很快把目光收回去，双唇轻合。 | **P-A**: Chin lowered, eyes cast down toward the table, cheeks carrying a soft natural warmth, lips gently closed.<br>**P-B**: Chin still lowered, eyes lifted briefly toward him off-frame with a faint trace of inner-brow worry before settling down. | With her chin kept low, her inner brows rise just a touch in quiet apprehension; she lifts only her eyes to look at him for a single brief beat, then lowers her gaze again, lips gently closed. | **身**：指尖轻按袖缘、肩略收、呼吸轻慢。<br>**视**：灯下案面→他眼里一瞬→案面。 | 禁娇羞扭捏、咬手指、`12≥C` 媚笑、`46` 抛媚眼、露骨体态 |
| **Y09 · 长亭送别无声落泪** `[准C]`（EP16 长亭） | `1C+4B→7B+17A+24B→64`＋`TEAR`＋`BREATH-S`｜f0–35 望远/36–83 眉心起折·单泪落/84–143 抿唇垂目 | 她望着马头方向，两眉内端清楚抬起、眉心聚出一道浅折，下巴轻轻一绷，一颗泪顺着眼尾无声滑下，她不抬手抹、只把双唇抿紧，靠气息轻轻一抖压住哭声。 | **P-A**: Standing straight in pale cloak, gaze fixed on the road ahead, eyes glistening, inner brows slightly lifted, lips closed.<br>**P-B**: Inner brows lifted clearly with a soft crease between them, chin slightly tense, a single quiet tear tracing one cheek, lips pressed shut. | Looking toward the departing road, the inner corners of her eyebrows lift and draw gently inward; her chin tenses slightly as a single silent tear slips from her eye; she does not wipe it away, pressing her lips shut as a quiet breath trembles through her shoulders. | **身**：立得端正不扑追、苍色斗篷下双肩极轻一颤（气息抖）、不抹泪。<br>**视**：马去方向→缓缓垂落。 | 禁 `27` 哭喊、五官扭曲、`15≥C` 垮嘴角、闭眼嚎哭、满面泪流 |

#### 组二：红娘（6 条 · 机灵花旦：眼亮转得快、嘴快护短，梨涡藏俏不油滑）

| 条目名（档位·场次） | 内部编码（CARD 码＋强度＋时序） | B2 中文母稿（可直接抄） | D3 P-A / P-B 英文首尾帧动作句 | D3 P-C / H3 英文视频动作句 | 身体承载与视线目标 | 禁现 |
|---|---|---|---|---|---|---|
| **H01 · 捂嘴偷笑** `[≤B]`（EP02/EP11） | `6B+12B(含14B)→24A→72(下脸NA)`｜f0–23 听罢/24–47 梨涡起/48–95 抬袖掩口只留笑眼 | 红娘听罢嘴角忽然一牵、两颊梨涡刚起，赶紧把笑抿住，抬袖掩住下半张脸，只剩眼尾和卧蚕还藏着一点压不住的笑意。 | **P-A**: Alert bright eyes, cheeks just beginning to lift with faint dimples, closed lips twitching slightly.<br>**P-B**: Sleeve raised neatly across her mouth and chin (lower face hidden), eyes bright and slightly crinkled at the outer corners with a restrained laugh. | Her cheeks lift and her dimples appear as the corners of her closed lips twitch upward; catching herself at once, she raises her sleeve to cover her mouth, leaving only her bright, slightly crinkled eyes showing a suppressed laugh. | **身**：肩轻耸一瞬即收、右袖迅速掩口（挡住下脸，盲判记 `72 NA`）。<br>**视**：先瞟莺莺→斜瞟张生方向。 | 禁 `12≥D` 咧嘴大笑、`27` 大张口、`46` 挤眉弄眼、`9` 皱鼻做鬼脸 |
| **H02 · 窗外窥看打量** `[≤B]`（EP10 探病） | `57(头微前探)+7A+61/62→45`｜f0–23 凑近/24–71 眼尾微收细看/72–95 轻眨收身 | 她先轻手轻脚凑到窗格旁，头微前探，下眼睑微微收起一点往里瞧，眼神又亮又快地扫过屋里，看清了便眨一下眼缩回半步。 | **P-A**: Head leaned slightly forward near the window lattice, lower eyelids faintly narrowed in sharp curiosity, lips closed.<br>**P-B**: Eyes widened back to normal brightness after a quick blink, head drawing back slightly with a knowing look. | She leans slightly closer to the lattice, narrowing her lower eyelids just a touch to peer sharply inside; her bright eyes dart once across the room, then she blinks and pulls back half a step, lips still closed. | **身**：重心前倾、手轻扶窗棂、裙摆不动。<br>**视**：窗缝→屋内张生（先看眼再看手）。 | 禁鬼祟贼笑 `12C`、挤眼 `46`、动作过大像喜剧丑角 |
| **H03 · 廊下轻笑叮咛** `[≤B]`（EP01 S01-C03b） | `55(头微偏)+6A+14B+12A`｜f0–35 俯身看领/36–83 嘴角轻牵带梨涡/84–143 眼抬看欢郎 | 红娘俯身替欢郎把衣领理平，头微微一偏，嘴角轻牵出浅浅梨涡，眼里带着贴身大丫头的促狭与照拂，低声叮嘱一句。 | **P-A**: Leaning forward beside Huanlang, hands smoothing his collar, head slightly tilted, a light composed smile touching her dimples.<br>**P-B**: Gaze lifted briefly to meet Huanlang's eyes, dimples softly held, lips gently closed. | Leaning gently forward to straighten the boy's collar, she tilts her head slightly with a soft dimpled smile and warm, lively eyes, whispering briefly before settling her gaze warmly on him. | **身**：上身前倾约 20°、双手落肩与衣领（严格对齐 `C03bP1` 测试包）。<br>**视**：欢郎衣领→欢郎眼睛（不看镜头）。 | 禁露齿大笑 `12C+25`、呆立看镜头、过度亲昵摸头 |
| **H04 · 献琴心计·定计** `[≤B]`（EP08 廊下） | `61/62(眼转一圈)→14A+12A→53A(微抬颌)`｜f0–23 思忖/24–47 眼珠一转定主意/48–95 唇角轻收带笃定 | 她眼神转得极快，往墙角一扫便有了主意，眉头舒展开，嘴角往内轻收出一丝笃定，下巴略抬半分看向张生。 | **P-A**: Head slightly tilted, eyes glancing sideways in quick thought, lips lightly closed.<br>**P-B**: Gaze turned squarely back to Zhang Sheng, chin lifted slightly, a subtle confident tightening at the corners of her closed lips. | Her bright eyes flick sideways in a quick beat of thought, then settle cleanly back onto Zhang Sheng; her brow smooths, her chin lifts slightly, and a subtle, assured dimple touches the corners of her closed lips. | **身**：手指停住绞香囊带、身子略转向张生。<br>**视**：廊角虚处→直视张生。 | 禁阴险坏笑 `12C`、托腮卖萌、现代“灵光一现”夸张动作 |
| **H05 · 拷红跪审·不低头** `[准C]`（EP15 正厅） | `53A+4B+7B+24B`（A1让下脸）｜f0–23 跪定/24–71 迎视老夫人不躲/72–119 唇压平收句 | 她虽跪在堂下却绝不低头，脊背挺直，下巴略抬迎着老夫人的目光，两眉微压、下眼睑收紧，眼神清亮硬气，说完便合紧双唇不退半寸。 | **P-A**: Kneeling upright with back straight and chin slightly raised, looking directly up toward the matriarch, brows faintly set, lips closed.<br>**P-B**: Brows drawn clearly inward, lower lids taut and fearless, lips pressed firmly shut after finishing her retort. | Kneeling straight without bowing her head, she holds the matriarch's gaze steadily with slightly knit brows and taut lower eyelids; once her argument lands, she presses her lips firmly flat, eyes bright and unyielding. | **身**：双膝跪稳、脊背笔直、手扶裙膝不发抖（A2 可拍行为②）。<br>**视**：仰视老夫人正眼，绝不游移。 | 禁尖叫撒泼 `27`、翻白眼 `68`、哭天抢地、垮肩缩头 |
| **H06 · 痛骂郑恒·护短凌厉** `[准C]`（EP20 拆白道字） | `4B+7B+57(身略前压)+14A`｜f0–23 盯住郑恒/24–71 眉眼锋利语速快（A1）/72–95 冷收下颌 | 她上前半步，眼睛盯住郑恒不放，眉峰略压、眼尾绷利，字字咬得清脆利落，说完下巴微微一收，眼神里满是不屑与护短。 | **P-A**: Stepped half a pace forward, sharp bright eyes locked onto Zheng Heng, brows slightly lowered, lips closed.<br>**P-B**: Brows clearly knit, lower eyelids taut, corners of lips drawn tightly flat in crisp contempt. | Stepping half a pace forward, she fixes sharp, unblinking eyes on Zheng Heng with knit brows and tight lower lids; as her words finish cleanly, her lips snap shut flat with crisp disdain. | **身**：身子微前倾、下巴收利落、手按腰侧香囊带不乱指。<br>**视**：死盯郑恒眼睛。 | 禁叉腰泼妇架势、指鼻大骂、`9D` 厌恶扭曲、咆哮 `27` |

#### 组三：张生（7 条 · 痴而不蠢的书生：目光定、说话前先眨眼、激愤靠压嗓）

| 条目名（档位·场次） | 内部编码（CARD 码＋强度＋时序） | B2 中文母稿（可直接抄） | D3 P-A / P-B 英文首尾帧动作句 | D3 P-C / H3 英文视频动作句 | 身体承载与视线目标 | 禁现 |
|---|---|---|---|---|---|---|
| **Z01 · 佛殿看呆** `[≤B]`（EP01 S04-C10/C11） | `5B+25A→BLINK-0`（可接 `45` 一次）｜f0–23 停步/24–71 上睑略抬唇分一线定视/72–95 仍静止 | 张生忽然停步，目光定在她身上不移，上眼皮略微抬起，双唇自然分开一线，原本要说的话全停在嘴边，连眨眼都忘了片刻。 | **P-A**: Standing halted three-quarter to camera, eyes open and fixed off-frame right, lips loosely closed.<br>**P-B**: Upper eyelids lifted slightly wider, gaze locked unblinking on the same off-frame point, lips parted by a narrow slit. | He stops dead in his tracks; his upper eyelids lift slightly and his gaze locks unblinking off-frame right, his lips parting by a narrow slit as the words he meant to say vanish; he holds completely still. | **身**：重心刚落定未收回、右手虚握书卷垂于身侧、肩背直而僵。<br>**视**：画右外（莺莺）死锁不飘。 | 禁 `5≥D` 铜铃瞪眼、`26D/27` 掉下巴流口水、`12≥C` 痴汉傻笑、`4` 皱眉 |
| **Z02 · 廊下余望攥卷** `[≤B]`（EP01 S04-C19） | `4A(极淡)+7A→24A`＋`BLINK-0`｜f0–47 目光不收/48–119 眉心微沉·手指收拢攥卷/120–191 静立 | 人已转过廊角，张生仍立在原地，目光始终停在空廊拐角不肯收回，下眼睑微收、双唇轻合，直到听不见脚步，右手五指才慢慢把书卷攥出一道折痕。 | **P-A**: Standing motionless facing off-frame left, eyes locked unblinking on the empty corner, lips closed, scroll held loosely.<br>**P-B**: Same stillness and fixed gaze, faint focus between his brows, right fingers closed tight creasing the paper scroll. | He remains motionless with unblinking eyes fixed on the empty corridor corner off-frame left; a hairline tension settles gently between his brows as his lips stay closed, and toward the end only his right fingers slowly tighten around the paper scroll until it creases. | **身**：头肩丝毫不转，唯一运动在右手攥紧书卷（A3 L161 原文动作）。<br>**视**：画左外空廊角。 | 禁左顾右盼、叹气摇头、`15≥B` 委屈哭相、笑意 `12≥B` |
| **Z03 · 借厢被怼·痴而不退** `[≤B]`（EP02 遇红娘） | `45→5A+1A→24A→45`｜f0–23 被堵一怔/24–47 眨眼不退/48–95 目光仍定预备续话 | 被红娘一句堵回来，他上眼皮极轻地一抬、眉头微浮，却不躲闪也不收回目光，只稳稳眨了一下眼，把话头收齐准备再接上去。 | **P-A**: Eyes fixed steadily on Hongniang off-frame, faint surprise at the inner brows, lips closed.<br>**P-B**: One composed blink completed, brows smoothed back to earnest focus, gaze still firmly anchored without flinching. | Caught short by the retort, his inner brows lift faintly for a beat, yet he does not look away; he blinks once deliberately, steadies his brow, and holds his earnest gaze on her ready to speak again. | **身**：站得端正不后退、双手在身前自然合拢或轻整领口。<br>**视**：始终落在红娘方向，绝不移开。 | 禁羞愧低头逃避 `54+64`、怒眉 `4C`、嬉皮笑脸 `12C` |
| **Z04 · 兵围挺身·压嗓顶上** `[准C]`（EP05/EP06） | `4B+7A+31B→24B`（A1开口前先眨 `45`）｜f0–23 沉步/24–47 眉骨定压/48–95 收袖压声发话 | 兵围危急，他不吼不叫，只把背挺得笔直，眉心清楚一收、下颌线绷利，说话前先稳稳眨一次眼，收拢袖口，把声音压低顶了上去。 | **P-A**: Standing square, sleeves gathered neatly, brows slightly set and jaw firm, gaze locked steadily ahead, lips closed.<br>**P-B**: One steady blink before speaking, brows drawn clearly in quiet resolve, jaw subtly clenched, gaze unwavering. | Without shouting or rushing, he gathers his sleeves and straightens his shoulders; his brows knit clearly and his jaw firms as he blinks once deliberately before speaking in a low, resolute cadence. | **身**：先停步、收拢袖口、背直不前扑（A2 可拍行为②）。<br>**视**：直视老夫人与众僧。 | 禁怒吼张大嘴 `27`、挥拳拍案、慌张游移 `61/62` |
| **Z05 · 赖婚失措·僵住不接盏** `[准C·瞬态]`（EP08 宴席） | `5B+1B+25A→4A+24B`＋`BREATH-H`｜f0–23 听闻改口/24–59 眼睑微抬微张口僵住/60–119 眉聚抿唇收回手 | 听见「兄妹」二字，他整个人像被钉在席前，上眼皮略抬、眉头内端一紧、双唇微张半瞬说不出话，随即气息一窒，把嘴唇压住，手停在半空不接酒盏。 | **P-A**: Seated upright facing the table, eyes fixed ahead, lips gently closed.<br>**P-B**: Inner brows lifted in quiet shock, upper eyelids slightly raised, lips parted a hairline as he freezes, hand held still away from the cup. | At the sudden reversal, his upper eyelids lift slightly and the inner ends of his brows draw up; his lips part a hairline in silent disbelief as his breath catches, then his lips press shut and his hand stays frozen, refusing the cup. | **身**：上半身微僵、手停距酒盏一寸处不动。<br>**视**：先定老夫人→极慢移向莺莺。 | 禁摔杯拍桌、崩溃大哭 `15D+27`、夸张瞪眼 `5E`、抱头 |
| **Z06 · 相思病倦·隔窗听风** `[≤B]`（EP10/EP12 书院） | `43B+1A→64→45(慢)`＋`BREATH-S`｜f0–47 眼睑沉倦望窗/48–95 慢眨/96–143 垂目 | 他靠在案边，眼皮半垂带出几分病倦，眉心浮着一道淡折，目光虚虚落在窗纸微动处，极慢地眨了一下眼，唇色略淡而轻合。 | **P-A**: Seated near the desk, upper eyelids resting low in quiet fatigue, faint lift at inner brows, gaze resting vaguely toward the window.<br>**P-B**: One slow weary blink finished, gaze drifted gently downward toward the folded paper on the desk, lips softly closed. | Resting beside the desk, his upper eyelids sit heavy with quiet weariness and a faint tension at his inner brows; he gazes distantly at the paper window, blinks once very slowly, and lets his eyes drift down to the desk. | **身**：肩略松但仍不驼垮、手指虚搭案沿、呼吸慢。<br>**视**：窗纸→案上书简。 | 禁病入膏肓惨白妆、咬牙痛楚 `9C`、流泪嚎啕 |
| **Z07 · 草桥惊梦·骇醒失神** `[准C]`（EP17 草桥店） | `43E(睡)→5C+1B+25B→61/62(扫暗室)→24B`＋`BREATH-H`｜f0–18 闭目/19–35 骤睁吸气/36–83 扫视竹影/84–119 喘定合唇 | 他从残月冷光里骤然睁眼，上眼皮猛地抬高、双唇微张倒抽一口凉气，眼神仓促扫过颤动的竹影，认出只剩空店，胸口一起一伏才慢慢把唇合上。 | **P-A**: Eyes shut in uneasy sleep on the simple cot, brows faintly knitted in moonlight.<br>**P-B**: Eyes snapped open wide (controlled, not bulging), inner brows raised, lips parted slightly in a sharp quiet gasp, gaze fixed toward the window shadows. | In the pale moonlight, his eyes snap open with his inner brows lifted and lips parted in a brief, sharp intake of breath; his gaze darts once toward the trembling bamboo shadows on the window, then settles as his chest heaves once and his lips slowly close. | **身**：上身半支起、手按榻沿、胸口可见一次深起伏（急气转平）。<br>**视**：骤睁直视→窗上竹影→空榻。 | 禁尖叫嚎哭 `27`、满头大汗夸张滴落、恐怖片式 `5E` 瞪眼 |

#### 组四：崔老夫人（5 条 · 大家主母：高眉峰＋略垂眼睑＝审视，发怒只压低音量）

| 条目名（档位·场次） | 内部编码（CARD 码＋强度＋时序） | B2 中文母稿（可直接抄） | D3 P-A / P-B 英文首尾帧动作句 | D3 P-C / H3 英文视频动作句 | 身体承载与视线目标 | 禁现 |
|---|---|---|---|---|---|---|
| **L01 · 端坐审视·放盏抬眼** `[≤B]`（EP01 S01-C01） | `64(看盏)→53A+63→7A`｜f0–47 放盏/48–95 抬颌平视/96–143 停定 | 老夫人端坐椅中，先把青瓷盏稳稳放回桌面正中，这才微抬下巴、平平把目光抬起，眼睑略垂而眼神不游移，稳稳落到对方身上。 | **P-A**: Seated straight-backed, celadon cup held slightly above table centre, eyelids lowered toward the cup, lips flat.<br>**P-B**: Cup settled at table centre, chin slightly lifted, eyes raised in a level unmoving gaze with softly drooping upper lids and flat closed lips. | She sets the celadon cup calmly onto the centre of the black-lacquer table, then lifts her chin slightly and raises her eyes into a level, unblinking gaze; her upper lids sit gently low and her lips remain flat and still. | **身**：脊背不靠椅背、手放盏后停在盏沿不动、先动眼再微动头。<br>**视**：茶盏正中→镜头侧平视。 | 禁慈祥微笑 `6B+12B`、瞪眼 `5C`、身体前倾或晃动 |
| **L02 · 寄柩沉气·不带哭腔** `[≤B]`（EP01 S01-C05） | `43B(眼睑更低)→24B`＋`BREATH-S`｜f0–23 垂眼/24–59 眼睑压低唇收紧/60–95 静停 | 她慢慢垂下眼睑，手仍不离茶盏，眉心并不深拧，只把眼皮再放低一线、唇线轻轻收紧，暗暗沉下一口气，绝不带半点哭腔。 | **P-A**: Seated straight, hands resting on the celadon cup, eyelids lowered, lips loosely closed.<br>**P-B**: Eyelids resting a shade lower and lips pressed into a thinner, firmer line; hands unchanged on the cup. | Her eyelids sink a fraction lower and her lips press into a thinner, firmer line as a quiet, heavy breath settles in her chest; her hands on the celadon cup do not move at all. | **身**：双手稳按茶盏不动、胸肩极微一沉（沉气）。<br>**视**：垂目看盏，不抬头。 | 禁落泪 `TEAR`、`1B+15B` 悲苦撇嘴、擦眼、叹气张口 |
| **L03 · 赖婚压场·不怒自威** `[≤B]`（EP08 宴席） | `4A+7B→24A→保持`（平视不游移）｜f0–35 静坐/36–83 眉心略收下睑绷稳/84–143 定视压场 | 老夫人端坐不动，高眉峰下眉心只收紧一点，下眼睑微微绷住，嘴唇平直合拢，目光停在张生脸上比对方多留半拍，满堂便不敢出声。 | **P-A**: Seated straight and composed, high brow arch steady, eyelids gently low, lips flat and closed.<br>**P-B**: Faint tension between the brows, lower eyelids slightly tightened, flat lips held firm, level gaze locked unblinking ahead. | Sitting completely still, she draws the centre of her brows inward just a touch and softly tightens her lower eyelids; her lips stay flat and closed as she holds a level, unblinking gaze a half-beat longer than her listener. | **身**：双肩端平如铁、双手平置桌面或茶盏、头纹丝不动。<br>**视**：平视张生/莺莺，毫不游移。 | 禁 `4≥D` 怒目圆睁、`5≥C`、拍桌、歪嘴冷笑 `12B/14C` |
| **L04 · 拷红震怒·压声冷压** `[准C·仅上睑/眉]`（EP15 审红娘） | `4B+7C+43A(压低眼皮一线)+31B→24B`｜f0–23 听禀/24–71 眼皮反压低一线·咬肌微绷/72–119 平唇收威 | 她发怒不睁眼也不尖叫，反把眼皮再压低一线，眉心竖纹清楚立起，下眼睑收得紧利，两唇压平、颊侧微微绷紧，把声音压低了往下审。 | **P-A**: Eyes fixed downward toward kneeling Hongniang, brows slightly drawn, lips flat.<br>**P-B**: Upper eyelids pressed a line lower rather than widening, brows clearly knit, lower lids taut, lips pressed thin and hard. | Rather than widening her eyes in anger, she lowers her eyelids a fraction further while knitting her brows clearly and tightening her lower lids; her jaw firms subtly and her lips press into a hard, flat line. | **身**：坐姿愈发端直、手绝不乱动、重音前停半拍（A2 可拍行为②）。<br>**视**：俯视跪着的红娘。 | 禁尖叫吼叫 `27`、瞪圆双眼 `5C`、拍案站起、面目狰狞 `9C` |
| **L05 · 听谣动摇·权衡思量** `[≤B]`（EP20 郑恒造谣） | `4A+64→61/62(斜睨一声)→24A`｜f0–35 听谎/36–71 眼微垂权衡/72–119 侧目复审 | 听郑恒说得有板有眼，她眉心轻轻一压，目光先从郑恒脸上移开半寸落向桌面，停了一息权衡门第利害，才又把眼抬回去审视。 | **P-A**: Listening steadily with level gaze, brows faintly set, lips closed.<br>**P-B**: Eyes shifted slightly down toward the tabletop in quiet calculation, faint crease between the brows, lips lightly pressed. | Listening in stillness, she draws her brows faintly inward and lets her gaze drop briefly to the tabletop to weigh the claim; after a measured pause, her eyes lift back toward the speaker, lips pressed flat. | **身**：手指在茶盏边极缓地一停、身姿稳坐不动。<br>**视**：郑恒→桌面停顿→郑恒/莺莺。 | 禁慌乱失态、皱眉成川字 `4D`、托腮沉思 |

#### 组五：郑恒（4 条 · 轻浮外强中干：眼尾上挑、眼神游移、说谎反稳、拆穿挪目）

| 条目名（档位·场次） | 内部编码（CARD 码＋强度＋时序） | B2 中文母稿（可直接抄） | D3 P-A / P-B 英文首尾帧动作句 | D3 P-C / H3 英文视频动作句 | 身体承载与视线目标 | 禁现 |
|---|---|---|---|---|---|---|
| **ZH01 · 进门整袖·端架打量** `[≤B]`（EP20 入厅） | `64(先看袖)→53A+61/62(游移扫人)→14A`｜f0–35 低眼理袖/36–71 抬颌扫人/72–119 眼波不落定 | 他进门不先看人，先垂眼扫过自己袖口是否平整，这才微抬下巴，上挑的细长眼先从对方的衣饰扫到脸，眼神游移不停在一处，嘴角带一丝端着的薄笑。 | **P-A**: Standing slightly narrow-shouldered, eyes lowered to check his own cuff, lips thin and closed.<br>**P-B**: Chin lifted slightly, narrow upturned eyes glancing obliquely across the room rather than anchoring squarely, faint smug tightening at one corner of his lips. | He first glances down to check the neatness of his brocade cuff, then lifts his chin slightly; his narrow, slightly upturned eyes flick across the other person's attire before skimming their face without settling, a faint self-satisfied tightness at the corners of his thin lips. | **身**：窄肩微含、重心偏一脚、手轻抚袖缘（A2 可拍行为①）。<br>**视**：自己袖口→对方衣饰→飘过对方脸。 | 禁凶狠反派相 `4C+9C`、折扇（D7 禁）、油腻大笑 `12C` |
| **ZH02 · 慢语造谣·端稳装定** `[≤B]`（EP20 编谎） | `53A+7A+24A`（说谎反把眼神强停稳）｜f0–35 端稳茶盏/36–83 强把眼神定住慢语（A1）/84–119 轻眨收口 | 轮到编排张生时，他反而放慢语速，双手把茶盏端稳在胸前，刻意把平时爱飘的眼神停定在老夫人脸上，薄唇收齐，装出一副稳重诚恳的架势。 | **P-A**: Holding his tea cup steady before his chest, chin slightly up, eyes deliberately fixed on the matriarch, thin lips closed.<br>**P-B**: Gaze held unnaturally steady with slightly narrowed lower lids, thin lips pressed neatly flat after delivering the lie. | Holding the tea cup deliberately steady, he slows his manner and forces his usually restless gaze to stay fixed on the matriarch; his thin lips stay neat and controlled, showing practiced composure. | **身**：把茶盏端得极稳、肩背刻意微挺装诚恳（A2 可拍行为②）。<br>**视**：强行停稳在老夫人脸上。 | 禁贼眉鼠眼东张西望（那是被拆穿后，造谣时他反而“稳”）、邪笑 `12C` |
| **ZH03 · 假笑敷衍·皮笑肉不笑** `[≤B]`（EP20/EP21） | `12B(无6)+14A`｜f0–23 薄唇平直/24–59 仅嘴角拉起眼周不动/60–95 迅速收平 | 他只把薄唇两侧轻轻一牵，眼角却丝毫不起笑纹、卧蚕不动，眼神仍冷淡游离，笑意在唇边停了一瞬便收得干干净净。 | **P-A**: Thin lips closed flat, narrow eyes cool and detached.<br>**P-B**: Corners of his thin lips pulled slightly upward in a shallow polite smile while his cheeks and eyes remain completely uninvolved and cool. | Only the corners of his thin lips draw slightly upward in a shallow, practiced smile while his cheeks and eyes stay completely still and cool; after a brief beat, his lips drop back flat. | **身**：微颔首敷衍、下巴仍略抬、肩微含。<br>**视**：掠过对方额头或肩侧，不真诚对眼。 | 禁真笑起颊 `6B+12B`、露齿大笑 `25`、挤眉弄眼 |
| **ZH04 · 当面拆穿·心虚挪目** `[准C·头眼撤离]`（EP21 对质） | `45(快眨)→61/62(眼神先挪半步)→51/52小+24B`｜f0–23 怔住/24–47 快眨挪目/48–95 抿薄唇头微偏 | 谣言当堂戳穿，他先急促眨了一下眼，目光抢在脚步前面往旁边挪开半步，薄唇紧抿发僵，喉结轻动，强撑着的下巴也跟着沉下来一线。 | **P-A**: Eyes trying to hold steady ahead, jaw slightly tense, thin lips closed.<br>**P-B**: Eyes darted half a step off to the side after a quick blink, thin lips pressed tight and stiff, chin dipped slightly from its haughty angle. | Exposed on the spot, he blinks once quickly and his eyes slip half a step sideways ahead of his body; his thin lips press stiffly together and his lifted chin dips slightly as his poise cracks. | **身**：眼神先挪半步、脚步随后才微撤、手下意识收紧袖口（A2 可拍行为②）。<br>**视**：对方正眼→迅速滑向画侧空处。 | 禁崩溃嚎叫 `27`、满头大汗、`5E` 卡通惊恐、跪地求饶（原著触树死前仍是死撑失措） |

#### 组六：杜将军（2 条 · 武将沉稳：平眉定点远看、话少不回头）

| 条目名（档位·场次） | 内部编码（CARD 码＋强度＋时序） | B2 中文母稿（可直接抄） | D3 P-A / P-B 英文首尾帧动作句 | D3 P-C / H3 英文视频动作句 | 身体承载与视线目标 | 禁现 |
|---|---|---|---|---|---|---|
| **D01 · 扫信折袖·沉稳决断** `[≤B]`（EP07 接求救书） | `64(扫信)→4A+24A→53A+63(远看)`｜f0–47 扫一遍信/48–83 折信收袖/84–119 目光一次到位平视远方 | 杜将军把求救书只扫一遍便折好收进袖中，不问第二句；平直的眉线略微一压，唇线合得利落，目光抬起时一次到位，直接越过近处落向远方。 | **P-A**: Head lowered slightly over the open letter, brows straight and steady, lips closed.<br>**P-B**: Letter folded away into his sleeve, gaze lifted cleanly in one motion to a distant point off-frame, brows faintly set, jaw firm. | Scanning the letter once, he folds it cleanly into his sleeve without a second glance; his straight brows settle faintly lower, his lips stay firm, and his eyes lift in one decisive shift toward the far distance. | **身**：肩线平直宽阔、动作干净无多余碎步（A2 可拍行为①）。<br>**视**：信纸→一次到位越过信使看远方。 | 禁皱眉苦思 `4C+1B`、眯眼 `7C`、摇头晃脑、大笑拍案 |
| **D02 · 阵前挥令·凛然短促** `[准C]`（EP07 退敌 / EP21 主婚） | `4B+7A+31B`（A1 喊令短促收口）｜f0–23 定点远视/24–59 眉骨压实抬手一次/60–95 唇合不回头 | 他端立阵前，眉骨下的平眉沉稳压实，下颌咬紧显得利落，只抬起一次手下令，喊声短促收得干脆，说完便合拢双唇，绝不回头看身后。 | **P-A**: Upright in bright silver armour, eyes fixed steadily on the far distance, flat brows firm, lips closed.<br>**P-B**: One hand raised once in a crisp command gesture, brows firmly set, jaw clean and taut, gaze never turning back. | Standing square and unmoving, his flat brows set firmly and his jaw firms as he raises one hand once in a crisp signal; his gaze stays locked forward without ever glancing back behind him. | **身**：一手稳扶亮银长枪杆、另一手只抬一次、整个人不回头（A2 可拍行为②）。<br>**视**：远方阵前定点。 | 禁暴怒呲牙 `9C+27`、眯眼凶相 `7D`、回头张望 |

#### 组七：配角基本态（5 条 · 功能清爽、绝不抢主戏）

| 条目名（档位·场次） | 内部编码（CARD 码＋强度＋时序） | B2 中文母稿（可直接抄） | D3 P-A / P-B 英文首尾帧动作句 | D3 P-C / H3 英文视频动作句 | 身体承载与视线目标 | 禁现 |
|---|---|---|---|---|---|---|
| **S01 · 法本长老·捻珠静听** `[≤B]`（EP02/EP05） | `64(垂目听完)→53A+63(缓抬一次)→45(慢)`｜f0–59 垂目捻珠/60–95 听完缓抬眼定点 | 长老立定不急，垂目听来客把话说完，拇指极缓地拨过一颗木念珠，这才慢慢抬起一次眼，眼神沉稳定点，不眯不游移。 | **P-A**: Elderly monk standing still, eyes lowered calmly while thumb rests on wooden prayer beads, lips closed.<br>**P-B**: Eyes lifted slowly once to meet the speaker in a calm, steady gaze, brow relaxed, lips closed. | He stands still listening with lowered eyes as his thumb shifts one wooden bead; only after the speaker finishes does he raise his gaze once slowly into a calm, steady look. | **身**：双脚并稳、只拇指拨一颗念珠、转身须整身同转。<br>**视**：低垂→听完后平视来客。 | 禁卡通慈祥胖僧大笑 `6C+12C`、挤眉弄眼、频频点头 |
| **S02 · 法聪小僧·憨实不接话** `[≤B]`（EP01 S04/S05） | `54A+64(低头看一眼)→24A→53A`｜f0–35 低头看苔/36–83 抿唇不接话/84–119 平视回看 | 小僧依着示意低头看了一眼石阶苔痕，圆脸老实，嘴唇合着没接话，停了一息抬眼看张生，神色里只透出一点本分的劝意。 | **P-A**: Young novice monk standing upright behind the scholar, eyes directed down at the mossy step, honest round face neutral, lips closed.<br>**P-B**: Head lifted slightly back toward the scholar, lips still quietly closed, a mild dutiful stillness in his eyes. | The young novice glances down once at the mossy step with an honest, quiet expression, keeps his lips closed without replying, and after a beat raises his eyes mildly toward the scholar. | **身**：手按腰间钥匙串或轻掂一下、步子老实。<br>**视**：石阶苔痕→张生。 | 禁古灵精怪挤眼 `46`、偷笑 `12B`、嘲讽撇嘴 `15B` |
| **S03 · 欢郎·仰头回望微赧** `[≤B]`（EP01 S01-C03b / EP15） | `53B+63(仰头看)→12A+14A→64(很快收回)`｜f0–35 仰望/36–71 唇角微扬不好意思/72–119 眼略收回 | 少年坐在矮木凳上，背微挺、仰起下巴回望红娘，脸上没有心事，唇角略微一扬带出一点少年的不好意思，看一眼便很快把目光收回去。 | **P-A**: Boy seated on the low stool, chin lifted to look up at Hongniang, open boyish face, lips loosely closed.<br>**P-B**: Corners of his closed lips lifted slightly in a shy, pleased boyish smile, eyes bright before glancing briefly down. | Seated on the low stool, the boy lifts his chin to meet Hongniang's gaze; the corners of his closed lips curve gently upward in a brief, shy smile, then he glances politely back down. | **身**：一手按身旁麻布包袱或捏衣角、动作轻快。<br>**视**：仰看红娘→略收向包袱/地面（不看镜头）。 | 禁成熟世故眼神、露齿傻笑 `12C+25`、呆板僵坐 |
| **S04 · 店小二·殷勤利落迎客** `[≤B]`（EP01 S03） | `6A+12A+57A(略前倾)`（A1让下脸）｜f0–23 迎上/24–83 眼角微扬利落应答/84–119 收口立定 | 店小二站在门槛外，眼角微微带笑却不过分，眼神麻利地落在客官身上，话毕干净收口，肩膀脚下稳稳站定不多做碎动作。 | **P-A**: Inn waiter standing outside the threshold, alert narrow eyes fixed on the scholar off-frame right, slight welcoming lift at the cheeks, lips closed.<br>**P-B**: *A1 自动 F2，无 P-B。* | He speaks briskly and hospitably to the attached dry-voice audio with alert eyes and a slight, natural lift of the cheeks; his shoulders and feet stay put with no added hand gestures. | **身**：双臂自然垂于身侧、微前倾迎客，绝不加原创擦桌甩毛巾动作（B2 铁律）。<br>**视**：画右外（张生）。 | 禁谄媚大笑 `12C+25`、点头哈腰、挤眉弄眼、加原创小动作 |
| **S05 · 琴童·本分听命快答** `[≤B]`（EP01 S03-C06） | `51/52小+5A(听命警觉)→45`（A1让下脸）｜f0–23 听唤/24–59 利落应承/60–72 收口 | 小厮立在墙边听公子吩咐，眼神干净利落望向门内方向，应答短促不拖腔，说完便合紧双唇站稳不动。 | **P-A**: Boy servant standing neatly near the wall, clear attentive eyes turned toward the doorway at screen left, lips closed.<br>**P-B**: *A1 自动 F2，无 P-B。* | He answers dutifully and briskly to the attached dry-voice audio with attentive eyes and steady head and shoulders, closing his lips cleanly on the last word. | **身**：手垂身侧、头肩稳。<br>**视**：画左门洞（张生方向）。 | 禁畏缩躲闪、嬉皮笑脸 `12B`、晃肩 |

---

### C2. 知乎 60 条词表正面评估与逐组「采用 / 改写 / 禁用」映射

#### 1. 对知乎文章整体方法的正面评估（不盲捧、不盲贬）
- **原文信息**：《AI漫剧超全60种人物表情提示词：用上这套，新手也能做出精美短剧》（侯哥Ai副业，2026-06-28，`https://zhuanlan.zhihu.com/p/2054660526349751002`；*注：外部直抓受知乎平台反爬限制，本文逐条核对基于任务书提供的完整 60 条目录与五段式要点*）。
- **值得直接吸收的 3 点精华**：
  1. **表情拆 5 部位（眼神/眉毛/嘴角嘴唇/身体反应/剧情状态）**，特别是**“别只写脸（手/肩/呼吸/后退半步）”**——与本剧“身体承载＋戏曲身段”高度共振；
  2. **“一镜一主情绪”“别堆极度/强烈”“表情戏用近景特写”**——与本剧 `CARD v1` 三条铁律完全同向；
  3. **“失败四因定位（角色图/表情词/镜头距离/场景情绪）”**——极适合改造进本剧 F 节盲判复盘表。
- **必须剥离的 4 处水土不服**：
  1. **五段公式与 `bright02` 锁冲突**：不能让“场景情绪”去改光影调色；
  2. **爽剧/二次元高外显底色**：文章服务于快节奏网文漫剧（逆袭/打脸/虐恋崩溃），大量条目天然落在 D–E 档，照搬进《西厢记》会瞬间把唐代古装电影感变成网剧狗血腔；
  3. **缺工程控制件**：无强度刻度、无 24fps 帧位、无禁现项、无遮挡 `NA`、无角色上限；
  4. **不可复现的微生理词**：如“瞳孔微缩”“脸色发白”在中近景与亮02 肤色锁下既拍不稳又易串色。

#### 2. 知乎 60 条逐组全量取舍表（6 组 × 10 条＝60 条，零遗漏）

> **处置口径**：**采用**（核心状态契合，只需去形容词＋补内部编码与禁现，共 **14 条**）｜**改写（降级）**（有对应剧情，但必须压档到 ≤B/准C 并替换为古装动作，共 **31 条**）｜**禁用**（违背《西厢记》古装克制尺度或全剧角色上限，共 **15 条**）。

| 组别 | 序号与知乎原词 | 处置 | 映射本库 | 理由与古装写实改写指令 |
|---|---|---|---|---|
| **一、基础微表情（10）** | 1. 平静克制 | **采用** | Y02 / L01 | 贴合全剧主基调；去形容词，落为定视＋平唇＋端坐 |
| | 2. 轻微疑惑 | **改写** | Z03 / L05 | 压至 `1A+4A` 极浅眉动，禁歪头皱鼻的现代卡通疑惑 |
| | 3. 认真倾听 | **采用** | Y03 / S01 | 改为「目光放低像在听」「听完才抬眼」，贴合莺莺与法本 |
| | 4. 若有所思 | **采用** | L05 / Z06 | 落为垂目 `64`＋静止停顿，禁托腮/咬笔等现代姿态 |
| | 5. 欲言又止 | **采用** | Y02 | 全剧高频戏眼！定译 `1A+4A→24B→64`，禁反复张合嘴 |
| | 6. 强装镇定 | **采用** | ZH02 / Y05 | 郑恒端稳茶盏说谎、莺莺扶病入厅均适用，重点写“反常的稳” |
| | 7. 礼貌微笑 | **改写** | ZH03 / S04 | 仅郑恒/店小二可用；莺莺**禁用礼貌笑**（极易滑向甜笑），改纯平唇颔首 |
| | 8. 尴尬停顿 | **改写** | Z03 / ZH04 | 去掉现代抓头挠耳，改为「眨眼停半拍＋目光略错开」 |
| | 9. 不动声色 | **采用** | L03 / D01 | 极贴合老夫人与杜将军，直接落为 `4A+7A+24A` 静止持重 |
| | 10. 暗自判断 | **采用** | L05 / H02 | 落为「眼皮略垂、停半拍权衡」，老夫人与红娘均可复用 |
| **二、开心松弛（10）** | 11. 浅浅开心 | **改写** | Y01 / S03 | **禁写“开心/微笑”**，降级为 `12A` 嘴角似有若无一动，防甜笑 |
| | 12. 忍不住笑 | **改写** | H01 | **只许给红娘**，且必须叠 `24A→72` 抬袖捂嘴，莺莺禁此条 |
| | 13. 释然一笑 | **改写** | *EP21 团圆微用* | 压至 `6A+12A` 闭唇轻舒眉，绝不露齿 |
| | 14. 久别重逢 | **改写** | *EP21 重逢* | 去掉飞扑相拥痛哭，改为「停步定视＋眼眶微湿 `WET`＋眉心舒展」 |
| | 15. 得意小表情 | **改写** | ZH01 / H04 | 郑恒降为 `53A+14A` 端架子；红娘降为眼亮轻笃定，禁挑眉晃头 |
| | 16. 调皮挑衅 | **禁用** | — | 现代甜宠/二次元语汇，易触发 `46` 抛媚眼/吐舌，连红娘都显轻浮 |
| | 17. 被夸后的害羞 | **改写** | Y08 / S03 | 禁捂脸跺脚/卡通腮红，改为 `54B+64` 低眉避目一瞬 |
| | 18. 松了一口气 | **改写** | *EP07 解围* | 改为「肩极轻一沉＋闭唇缓呼 `BREATH-S`＋眉舒」，禁张嘴哈气 |
| | 19. 温柔注视 | **改写** | Y01 / H03 | 去“温柔”形容词，落为「目光停稳、下睑放松、眉展」 |
| | 20. 喜极而泣 | **禁用** | — | 复合高幅哭笑 `6C+12C+TEAR` 在 AI 模型里极易画出诡异扭曲鬼脸，全剧无此戏 |
| **三、紧张恐惧（10）** | 21. 轻微紧张 | **采用** | Y08 / S03 | 落为手指轻按袖缘/包袱＋短屏息 `BREATH-H` |
| | 22. 突然警觉 | **采用** | H02 / Z07 | 落为「眼珠先转 `61/62`＋上睑微抬 `5A`＋停步」 |
| | 23. 不安预感 | **采用** | Y08 / EP05 | 落为 `1A+64`＋轻顿手势，不靠阴暗打光演 |
| | 24. 被吓一跳 | **改写** | Z07 / EP12错搂 | 压至 `5B+25A` 短瞬定住，禁卡通跳起/夸张张大嘴 |
| | 25. 强烈恐惧 | **禁用** | — | 必触发 `5D+20D+27` 五官扭曲；EP05 兵围时莺莺仍守礼献身，不演溃散恐惧 |
| | 26. 惊恐求救 | **禁用** | — | 爽剧受虐/恐怖片模板，违背本剧全部主角体面与原著格调 |
| | 27. 压抑害怕 | **改写** | Y04 / EP05 | 压为「背更直、下颌微绷、指尖攥袖、眼不躲」，以“硬撑”代“发抖” |
| | 28. 绝境慌乱 | **禁用** | — | 易出乱眨眼、眼神乱飞、头发散乱崩脸；兵围绝境靠静默与老夫人稳坐反衬 |
| | 29. 发现真相 | **改写** | Z05 / EP15 | 去“瞳孔微缩”，改为 `5B+1A→24B` 动作骤停＋呼吸一窒 |
| | 30. 大脑空白 | **改写** | Z01 / Z05 | 落为 `5B+25A+BLINK-0`（零眨眼定住），专供张生看呆与赖婚失措 |
| **四、悲伤崩溃（10）** | 31. 隐忍难过 | **采用** | Y06 / L02 | 全剧核心悲情口径！落为 `1B+4A→24B→64` |
| | 32. 失望低头 | **采用** | Y06 / Z06 | 严格区分 `54`（微低头）与 `64`（垂目），不驼背垮肩 |
| | 33. 委屈想哭 | **改写** | Y06 | 去掉撒娇瘪嘴 `17C+18`，仅保留 `1B+WET+24B` 眼湿不落 |
| | 34. 无声落泪 | **改写** | Y09 | **全剧严控场次（仅 EP16 长亭等极少数镜）**，只许单泪滑落、禁擦泪与哭腔 |
| | 35. 压住哭腔 | **采用** | Y09 / L02 | 正合 A2 莺莺“落泪不带哭腔、靠气息抖”，交由 `24B`＋肩微颤＋H3 气息声 |
| | 36. 彻底心碎 | **禁用** | — | 抽象重情绪词，必把 AI 推向 `1D+4D+15D` 狗血苦相 |
| | 37. 崩溃大哭 | **禁用** | — | 触犯 `27` 大张口＋五官扭曲红线，与《西厢记》闺秀/书生格调彻底背离 |
| | 38. 麻木悲伤 | **改写** | Z06 / Y05 | 去“麻木/空洞死眼”，改为 `43B` 上睑略沉＋动作放慢半拍 |
| | 39. 悔恨自责 | **改写** | *EP13 莺莺寄方前* | 压为垂目 `64`＋轻抿唇 `24A`＋手停笔/药方旁，不拍拍胸顿足 |
| | 40. 告别时微笑 | **禁用** | — | EP16 长亭送别莺莺**绝不可强笑**（原著是“泪随流水急、愁逐野云飞”），且强笑易崩成怪笑 |
| **五、愤怒对抗（10）** | 41. 轻微不满 | **采用** | L03 / Y07 | 落为 `4A+7A+24A`，不撇嘴 |
| | 42. 忍着怒气 | **采用** | L04 / Z04 | 落为 `4B+7B+31B+24B`，压低眼皮/咬肌微绷，绝不怒吼 |
| | 43. 冷笑反击 | **禁用** | — | 现代爽剧“歪嘴龙王”高频坑，单侧 `12C` 极易把古装演油腻；红娘反击靠正气 `H05/H06`，不靠冷笑 |
| | 44. 被激怒 | **改写** | Z04 / H06 | 压成「停步/上半步＋眉心立起＋压嗓」，禁红脸粗脖 |
| | 45. 愤怒质问 | **改写** | Y07 / H05 / EP08张生 | 改为 `4B+7B` 定视发问（A1 交干声），禁伸手指脸、身体前扑 |
| | 46. 失控暴怒 | **禁用** | — | 全剧**零角色**拥有此档位（连孙飞虎亦只压阵蛮横，不做疯癫扭曲） |
| | 47. 含泪愤怒 | **改写** | *EP08/EP15 极少用* | 降级为 `WET+4B+7B+24B`（眼微湿而不流、唇紧压），禁边吼边哭 |
| | 48. 被背叛的怒 | **改写** | Z05 | EP08 张生遇赖婚是“失措僵住→压嗓质问”，非暴烈复仇怒 |
| | 49. 决裂表情 | **禁用** | — | 网文休妻/黑化标签，本剧无现代式决裂戏，EP12 赖简实为假怒真护体面 |
| | 50. 战斗前狠劲 | **禁用** | — | 杜将军是“沉稳话少、平眉远看”（D02），不是嗜血狠劲；孙飞虎按压简拍不进近景微表情库 |
| **六、复杂转折（10）** | 51. 笑里藏刀 | **禁用** | — | 老夫人靠威严礼法不靠阴笑，郑恒是外强中干虚架子不是权谋反派，全剧无此人设 |
| | 52. 表面答应 | **改写** | Y04 / H01 | 改为「低眉应承 `54A+64`、唇合得比平常更平」，不演翻白眼 |
| | 53. 强颜欢笑 | **禁用** | — | `12+15` 强叠是 AI 最易崩成恐怖谷畸形脸的组合，宁用“平唇垂目”代之 |
| | 54. 半信半疑 | **改写** | L05 / EP13张生读药方 | 落为 `4A+64→63` 停顿复看书简/说话人 |
| | 55. 突然明白 | **改写** | H04 / EP11猜出暗约 | 落为「眉心由聚转舒＋眼睑轻抬 `5A`＋短停一息」，禁拍脑门 |
| | 56. 心虚躲闪 | **改写** | ZH04 | 专供郑恒！精准写死「先快眨、目光先挪半步、脚步后动」，禁贼眉鼠眼 |
| | 57. 嫉妒压抑 | **禁用** | — | 郑恒争婚靠门第与造谣（外强中干），不走宫斗妒妇微表情路线 |
| | 58. 被看穿后慌张 | **改写** | ZH04 | 合并入 ZH04，压在「下巴微落＋薄唇发僵＋挪目」，禁满脸惊慌崩溃 |
| | 59. 重新燃起希望 | **改写** | EP13张生得药方 | 压为「眼睑略抬、眉展、呼吸一轻、指尖收紧药方」，禁双眼放光/大笑 |
| | 60. 下定决心 | **改写** | Y04 / Z04 / D01 | 落为「眨眼一次→目光落定→下颌微收/双唇合平」，不握拳咬牙 |

---

## 五、D 三种提示词与三条产品线的写法规范

### D1. 硬边界：与既有 D3 架构的无缝嵌入位

依据 [D3_提示词包_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D3_提示词包_v1.md) 与 [D3_提示词包_S01重构_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D3_提示词包_S01重构_v2.md)，完整送图串结构**一字不动**：

```text
~~~~text
[P-A body：场景与参考说明 → Mapping（人物形象锚＋【表情预备态句插此处】）→ FRAMING LOCK / CAMERA LOCK → AUTHORITY PRIORITY → VISIBLE HARD RULES → 分组 BLACKLIST → Moment（【表情静态相位＋防越界正向收口插此处】）]
[global_style_head（1392 字符，verbatim from style_lock_bright02.json）]
[global_style_tail（243 字符，verbatim from style_lock_bright02.json）]
~~~~
```

### D2. P-A / P-B / P-C（含 H3）三支提示词的分工铁律

| 提示词 | 写什么（必填） | 不写什么（严禁） | 插入位与英文骨架 |
|---|---|---|---|
| **`P-A` 首帧**（image-edit） | ① **只写预备态（≤B 档，多为 A 档或中性微蓄）**；② 视线精确落点；③ 身体承载的起手位置（如手在茶盏上方、花枝举稳）；④ 正向防越界收口（如 `lips closed flat, teeth not visible, no smile` 视需要选 1 句正向表述）。 | 禁给峰顶表情（防 i2v 二次放大成甜笑/苦相）；禁写时间变化词（`then / slowly turns`）；禁写 AU 编号；禁写情绪形容词；禁写破坏 `bright02` 的氛围光词。 | `Mapping` 人物段尾：`[Gaze & prep face clause], [body anchor].`<br>`Moment:` `Moment: [static prep phase], [positive mouth/eye restraint].` |
| **`P-B` 尾帧**（F1 同底图局部重绘） | ① `Same camera, same framing, same light, same [person] as the first frame.` 固定头；② `Change only this:` 后**只写一处表情/视线相位到达点**（≤B，极少准 C）；③ `Everything else — [列出不变部位与衣景] — identical.` 固定尾。 | 禁同时改表情＋改机位＋改服装/光影；禁另起底图；禁写 A1 说话镜的 `P-B`（A1 自动 F2）。 | `Same camera, same framing, same light, same woman as the first frame. Change only this: [single target face/gaze change from C1]. Everything else — [posture, hands/props, robe, background, light, grain] — identical. No text, no subtitles, no watermark.` |
| **`P-C` 视频**（`image2video` / `element2video`） | ① 沿用既有静态机位头：`Static [focal] [shot size], locked camera, no move, no cut. [N.N] s.`；② **只演 1 个主动作（最多 2 拍）的起→峰→落**；③ 先眼后头、停顿拍、身体微动承载；④ A1 镜只写干声对口型＋上脸/头眼锚。 | 禁重复写静态外貌与建筑材质（首帧已锁）；禁 4–6 s 内塞 ≥3 个表情转折；禁叠互斥动作（如同时笑和压唇）；禁 A1 镜写与干声冲突的闭唇/抿唇指令。 | **F1/F2 (A0)**：`Static [lens] close shot, locked camera, no move, no cut. [X.X] s. [Onset gaze/micro-cue]; [Apex single facial shift + body carry]; [Hold / Offset]. Silent. No other person. No text, no subtitles.`<br>**A1**：`Medium close shot, locked camera, no move, no cut. [X.X] s. [Character] speaks to the attached dry-voice audio, lip-sync exact to it: [upper-face & gaze anchor + pre-speech blink/pause]; only natural speech movement of the mouth, no added gesture. Silent where the line is silent. No text, no subtitles.` |

### D3. 三条产品线（F1 / F2 / A1）的表情适用规则

| 产品线 | 通道与帧配置 | 表情适用规则 | 典型镜例（EP01） |
|---|---|---|---|
| **F1（A0）** | 首帧 `P-A` ＋ 同底图尾帧 `P-B` ＋ `image2video` | **微表情主场**（对照 [B0_D1首尾帧分级口径_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/B0_D1首尾帧分级口径_v1.md) §1/§3）。`P-A` 锁预备态，`P-B` 锁峰顶或落点单处变化（控制位移 ≤15%），`P-C` 只管中间如何顺滑过渡，最能压住 i2v 自由发挥导致的笑过头与脸漂移。 | `S01-C01-P1`（老夫人放盏抬眼）、`S01-C05-P1`（老夫人垂睑沉气）、`S04-C10-P1`（张生看呆）、`S04-C18-P2`（莺莺秋波） |
| **F2（A0）** | 仅首帧 `P-A` ＋ `image2video`（无尾帧） | 用于氛围镜、大位移、入出画或**极微弱单拍呼吸/余望**。表情锚尽量收敛为“静持＋1 次眨眼或微垂目”，避免跨度大的表情转折（无尾帧兜底易飘）。 | `S01-C02-P1b`（闺房背影，无表情锚）、`S01-C03b-P1`（红娘欢郎廊下微动）、`S04-C12`（莺莺游殿 OS 近景） |
| **A1（自动 F2）** | 仅首帧 `P-A` ＋ 干声 WAV ＋ `element2video`（或 H3 原生音频对白） | **核心铁律：上脸归锚、下脸归干声**。① `P-A` 首帧一律锁**「开口前一刻：唇闭、视线与机位/对手对齐、上脸仅给 A 档预备态」**；② `P-C` 绝不复述台词（干声驱动时），只锁「说话前眨眼/停顿、眉眼与视线保持、收句后唇平合」；③ **发音期间的张口不按 AU25/26 表情过演判罚**。 | `S01-C03-P1`（老夫人叙婚约）、`S03-C03-P1`（张生问游处）、`S04-C11-P1`（张生「呀！正撞著…」） |

### D4. MiniMax H3 原生音频三字段 / 六段式的表情与气息分工

严格对齐 [SOP_MiniMax_H3_原生音频_提示词写法与通道边界_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/SOP_MiniMax_H3_原生音频_提示词写法与通道边界_v1.md)（全英文，仅对白保留 `<d>[Chinese] …</d>`；有参考图时用六段式，把 `integrated_multimodal_description` 换入 `detailed_description`）：

| 声画元素 | 归属字段 | 写法要点与通道边界 |
|---|---|---|
| **面部微动作、头眼先后、身体承载、卡点轻叹/衣袖微响、对白** | `integrated_multimodal_description`（参考模式入 `detailed_description`） | 用 `At 00:01.500 …` 给节奏倾向（知晓 SOP §4.1 实测：时间戳是倾向非硬卡点）；把“落泪不带哭腔、靠气息抖”写成画面肩微顿＋同步轻微气声 `a soft, barely audible trembling breath`；有对白写 `(S1) speaks in a low, restrained voice: <d>[Chinese] …</d>`。 |
| **全片持续室底噪、安静气息底色、远风/竹叶/布料持续声** | `overall_soundscape` | 1–4 句英文。**无对白静默微表情镜**写极轻室底噪＋安静呼吸底色（如 `Quiet daytime hall room tone; a faint, controlled exhale carries gently in the stillness. No other sound is present.`）；**绝不在此重复对白或画内音乐**；且牢记 SOP §5 实测——有对白时环境层会被自动压低，后期独立铺 FOL/AMB。 |
| **配乐** | `non_diegetic_music` | 本剧常规镜一律写 `N/A`（不写口语否定词“no music”）。 |

---

## 六、E 6 核心角色表情天花板与身份锁

> **治理红线**：本节严格承接 [A2_人物卡_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/approved/A2_人物卡_v2.md) 与 `00_全剧/approved/A2_人物文件/*.md`（24 段哈希正本锁）。**当前本表仅作为外挂规范供 B2 / D3 / 盲判调用，绝不修改 `approved/` 目录任何文件**；未来若决定把“四行表情锁”并入 A2 人物文件，须经用户明确审批并走升版重锁流程。

### 1. 崔莺莺（CHR002｜19 岁｜永久锚：左眼下 1 mm 浅褐小痣；右眼略圆、左嘴角略低）
| 维度 | 规范口径 |
|---|---|
| **习惯动作** | 看人时不躲但停不长（`61/62→停1拍→64`）；望墙外时目光放低一线像在听；说话压着话先抿唇 `24B`；落泪不带哭腔靠气息微抖 |
| **允许最高档** | **日常与情感戏严格 ≤B**；仅 EP12 假怒赖简（上脸眉睑）与 EP16 长亭送别（`1C+4B+TEAR`）允许短促触及 **C** |
| **绝对禁现** | `12≥C` 甜笑/露齿大笑、`6≥B` 挤笑纹、`15≥C` 苦相撇嘴、`27` 大张口哭喊、`46` 抛媚眼；造型红线：禁欧式大双眼皮、美瞳、上挑狐狸眼、放大眼睛、左眼下小痣丢失 |
| **身体承载偏好** | 极小幅度：背挺直、下巴微收、粉颈低垂、双手交叠或稳执花枝/香炷、说完才缓收袖口、肩不晃、走时裙摆先动 |

### 2. 红娘（CHR003｜17 岁｜永久锚：右耳垂 1 mm 深色小痣；右颊梨涡略深、右嘴角略高）
| 维度 | 规范口径 |
|---|---|
| **习惯动作** | 眼神亮、转得快，看人先看眼再看手；听人说话头先偏一点 `55/56`；偷笑起梨涡 `6B+12B/14B` 后立刻抬袖掩嘴 `72(NA)`；窗纸外微收下睑 `7A` 窥看 |
| **允许最高档** | **日常偷笑/机灵 ≤B**；EP15 拷红跪审与 EP20 痛骂郑恒允许到 **C**（仅眉睑锋利与神态硬气，仍禁狰狞失态） |
| **绝对禁现** | `12≥D` 露全牙狂笑、`27` 泼妇嘶吼、`46` 鬼脸单眼眨、`9≥C` 夸张厌恶、`68` 翻白眼；造型红线：禁网红尖下巴、大袖贵女态、右耳垂小痣丢失 |
| **身体承载偏好** | 轻快利落：重心略前倾、手绞香囊带（定计时停住）、抬袖掩口、跪审时脊背笔直不低头、步幅小频率快 |

### 3. 张生（CHR001｜23 岁｜永久锚：右眉尾 6 mm 浅色旧痕；右眉略高、左嘴角略平）
| 维度 | 规范口径 |
|---|---|
| **习惯动作** | 目光落定不飘、盯着一处不移（`BLINK-0`）；**说话前先稳稳眨一次眼 `45`**；看呆时上睑略抬＋双唇分一线 `5B+25A`；激愤不吼，靠压低音量顶上去 |
| **允许最高档** | **日常与相思 ≤B**；EP05 挺身、EP08 赖婚瞬态失措、EP17 草桥惊醒允许短促到 **C** |
| **绝对禁现** | `5≥D` 铜铃瞪眼、`26D/27` 掉下巴或怒吼、`12≥C` 油滑痴笑、`4D` 凶狠皱眉；造型红线：禁折扇（D7）、禁窄肩含胸（那是郑恒）、右眉尾旧痕丢失 |
| **身体承载偏好** | 端正书生仪态：直背不前倾、急话先停步再开口、收拢袖口说出故人、右手攥紧书卷（仅限原文已有镜）、出门前整领口 |

### 4. 崔老夫人（CHR004｜60 岁｜永久锚：左眉尾 2 mm 深褐小痣；左眉略高、左法令纹略深）
| 维度 | 规范口径 |
|---|---|
| **习惯动作** | 高眉峰＋略垂眼睑构成“审视”（`4A+7B+43A`）；眼神平视不游移，落在人身上比对方多停半拍；抬眼先动眼再动头；**发怒不睁大不眯死，反把眼皮再压低一线** |
| **允许最高档** | **全剧绝大部分 ≤B**；仅 EP15 拷红震怒允许眉睑收紧至 **C**（口部仍平直压紧 `24B`） |
| **绝对禁现** | 慈眉善目满脸堆笑 `6B+12B`、`5≥C` 瞪眼、`27` 尖叫咆哮、`9` 嫌弃皱鼻、流泪哭腔；造型红线：禁驼背佝偻、禁嫩白磨皮抹去法令纹与银丝、左眉尾小痣丢失 |
| **身体承载偏好** | 分量在静：脊背绝不靠椅背、说话前先把茶盏放回桌面正中才抬眼、手不离茶盏、发怒手不乱动、转身整人一起转 |

### 5. 郑恒（CHR006｜25 岁｜永久锚：右颊近耳 1.5 mm 深色小痣；左眉略高、右嘴角略低）
| 维度 | 规范口径 |
|---|---|
| **习惯动作** | 上挑细长眼尾、**眼神游移不长时间定在一处**（先看衣饰再看脸）；假笑仅牵薄唇不起颊 `12B(无6)+14A`；**说谎时反常地把眼神停稳、语速放慢**；被拆穿先快眨并挪开目光半步 |
| **允许最高档** | **日常与造谣 ≤B**；仅 EP21 当面对质被拆穿允许到 **C**（以眼神撤离、薄唇僵硬为主，非崩溃嚎哭） |
| **绝对禁现** | 孙飞虎式凶狠暴力反派脸 `4D+9C+27`、真挚大笑 `6B+12C`、卡通贼笑；造型红线：禁折扇（D7）、禁直背硬朗（须比张生窄肩含胸）、右颊小痣丢失 |
| **身体承载偏好** | 讲究而虚浮：重心偏一脚、窄肩微含、下巴略抬、进门先低眼看袖口、说谎把茶盏端稳、拆穿时眼神先挪脚步后退 |

### 6. 杜将军（CHR005｜28 岁｜永久锚：右颧骨上缘 1 cm 浅色旧疤；右眉略浓、左嘴角略平）
| 维度 | 规范口径 |
|---|---|
| **习惯动作** | 清晰眉骨＋下压平眉线；**眼神定点远看**（越过近处落到更远），听人说完才把视线一次到位收回，不眯眼不游移；嘴唇常平合、咬肌利落 `31A/B` |
| **允许最高档** | **日常 ≤B**；EP07 阵前喊令允许到 **C**（`4B+7A+31B`，短促有力） |
| **绝对禁现** | 嗜血暴戾凶相 `9C+27`、眯眼算计 `7D`、轻浮笑 `12≥B`、眼神飘移 `61/62` 频繁；造型红线：禁络腮胡、禁把枪画成戟、右颧骨旧疤丢失 |
| **身体承载偏好** | 行伍整饬：两脚略开重心沉稳、肩平直宽、扫信即折入袖、下令只抬一次手绝不回头、转身整身同转、一手稳扶枪杆 |

---

## 七、F 盲判评分表与 EP01 零成本纸面试点

### F1. 独立「表情盲判评分表」（可直挂现有 5 维 25 分表）

#### 执行流程：严格两轮法（先看戏，再对表）
1. **第一轮（静音无表盲看戏）**：复核员**不看 B2 表情锚、不看 AU 编码**，只看首尾帧或静音成片，用 1 句话写下：“我觉得角色此刻在想什么？哪一帧变了？有没有笑过头、僵住、苦相或不像本人？”
2. **第二轮（开表核对＋打分＋四因归位）**：对照 B2 表情锚与下表逐项打分。**远景、脸宽 <160 px、严格背影/侧脸、被袖/手遮挡的下脸一律记 `NA`，不记 0 分。**

#### 表情 6 维评分表（每项 0–2 分，满分 12 分；兼容遮挡 NA 折算）

| 维度 | 0 分（不合格） | 1 分（偏差/勉强） | 2 分（精准过关） | 遮挡/不可见 |
|---|---|---|---|---|
| **1. 目标动作到位** | 没演出来，或演成相反情绪 | 动作有方向但含糊，或两拍丢一拍 | 第一轮盲看即能准确读出目标微动作与头眼次序 | `NA` |
| **2. 强度守档** | 明显越档（如要求 ≤B 却演到 C/D 露齿笑或苦相） | 略偏轻（几乎看不出）或临近上限边缘 | 严守设定档位，古装克制分寸准确，有“戏味” | `NA` |
| **3. 禁现守界** | 出现列表明禁动作（**关键禁现直接触发否决红线**） | 边缘擦边（如唇角微松但未成笑） | 零禁现偷跑，克制感干净 | 遮挡区 `NA` |
| **4. 时序与稳定性**（动态视频填；静帧记 NA） | 瞬移复位、面部抽搐、2s→4s 重绘变脸、过早达峰后死僵 | 起落略快或略平，微有闪烁但可接受 | 起→峰→落节奏自然，先眼后头连贯，跨帧五官无重绘 | 静帧记 `NA` |
| **5. 身体承载与视线** | 只有脸动像提线木偶、视线穿帮看镜头、或手/肩与情绪脱节 | 视线对但身体呆硬，或反之 | 视线目标精准（不偷看镜头），手/肩/呼吸/袖口与面部同拍共振 | `NA` |
| **6. 身份锚与妆面稳定** | 变网红脸/欧式双眼皮/丢永久痣疤、或 A1 口型拖垮脸型 | 脸大致像本人但眼型略飘/轻微磨皮感 | 五官骨相、永久识别锚（痣/疤）、单眼皮与 `bright02` 肤色全程稳固 | 远景/背影 `NA` |

- **折算与通过门槛**：
  - 有效得分率 ＝ `实得总分 ÷ (非 NA 项数 × 2)`；
  - **通过线**：有效得分率 **≥ 80%**（动态全 6 项即 **≥ 10/12**，首尾帧 5 项即 **≥ 8/10**），且 **0 否决红线**（*注：此门槛为工程初始阈值，非行业标准，待 EP01 试点后校准*）。
- **6 条一票否决红线（任中一条直接退回，无论总分高低）**：
  1. **甜笑/苦相越界**：克制镜出现 `12` 持续上牵＋`6` 提颊＋`25` 露齿，或悲情镜出现 `15≥C` 垮嘴/`27` 大张口；
  2. **关键禁现偷跑**：触发该条表情库明确标红的禁现项（如莺莺抛媚眼、老夫人慈祥笑、张生瞪眼）；
  3. **身份漂移或锚点丢失**：人物变脸、出现美瞳/欧式双眼皮/上挑狐狸眼（莺莺/老夫人/张生/杜将军），或近景清晰正脸丢掉永久痣/疤；
  4. **无声镜乱动嘴**：A0 无对白镜出现明显对口型张合嘴（排除设计内的 `25A` 轻张一丝）；
  5. **眼神穿帮**：非看镜头设计的镜次突然直视镜头，或该定视却乱飘；
  6. **风格锁破防**：因表情词导致暗调压光、惨白病态脸或塑料磨皮，违背 `bright02`。

#### 失败四因归位诊断表（改造自知乎“失败定位”＋适配本剧管线）

每条不合格镜头**必须且只能**勾选 1–2 个主因，杜绝盲目重抽烧额度：

| 归因代码 | 失败根因 | 典型症状 | 唯一对应的最小修法 |
|---|---|---|---|
| **E-1 角色图/底图因** | 首帧给太满、头像与白模角度打架、或尾帧非同底图重绘 | 首帧已经是 C 档大笑/皱眉；视频中段突然换脸或尾帧突跳（差异均值 >0.10） | **不改视频词**；退回 D1 重出 ≤B 预备态首帧，或严格用 F0 同底图重绘 F1 尾帧 |
| **E-2 表情词因** | 混入形容词/夸张副词、塞了 ≥2 个转折、或负面禁现词触发粉红大象 | 演过头成甜笑/苦相；动作抽搐打架；写了 `no smile` 反而笑出来 | 清洗 D3 表情段：删副词、拆成单主动作、把否定句改为正向物理态（`lips closed flat`） |
| **E-3 景别/遮挡因** | 脸部像素过小（<160 px）、侧脸过偏、或发饰/柱子/袖口挡住关键肌群 | 微表情根本看不出、眼白糊成一团、侧脸嘴角畸变 | **放弃在该镜做微表情**；按 B7/D2 退回“一句大动作”，或切近景白模重排 |
| **E-4 场景情绪/声画冲突因** | 表情词带入暗调氛围冲撞 `bright02`；或 A1 干声语调急促压垮上脸静态锚 | 画面突然变暗发冷；A1 说话时上脸僵死、下脸口型错位 | 剥离情绪氛围词交回 `bright02`；A1 镜删除 `P-C` 中所有下脸约束，只留上脸与视线锚 |

---

### F2. EP01 零成本纸面试点方案（5 镜全真对照，0 积分、0 生图）

#### 试点挑镜（严格取自 [D2_两级分镜转换表_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D2_两级分镜转换表_v2.md) 与 [D3_提示词包_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D3_提示词包_v1.md) 真实片段）

| 序号 | EP01 真实片段号 | 角色 / 景别 / 产品线 | 套用本库条目 | 挑它验证什么核心痛点 |
|---|---|---|---|---|
| **1** | `S01-C01-P1`（6.0″） | 老夫人｜中景含案盏｜**F1/A0** | **L01**（放盏抬眼审视） | 验证「先放盏→微抬颌→平视不游移」的 F1 首尾帧单点改写与威严防慈祥 |
| **2** | `S01-C05-P1`（4.0″） | 老夫人｜近景含手盏｜**F1/A0** | **L02**（寄柩沉气不哭） | 验证「克制沉气（`43B→24B+BREATH-S`）」如何防 AI 滑向悲苦哭相 |
| **3** | `S01-C03-P1`（7.5″） | 老夫人｜近景视觉重点 X｜**A1/F2** | **L01/L03 上脸版** | **专项验 A1 冲突**：检验“开口前一刻闭唇＋上脸审视锚＋下脸让渡干声”是否与现有 CAMERA LOCK 和 A1 模板零冲突 |
| **4** | `S04-C10-P1`（4.0″） | 张生｜近景 60mm｜**F1/A0** | **Z01**（佛殿看呆） | 验证“先眨眼/停步/上睑略抬/唇分一线”如何防瞪眼掉下巴和傻笑 |
| **5** | `S04-C18-P2`（4.5″） | 莺莺｜近景 40mm｜**F1/A0** | **Y01**（临去秋波） | **全集最难戏眼**：验证“眼先于头＋嘴角似有若无 `12A`＋即收垂目”能否防甜笑与转成正面直视 |

*(附注：若需顺带校验双人互动，可加第 6 镜 `S01-C03b-P1` 红娘＋欢郎，套用 H03＋S03，直接对接既有 [EP01_S01_C03bP1_表演设计与AB测试包_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_C03bP1_表演设计与AB测试包_v1.md)。)*

#### 纸面试点执行步与“系统有效”判定标准
1. **做法（约 45 分钟，0 费用）**：
   - 将上述 5 镜的旧版 B2/D3 文本作为 **对照组（旧稿）**；
   - 按本系统改写 5 镜的 B2 表情锚＋D3 `P-A/P-B/P-C`（只改表情句，其余逐字不动）作为 **实验组（X-FES 稿）**；
   - 由独立复核 Agent（不参与改写）按 **纸面 5 项返工风险清单** 逐镜盲审对照组与实验组：
     - ① 形容词/黑名单副词漏网数；
     - ② 缺失禁现或首帧越档（给到峰顶）的镜数；
     - ③ 缺视线落点/头眼先后/身体承载的镜数；
     - ④ 违反 `bright02` 锁、双围栏或 A1 下脸让渡的冲突数；
     - ⑤ 读完英文 `P-A/P-B/P-C` 后，能否不看中文母稿直接反推出同一场戏的准确表演（反译一致率）。
2. **纸面有效判据**：实验组须达到 **①–④ 项全部归零**、**⑤ 反译一致率 5/5（对照组预计 ≤2/5）**、且每镜新增英文字符 ≤260 字符（不挤爆 H3 的 7000 字符上限与首帧提示词注意力），方判定纸面设计通过，准予推进后续按需生成测试。

### F3. 需额度时的最小生成 A/B 实测方案（须用户另行批预算，本轮不执行）

- **单变量原则**：只挑最容易“笑过头/演苦相”的 2 镜——**`S04-C18-P2`（莺莺秋波）**与 **`S01-C05-P1`（老夫人沉气）**；
- **固定变量**：同一张已验收的 F0 首帧底图（或同白模/同种子/同参考图）、同一模型版本与通道（**严禁跨通道混跑**，沿用 `C03bP1` 测试包纪律）、同一时长（4.0–4.5 s）；
- **唯一自变量**：
  - **A 组（旧稿）**：沿用 [D3_提示词包_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D3_提示词包_v1.md) 既有 `P-B`/`P-C`；
  - **B 组（X-FES 稿）**：替换为本系统 `Y01`/`L02` 的 `P-B`/`P-C`（及可选 H3 三字段）；
- **预算估算与决策线**：每镜 A/B 各出 1 条 5 s 视频（按 LumaCraft 50 光豆/条计，2 镜×2 组＝200 光豆，处于每日 300 光豆单日额度内）；由独立复核做两轮盲判（打乱 A/B 顺序），**B 组在「表情 6 维表」较 A 组净高 ≥2 分且 0 否决红线**，即认定系统在生成端产生净收益，可铺开至 EP02–EP21。

---

## 八、G 落地件清单与最小侵入改造

### G1. 逐文件改造与“零改动红线”清单

| 操作类型 | 文件路径（相对 `21集_工作流/`） | 具体内容 | 审批门槛 |
|---|---|---|---|
| **[NEW] 新增草稿件 1** | `_ledger/SOP_表情提示词与表演控制系统_X-FES_v1.md` | 沉淀本系统总规范（双层隔离、扩展码、A–E 对照表、知乎 60 条禁改名单、角色天花板） | 草稿 `approved_by: null`，经三路裁定后生效 |
| **[NEW] 新增草稿件 2** | `_ledger/LIB_西厢记核心表情库_38条_v1.md` | C1 的 38 条全 7 列可查表（供 B2/D3 写稿直接 Ctrl+C/V） | 同上 |
| **[NEW] 新增草稿件 3** | `_ledger/TEMPLATE_近景特写表情盲判表_v1.md` | F1 的两轮盲判 6 维表＋6 红线＋四因归位表 | 同上 |
| **[MODIFY] 草稿最小增量 1** | `EP01/drafts/B2_表演设计_v1.md`（升 `v2` 草稿） | **不动既有四列表**；文末增设 `## 3 关键近景/特写表情锚（试点 5 镜）` 一节 | 用户批试点后操作 |
| **[MODIFY] 草稿最小增量 2** | `EP01/drafts/D3_提示词包_v1.md`（或新立试点对照包） | 仅替换试点 5 镜 `Mapping` 尾句、`Moment`、`P-B` `Change only this` 及 `P-C` 动作句 | 用户批试点后操作 |
| **[DEFERRED] 暂缓项** | `00_全剧/approved/A2_人物文件/*.md` | 未来如需将 E 节四行表情天花板写入 A2，须另立议案并经用户明批＋重算哈希锁 | **本轮绝不动** |
| **[LOCKED] 完全不动清单** | `_ledger/style_lock_bright02.json`、`00_全剧/approved/` 全目录、`正本锁.json`、`manifest.yaml`、`WORKFLOW_V1.0.md`、`D3` 双围栏与参考位 1–4 分工、`EP01` 已冻结 `Plate-D` | **一字不改，零侵入** | 永久保护 |

### G2. 三份可直接复制开用的成稿模板

#### 模板 1：B2 表演设计「表情锚」追加段（以 EP01 `S04-C18-P2` 为例）

```markdown
## 3 关键近景 / 特写表情锚（仅限近景/特写；AU 码仅限本表与盲判，严禁入 D3 提示词）

| 片段号 | 角色 | 档位 | 四轨并行与表情锚（剧目状态｜主动作｜身体承载｜视线目标｜24fps时序｜上限｜禁现｜遮挡与附加） | B2 中文母稿（D3 直抄源） |
|---|---|---|---|---|
| S04-C18-P2 | 崔莺莺 | F1/A0 | `[Y01·临去秋波]`｜主动作：`61小→51小→12A→64`｜身段：步未停、肩不晃、手稳执花枝、步摇轻摆落定｜视线：廊角→画左外（张生）→地面｜时序：f0–23 走/24–47 眼先转/48–71 头微回停/72–107 唇痕即收垂目（4.5s/108f）｜上限：`≤B`｜禁现：`12≥C、6≥B、25露齿、46单眼眨、停步正面直视`｜遮挡/附加：无遮挡 | 她脚步未停，眼珠先向左寻到他，头随后只转过一点，目光停了短短一瞬，嘴角似有若无地动了一下，便垂眼继续走。 |
```

#### 模板 2：D3 提示词包「表情段」嵌入成稿（F1 双围栏版＋H3 原生音频三字段版）

*（以 EP01 `S04-C18-P2` 为例；严格保留双围栏 `~~~~text`、参考位分工与 `bright02` 拼接位，**零 AU 编号**）*

**① D3 `P-A` 首帧正文（送图时其后逐字拼接 `global_style_head` ＋ `global_style_tail`）：**
```text
~~~~text
One camera setup at close range in the temple gallery, morning. Image 1 is a LIT colour-coded mannequin blocking render: it fixes the young woman's place, her turned pose, scale and the light. Image 2 is the empty scene master used for the gallery behind her: vermilion columns, grey-tiled eaves, white plaster wall of the side hall, grey stone paving. Rebuild it as the real temple.

Mapping: the ivory figure at left of centre, close, caught at the end of a turn with her back three-quarters to camera, head still turned away toward the corridor corner at screen right = the young noblewoman of nineteen (face: image 3): oval face, long narrow single-lidded eyes with slightly drooping outer corners, a small light-brown mole under her left eye (screen right); high cloud chignon with white jade hairpin and pearl-tassel buyao; ivory-white and champagne-gold chest-high ruqun with a sheer shawl, white pear blossom held steady at her waist. Only the edge of her cheek, jaw and one lowered eyelash are visible; her lips stay gently closed and neutral, shoulders level and still.

AUTHORITY PRIORITY (conflict resolution, highest first): (1) Image 1 = camera / composition / framing / light-direction authority — copy its layout, never widen or re-aim; (2) the bright02 style lock = physical fact authority; (3) Image 2 = architectural material reference ONLY; (4) Image 3 = facial identity reference ONLY.
VISIBLE HARD RULES: Horizontal 16:9 live-action Tang-era Chinese historical film still; one warm morning sun from screen left skimming her cheek and shoulder with clean transparent warm-gray shadows; no frontal fill, no second key light, no mannequin, no colour-coded puppet, no text, no subtitles, no captions, no watermark, no borders.

Moment: pre-action beat — the turn has just finished, she has not yet looked back, eyes lowered, face calm and composed. Exactly one person in frame. No folding fan, no letter, no text, no subtitles, no watermark.
~~~~
```

**② D3 `P-B` 尾帧（F1 同底图局部重绘，只改一处）：**
```text
~~~~text
Same camera, same framing, same light, same woman as the first frame. Change only this: her head has turned slightly back over her right shoulder into a three-quarter profile toward screen left, her eyes resting briefly on the camera side, her lips closed flat with a barely perceptible softening at the corners and teeth not visible. Everything else — her forward-facing shoulders, steady blossom spray, pearl tassels, robe, temple gallery, warm morning rim light, film grain and exposure — identical. No text, no subtitles, no watermark.
~~~~
```

**③ D3 `P-C` 视频（普通 `image2video` 首尾帧版，4.5 s）：**
```text
~~~~text
Static 40mm close shot, locked camera, no move, no cut. 4.5 s. She keeps walking gently without stopping; her eyes shift sideways first, then her head turns slightly back over her right shoulder so her gaze rests on the camera side for one quiet beat; the corners of her closed lips soften almost imperceptibly with teeth not visible, the pearl tassels swing and settle, then she lowers her eyes away. Silent. No camera move, no other person, no text, no subtitles.
~~~~
```

**④ H3 原生音频三字段版（若该镜直出 MiniMax H3 音视频联合生成，无参考模式示例；带参考图时套六段式把第一段移入 `detailed_description`）：**
```text
~~~~text
integrated_multimodal_description: [Shot 1] Live-action, cinematic 40mm close shot in a bright morning Tang-era temple gallery, locked static camera, no cut. Starting in three-quarter back view, the young noblewoman in ivory silk walks steadily forward without pausing. At 00:01.000 her eyes shift sideways toward screen left first, followed gently by her head turning slightly back over her right shoulder while her shoulders remain turned away; her gaze rests on the camera side for one quiet beat as the pearl tassels at her temple sway and settle with a barely audible faint clink. At 00:02.400 the corners of her closed lips soften almost imperceptibly, teeth hidden, then at 00:03.200 she lowers her gaze and turns smoothly back toward the corridor corner. Light silk footsteps and the soft rustle of her shawl fade gently as she moves on.
overall_soundscape: A quiet, bright morning temple courtyard with a very faint open-air room tone, distant soft breeze in cypress leaves, and the gentle, receding rustle of silk and light cloth-soled steps on stone paving. No voices, no other sound is present.
non_diegetic_music: N/A
~~~~
```

#### 模板 3：独立表情盲判表（直接粘贴进各 EP 盲判单）

```markdown
### 表情盲判记录单（片段：________｜角色：________｜产线：F1 / F2 / A1｜条目：____）

- **第一轮·静音无表盲看戏（1 句）**：________________________________________________
- **第二轮·6 维打分**（0=不合格 / 1=偏差 / 2=精准 / `NA`=遮挡或静帧不适用）：
  - [ ] 目标动作到位：___｜[ ] 强度守档：___｜[ ] 禁现守界：___
  - [ ] 时序与稳定性：___｜[ ] 身体承载与视线：___｜[ ] 身份锚与妆面稳定：___
  - **有效得分率**：___ / ___ ＝ ___%（≥80% 且 0 红线＝PASS）
- **否决红线核查（有勾选即 FAIL）**：
  - [ ] 甜笑/苦相越界　[ ] 关键禁现偷跑　[ ] 身份漂移/痣疤丢失
  - [ ] A0 镜乱动嘴　　[ ] 眼神穿帮看镜　[ ] 违背 bright02 风格锁
- **失败四因归位（仅 FAIL 时勾 1–2 项）**：
  - [ ] `E-1` 角色图/底图（首帧给满/尾帧超差） → 退回 D1
  - [ ] `E-2` 表情词（副词过演/粉红大象/多拍打架） → 退回 D3
  - [ ] `E-3` 景别/遮挡（脸太小/侧脸/遮挡过重） → 退回 B7/D2 改大动作
  - [ ] `E-4` 场景情绪/声画冲突（抢光色/A1 下脸冲突） → 清洗氛围词或释放 A1 下脸
```

---

## 九、H 反对意见、风险与不确定性（直面失效点与止损线）

本系统虽经完整设计，但仍存在 **7 条高优先级硬风险**，绝不能将其误认为“上了词表就能百发百中”：

1. **【风险 1 · 文本强度分级在闭源模型上的真实灵敏度未经证实】**  
   - **问题**：本表将强度细分为 A/B/C 三档并给出英文句式（如 `barely perceptible` vs `slightly` vs `clearly`），但目前**无公开对照实验证明**现有图像模型与 MiniMax H3 能够稳定区分 A 档与 B 档的微小像素位移【工程经验/无公开对照证据】。模型完全可能忽略 `barely perceptible`，照样画出 B/C 档微笑。  
   - **缓解**：不把全部希望押在文字副词上——核心抓手是 **F1 首尾帧约束**（用 `P-A` 预备态和 `P-B` 实画落点做双向物理卡位，将位移锁在 ≤15%）＋ EP01 两镜小样本 A/B 实测，测不出差异就砍掉 A/B 文案细分，只保留“预备态 / 轻动作 / 显动作”三粗档。

2. **【风险 2 · 英文否定禁现词的“粉红大象效应”】**  
   - **问题**：在扩散与视频模型中，直接写 `no wide smile, no crying, no fierce anger` 常常因为注意力机制激活 `smile / crying / anger` 词元，反而诱发模型把笑或哭画出来【工程经验/无公开对照证据】。  
   - **缓解**：本系统已设防火墙——**把否定清单（禁现码）留在内层 B2 和盲判表**；外层 D3 提示词一律改写为**正向物理闭环句**（例：不写 `no big smile`，写 `lips closed flat, teeth not visible`；不写 `not glaring`，写 `eyelids resting gently low`）。

3. **【风险 3 · “过度解剖化”把古装写实戏演成木偶戏】**  
   - **问题**：一旦写稿人机械地把每一镜都填满“眉动＋下睑动＋嘴唇动＋呼吸＋手部微动”，图像/视频模型会在 4 秒内同时拉扯多个局部区域，造成五官像独立齿轮般抽动、神气全无（反不如一句有整体感的表演动作自然）。  
   - **缓解**：死守三条减法——**每集只挑 5–8 个近景/特写用本系统**；每镜主动作 **≤1 个**（主 AU ≤3）；一旦发现某镜加完表情段反而变僵，立刻做减法删掉次要部位指令。

4. **【风险 4 · “身体承载”与 19 骨白模 / B2 原文铁律的潜在冲突】**  
   - **问题**：知乎文章鼓励加“握紧拳头、后退半步、深呼吸”等身体反应；但本剧 B2 有铁律**「出现原文没有的动作＝退回」**，且本地白模已锁死 19 骨站位与手臂姿势（如 [D3_提示词包_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D3_提示词包_v1.md) 的 `AUTHORITY PRIORITY` 第一权威是白模）。若表情库里的身体承载词与白模姿态打架，反而会撕裂画面。  
   - **缓解**：规定本库的“身体承载”**只许写不破白模骨架的零位移微动**（如手指轻攥已有书卷、背挺直、肩微沉一口气、视线先动），凡涉及跨步、大幅抬手、新增道具者，必须先验 A3 原文和白模，不合则一律删除该承载句。

5. **【风险 5 · 戏曲“先眼后头、一顿再收”的三拍节奏难以塞进 4–5 s 视频窗口】**  
   - **问题**：传统戏曲“临去秋波”讲究眼先动、头缓跟、停一拍、唇微动、再垂目，但在 24fps、4.5 s 的 AI 图生视频里，模型经常把前两拍压缩到 0.5 s 内完成，后 3 s 开始自由加戏乱转头（SOP §4.1 脚步实测已证：H3 对精确时间戳仅具倾向性，无硬卡点【已核实】）。  
   - **缓解**：① 复杂两拍戏（如 `S04-C18` 秋波）在 D2 层已拆成 3 个片段（`P1 转身 → P2 回眸 → P3 收目离开`），**用剪辑拆拍代替单镜硬塞三拍**；② 单镜 `P-C` 最多承接 1 个起→峰或峰→落半程，靠 E 组剪辑卡气口。

6. **【风险 6 · 侧脸、小脸、发饰步摇与水袖遮挡的盲判盲区】**  
   - **问题**：古装戏大量存在 3/4 侧脸、大袖/水袖遮嘴、垂鬓发丝与步摇流苏掠过眼角。在这些镜里，内眉/抿唇的细微变化在 768p–1344p 视频里极易被压缩或涂抹，强行按表打分只会制造无意义的返工内耗。  
   - **缓解**：硬规定中远景、脸宽 <160 px、大角度侧脸直接跳过表情锚（D2 标 `EXP-NA`）；遮挡部位严格记 `NA`，绝不把遮挡判成 0 分逼生成端重抽。

7. **【风险 7 · A1 说话镜的“口型吞噬表情”效应】**  
   - **问题**：无论走 `element2video` 干声驱动还是 H3 原生音频，人声抑扬顿挫都会强行牵动下脸甚至两颊；若干声表演情绪本身偏急或偏平，视觉模型会跟着干声走，导致文字写的“眉眼审视”被冲淡，或者出现“嘴在激动说、眼睛死盯着不动”的恐怖谷割裂。  
   - **缓解**：把 A1 表演质量的前置杠杆放到 **E3a 干声录制/生成阶段**（先让声音带出“压低音量、语速慢半拍、靠气息抖”的真实物理节奏），D3 表情锚只提供简洁稳定的上脸与视线框架，绝不跟干声对着干。

### 止损红线：何时应立刻放弃细化，退回“一句话动作”？
凡满足以下 **任意 1 条**，本镜立即退出 X-FES 细化系统，退回 B2 原生的一句话可拍动作：
1. 镜头为大远景、全景、中景群戏，或主角人脸在画面中宽度不足 1/8 屏宽；
2. 该镜核心叙事是走位、进出画、拿放道具或环境空镜，脸部不是视觉重点；
3. 同一片段按 X-FES 细化稿连续重抽 2 次仍出现“五官僵硬/局部抽搐”，且归因落在 `E-2`；
4. 片段时长 ≤2.5 s（60 帧以内只够交代一个清晰静态态或单次眨眼，不够演起→峰→落）；
5. EP01 生成 A/B 实测结果证实：细化稿与旧稿在盲判中无显著分差（分差 <1 分），则全剧立即将本系统降级为**「B2 禁现检查表＋首帧压档纪律」**的极简版，停止写繁琐的英文肌群句。

---

## 十、来源清单（均核验抓取日期，区分已核实与工程经验）

| 编号 | URL / DOI / 文件定位 | 日期 | 来源性质 | 核验要点与证据级别 |
|---|---|---|---|---|
| [1] | https://www.paulekman.com/product/facs-manual/ | 2002 修订版（2026-12-29 核） | 官方文档 | FACS 2002 手册口径、A–E 强度、版权边界【已核实】 |
| [2] | https://en.wikipedia.org/wiki/Facial_Action_Coding_System | 2026-12-29 核 | 百科汇总参考 | AU/AD 完整编号、2002 删并 41/42/44 至 43/7、头眼码 51–66【已核实】 |
| [3] | `Ekman, Friesen & Hager (2002)` 及项目核验件 [REVIEW_AU_FACS_三路合研_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261229_au_facs/REVIEW_AU_FACS_三路合研_v1.md) | 2026-12-29 | 学术专著＋项目三路合研定稿 | 2002 口径 32 个非中性 AU＋9 AD＋头眼＋17 辅助码（含 70–74 遮挡 NA）、OpenFace 2.x 无 AU24、py-feat 默认权重非商用【已核实】 |
| [4] | https://doi.org/10.1073/pnas.1200155109 | 2012-05 | 同行评议论文（*PNAS*） | Jack et al. (2012)：表情非跨文化一致，东亚人显著依赖眼部动态传递情绪强度——支撑本剧“戏在眼波、轻嘴重眼”设计【已核实】 |
| [5] | https://doi.org/10.1177/1529100619832930 | 2019-07 | 同行评议综述（*PSPI*） | Barrett et al. (2019)：一情多面、一面多情，否定把原型 AU 当情绪公式【已核实】 |
| [6] | https://doi.org/10.1073/pnas.1322355111 | 2014-04 | 同行评议论文（*PNAS*） | Du, Tao & Martinez (2014)：21 类复合情绪及其 AU 组合规律【已核实】 |
| [7] | https://doi.org/10.1037/0022-3514.68.3.441 | 1995-03 | 同行评议论文（*JPSP*） | Keltner (1995)：窘迫/克制笑的特征为视线移开＋下脸抑制（如抿唇 24），支撑红娘偷笑与莺莺微赧编码【已核实】 |
| [8] | https://doi.org/10.1371/journal.pone.0086041 | 2014-01 | 同行评议论文（*PLOS ONE*） | Yan, Fu et al. (2014) CASME II 华人自发微表情库：东亚压抑语境下泄露多为低强度局部单/双 AU【已核实】 |
| [9] | https://huggingface.co/MiniMaxAI/MiniMax-H3 （及 `MiniMax-AI/MiniMax-H3` 提示词规范） | 2026-07 / 2026-08 | 官方发布仓库与规范 | H3 音视频联合建模、基础三字段（`integrated_multimodal_description / overall_soundscape / non_diegetic_music`）、无 AU 数值控制接口【已核实】 |
| [10] | 项目实证件 [SOP_MiniMax_H3_原生音频_提示词写法与通道边界_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/SOP_MiniMax_H3_原生音频_提示词写法与通道边界_v1.md) | 2026-12-26 | 项目一手实测 SOP | LumaCraft 通道边界、时间戳为节奏倾向非硬卡点、有对白时环境被压、提示词 7000 字符上限【已核实】 |
| [11] | 项目实证件 [B0_D1首尾帧分级口径_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/B0_D1首尾帧分级口径_v1.md) | 2026-12-24 | 项目裁定＋本机差分实测 | F1 尾帧须同底图局部重绘（差异均值 ≤0.10）、运动幅度 ≤15% 为首尾帧有效窗口（其中行业幅度比例属【工程经验/非严格实验数据】） |
| [12] | https://zhuanlan.zhihu.com/p/2054660526349751002 | 2026-06-28（任务书提供） | 行业自媒体文章（侯哥Ai副业） | 《AI漫剧超全60种人物表情提示词》五段公式、60 条词表与 5 个避坑点；*外部直抓受知乎反爬限制，内容据任务书核对*；文中提示词效果主张属【工程经验/无公开对照证据】 |
| [13] | https://hailuoai.video （及社区 Hailuo/视频生成提示词指南） | 2025–2026 | 产品官网与社区实践 | 视频模型时间线叙事结构（`initially / then / slowly`）与静态机位锁定写法；对闭源模型微表情幅度的精确控制力属【工程经验/无公开对照证据】 |
| [14] | 项目内部锚件：[A2_人物卡_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/approved/A2_人物卡_v2.md)、[style_lock_bright02.json](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/style_lock_bright02.json)、[B2_表演设计_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/B2_表演设计_v1.md)、[D2_两级分镜转换表_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D2_两级分镜转换表_v2.md)、[D3_提示词包_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D3_提示词包_v1.md)、[D3_提示词包_S01重构_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/EP01/drafts/D3_提示词包_S01重构_v2.md)、[EP01_S01_C03bP1_表演设计与AB测试包_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_C03bP1_表演设计与AB测试包_v1.md) | 2026-12-22 至 2026-12-27 | 项目正式锁定件与现行草稿 | 6 核心角色识别锚、亮02 全局头尾逐字锁、EP01 91 片段分档与双围栏结构【已核实】 |

> **未找到项如实声明**：① 公开可复现、针对闭源图生图/图生视频模型（含 MiniMax H3）测试“英文程度副词（`barely / slightly / clearly`）与面部肌肉振幅定量关系”的同行评议消融实验——**未找到**；② 公开定量评测“英文否定禁现词在视频扩散模型中的粉红大象失效率”之标准基准——**未找到**；以上两项在文中均已明确标为【工程经验/无公开对照证据】，须通过本报告 F 节试点验证。
