# 《西厢记》21 集表情提示词系统设计报告 v1.0

**独立方案｜Codex｜2026-12-29｜只读设计稿｜`approved_by: null`**

适用范围：《西厢记》古装写实电影感漫剧，EP01–EP21，重点用于人物近景、特写及关键反应镜。

本报告已查阅项目内 `TASK_shared.md`、CARD FACS v1、AU/FACS 合研结论、A2 人物卡与六份人物文件、六份定妆提示词正本、各集 A3 相关动作、现有 B2、EP01 分镜与提示词包、H3 SOP、机位锁、首尾帧分级口径及表演测试包。未改动任何项目文件，未调用生成接口，未运行渲染，未消耗生成额度。

**证据标记约定**

- **【已核实】** 有项目原文、官方资料、论文或可检查的数据表支持。
- **【推断】** 根据已核实事实推导出的项目适配判断。
- **【经验】** 本报告提出的制作规范、措辞、阈值或试验设计，尚待项目验证。
- **【无公开证据】** 未找到足以证明特定模型效果、精度或因果关系的公开对照证据。

以下所有英文表演句、帧位建议、角色强度上限及评分阈值，除明确标记外，统一属于**【经验】**。其对生成模型的实际控制效果统一属于**【无公开证据】**。

---

# 一、结论先行

1. 建议建立 **《西厢记》表情表演规范 EXP v1**，将现有 FACS 简记卡升级为可编写、可传递、可检查、可复盘的表演系统。
2. 保留 CARD v1 的 12 主码与 4 备用码，增补 4 个必要方向码，另设可见性与发音标记，不扩大到完整 FACS 编码工作。
3. 全系统最重要的字段是**剧情触发、可见动作、禁止出现的反应**，三者共同决定表演是否成立。
4. A–E 只作为人工描述与验收尺度，日常以 A、B 为主，C 仅供少数有剧本依据的转折，D、E 留作越界识别。
5. B2 维持原有四列表，只在关键表演对应的第三列追加表情锚，禁止词仍归第四列。
6. D3 只接收翻译完成的自然语言动作句，不接收 AU 编号、内部档位、评分表或情绪配方。
7. 首帧交代动作发生之前的状态，尾帧锁定唯一变化，视频负责动作经过及其时间关系。
8. 知乎 60 条可以保留为检索词，但必须经过人物上限、原著动作、可见性与产品线四道筛选。
9. 现有 EP01 已有几处首尾相位、视线方向及通道能力冲突，建议先用这些真实问题验证系统。
10. 最大风险是将文字描述的精确性误认为模型控制的精确性，因此本方案优先改善写稿、审稿与返工归因，生成提升另行实测。

---

# A. 系统定位与总架构

## A1. 系统名称及边界

建议名称 **EXP v1｜表情表演规范**。

适用对象包括人物表演设计、分镜转换、首尾帧编写、视频动作编写以及盲判。

系统解决五个问题。

| 问题 | 系统提供的能力 |
|---|---|
| 同一个“克制”被写成不同表演 | 统一五官动作、强度、视线与禁止项 |
| 首帧已经把戏演完 | 明确预备态、峰值与收束态 |
| 静帧正确，视频途中变脸 | 分段验收动作过程和身份连续性 |
| 同一人物跨集性格漂移 | 人物习惯、绝对禁现、强度天花板 |
| 返工只说“不自然” | 具体定位动作、档位、时间、遮挡和参考链 |

暂不解决以下事项。

- 面部骨骼、表情绑定及表情锚图建设。
- 自动表情识别、认证级 FACS 标注。
- 生成模型内部 AU 参数控制。
- 人物身份参考图质量本身的问题。
- 无依据地补充原著表演或修改人物性格。
- 原生音频精准口型、精确到帧的声音同步保证。

【已核实】FACS 用于描述可观察的面部动作，情绪含义仍需结合情境判读。[Paul Ekman Group](https://www.paulekman.com/facial-action-coding-system/) 与 [Barrett 等，2019](https://pubmed.ncbi.nlm.nih.gov/31313636/) 均支持这一边界。

## A2. 三层隔离

| 层级 | 存放内容 | 可出现 AU 编号 | 可送生成模型 |
|---|---|---:|---:|
| 内部表演层 | 剧情事实、CARD 编码、强度、帧位、禁现、NA | 是 | 否 |
| 对外提示词层 | 英文可见状态、动作、时间关系、声音要求 | 否 | 是 |
| 验收复盘层 | 目标编码、实际观察、失败帧、评分、原因 | 是 | 否 |

**强制隔离规则**

内部编码只出现在 B2 表演锚、D2 内部备注、验收单和复盘记录。

D3 送模围栏以内不得出现 `AU12`、`12B`、`FACS`、`强度 B`、`Apex=36f` 等内部记法。角色年龄、参考图编号、镜头焦段和正常时间戳照旧保留。

## A3. 全流程数据流

| 关卡 | 读取 | 本系统新增或传递内容 | 负责人 | 成本 |
|---|---|---|---|---|
| A3 剧本 | 原著、A2、剧情事实 | 引用场次、动作原句、知情状态 | 编剧 | 纸面零额度 |
| B1 节拍 | A3 | 标出改变人物反应的事件 | 节拍设计 | 零额度 |
| B2 表演 | A3＋A2＋CARD | 中文动作母稿、表情锚、禁现 | 表演设计 | 零额度 |
| B7 分镜 | B2＋调度 | 明确谁的脸可判、何时切出 | 导演 | 零额度 |
| D2 转换 | B7＋片长＋声道 | 帧位、F1/F2、A0/A1、唯一尾帧变化 | 转换人员 | 零额度 |
| D3 提示词 | 表情锚＋参考位 | P-A 状态、P-B 差量、P-C 经过 | 提示词人员 | 零额度 |
| D1 首尾帧 | D3＋参考图＋风格锁 | 首尾相位、身份与表情验收 | 图像制作 | 依通道 |
| D4/D6 视频 | 合格帧＋P-C＋声音方案 | 动态表演、实际动作时序 | 视频制作 | 需额度 |
| 独立盲判 | 匿名候选＋验收目标 | EXP 分数、否决项、失败原因 | 盲判人员 | 人工零生成额度 |
| E5 字幕 | 成片＋对白 | 检查表情关键点是否被字幕遮住 | 后期 | 零生成额度 |

这里的零额度指不产生图像、视频和音频生成费用，仍存在人工审核时间。

## A4. 先纠正六项项目执行差异

这些差异均来自本次实际查阅的文件。

| 项目 | 核查结果与处理建议 |
|---|---|
| B2 引用版本 | EP01 B2 v1 引用 A3 v6，S01 重构已引用 v7。新增表情锚必须注明实际依据版本，不能直接继承旧行号。 |
| 参考图数量 | 第一批存在 Image 3/4 的历史参考语法，S01 重构中 Image 2 又可承担联卡身份。位置应服从逐镜参考位表，≤3 图时不得凭空生成第四参考位。 |
| F1 与说话镜 | B0 将对话与微表情列作 F1 适用情形，EP01 D2 对 A1 明确执行自动 F2。优先服从实际通道能力。 |
| H3 提示词 | 官方基础模式的图生、首尾帧模式在三字段前另有图像对齐指令，项目 SOP 对这一层有所简化。 |
| H3 时长 | H3 官方仓库列明 4–15 秒，现有 D2 有 1.5、2.5、3 秒片段。此类片段不能直接假定可以按原时长提交 H3。 |
| A1 干声 | 项目 SOP 记录的 SCNet LumaCraft 通道只收图片参考。不能把已有 `element2video` 干声驱动方案直接视作该通道已支持的能力。 |

【已核实】H3 基础模型官方规格为 24 fps、4–15 秒、32 kHz 立体声。[MiniMax-H3 官方仓库](https://github.com/MiniMax-AI/MiniMax-H3)

**处理原则：** 时长、机位、声道或调度存在冲突时，表情系统登记冲突并退回对应关卡，不自行更改上游。

---

# B. 描述语法与强度对照表

## B1. 统一的八字段表情描述

建议沿用 CARD 的五段表情锚，将完整信息展开为以下八个字段。

| 字段 | 必填内容 | 合格写法 | 退回写法 |
|---|---|---|---|
| 剧情状态 | 已知事件、触发点、尚未知的信息 | 听见夫人改称兄妹，尚未得知郑恒旧约 | 绝望、心碎 |
| 主动作 | 五官变化及头眼关系 | 双唇分开一线，随即合住 | 难以置信 |
| 身体承载 | 已获准的手、肩、呼吸、重心 | 原地站定，没有拜下去 | 突然后退、扶额 |
| 视线目标 | 起点、终点、是否收回 | 席面→夫人，停住 | 眼神复杂 |
| 时序 | 预备、起、峰、落或保持 | f0–23 静，24–35 起，36–47 停，48–95 收 | 慢慢地有所变化 |
| 强度 | 分动作目标档、最高档 | 25A→24A，最高 B | 强烈压抑 |
| 禁现 | 本镜具体错误反应 | 禁露齿、抬颊、张口停留 | 不要夸张 |
| 可见性 | 哪个区域何时不可判 | f48 后下脸 NA，手遮嘴 | 猜测袖后仍在笑 |

**推荐完整记法**

```text
表情锚 EXP-08-04
剧情＝听见“妹妹拜哥哥”，尚未得知郑恒旧约
主动作＝25A→24A
身体＝立定，未拜
视线＝承前镜既定席面方向
时序＝24fps，f0–23预备／24–35起／36–47停／48–95合住
上限＝B，主动作2项
禁现＝12、6≥B、15≥C、持续张口、立即落泪
可见＝眉眼及下脸可判，手部画外NA
```

这是 EP08 赖婚瞬间的一种**候选表演细化**。A3 已写明“嘴唇动了一下，没出声”，因此可以讨论唇部相位。若分镜没有交代视线转向夫人，就不能额外添加。

## B2. CARD v1 对应及增补

【已核实】Girard 的 2002 FACS 数据表列出 32 个非中性 AU、9 个其他动作描述、8 个头位、6 个眼位及17个辅助码。头位和眼位属于 AD 类别，项目内部可以继续沿用统一数字简记。[码表原始数据](https://raw.githubusercontent.com/jmgirard/facs/main/data-raw/facs_codes.csv)

### 12 主码

| 码 | 内部名称 | 可观察判据 | 对外英文词组 |
|---|---|---|---|
| 1 | 内眉抬 | 眉毛靠近眉心的一端抬高 | the inner ends of the brows lift |
| 4 | 压眉 | 两眉内侧靠拢并略向下 | the brows draw slightly together and down |
| 5 | 上睑抬 | 上眼皮提高，眼裂垂直方向增加 | the upper eyelids lift slightly |
| 6 | 提颊 | 面颊抬高，眼下组织随之上移 | the cheeks lift gently |
| 7 | 收睑 | 下眼睑绷紧，眼裂略窄 | the lower eyelids tighten slightly |
| 12 | 嘴角上牵 | 嘴角向斜上方移动 | the corners of the lips lift |
| 15 | 嘴角下压 | 嘴角向下移动 | the corners of the lips lower |
| 24 | 双唇相压 | 上下唇相互压紧 | the lips press together |
| 25 | 双唇分开 | 两唇之间出现可见缝隙 | the lips part slightly |
| 51 | 头左转 | 鼻尖方向转向人物自身左侧 | the head turns slightly to her left |
| 61 | 眼球左移 | 头位不变，眼球向人物自身左侧 | the eyes shift to her left |
| 64 | 垂目 | 眼球向下，头可以不动 | the gaze lowers |

### 4 备用码

| 码 | 判据 | 推荐用途 |
|---|---|---|
| 17 | 下唇上推，颏部出现轻微隆起或纹理 | 有明确忍泪、强忍依据时备用 |
| 26 | 下颌松开，下巴实际下降 | 惊觉、失语，默认慎用 |
| 43 | 眼睑闭合过程及闭眼状态 | 入睡、原著闭眼科 |
| 45 | 一次闭合再睁开的眨眼事件 | 张生说话前、明确眨眼动作，不标强度 |

### 建议增补的 4 个方向码

| 码 | 含义 | 增补理由 |
|---|---|---|
| 52 | 头向自身右转 | 莺莺回眸与左右反打不能都写成 51 |
| 54 | 低头 | EP08 粉颈低垂、EP11 红娘低头看人，需与垂目区分 |
| 62 | 眼球向自身右移 | 处理郑恒避视、方向反打 |
| 63 | 眼球向上 | 老夫人抬眼、法本看张生，需与上睑抬区分 |

另外允许引用原体系中的 `69` 看向目标及 `70/71/72/73/74` 可见性辅助码，作为备注字段，不计入常用动作词汇数量。

**最终规模：12 主码＋4 备用＋4 方向增补。**

### 五项必须澄清的区别

1. `5` 是上眼皮提高，`63` 是眼球向上。抬眼不一定变成睁大眼。
2. `7` 是睑部收紧，`43` 是眼睑闭合。轻垂眼皮不必强行标记闭眼。
3. `24` 是双唇相压，自然闭唇可以保持中性，不必每次都记 `24A`。
4. `25` 是唇分开，`26` 是下颌下降。前者可以不伴随后者。
5. `17` 是颏部肌肉动作，不等于把整颗头的下巴抬高。

保留 CARD 的“23 在项目内归并到 24”做法，但原始 FACS 把两者分开。若画面只是唇线变薄，内部备注应写“唇线收紧，23 类”，不能因此认定已出现标准 24。

## B3. 组合语法及互斥

| 符号 | 含义 | 示例 |
|---|---|---|
| `+` | 同时发生 | `1A+4A` |
| `→` | 先后发生 | `25A→24A` |
| `×1` | 发生一次 | `45×1` |
| `保持` | 延续已存在状态 | `64保持` |
| `回中` | 回到当镜起始状态 | `12A→回中` |
| `≤B` | 本镜强度上限 | `24B，≤B` |
| `NA` | 无法观察 | `72，唇部NA` |
| `Ø` | 已看清，未出现目标变化 | `12Ø` |
| `基线` | 人物原有结构或既定姿态 | 老夫人上睑略垂 |

【已核实】Girard 整理的互斥表包含 `24/25`、`5/43`、`5/45`、`43/45`、`51/52`、`61/62`、`63/64` 等互斥关系。[互斥数据表](https://raw.githubusercontent.com/jmgirard/facs/main/data-raw/facs_exclusives.csv)

执行时分为两类。

- **编码层互斥**：同一时刻不能写 `24+25`，眨眼闭合期间不能继续标上睑抬高。但可以写先后变化。
- **项目层冲突**：双侧同强度的嘴角上牵与下压、稳视与反复游移等，即使存在复杂生理组合，本剧默认不同时要求。

**每镜一个主要表演意图，最多两拍，最多三个主要面部动作码。**

头眼方向、可见性、发音状态不占主要面部动作名额，但同样受动作复杂度限制。

原 CARD 的忍泪示例包含四个面部动作码，建议实际编写时简化为 `1B+24B→64`，或 `7A+24B→64`。保留另一个版本供试验，不能把所有细节同时塞入一句。

## B4. A–E 强度逐档对照

【已核实】A、B、C、D、E 是从痕迹到最大程度的有序强度等级。每个动作有各自的观察标准，档位间隔不能当作等距比例。[FACS 数据说明](https://github.com/jmgirard/facs)、[2022 年表情时空验证研究](https://pmc.ncbi.nlm.nih.gov/articles/PMC8855677/)

下表用同一个“双唇相压”动作演示逐档措辞，避免换动作时把幅度、持续时间和意义混为一谈。

| 档 | 人工判据【经验】 | B2 中文母稿 | D3 静帧英文 | P-C / H3 动态英文 | 本剧权限 |
|---|---|---|---|---|---|
| A 痕 | 与起始帧对照才能确认，外轮廓几乎不变 | 上下唇刚刚相抵，唇形几乎不变。 | Her lips touch with barely perceptible pressure. | Her lips press together almost imperceptibly, then relax. | 常用 |
| B 轻 | 正常近景能看出变化，邻近区域基本安静 | 她轻轻抿住双唇，唇线略收，下巴不动。 | Her lips are gently pressed together, with the jaw relaxed. | She gently presses her lips together, holds briefly, then eases the pressure. | 主工作档 |
| C 明显 | 不经前后比较也能认出动作，变化清楚但未失形 | 她把双唇明显压紧，唇线收窄，颏部仍稳。 | Her lips are firmly pressed together, visibly narrowing the lip line. | She presses her lips firmly together, holds the pressure for a beat, then releases it. | 指定反转 |
| D 强 | 局部动作突出，周围组织明显受牵动 | 双唇用力相压，唇缘明显变薄，口周绷紧。 | Her lips are tightly compressed, with visible tension around the mouth. | She compresses her lips forcefully, visibly tightening the area around her mouth. | 默认禁用 |
| E 极 | 达到该人物可见动作范围的极端 | 双唇压至最紧，口周形态出现大幅改变。 | Her lips are compressed to their fullest visible extent. | She presses her lips together to the limit of the movement. | 本剧禁用 |

D/E 句子用于培训、识别误差和越界复盘，不进入常规送模稿。C 档静帧句只可用于允许达到峰值的尾帧或验收描述。

### 常用动作 A/B/C 精确措辞

| 动作 | A 痕 | B 轻 | C 明显 |
|---|---|---|---|
| 内眉抬 | 眉头刚浮起／The inner brows rise a fraction. | 眉头略抬／The inner brows lift slightly. | 眉头明显抬高／The inner brows rise noticeably. |
| 压眉 | 眉心刚收／The brows barely draw together. | 眉心轻收／The brows draw gently together. | 眉间明显收紧／The brows draw firmly together. |
| 上睑抬 | 上眼皮微动／The upper lids lift a fraction. | 上眼皮略抬／The upper lids lift slightly. | 上眼皮明显提高／The upper lids rise noticeably. |
| 提颊 | 眼下刚有起伏／The cheeks barely lift. | 面颊轻提／The cheeks lift gently. | 面颊明显抬起／The cheeks rise visibly. |
| 收睑 | 下睑略有张力／The lower lids barely tighten. | 下睑轻收／The lower lids tighten slightly. | 下睑明显收紧／The lower lids tighten visibly. |
| 嘴角上牵 | 唇角刚起／The lip corners lift a fraction. | 唇角轻扬／The lip corners lift slightly. | 唇角清楚上扬／The lip corners curve visibly upward. |
| 嘴角下压 | 唇角微沉／The lip corners dip a fraction. | 唇角轻沉／The lip corners lower slightly. | 唇角明显下降／The lip corners turn visibly downward. |
| 双唇相压 | 双唇刚抵住／The lips meet with faint pressure. | 双唇轻抿／The lips press gently together. | 双唇压紧／The lips press firmly together. |
| 双唇分开 | 唇间一线／The lips part by a sliver. | 双唇略分／The lips part slightly. | 唇间明显留缝／The lips part visibly, the jaw still steady. |

【无公开证据】未找到证明 `a fraction`、`slightly`、`noticeably` 在本项目图像模型或 H3 中分别稳定对应 A、B、C 的公开实验。

因此必须以人工评定实际画面，出现偏差时修词、修相位或降档，不追求副词与生理幅度的一一对应。

### 禁用措辞

常规执行稿禁用以下表达。

- 中文强度堆叠：极度、非常非常、强烈无比、撕心裂肺、歇斯底里、令人窒息。
- 英文强度堆叠：`extremely`、`incredibly`、`overwhelmingly`、`intensely emotional`、`as dramatically as possible`。
- 默认禁用整脸表情命令：`a huge smile`、`a heartbreaking expression`、`a furious glare`、`eyes wide with terror`。
- 默认禁用生理猜测：瞳孔骤缩、脸色瞬白、血色退尽、眼睛变大一倍。
- 禁用互相抵消的修饰：`a deeply dramatic yet almost invisible expression`。

## B5. 24 fps 时间语法

对真正的 24 fps 片段，采用从零开始的帧号。

`总帧数＝片长秒数×24`，合法帧位为 `f0` 至 `f(N−1)`。

为减少 C 库重复，定义以下人工表演时序，均为【经验】。

| 代号 | 4 秒、96 帧参考时序 | 适用 |
|---|---|---|
| T1 轻起 | 0–23 预备，24–35 起，36–47 峰，48–71 收，72–95 稳 | 压话、轻微反应 |
| T2 落定 | 0–23 预备，24–47 起，48–71 落定，72–95 保持 | 抬眼、定视、F1 精确落点 |
| T3 一闪 | 0–23 预备，24–29 起，30–35 峰，36–47 收，48–95 回稳 | 一眼、嘴角刚起 |
| T4 双拍 | 0–23 预备，24–39 第一拍，40–47 停，48–71 第二拍，72–95 稳 | 想说又收、先看物再看人 |
| T5 静持 | 0–95 保持既定视线及姿态 | 相思、等待、旁白凝视 |
| T6 惊觉 | 0–11 预备，12–19 起，20–31 峰，32–55 收，56–95 定 | 草桥惊醒等有依据的突然变化 |
| T7 眨眼 | 0–59 定视，60–62 合，63–65 闭合过渡，66–70 睁，71–95 停 | 张生开口前一次眨眼 |

使用规则：

- T1–T7 是内部动作窗口，实际触发服从 D2、对白、声道与剪辑。
- 长镜头保留动作本身的自然长度，将额外时间留给等待、停留及身体动作，避免把一次眨眼拉长到两秒。
- 短镜头保留动作顺序，优先删掉不必要的第二拍。
- “落”可以是落定在新状态，不要求每一次都恢复中性。
- 首帧必须是预备态或上镜自然延续状态。原文已有稳定闭眼、垂目等状态时，不能为了制造变化任意改成睁眼平视。

【无公开证据】文字时间戳并不能保证 H3 按指定帧执行。本项目 SOP 的既有脚步测试也记录了事件数量与落点偏差。

---

# C. 完整表情库

## C1. 使用说明

以下共 **40 条**，覆盖 EP01–EP21 的主要情境。

所有条目均是经过项目情境筛选的候选表演句。**具体动作仍以实际 A3、A2、B2、B7、D2 为准。** 若母稿、身体承载或眼位没有上游依据，只取已获准的部分。

- **K** 表示克制类，最高 B。
- **C** 表示特定时刻允许 C，其余阶段仍控制在 B 以内。
- `基线` 表示保留人物既有五官、唇形及朝向。
- `目标` 表示已由调度证明的对象，采用 `69` 备注，避免在左右方向未确定时猜测。
- `A / B` 分别是静帧首态与末态英文句。F2、A1 只使用 A，B 仅供终态检查。
- 所有 P-B 句均需接 D 章的同底图单变化约束。若尾帧变化已经分配给手或身体，脸只作为不变项。
- 以下面部动作词均为【经验】，模型执行效果【无公开证据】。

## C2. 莺莺表情库（01–15）

| 条目名 | 内部编码、强度、时序 | B2 中文母稿 | D3 P-A / P-B 英文动作句 | P-C / H3 英文视频动作句 | 身体承载与视线目标 | 禁现 |
|---|---|---|---|---|---|---|
| 01 莺莺·持花静立 EP01 K | 64保持，基线≤B，T5 | 眼睛落在花枝上，双唇自然合着，目光不往廊下抬。 | A: Her eyes rest on the pear blossom. B: Her gaze remains lowered. | She keeps her eyes on the blossom as she breathes quietly. | 持花原位，视线→花枝 | 主动找张生、甜笑、张口 |
| 02 莺莺·临去秋波 EP01 K | 眼向目标→51或52，12默认Ø，T2 | 人已转去，临走才回首望张生一眼，眼神落到便收。 | A: Her head is turned away. B: Her head is turned back toward the scholar's side. | She turns her head back, finds the scholar with her eyes for one brief beat, then breaks the look. | 身体仍向廊角，目标→张生→去路 | 露齿、提颊、勾眼、身体回转、第二次回望 |
| 03 莺莺·压着话 EP03 K | 1A+4A→24B，T4 | 眉心刚收，到了唇边的话轻轻抿住，仍不说出来。 | A: Her lips rest together. B: Her lips are gently pressed together. | Her inner brows draw together slightly, then she gently presses her lips together and holds. | 承第三炷香既有动作，眼向香案 | 眉峰高挑、甜笑、咬唇、出声 |
| 04 莺莺·隔墙听诗 EP03 K | 64保持，≤B，T5 | 刚插香的手在炉边按稳，眼睛仍看香炉，停一息才开口。 | A: Her eyes are on the incense burner. B: Her gaze stays on the burner. | She steadies her hand beside the burner and listens without turning toward the wall. | 手按炉边，目标→香炉 | 抬头寻找、回身、笑意抢先 |
| 05 莺莺·入殿守礼 EP04 K | 64，T2 | 随母亲入殿，目光低垂，不越过前面的人找谁。 | A: Her gaze rests low ahead. B: Her eyes remain respectfully lowered. | She keeps her gaze lowered as she enters behind her mother. | 步幅服从调度，目标→前方低处 | 四顾、主动寻找张生、合眼 |
| 06 莺莺·窗前相思 EP05 K | 目标保持，≤B，T5 | 人倚在窗边，目光停在窗棂的一处，身体没有跟着动。 | A: Her eyes rest on the window lattice. B: Her gaze stays at the same point. | She remains by the window, her eyes resting on one point of the lattice. | 倚窗，目标→窗棂 | 新增照镜、流泪、托腮、苦相 |
| 07 莺莺·献身陈词 EP05 K | 目标保持，4A可选，T2 | 说到第五件事，目光仍落得住，句尾收住，不往下哭。 | A: Her lips are closed before speaking. B: Her gaze remains level. | She addresses those before her, keeping her gaze steady through the final phrase. | 站位不改，目标→法堂听者 | 跪求、哭倒、瞪眼、变成解说腔 |
| 08 莺莺·扶病入厅 EP08 K | 64保持，基线≤B，T5 | 红娘扶着她进门，步子慢，眼帘稍低，衣袖仍端正。 | A: Her eyes rest slightly downward. B: Her gaze remains low and steady. | She enters slowly with support, keeping her gaze low and her shoulders composed. | 原有扶入，目标→厅内礼位 | 咳喘、扶额、踉跄、惨白妆、吊眉 |
| 09 莺莺·帘前收眼 EP08 K | 61或62→回中，T3 | 隔帘照面，眼波刚向他转去，便又收回来。 | A: Her eyes face the opening ahead. B: Her gaze has returned to its former point. | Her eyes move briefly toward him and return before the look can linger. | 帘后挪足沿用原稿，目标→张生→原处 | 连续回看、眨单眼、露齿 |
| 10 莺莺·赖婚反转 EP08 K | 25A→24A，T4 | 听见兄妹二字，嘴唇只动了一下，随即合住，没有出声。 | A: Her lips are naturally closed. B: Her lips meet again with faint pressure. | Her lips part by a sliver, then close again before any sound comes out. | 立定，未拜，视线承前 | 立即哭、张大嘴、露齿、后退 |
| 11 莺莺·低颈把盏 EP08 K | 54→64保持，T2 | 把盏时粉颈低垂，眼睛落在盏沿，不再向人抬起。 | A: Her chin is level. B: Her head is gently bowed. | She lowers her head toward the cup and keeps her eyes on its rim. | 原稿把盏，手背微起，目标→盏沿 | 把低头演成闭眼、摔盏、摇头 |
| 12 莺莺·强忍的泪 EP09 K | 1B+24B，眼角湿润另记，T1 | 眉头内侧略抬，唇边收住；按一下眼角，气息一抖，没有哭腔。 | A: Her lips rest together. B: Her lips are lightly compressed. | Her inner brows lift slightly as she holds her lips together. One breath catches as she touches the corner of her eye. | 已有按眼动作，触碰后局部NA | 大哭、颏部剧颤、泪流满面、哭喊 |
| 13 莺莺·赖简训人 EP12 K | 目标保持，4A可选，T5 | 人虽站在张生面前，话却向红娘说，眼睛始终没有转过去。 | A: Her eyes are on the maid, lips closed. B: Her gaze remains on the maid. | She speaks while keeping her eyes on the maid, never turning toward the scholar. | 说完才收袖，目标→红娘 | 偷瞄张生、娇笑、咬唇、抢收袖 |
| 14 莺莺·长亭收雁 EP16 K | 63基线→64或回平，T2 | 望过雁阵，把目光慢慢收回来，人仍立在亭外。 | A: Her gaze is lifted toward the geese. B: Her gaze has returned to the space ahead. | Her eyes leave the distant geese and settle slowly ahead while she remains still. | 原位站定，目标→雁阵→前方 | 突然痛哭、仰天、挥手、拖步追马 |
| 15 莺莺·窗光读书 EP18 K | 64保持，24A可选，T5 | 信拆开后就着窗光看，眼睛留在纸上，话没有跟着出来。 | A: Her gaze rests on the opened letter. B: Her eyes remain on the page. | She reads beside the window, her gaze following the letter in silence. | 已拆家书，目标→信纸 | 臆造泪滴落点、晃信、闭眼痛哭 |

**莺莺的关键裁决**

CARD v1 的秋波示例有 `12A`，但 EP01 A3 明确要求回望不驻留，并维持“她未必有意”的知情差。因此本集默认只写回眸与短暂停留，不主动要求嘴角上扬。`12A` 可留作待批试验版本。

EP08 赖婚与长亭送别都不因为剧情分量大而自动提高面部动作等级。

## C3. 红娘表情库（16–22）

| 条目名 | 内部编码、强度、时序 | B2 中文母稿 | D3 P-A / P-B 英文动作句 | P-C / H3 英文视频动作句 | 身体承载与视线目标 | 禁现 |
|---|---|---|---|---|---|---|
| 16 红娘·先见来人 EP01 K | 目标→定住，5A可选，T2 | 看见廊下有人，先侧身挡在小姐前头，眼神已经认准来人。 | A: Her eyes face the gallery. B: Her gaze has found the approaching figure. | She notices someone in the gallery and moves half a step in front of her mistress. | 原稿半步护位，目标→来人 | 另加敌视、挥手、拉扯小姐 |
| 17 红娘·谁问你来 EP02 K | 目标保持，4A可选，T5 | 话截得干脆，眼睛仍对着张生，一步也不退。 | A: She faces the scholar with her lips closed. B: Her gaze stays on him. | She cuts in promptly, holding her ground and keeping her eyes on the scholar. | 原地，目标→张生 | 翻白眼、挑眉媚笑、叉腰 |
| 18 红娘·打量衣冠 EP07 K | 目标→64，T4 | 回过礼，眼睛从他的帽檐掠到白襕，短短一眼便看完。 | A: Her eyes rest near his cap. B: Her gaze has moved to his robe. | Her eyes pass once from the brim of his cap to his white robe. | 已有回礼，目标→帽檐→衣襕 | 从头到脚反复打量、抿嘴嘲笑 |
| 19 红娘·捂嘴偷笑 EP08 K | 6B+12B→72，T4 | 面颊刚提起来，嘴角跟着一扬，便让手遮住了。 | A: Her mouth is relaxed and visible. B: Her hand now covers her mouth. | Her cheeks lift and the corners of her lips rise briefly as she covers her mouth with her hand. | 原稿掩嘴，遮后下脸NA | 张口大笑、挤眼、捂嘴后继续判唇 |
| 20 红娘·一言定计 EP08 K | 目标保持，7A可选，T2 | 按住张生拿带子的手，抬眼把话说定，句尾不拖。 | A: Her lips are closed, her attention on him. B: Her gaze rests steadily on him. | She steadies his hand and delivers the last phrase with her attention fixed on him. | 原稿按手，目标→张生 | 得意挑眉、笑里藏刀、抢拉起身 |
| 21 红娘·破窗探看 EP10 K | 单眼7A，单眼可见，T2 | 从窗纸小孔往里瞧，露出的那只眼略收一点，先看清才进去。 | A: One eye is visible at the opening. B: The visible eyelid is slightly narrowed. | She peers through the small opening, tightening the visible eyelid just enough to look inside. | 靠窗原位，目标→室内，余脸NA | 两眼同时入孔、眨单眼、手遮脸仍判全脸 |
| 22 红娘·被训不低头 EP15 K | 目标保持，24A仅停顿，T5 | 跪着受训，头没有低下去，话出口时声音反而放低。 | A: She kneels upright with her lips closed. B: Her head remains level. | She stays upright on her knees and speaks in a lower voice without bowing her head. | 跪姿既定，目标→夫人 | 哭倒、缩肩、赔笑、提前起身 |

红娘可以比莺莺更快、更亮，优先通过视线切换和反应时机表达。EP08 的偷笑本版仍采用 CARD 已定的 B 档，梨涡属于身份特征，不额外要求深挤。

## C4. 张生表情库（23–32）

| 条目名 | 内部编码、强度、时序 | B2 中文母稿 | D3 P-A / P-B 英文动作句 | P-C / H3 英文视频动作句 | 身体承载与视线目标 | 禁现 |
|---|---|---|---|---|---|---|
| 23 张生·佛殿看呆 EP01 K | 目标保持→45×1，T7 | 脚步停住，眼睛落在她那一边，开口前只眨一次。 | A: His eyes are open, his lips closed. B: His eyes are open again on the same point. | He holds his gaze, blinks once, and settles on the same point with his lips still closed. | 停步，目标→莺莺侧 | 连眨、嘴巴张开、傻笑、身体前扑 |
| 24 张生·目送攥卷 EP01 K | 目标保持，T5，尾差＝手 | 人还站在原地，眼睛没有跟着收回来，听不到脚步了才攥紧书卷。 | A: His gaze remains fixed on the empty corner. B: His gaze is unchanged as his fingers grip the scroll. | He keeps looking at the empty corner. Only after the footsteps fade does his grip tighten. | 立定，手收卷，目标→廊角 | 追出去、另转头、眉眼突然发狠 |
| 25 张生·借厢被怼 EP02 K | 目标保持→45×1，T7 | 被一句话堵住，目光还是不收，往前半步，开口前眨一次。 | A: His gaze rests on the maid. B: His eyes return to the same point after the blink. | He keeps looking at the maid, advances half a step and blinks once before replying. | 原文半步，目标→红娘 | 退缩、垂头、油滑赔笑、抢话 |
| 26 张生·墙外相思 EP03 K | 63→目标保持，T2 | 在墙外抬头看一眼花梢，袖口慢慢垂下去，目光没有越墙找人。 | A: His eyes face the courtyard. B: His gaze rests on the flowering branches. | He looks up toward the flowering branches as his sleeve settles at his side. | 原稿抬头、垂袖，目标→花梢 | 眯眼、翻墙探看、托腮 |
| 27 张生·挺身应策 EP05 K | 目标保持，T2 | 从班末挺身出来，目光落向堂上，说话不抢，也不喊。 | A: His lips are closed and his gaze is steady. B: He faces the assembly. | He steps forward from the back of the group and addresses the assembly without raising his voice. | 已有挺身动作，目标→众人 | 挥拳、指人、暴怒、提前说计 |
| 28 张生·收袖说计 EP06 K | 目标保持，T5 | 把袖口收拢才开口，眼睛落住一处，不催人答应。 | A: His lips are closed before the first word. B: His eyes stay on the listeners. | He gathers his sleeves before speaking, holding a steady gaze throughout. | 收袖，目标→夫人与法本 | 重复整袖、抢声、故作神秘 |
| 29 张生·赖婚不接盏 EP08 K | 64保持，T5 | 盏已经递到眼前，手没有去接，眼睛只看案上那一小片酒渍。 | A: His eyes are on the spill. B: His gaze remains on the same spot. | He leaves the cup untouched, his gaze resting on the small spill on the table. | 不接盏，目标→酒渍 | 看夫人质问、愤然推盏、立刻起身 |
| 30 张生·再读药方 EP13 K | 64→目标保持，T2 | 把药方举到眼前再看一遍，纸停在手里，话也停了一拍。 | A: His eyes rest on the prescription. B: His gaze remains on the raised sheet. | He raises the prescription to eye level, reads it once more and holds it still. | 原稿举纸，目标→药方 | 狂喜、挑眉、甩纸、增读出声 |
| 31 张生·阶前候人 EP14 K | 目标保持，T5 | 手从门框收回来，向廊外望去，廊里还没有人。 | A: He faces the empty gallery. B: His gaze stays beyond the doorway. | He withdraws his hand from the doorframe and looks into the empty gallery. | 已有扶框、收手，目标→廊外 | 抓耳挠腮、来回踱步、额外探身 |
| 32 张生·草桥惊觉 EP17 C | 43结束→5C→5B，T6 | 梦里那一劫断在眼前，他一下睁开眼，眼神很快落定。 | A: His eyelids are closed in sleep. B: His eyes are open and focused. | His eyes open abruptly, the upper lids lifting clearly before his gaze settles in the room. | 和衣卧榻，目标→醒后室内可见处 | 尖叫、弹坐、瞪出大片眼白、立刻冲门 |

第 23 条应优先服从 EP01 实际分镜。CARD 的 `5B+25A` 零眨眼“看呆”可用在另外获得批准的无声反应窗口，不能覆盖本镜明写的眨眼与闭唇要求。

第 32 条的闭眼属于睡眠起始状态。C 档只用于醒来的瞬间，不能把张生定格成持续惊恐。若惊觉台词与睁眼落在同一 A1 片段，需按干声和分镜重新划分相位。

## C5. 老夫人、郑恒、杜将军及配角（33–40）

| 条目名 | 内部编码、强度、时序 | B2 中文母稿 | D3 P-A / P-B 英文动作句 | P-C / H3 英文视频动作句 | 身体承载与视线目标 | 禁现 |
|---|---|---|---|---|---|---|
| 33 老夫人·垂眼沉息 EP01 K | 64，T2，唇线承前 | 手仍在茶盏上，眼睛垂下一线，气息沉住，不带哭腔。 | A: Her gaze is level, her lips at rest. B: Her gaze is slightly lowered. | Her eyes lower a little as her breathing settles. Her hands remain on the cup. | 手不离盏，目标→案面 | 掉泪、撇嘴、增放盏、深皱眉 |
| 34 老夫人·审视不怒自威 EP08/15 K | 63→目标保持，4A或7A，T2 | 茶盏放回正中才抬眼，看住对方，比对方多停半拍。 | A: Her gaze rests near the cup. B: Her eyes are raised toward the person before her. | Only after the cup is settled does she raise her eyes and hold the other person's gaze. | 腰背直，盏归中，目标→受问者 | 睁大、怒眯、抬下巴、冷笑 |
| 35 老夫人·称谓施压 EP07/08/15 K | 目标保持，4A，T5 | 话到称谓处停一下，声音放低，手不乱动，眼睛不游移。 | A: She looks levelly ahead, lips closed. B: Her gaze remains level and still. | She pauses briefly on the form of address and continues in a lower voice, her gaze steady. | 原有坐立姿态，目标→对方 | 拍桌、吼叫、露齿、额外挥袖 |
| 36 郑恒·心虚说谎 EP20 K | 64→目标保持，T4 | 进门先看袖口，再看人；说到谎话，反把茶盏端稳，语速慢下来。 | A: His eyes are lowered toward his cuff. B: His gaze has settled on the listener. | He checks his cuff before looking up. As he speaks, he steadies the cup and slows his delivery. | 按实际场次拆开袖口与茶盏，目标→听者 | 说谎全程乱瞟、奸笑、手抖洒茶 |
| 37 郑恒·被拆穿 EP21 K | 61或62→保持，T3 | 对质到了实处，先把目光挪开一点，脚还留在原地。 | A: His eyes meet the other man's gaze. B: His eyes rest just to one side. | His eyes slip away first while his feet remain planted. | 窄肩微含，目标→对方→近旁空处 | 抢先后退、凶狠瞪眼、咬牙暴怒 |
| 38 杜将军·接书决断 EP07 K | 64→目标保持，T2 | 信只扫一遍，折好收进袖中，目光已落向远处，没有再问。 | A: His gaze rests on the letter. B: His eyes are focused beyond the messenger. | He scans the letter once, folds it away and fixes his attention beyond the messenger. | 肩线平直，目标→书→前路 | 眯眼、皱成怒相、反复读信、回头 |
| 39 法本·抬眼问书生 EP02 K | 63→目标保持，T2 | 从案上银子抬眼看张生，手指在银子旁轻轻一叩。 | A: His gaze rests near the silver. B: His eyes are raised toward the scholar. | He raises his eyes to the scholar and taps once beside the silver. | 原稿指叩，目标→张生 | 贪笑、夸张挑眉、新增收银 |
| 40 欢郎·廊下应答／店小二·迎客 K | 欢郎63+12A，T2；店小二目标保持，T5 | 欢郎仰头看红娘，唇角刚扬；店小二迎上张生，面向来客答话。 | A: The boy looks toward the maid. B: His lip corners lift a fraction. / A: The attendant faces the traveller. B: His gaze stays on the traveller. | The boy looks up at the maid and gives the faintest closed-mouth response. / The attendant answers the traveller directly, without added gestures. | 欢郎依测试包坐姿，目标→红娘；小二依原稿，目标→张生 | 欢郎成人化、挤眉；小二抢戏、招手、谄笑 |

### 补充五条独立条目，补齐跨集连续性

| 条目名 | 内部编码、强度、时序 | B2 中文母稿 | D3 P-A / P-B 英文动作句 | P-C / H3 英文视频动作句 | 身体承载与视线目标 | 禁现 |
|---|---|---|---|---|---|---|
| 41 红娘·拾简不看 EP11 K | 64保持，T5 | 弯腰拾起地上的书，手停住，没有立刻翻开。 | A: Her eyes rest on the fallen letter. B: Her gaze stays on the folded paper. | She picks up the letter and holds it without opening it. | 原稿拾简，目标→回书 | 立刻偷读、偷笑、冲出门 |
| 42 莺莺·长亭不举杯 EP16 K | 目标保持，24A可选，T5 | 酒盏已到跟前，她仍坐着，手没有抬起来。 | A: Her hands remain at rest. B: Her hands are still lowered. | The cup is offered. She remains seated without lifting her hands to receive it. | 承原坐姿，视线承前 | 推盏、摇头、主动碰杯、破涕而笑 |
| 43 张生·封皮泪点 EP19 K | 64保持，T5 | 接了回书，先看封皮上的泪点，信还没有拆开。 | A: His gaze rests on the sealed letter. B: He is still looking at the marks on its cover. | He studies the tear marks on the sealed letter before opening it. | 已接书，目标→封皮 | 提前拆信、擅加掉泪、喜笑 |
| 44 杜将军·一抬手 EP07/21 K | 目标保持，T5，尾差＝手 | 眼睛定在前方，只抬一次手，不回头看身后。 | A: His gaze is fixed ahead. B: His gaze is unchanged as one hand rises. | He raises one hand once, keeping his attention ahead without looking back. | 原有号令姿势，目标→前方 | 连续挥臂、怒目、扭头 |
| 45 老夫人·事后避看 EP21 K | 目标→61或62，T2 | 郑恒倒下，夫人站着没动，先把目光从他身上移开。 | A: Her eyes rest on the fallen man. B: Her gaze has moved away from him. | She remains where she stands and slowly takes her eyes off the fallen man. | 原地站定，目标→郑恒→原场空处 | 扑过去、掩面、跪倒、突然放声 |

**最终条目为45行，其中第40行包含两个配角独立版本。**

### 使用时的特别限制

- 第 19 条掩嘴、第 24 条攥卷、第 44 条抬手，末态的唯一变化应优先交给对应身体部位。
- 第 36 条的进门看袖口与说谎端盏实际发生在不同表演节点，正式写稿必须拆开。
- 第 37 条避视来自 A2 习惯。EP21 A3 已明确郑恒在相关静拍站着未动，只可讨论眼位变化，不可自动补退步。
- 第 40 条欢郎坐姿和略扬嘴角来自 C03bP1 表演与 AB 测试包。S01 重构 v2 原稿仍是站姿候命，两个版本不得混用。
- 库内没有命名为“高兴”“伤心”的万能表情。新建条目应首先指出具体触发事件。

## C6. 知乎60条的裁定与映射

【来源未独立核实】[知乎原文](https://zhuanlan.zhihu.com/p/2054660526349751002) 本次无法直接打开。下表完整依据任务书提供的标题、日期、作者与60条清单评估，不声称看过未提供的全文或配图。

标记含义：

- **留**：可保留作检索标签，执行时仍需展开动作。
- **降**：改写成更明确、更克制的表演。
- **禁**：本剧常规提示词禁用，若原著确有相应戏剧事件，重新依据科介另编。

| 组别 | 留 | 降级并指定替代动作 | 禁用及理由 |
|---|---|---|---|
| 基础微表情 | 平静克制、认真倾听、欲言又止、不动声色 | 轻微疑惑→眉心微收；若有所思→视线停住；强装镇定→手稳目定；礼貌微笑→唇角A；尴尬停顿→停一拍；暗自判断→看人或看物 | 无整组禁用，禁止把抽象状态直接送模 |
| 开心松弛 | 忍不住笑、松了一口气、温柔注视 | 浅浅开心→12A；释然一笑→唇角微起即收；久别重逢→先落眼再应声；得意小表情→红娘短促提颊；被夸后的害羞→垂目；喜极而泣→湿眼与呼吸另记 | 调皮挑衅，容易滑向现代戏谑与媚眼 |
| 紧张恐惧 | 轻微紧张、突然警觉、不安预感、压抑害怕 | 被吓一跳→上睑短抬；发现真相→唇动无声；大脑空白→视线停住 | 强烈恐惧、惊恐求救、绝境慌乱，容易附带尖叫、退步、失控肢体 |
| 悲伤崩溃 | 隐忍难过、无声落泪、压住哭腔 | 失望低头→原稿低颈；委屈想哭→内眉轻抬；彻底心碎→停止原有动作；麻木悲伤→既定目标静持；悔恨自责→有依据的避视；告别时微笑→唇角A且须原文许可 | 崩溃大哭，与主要人物的克制尺度冲突 |
| 愤怒对抗 | 轻微不满、忍着怒气 | 被激怒→眉心轻收；愤怒质问→稳视与压声；含泪愤怒→湿眼和稳视分开；被背叛的怒→原动作停住；决裂表情→撤回视线或拒接物件 | 冷笑反击、失控暴怒、战斗前狠劲，容易形成脸谱化反派和现代硬汉表演 |
| 复杂转折 | 半信半疑、突然明白、心虚躲闪、被看穿后慌张、下定决心 | 表面答应→应声不增笑；强颜欢笑→唇角A且不提颊；嫉妒压抑→既定目标停留；重新燃起希望→抬眼落定 | 笑里藏刀，强行替观众解释人物动机 |

总计：**保留21条，降级30条，禁用9条。**

另将“瞳孔微缩”“脸色发白”列入不可靠生理描述禁表，不计入上述60条。

知乎五段公式可以保留为写稿人员的思考顺序。实际进入本项目时，应分别归位。

| 原公式部分 | 本项目归属 |
|---|---|
| 角色设定 | A2、身份参考位、Mapping |
| 表情提示词 | EXP 表情锚及 D3 动作句 |
| 场景情绪 | A3 触发事件、B1 节拍、B2 情绪落点 |
| 镜头景别 | B4、B7、D2、CAMERA/FRAMING LOCK |
| 光影风格 | B5、Image 1 权威、bright02 锁 |

它提出的身体反应检查值得保留，但“后退半步、耸肩、手抖”等动作必须已经存在于项目依据中。不能为了让脸看起来生动而补造身体戏。

---

# D. 提示词写法规范与成稿模板

## D1. 三种提示词的职责

| 类型 | 时间相位 | 必须写 | 禁止写 |
|---|---|---|---|
| P-A | 动作发生前 | 当前眼位、自然唇态、已存在姿态、身份 | 完整起峰落、峰顶表情、未发生动作 |
| P-B | 完成后的唯一目标状态 | 同底图、唯一局部变化、其余不动 | 又换视线又抬手又改姿态、多处重绘 |
| P-C / H3 | 连续时间 | 起始、变化、峰值、收束、身体和声音关系 | 静帧矛盾、内部编码、无依据的新反应 |

### 推荐信息顺序

现有 D3 的场景、参考权威、Mapping、光向、Moment、可见铁律及锁段继续沿用。

表情句优先放在以下位置。

1. `Mapping` 末尾已有的眼位与唇态句，就地替换。
2. `Moment` 内补充一个预备状态，避免重复 Mapping 已写内容。
3. `P-B` 的唯一变化句。
4. `P-C` 静态机位和片长之后的主体动作句。

严禁把整张表情锚复制到提示词末尾。

## D2. P-A 通用首帧模板

以下为**可插入现有 P-A 的英文段落**，不构成完整送图串。

~~~~text
Her eyes rest on [the established target], with her lips naturally closed and her jaw relaxed. Her brow shape and the resting contours of her cheeks remain consistent with the identity reference.

Moment: the instant before [the approved action]. Her shoulders and hands retain the established pose.
~~~~

男性版本替换代词即可。方括号只作编辑槽位，实际送模前必须填写。

### P-A 角色专用句，可直接择一复制

**莺莺·持花低目**

~~~~text
Her eyes rest on the pear blossom in her hands. Her lips are naturally closed, the corners level, her cheeks relaxed. The small light-brown mole beneath her left eye remains in its original position.
~~~~

**张生·停步欲言**

~~~~text
He has just come to a stop. His eyes are open and fixed on the established point beyond the frame. His lips are closed and his jaw is relaxed.
~~~~

**老夫人·抬眼之前**

~~~~text
Her gaze rests just above the cup. Her naturally high brow arches and slightly drooping upper lids remain unchanged. Her lips rest together without a smile.
~~~~

**郑恒·说谎之前**

~~~~text
He faces the listener with his lips closed. His gaze has settled on the listener, and the cup is held steady in its established position.
~~~~

【经验】“嘴角平、面颊放松”比直接叠加多个“不许笑”便于人工核查。【无公开证据】尚不能断言它在具体图像模型中必然更加有效。

## D3. P-B 尾帧模板

### 单一唇部变化

~~~~text
Use the first frame as the sole edit base. Change only the lips. They are now gently pressed together, with the jaw still relaxed. Keep the eyes, brows, cheeks, head angle, hands, clothing, background, framing and lighting unchanged. No text, no subtitles, no captions, no watermark.
~~~~

### 单一视线变化

~~~~text
Use the first frame as the sole edit base. Change only the direction of her gaze. Her eyes now rest on the rim of the cup. Preserve the head angle, facial identity, mouth, hands, cup position, framing and light exactly as in the first frame. No text, no subtitles, no captions, no watermark.
~~~~

### 单一头部回转变化

~~~~text
Same woman, same camera, same framing and same light as the first frame. Change only the orientation of her head. She now looks back over her right shoulder toward the established off-screen position of the scholar. Her torso, hands, blossom spray and surroundings remain unchanged. No text, no subtitles, no captions, no watermark.
~~~~

第三个例子把头部转向及其自然附属的目标视线作为一次完整的头部姿态变化。若图像编辑通道只能稳定改变单个眼位，不得强行把大角度回眸当作普通局部眼神修图，应退回 D2 重新审定相位。

### 尾帧唯一变化预算

建议 D2 为所有 F1 填一个字段。

```text
尾帧唯一变化＝眼位／唇部／头部姿态／手部／既有动作落点
其余区域＝首帧锁定
```

有三项特别容易写错。

- 眨眼是一个时间事件，睁眼的尾帧无法证明中途眨过。
- 偷笑一旦被手遮住，尾帧不再要求看清下脸。
- 攥卷镜已经把尾帧变化分配给手，不能再要求抬眉和张嘴。

## D4. P-C 无声表演模板

### F1 模板

~~~~text
Static close shot, locked camera, no move, no cut. [Duration] seconds. At first, [opening state]. As [established cue] occurs, [one visible facial action]. The movement settles into [the exact last-frame state]. [Established body action or continuity condition]. No speech. No text, no subtitles, no captions, no watermark.
~~~~

### F2 模板

~~~~text
Static close shot, locked camera, no move, no cut. [Duration] seconds. [Subject] keeps [the established gaze and pose]. [One small approved change] develops briefly and settles. The gaze returns to [target]. The rest of the posture remains unchanged. No text, no subtitles, no captions, no watermark.
~~~~

如果本镜为纯静持，直接删掉中间的变化句与返回句，不为了凑足起峰落添加表情。

## D5. 三条产品线

| 产品线 | 标准组成 | 表情设计 |
|---|---|---|
| F1＋A0 | P-A＋P-B＋P-C | 精确落点、单一局部变化、尾帧连续 |
| F2＋A0 | P-A＋P-C | 无需精确尾态、旁白凝视、自然过渡 |
| A1 自动 F2 | P-A＋干声＋P-C | 开口前唇闭，视线与本镜调度一致，口型交干声 |

### A1 的四项规则

1. 首帧唇闭是发音相位要求，不等于用力抿嘴。
2. 视线与机位对齐，指服从拍摄轴线与既定对手位置。只有剧本或机位明确要求时才直视镜头。
3. 发音期间的嘴唇分合不做表情强度评分。
4. 眉眼动作和身体承载可以保留，禁止设置持续闭唇、持续抿嘴、持续张口等与说话冲突的指令。

**A1 可直接套用的首帧和视频句**

~~~~text
Moment: the instant before he speaks. His lips are naturally closed, his eyes fixed on the established off-screen listener. His shoulders and hands remain in the established position.
~~~~

~~~~text
Static close shot, locked camera, no move, no cut. He speaks in sync with the attached dry dialogue recording. His gaze stays on the established listener. His facial movement remains restrained, with natural articulation following the recording. He is silent during the recorded pauses. No additional voice. No text, no subtitles, no captions, no watermark.
~~~~

这段只适用于实际支持附加干声与口型同步的通道。

【无公开证据】不能据此保证 H3 原生联合音视频生成会严格重现干声的音素级时序。

## D6. H3 官方基础模式与项目 SOP

【已核实】[H3 官方基础模式写法](https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/base-en.txt) 规定：

- 文生模式直接进入三字段。
- 单首帧与首尾帧模式先写图像对齐指令，再空一行进入三字段。
- 第一镜不在镜头标题前加切镜时间。
- 动作及现场同步事件在主体描述内展开。
- `overall_soundscape` 描述整段环境、物理声和非语言人声。
- 没有非叙事音乐时用 `N/A`。

项目 SOP 的三字段继续使用，建议在 D4 模式检查时增加“图像对齐指令是否由通道或人工提供”。

### 首帧模式对齐指令

以下为官方 I2VA 指令。

~~~~text
For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.
~~~~

### 首尾帧模式

采用[官方基础模式 §2.1 的 FL2VA 固定指令](https://raw.githubusercontent.com/MiniMax-AI/MiniMax-H3/main/skills/h3-prompt-writing/references/base-en.txt)，将最终镜号替换成实际镜号，片长填写两位小数。

本剧单镜四秒的对齐关系应为：

```text
Picture 1 → Shot 1 → 0.00 s
Picture 2 → Shot 1 → 4.00 s
```

上面两行是内部核对用的映射说明，不是替代官方固定行的送模文字。

### H3 三字段成稿示例：EP01 S04-C12-P1

以下保留已查阅的9秒持花凝视及现有风吹披帛动作，音景为待 B6 对照的候选稿。

~~~~text
integrated_multimodal_description: [Shot 1] Live-action cinematic close shot. The camera remains completely static for nine seconds. The young woman stands in the temple gallery holding a pear blossom branch. Her eyes remain lowered toward the blossom, her lips naturally closed and her cheeks relaxed. The sheer shawl at her shoulder lifts and settles in the draught. One blossom trembles. She breathes quietly, keeping her attention on the branch until the end. No visible text, subtitles, captions or watermark.

overall_soundscape: A faint courtyard ambience continues throughout. There is a soft rustle of silk in the light draught and quiet natural breathing.

non_diegetic_music: N/A
~~~~

若采用单首帧 I2VA，将前述官方首帧对齐行置顶。若画外现代文由后期既有音轨承担，不在此处重新生成台词。

### H3 三字段成稿示例：EP08 赖婚瞬间

这里假设单独取得4秒的 A0 反应窗口，夫人台词由相邻声道衔接。

~~~~text
integrated_multimodal_description: [Shot 1] A locked live-action close shot of the young woman at the banquet. She stands still with her lips naturally closed. At 00:01.000 her lips part by a sliver. She stops before making a sound and gently closes them again. Her jaw stays relaxed and her gaze remains on the established point across the table. She remains standing without bowing. The camera does not move. No text, no subtitles, no captions, no watermark.

overall_soundscape: The quiet room tone of the hall continues beneath a faint sound of natural breathing.

non_diegetic_music: N/A
~~~~

### 全参考模式六字段模板

【已核实】[H3 官方参考模式](https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/ref-en.txt) 将素材定义、任务概述、保留关系与详细描述分开，并提供明确的参考关系标记。

以下为一张人物参考、一张场景参考的示范。图号按视频通道实际输入重新编号，不能直接套用 D1 的参考图号。

~~~~text
subject_definitions:
<Subject 1> is the young woman in <Picture 1>, including her facial identity, natural eye shape, hairstyle and ivory costume.
<Subject 2> is the temple gallery in <Picture 2>, including its columns, stone paving and established daylight.

summary:
[reference generation] A single locked close shot shows <Subject 1> standing in <Subject 2> and quietly looking down at the blossom in her hands.

retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - retain her facial identity, eye shape, skin texture, hairstyle and costume.
<Subject 2> (appears in [Shot 1]): fully_preserved - retain the established gallery materials and direction of daylight.

detailed_description:
[Shot 1] The camera remains locked. <Subject 1> holds the blossom in its established position. Her gaze rests on it, her lips remain closed and her cheeks stay relaxed. A small movement of the silk accompanies her quiet breathing. Her gaze remains lowered through the end of the shot. No text, no subtitles, no captions, no watermark.

overall_soundscape: A quiet outdoor ambience and a faint movement of fabric continue throughout.

non_diegetic_music: N/A
~~~~

六字段适用于全参考模式。普通首帧或首尾帧条件输入应按其对应的官方基础模式处理。

## D7. 表情与声音分工

| 内容 | 主体描述／详细描述 | overall_soundscape |
|---|---|---|
| 双唇相压、眼角微湿 | 写 | 不写 |
| 呼吸带来的可见胸肩变化 | 有明确依据才写 | 不重复视觉信息 |
| 某一刻气息一抖 | 随动作写具体落点 | 可概括呼吸底声 |
| 整镜轻呼吸 | 必要时写姿态关系 | 写整体呼吸质感 |
| 哭腔、台词情感 | 服从对白及声音设计 | 不重复对白内容 |
| 有意静默一秒 | 主字段标明对应时间窗 | 其余时间按声景处理 |
| 全片完全无声 | 主字段维持动作 | `N/A` |
| 无背景配乐 | 不添加音乐描述 | `non_diegetic_music: N/A` |

莺莺忍泪可用以下独立句。

~~~~text
Her breath catches once, very softly, as she touches the corner of her eye. Her voice remains level when she continues.
~~~~

如果 A1 干声没有这次气息变化，不额外要求生成一个新的呼吸音覆盖干声。

---

# E. 六核心角色表情天花板与身份锁

六份 A2 定妆正本中均能查到“中性自然放松，平静地直视镜头，不做临场夸张表演”的要求。

**定妆保持中性，戏内表演从这一基线产生变化。**

本系统不修改 A2 正本、不改变24段哈希锁。若要更换人物眼型、身份锚、核心性格或定妆表情，必须由用户明确批准。

以下最高档是 EXP 提议的表演权限，尚未成为 A2 的正式裁定。

## E1. 崔莺莺

| 项目 | 规范 |
|---|---|
| 习惯动作 | 看人不躲却不停久；隔墙听时目光稍低；先把手里的东西稳住；左眼下约1毫米浅褐小痣。 |
| 允许最高档 | 日常A，压话、忍泪B；常规嘴角≤A；本版不预置C级大表情。 |
| 绝对禁现 | 甜笑露齿、挤眼、狐狸眼、泪崩、持久凝视邀约、擅改左眼下痣位置。 |
| 身体承载偏好 | 肩背端正、下巴略收、手交叠或依已有物件；气息轻抖承担悲伤。 |

## E2. 红娘

| 项目 | 规范 |
|---|---|
| 习惯动作 | 眼神亮、转得快，先看眼再看手；笑有两处梨涡，右侧略深；右耳垂深色小痣。 |
| 允许最高档 | 日常B；明确笑科可提出短暂C测试，掩嘴偷笑默认仍为B；受训≤B。 |
| 绝对禁现 | 成年媚态、反复眨单眼、吐舌、夸张鬼脸、露齿大笑抢戏、梨涡变面部凹坑。 |
| 身体承载偏好 | 重心稍前、动作快而轻、护人半步、先看再进门；受审跪而不低头。 |

## E3. 张生

| 项目 | 规范 |
|---|---|
| 习惯动作 | 目光落定不飘，开口前眨一次；望远不眯眼；右眉尾约6毫米浅色旧痕。 |
| 允许最高档 | 日常A–B，看呆≤B；草桥惊醒上睑可短暂C；下颌默认≤A。 |
| 绝对禁现 | 猥琐眯眼、油滑坏笑、持续张嘴、摇头晃脑、反复眨眼、旧痕变深变长。 |
| 身体承载偏好 | 急话先停步，直背不前扑；书卷、袖口、门框等只取原稿已有动作。 |

## E4. 老夫人

| 项目 | 规范 |
|---|---|
| 习惯动作 | 高眉峰、上睑自然略垂，平视多停半拍；抬眼先动眼；左眉尾约2毫米深褐小痣。 |
| 允许最高档 | 日常A，审视B以内；发怒主要通过压低眼皮、称谓停顿及音量实现。 |
| 绝对禁现 | 睁大眼、恶狠狠眯眼、狞笑、嘶喊、持续深皱眉、把自然高眉误作不断挑眉。 |
| 身体承载偏好 | 腰背直、手稳、盏归桌面正中后抬眼；已写的扬声与打科依原稿。 |

## E5. 郑恒

| 项目 | 规范 |
|---|---|
| 习惯动作 | 平日视线游移，先看衣饰再看脸；说谎反而定视、放慢；右颊近耳约1.5毫米深色痣。 |
| 允许最高档 | 日常A–B，拆穿最先发生的是眼位变化；不以扭曲五官放大慌张。 |
| 绝对禁现 | 凶狠反派脸、咧嘴奸笑、咬牙瞪眼、说谎全过程乱瞟、把原有上挑眼尾改成夸张狐狸眼。 |
| 身体承载偏好 | 窄肩略含、下巴稍抬；先稳茶盏；被拆穿先移目，脚步服从当镜原稿。 |

特别说明：A2 中郑恒的眼尾本来上挑，红娘也有略上扬眼尾。全片禁止的“上挑狐狸眼”应理解为禁止擅改眼型和夸张美化，不能抹掉个人已经锁定的眼型特征。

## E6. 杜将军

| 项目 | 规范 |
|---|---|
| 习惯动作 | 定点远望，听完才收回目光；看信只扫一遍；右颧骨上缘约1厘米浅色旧疤。 |
| 允许最高档 | 日常A，下令与对质≤B；喊阵声音可强，面部不随之自动升档。 |
| 绝对禁现 | 怒目圆睁、眯眼威吓、咬牙、刀疤反派脸、不断回头确认部下。 |
| 身体承载偏好 | 肩线平直、重心稳；按原稿抬手一次，转身整体转。 |

### 统一身份验收原则

先看人物固有眉眼结构，再看动作变化。

老夫人的上睑下垂不能每帧都算作表情收睑，红娘的梨涡不能单独证明她正在笑，郑恒的眼尾上挑不能单独证明他在讥讽。

---

# F. 盲判、复盘与试点

## F1. 采用独立的 EXP 评分

现有 C03bP1 测试包5维25分保留。新增表情验收单独计100分，避免用优美构图抵消人物演错。

下列权重及门槛均为【经验】，试点后可以校准。

| 项目 | 权重 | 0 分 | 1 分 | 2 分 |
|---|---:|---|---|---|
| 动作与视线正确 | 20 | 动作错误或目标错 | 有动作但方向、对象不够准 | 主动作和目标准确 |
| 强度与克制度 | 15 | 明显越档或完全缺失 | 略强、略弱 | 达到目标档与角色上限 |
| 禁现及笑过头 | 20 | 明确出现禁项 | 可疑、短暂轻微越界 | 无禁项 |
| 时间与相位 | 15 | 首帧演完、次序反、尾态错 | 动作正确但偏早偏迟 | 起峰落符合节拍 |
| 动态稳定 | 10 | 抽搐、跳变、冻结或漂移明显 | 有轻微不连续 | 连续自然 |
| 身份一致 | 10 | 换脸、五官结构变化 | 细节轻度漂移 | 与本人人物锁一致 |
| 身体承载 | 10 | 身体动作冲突或新增戏 | 承载不充分 | 与脸及原稿完整配合 |

计算：

```text
EXP＝100 × Σ（有效项权重 × 项目得分）
          ÷ ［2 × Σ有效项权重］
```

举例，手完全在画外，无法评价指定手部承载时，该项记 NA，其余有效权重为90。具体得分按90重新归一。

### 建议通过线

- **90–100**：优先采用。
- **80–89**：可通过，登记非关键瑕疵。
- **70–79**：定向返工。
- **低于70**：退回上游检查。
- **触发否决红线**：不论总分多少均退回。

目标动作及身份若均不可判，不得借 NA 归一获得高分，应记为“不可验收”。

## F2. 否决红线

命中任一项，直接退回。

1. 主角身份发生明显变化，包括眼型、年龄、五官比例或永久锚漂移。
2. 把克制表演演成明确甜笑、露齿大笑、调情或喜剧鬼脸。
3. 出现原著、A3、A2及已批准表演设计均没有的事件性动作。
4. 关键视线对象错误，导致观众误解人物关系或知情差。
5. A1 开口前已张嘴、镜头生成额外台词，或与干声明显错口。
6. 关键反应未发生，或发生在触发事件之前。
7. 原本应清楚可见的表情被生成结果中的新增遮挡掩盖。
8. F1 首尾帧出现第二项未经允许的变化，破坏接力关系。

### 笑过头的专门判据

| 观察结果 | 裁定 |
|---|---|
| 嘴角刚起，面颊无明显跟随，瞬间收回 | 有依据时可作为A |
| 嘴角轻扬，面颊轻提，闭唇 | 红娘获准时可作为B |
| 嘴角持续上扬，面颊明显抬起，露齿或唇间持续变宽 | 克制镜退回 |
| 说话时自然露齿 | 单独不判为笑 |
| 手遮嘴后看不见嘴角 | 下脸NA，依遮挡前动作与可见面颊验收 |

## F3. 盲判表成稿

```text
【EXP 表情盲判】

片段ID：
匿名候选ID：
角色：
版本／片长／实际fps：
判者：

第一遍，不看目标编码
看到谁在对谁做什么：
哪一刻发生变化：
最先看见的异常：
人物身份是否稳定：

第二遍，对照剧情和目标
动作依据：
目标动作／上限：
目标视线：
目标起峰落：
身体承载：
本镜禁止：
实际遮挡及NA范围：

动作与视线      __/2 ×20
强度与克制      __/2 ×15
禁现及过笑      __/2 ×20
时间与相位      __/2 ×15
动态稳定        __/2 ×10
身份一致        __/2 ×10
身体承载        __/2 ×10

有效权重：
EXP总分：
否决红线：
首次失败帧／末次失败帧：
失败原因：
建议仅修改的一项：
结论：采用／有条件采用／返工／退回上游／不可判
```

### 检查节奏

短镜先完整观看，再查：

- 首帧。
- 动作触发前后。
- 峰值附近。
- 回落与末帧。
- 每2秒补查身份稳定性。
- 眨眼、嘴角突变、掩嘴、对口型等事件逐帧回看。

对于4秒视频，最后一帧是 f95，不能把4.000秒当作额外存在的第97帧。

## F4. 失败四因归位及扩展

知乎提出的四因可直接保留，再补充时序、身体和通道三项。

| 原因 | 典型表现 | 首选返工 |
|---|---|---|
| R1 角色图 | 首帧本身已网红脸、眼型错、永久锚错 | 查身份参考位、Mapping、头像版本 |
| R2 表情词 | 构图身份稳定，表情却过笑或苦相 | 只改五官动作句、上限及局部禁项 |
| R3 景别 | 脸太小、侧角过大、眼睛没有可读细节 | 返回B7/D2检查可判性 |
| R4 场景情绪 | 把画外独白演成画内主动示爱 | 查A3知情差、情绪落点、表演主体 |
| R5 时序 | 表情提前、眨眼重复、峰顶用作首帧 | 修P-A/P-B/P-C相位对应 |
| R6 身体 | 手脸各演一套，白模没有支撑 | 查B3、B7、白模及尾帧变化预算 |
| R7 通道 | 时长不支持、干声未被接收、参考未保留 | 查D4模式能力与提交规范 |

一次返工只改一项主要原因。如果同时改角色图、提示词和机位，就无法判断是哪一项带来改善。

## F5. EP01 五镜零成本纸面试点

均选取现有 B7、D2、D3 中能定位的真实片段。

| 片段 | 产品线与帧数 | 纸面检查重点 | 当前发现／处理方案 |
|---|---|---|---|
| S01-C05-P1 | F1/A0，4秒，96帧 | 老夫人垂眼与气息 | D2和重构包同时要求眼睑更低、唇线收。若严格执行局部一处，建议选眼位为唯一变化，唇线只保持原态，交D2裁定。 |
| S04-C10-P1 | F1/A0，4秒，96帧 | 张生看呆与一次眨眼 | 第一批 P-B 写闭唇，P-C 片尾却写张唇。建议删除视频末尾的张唇动作，闭唇交接 C11。 |
| S04-C11-P1 | A1/F2，3秒，72帧 | 眨眼承接与干声 | C10 写画外右，第三批 C11 写画外左。两镜使用相同白模参考，应查实际轴线；本镜不再重复眨眼。3秒另登记H3通道冲突。 |
| S04-C12-P1 | F2/A0，9秒，216帧 | 莺莺低目静持 | 原稿目的为看花而非看张生。只检查眼位、嘴角、呼吸与身份，不添加回眸或微笑。 |
| S04-C18-P2 | F1/A0，4.5秒，108帧 | 回眸与视线收回 | D2 尾帧要求目光落到张生一侧，出切又要求收回目光。建议明确 P2 停在回望，P3 承接收回，或重新裁定 P2 尾态。 |

其中 C10、C11 属于明确的文本一致性问题。C18 属于上下游相位冲突，不能仅靠英文写得更细来消除。

### 五镜时序建议

| 镜号 | 内部表演帧位 |
|---|---|
| C05 | f0–23 保持，24–47 眼位下移，48–95 沉住 |
| C10 | f0–59 定视，60–70 一次眨眼，71–95 睁眼闭唇 |
| C11 | f0 开口前闭唇，发音起点按干声，余段持续定视 |
| C12 | f0–215 维持既有低目目标，允许自然呼吸与已有披帛动作 |
| C18 | f0–23 朝原去路，24–71 转头，72–95 眼神落到目标，96–107 保持供下一段承接，须先获D2相位裁定 |

这些帧位是纸面计划，未作生成验证。

### 纸面试点的有效判据

建议将原稿与 EXP 稿分别匿名交给两位读稿者，仅根据文字复述动作。

1. 至少4/5镜能够独立说对视线目标、主要动作和尾态。
2. 已发现的 P-A/P-B/P-C 明确矛盾全部登记且不遗漏。
3. 新版不得增加任何无来源动作。
4. 不出现 AU 编号进入送模围栏的情况。
5. 所有遮挡镜及 A1 发音状态均有对应验收规则。

纸面试点通过只能说明规范改善了描述一致性和可审核性。不能证明实际视频表情更准确。

## F6. 有额度时的生成 A/B

建议先选 C12、C10、C05 三镜，分别测试不笑、眨眼、垂眼。

### A/B-1：静帧表达精度

固定人物参考、Image 1、Image 2、模型版本、分辨率、风格锁及其他正文。

- A：现有眼位与唇态句。
- B：只替换为 EXP 的眼位及唇部描述。

例如 C12。

**A**

~~~~text
Her eyes are lowered toward the blossom, lips closed.
~~~~

**B**

~~~~text
Her eyes rest on the blossom. Her lips are naturally closed, the corners level and her cheeks relaxed.
~~~~

比较过笑、身份稳定、目标方向和人物气质。

### A/B-2：视频时序控制

固定同一张已合格首帧、同一尾帧、片长、声景与通道。

- A：一句自然语言动作。
- B：同一动作增加明确发生顺序和停留。

**A**

~~~~text
He blinks once and keeps looking toward the same point.
~~~~

**B**

~~~~text
He holds his gaze at first, blinks once near the end of the shot, then keeps his eyes open on the same point.
~~~~

只比较时间描述的增益，不能同时更换首帧或声音设置。

### 建议样本

- 首轮每条件2–3次，先观察严重失败类型。
- 有固定种子时进行配对，无种子时记录随机性。
- 不同版本匿名混排，先盲判后揭组。
- 所有生成前按项目现有额度审批流程执行，不预设单价。

【经验】可以把“EXP得分提高、关键禁项减少、身份稳定性没有下降”作为继续试验的门槛。少量样本不得宣称具有统计显著性。

---

# G. 落地件清单与最小侵入改造

以下均为建议文件及修改内容，**本次没有实际创建或修改**。

## G1. 建议新增四个文件

| 建议文件 | 内容 |
|---|---|
| `_ledger/CARD_EXP_表情表演规范_v1.md` | 八字段、12＋4＋4码、强度、时序、互斥及角色上限 |
| `00_全剧/drafts/EXP_全剧表情情境库_v1.md` | 本报告45行表情库、知乎映射、适用集次 |
| `_ledger/SOP_EXP_D3表情编译与验收_v1.md` | 三线写法、H3模式、围栏、单变化预算、验收方法 |
| `_ledger/reviews/EP01_EXP_五镜纸面试点与AB记录_v1.md` | 五镜原稿、候选稿、冲突、评分及返工记录 |

保留 CARD_FACS v1 和原合研报告，作为来源与变更历史。

## G2. 现有文件的逐项挂接

| 文件 | 建议挂接位置与内容 |
|---|---|
| `EP01/drafts/B2_表演设计_v1.md` | B1-01、B1-04、B1-05 的第三列增加对应表情锚，第四列补具体禁现；先核对A3 v7。 |
| `EP05/drafts/B2_表演设计_v1.md` | B1-01、03、04、05 分别挂窗前相思、献身陈词、许婚及挺身表演。 |
| `EP08/drafts/B2_表演设计_v1.md` | B1-02至05挂扶病、赖婚、把盏、不接盏、定计。 |
| 其余集未来B2 | 按剧本原动作选择条目，不提前批量改写尚未建立的表演稿。 |
| `EP01/drafts/B7_导演分镜表_v2.md` | 关键镜备注增加表演主体、脸部是否可判、视线落点。 |
| `EP01/drafts/D2_两级分镜转换表_v2.md` | 在现有首尾/拼接说明中增加 EXP 引用、唯一差量、实际时间窗。 |
| `EP01/drafts/D3_提示词包_v1.md` | 第一批 F1 只替换已有 Mapping/Moment、P-B 单变化、P-C 动作句。 |
| `EP01/drafts/D3_提示词包_第二批_v1.md` | 对 C12、C15 等 F2 把静持与观望主体写清，不增加P-B。 |
| `EP01/drafts/D3_提示词包_第三批_v1.md` | A1 首帧用唇闭预备句，P-C 只挂非口型表演及干声规则。 |
| `EP01/drafts/D3_提示词包_S01重构_v2.md` | 保留既有权威头、分组黑名单和机位锁，新增表情只进入人物表演句。 |
| `00_全剧/drafts/B0_D1首尾帧分级口径_v1.md` | 建议补一条“A1 通道能力优先，微表情需求不自动产生尾帧”。 |
| 盲判表／生成验收草稿 | 原评分之后追加独立 EXP 表，不覆盖原有25分项目。 |

## G3. B2 可直接粘贴的成稿

### 通用插入行

```text
表情锚 EXP-编号｜主动作＝___｜时序＝24fps，预备___／起___／峰___／落或保持___｜上限＝___｜禁现＝___｜遮挡＝___／视线＝___

依据＝A3版本与场次___，A2可拍行为___｜身体承载＝___｜剧情触发＝___
```

### B2 四列表实例

| Beat | 情绪落点 | 承载它的可拍行为 | 本关禁止 |
|---|---|---|---|
| B1-04 | 惊艳的单向性 | 张生停步，目光落定，说话前眨一次。<br>表情锚 EXP-23｜45×1→保持｜T7｜≤B｜视线＝莺莺所在方向｜身体＝立定｜可见＝眉眼 | 不加第二次眨眼、甜笑、前扑、提前张口 |
| B1-04 | 临去那一眼 | 莺莺转身离去，临去回顾望张生一眼，随即收回目光。<br>表情锚 EXP-02｜眼向目标→头随｜T2，收回承下一段待裁｜≤B｜初段侧脸NA | 不主动甜笑，不增第二次回望，不通名搭话 |

B2 只保留必要的表演时序。最终剪辑帧号在 D2 确定后填入，避免 B2 越权规定景别、焦段及实际片长。

## G4. D3 围栏内外成稿

### 围栏外，内部审核信息

```text
EXP引用＝EXP-23
上游＝A3 v7 S04／B1-04／D2 S04-C10-P1
相位＝开眼闭唇→眨一次→开眼闭唇
唯一尾差＝眨眼后的睁眼定视状态
禁现＝二次眨眼、片尾张口、视线换边
注意＝与C11共用目标方向，待核对轴线
```

### 围栏内，仅保留可见动作

**P-A**

~~~~text
His eyes are open and fixed on the established off-screen point. His lips are naturally closed, his jaw relaxed. He has just stopped walking.
~~~~

**P-B**

~~~~text
Same man, same camera, same framing and same light as the first frame. His eyes are open again and settled on the same off-screen point. His lips remain closed. Keep his posture, hands, scroll and surroundings unchanged. No text, no subtitles, no captions, no watermark.
~~~~

**P-C**

~~~~text
Static close shot, locked camera, no move, no cut. 4.0 seconds. He holds his gaze, blinks once near the end of the shot and opens his eyes on the same point again. His lips remain closed throughout. His body and the scroll remain still. No speech. No text, no subtitles, no captions, no watermark.
~~~~

此例只展示表情相关段落。制作人员应将它们放回对应现有场景正文，不能独立替代完整 P-A。

## G5. 不可动的结构

本次实际读取 `style_lock_bright02.json`，确认 `global_style_head` 为1392字符，`global_style_tail` 为243字符。

今后编写时保持：

```text
P-A body
  原有参考权威与场景说明
  原有人物Mapping及新增表情状态
  原有光向与Moment
  原有可见铁律及对应黑名单
  已有FRAMING LOCK／CAMERA LOCK

→ global_style_head 逐字
→ global_style_tail 逐字
```

执行检查：

- 保留 `~~~~text` 的独立闭合围栏规则。
- 不把内部审核信息放进可送模区域。
- 不替换 bright02 中的任何风格内容。
- 不给每张参考强行分配同一种职责。
- 不新增第四张参考图。
- 不删除已有的禁止文字、字幕、水印等约束。
- 不把正厅黑名单复制到佛殿、院落或其他场景。
- 不把已限定 S01 使用的机位锁擅自推广到全剧。
- 不修改 `approved/`、定妆正本、24段哈希或冻结 Plate。

---

# H. 反对意见、风险与不确定性

| 风险 | 为什么会失败 | 缓解办法 | 何时退回一句话动作 |
|---|---|---|---|
| 1. 表演过机械 | 每个眉眼都按顺序安排，人物像在演示动作 | 每镜只保留一个主意图，允许纯静持 | 已能通过看人、停步、持物传达剧情时 |
| 2. 情绪词表过拟合 | 一遇悲伤就套内眉、苦嘴、流泪 | 先找原动作，再选局部变化 | 同类情绪在三个角色身上演成同一张脸时 |
| 3. 模型不按档位 | 模型可能忽略轻微程度副词或自行夸张 | 通过实际画面标档，必要时删掉诱发动作 | 连续两轮只改副词仍无可辨改善时 |
| 4. 小脸及侧脸不可判 | 眼球、嘴角和永久锚看不清 | 分区NA，必要时回B7 | 目标区域在正常播放尺寸下不可辨时 |
| 5. 手袖遮挡 | 角色正在捂嘴却仍要求检查唇形 | 记录遮挡起止，只评价可见段 | 遮挡本身已承担全部戏意时 |
| 6. 身体与白模冲突 | 文字要求新增转身、扶袖，白模仍是静立 | 核对B3、B7及Image 1，核准后再写 | 任何新增动作会破坏原有空间关系时 |
| 7. 首尾帧约束过多 | 首尾跨大角度，又要求脸、手、衣物同时变化 | 只保留唯一可编辑差量 | 无法明确说出尾帧只改哪一处时 |
| 8. 戏曲身段被削弱 | 一味坚持面部小动作，忽略原著拜、打、掩、回顾等科介 | 优先保留原著动作完整性，表情配合其节拍 | 科介已足够清楚，微表情反而抢戏时 |
| 9. 身份锁与表情混淆 | 固有垂睑、梨涡、眼尾被误判为情绪 | 以本人同角度中性参考为基线 | 只能看到固有结构、没有明确动态变化时 |
| 10. 原生音频与干声冲突 | 同时要求模型自主说话与严格复现既有干声 | 先分通道，A1 使用支持干声驱动的实际方案 | 声音能力不满足时退回D4选型 |
| 11. 评分导致假精确 | 82分与84分可能只是判者差异 | 保留首个错误时间与文字原因，争议镜双判 | 两人认可戏意但对1小档无法达成一致时 |
| 12. 过度强调微表情 | 长镜头被不断塞入小动作，破坏“静默有意图” | 允许T5，不以动作数量作为生动程度 | 物件、声音、留白已经足以承载情绪时 |

## H1. 一句话降级版

任何镜头一旦不值得精细编码，恢复以下句式即可继续正常工作。

```text
谁｜因为什么已经发生的事｜对着谁或什么｜做了一个什么动作｜停在哪里｜绝对不出现什么
```

例如：

- 莺莺听见墙外吟诗，手停在香炉边，眼睛仍看香炉，不回头。
- 张生被红娘截住，目光不收，开口前眨一次，不退。
- 老夫人把茶盏放回正中才抬眼，停在对方脸上，不怒瞪。
- 郑恒说谎时把茶盏端稳，语速放慢，目光也稳住。

这些句子应当成为表情系统的最低可用单位。

---

# 十、外部来源与证据清单

**统一查阅日期为2026-12-29。** 未能确认首次发布日期的动态文档以查阅日期标记，不推测发布时间。

| 编号 | 来源及URL | 日期 | 来源性质与结论 |
|---|---|---|---|
| S01 | [Paul Ekman Group — Facial Action Coding System](https://www.paulekman.com/facial-action-coding-system/) | 查阅2026-12-29 | 官方体系介绍。【已核实】FACS 描述可见面部动作。 |
| S02 | [Girard — Official FACS codes](https://jmgirard.github.io/facs/reference/facs_codes.html) | 查阅2026-12-29 | 基于2002手册的研究软件文档。【已核实】区分AU、AD、SC。 |
| S03 | [Girard — facs_codes.csv](https://raw.githubusercontent.com/jmgirard/facs/main/data-raw/facs_codes.csv) | 查阅2026-12-29 | 可直接检查的结构化码表。【已核实】32个非中性AU及方向、可见性码。 |
| S04 | [Girard — facs_exclusives.csv](https://raw.githubusercontent.com/jmgirard/facs/main/data-raw/facs_exclusives.csv) | 查阅2026-12-29 | 研究软件原始互斥数据。【已核实】46对互斥及部分强度条件。 |
| S05 | [Girard — FACS coding package](https://github.com/jmgirard/facs) | 查阅2026-12-29 | 开源研究工具。【已核实】A–E、动作组合、时间事件及NA处理。 |
| S06 | [An Android for Emotional Interaction](https://pmc.ncbi.nlm.nih.gov/articles/PMC8855677/) | 2022 | 同行评议论文。【已核实】五级强度使用及面部动作时空评价，不证明生成模型服从字词。 |
| S07 | [Barrett et al. — Emotional Expressions Reconsidered](https://pubmed.ncbi.nlm.nih.gov/31313636/) | 2019-07 | 学术综述。【已核实】面部动作和情绪解释受情境影响，不能简单一一映射。 |
| S08 | [CMU — FACS](https://www.cs.cmu.edu/afs/cs/project/face/www/facs.htm) | 查阅2026-12-29 | 高校旧版教学资料。【已核实】可交叉核对头眼方向名称，不用于裁定2002版总数。 |
| S09 | [OpenFace — Action Units](https://github.com/TadasBaltrusaitis/OpenFace/wiki/Action-Units) | 查阅2026-12-29 | 工具官方Wiki。【已核实】出现和强度分开预测，连续分值存在局限。 |
| S10 | [OpenFace — AU_all_best.txt](https://raw.githubusercontent.com/TadasBaltrusaitis/OpenFace/master/lib/local/FaceAnalyser/AU_predictors/AU_all_best.txt) | 查阅2026-12-29 | 模型配置原件。【已核实】此配置18个出现项、17个强度项，均无AU24。 |
| S11 | [Py-Feat — Licensing v2](https://py-feat.org/pages/licensing_v2/) | 查阅2026-12-29 | 项目官方许可说明。【已核实】多任务权重指定非商业研究，代码许可不能代替权重许可。 |
| S12 | [Py-Feat — Licensing v1](https://py-feat.org/pages/licensing_v1/) | 查阅2026-12-29 | 项目官方许可说明。【已核实】不同预训练资产有各自许可条件。 |
| S13 | [FineFace — Towards Localized Fine-Grained Control for Facial Expression Generation](https://arxiv.org/abs/2407.20175) | 2024-07 | 研究预印本。【已核实】通过专门适配模块引入AU控制，不能外推为普通提示词的效果。 |
| S14 | [MiniMax-H3 官方仓库](https://github.com/MiniMax-AI/MiniMax-H3) | 查阅2026-12-29 | 官方模型与技术仓库。【已核实】24fps、4–15秒及多模态生成规格。 |
| S15 | [H3 Base Prompt Writing Guide](https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/base-en.txt) | 查阅2026-12-29 | 官方提示词规范。【已核实】基础模式、图像对齐指令、三字段及声音分工。 |
| S16 | [H3 Reference Prompt Writing Guide](https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/ref-en.txt) | 查阅2026-12-29 | 官方全参考模式规范。【已核实】六字段、素材标签及保留关系。 |
| S17 | [侯哥Ai副业《AI漫剧超全60种人物表情提示词》](https://zhuanlan.zhihu.com/p/2054660526349751002) | 任务书标注2026-06-28 | 行业经验文章。原页未能独立打开，评估依据用户提供的完整清单。 |

## 最终证据边界

| 判断 | 证据等级 |
|---|---|
| FACS 可以帮助把眉眼、唇部和头眼方向分开描述 | 已核实 |
| 自然语言动作句能改善团队对动作的共同理解 | 本项目可试验的合理推断 |
| 具体英文副词稳定对应A–E档 | 无公开证据 |
| 在H3里写AU编号就能稳定控制表情 | 无公开证据 |
| 禁现句越多，模型越准确 | 无公开证据 |
| 近景关键镜采用每镜最多3个主要动作码 | 工程经验 |
| 角色A/B/C天花板、时序窗口、EXP分数线 | 本报告设计建议 |
| 本系统可以降低实际抽卡次数或生成成本 | 未验证，需对照试验 |
| 当前H3所有商业封装均有相同功能和行为 | 未找到可靠依据 |
| 现有通用生成模型具备项目可直接使用的逐AU数值接口 | 本次核查未找到 |

---

## 最终建议

第一版落地优先采用三件东西：**B2 八字段表情锚、D3 首尾相位及单变化规则、独立 EXP 盲判表。**

以 EP01 五镜完成纸面验证，再决定是否开展生成对照。表情库作为可查阅的全剧母库，逐镜按需引用。A2 人物正本、bright02、既有参考权威、机位锁及视觉资产体系保持不动。

全系统最终要守住一条表演标准：

**人物已经做出的动作，观众能够看见；人物尚未说出口的话，观众仍有余地自己体会。**
