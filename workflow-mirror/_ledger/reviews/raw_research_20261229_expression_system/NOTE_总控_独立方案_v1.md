# 总控独立方案：西厢记表情提示词系统 EPS-v1（草案）

> 独立成稿于 Codex／Gemini 回报之前，供三路对照与裁定；`approved_by: null`，不改 `approved/`。
> 依据：AU/FACS 三路合研定论与 `CARD_FACS表情简记卡_v1.md`；知乎《AI漫剧超全60种人物表情提示词》（2026-06-28）；本项目 B2／D3／bright02／H3 SOP／A2 人物文件实况。

---

## A. 系统定位与总架构

**名字**：EPS-v1（Expression Prompt System，《西厢记》表情提示词系统）。
**一句话**：把「情绪形容词」翻译成「**内部可编码、对外可写成英文动作句、盲判可逐项核对**」的四层流水线。

| 层 | 载体 | 允许出现什么 | 绝不允许 |
|---|---|---|---|
| L0 内层（编码） | B2 表情锚行（内部稿） | CARD 码＋A–E 档＋24fps 帧位＋禁现＋NA | 进任何送图/送视频提示词 |
| L1 中层（中文母稿） | B2 表 / CARD 库 | 中文可拍动词短语＋身体承载＋视线目标 | 「悲伤、愤怒、克制、温柔」等抽象形容词 |
| L2 外层（提示词） | D3 P-A/P-B/P-C、H3 三字段 | 英文动作句（一次一个主动作、无情绪抽象名词） | `AU4` 编号、强度百分比、中文口语情绪长句、极度副词 |
| L3 验收层 | 盲判表＋复盘栏 | 四查＋五项评分＋失败四因归位 | 把机器检测分当表演真值 |

**数据流**：`A3 剧本（已写的科介/动作）→ B2（每集 5–8 个近景/特写写 L0+L1）→ D3（查 CARD 库译 L2，按 P-A/P-B/P-C 分写）→ D1 首帧 / D4 视频（首帧只给预备态）→ 盲判 L3 → 复盘写回 B2/D3`。
**边界**：不解决远景/小脸/群演表情；不替代 A2 人物身份锁与正本锁；不新增面部绑定/表情锚图/检测器；**零成本、零生成**即可上线纸面层。

**相对 CARD v1 的三处扩容**（不推翻已定事实）：
1. 增加**身体承载受控词表**（L1 层，非 AU 码），接 A2「情绪时物理变化」与知乎「别只写脸」。
2. 明确 **P-A / P-B / P-C 与 H3 的分工**（CARD v1 只给了中文母稿与 H3 英文句，没给 P-A/P-B 的英文规则）。
3. 增加**盲判四查＋失败四因归位**与**角色天花板表**。

---

## B. 描述语法与强度对照

### B1 七段语法（挂在 CARD v1 五行之上，只用于近景/特写）

```
表情锚：主动作(≤2 拍)｜身体承载｜时序(24fps 起→峰→落)｜强度上限(A–E)｜禁现｜遮挡/视线目标｜剧情状态
```
示例（莺莺·压话）：`1A+4A→24B｜呼吸停、手稳｜f24–36 起/36–48 停/48–60 落｜≤B｜禁 12≥B、6≥B、15≥C、25 持续｜视线：对方眼→袖口｜画外提到婚约、未答`

- **主 AU ≤3**；同镜只一个主动作（最多两拍）；不叠冲突对（24≠25、12+15 不同强、43/45/46 互斥）。
- **记法**：`码+档`；`+` 同时；`→` 先后；角色自身 L/R；`51/61` 的镜像记 `51R/61R`；扩展记号 `54` 低头、`63` 抬眼、`72` 下脸不可见（不新增主码，仅作系统扩展记号登记）。
- **遮挡记 `NA`，不记 0**：袖/手遮下脸时下脸 NA；侧脸/背影/远景不写表情锚。

### B2 身体承载受控词表（10 条，全部出自 A2 已写行为或知乎共识，零新增动作）

| 记号 | 中文 | 出处/用途 |
|---|---|---|
| `手稳` | 把手里东西举稳不晃 | A2 莺莺「听见什么先把手里的东西举稳」 |
| `攥紧` | 手指慢慢收紧 | A2/A3 攥书卷、攥袖口 |
| `肩落` | 肩膀慢慢放下 | 松一口气类 |
| `前倾` | 上身微前倾 | 倾听、叮咛（C03b 已写 20–25°） |
| `后撤` | 重心微后移／后退半步 | 惊、退、拒 |
| `呼吸停` | 呼吸短停一息 | 压话、被点破 |
| `气息抖` | 气息发抖但不出哭腔 | A2 莺莺「落泪不带哭腔，靠气息抖」 |
| `下巴收` | 下巴微收 | 守礼、端着（A2 站姿） |
| `头偏` | 头轻轻偏向一侧 | 疑惑、调皮 |
| `手掩下脸` | 手/袖遮住下半脸 | 红娘捂嘴偷笑 → 下脸 NA |

### B3 强度 A–E → 中英逐档措辞（让「档」变成能直接抄的字）

| 档 | 中文判据 | 可抄中文措辞 | 可抄 D3/H3 英文措辞 | 本剧适用 |
|---|---|---|---|---|
| **A 痕** | 几乎不可察，需近景才读得出 | 「几乎看不出…」「只是…极轻地…」 | `barely perceptible`, `the slightest trace of`, `almost imperceptible` | 全员，莺莺主力 |
| **B 轻** | 轻轻、克制，仍有余量 | 「轻轻」「略微」「只起一点」 | `slight`, `gentle`, `just a touch of`, `barely lifting` | **克制类上限**，莺莺/张生/老夫人常态 |
| **C 明显** | 清楚可读但不失控 | 「明显」「清楚地」 | `clearly`, `noticeable`, `distinct` | 仅红娘活泼、老夫人施压、郑恒、少年 |
| **D 强** | 幅度大、带冲击 | 「猛地」「明显加重」 | `sharp`, `strong`, `pronounced` | **主角一般禁用**；仅原著明写科介时单独报批 |
| **E 极** | 失控/崩溃 | 「极度」「崩溃」 | `extreme`, `violent`, `hysterical` | **本剧禁用** |

**禁用强化词**：中文「极度／强烈／震撼／猛地／崩溃／放声／号啕／瞪大／死死／狠狠」；英文 `extreme, intense, violent, furious, hysterical, exaggerated, dramatic, over-the-top, wide-eyed shock`。这一条同时兑现知乎「别堆极度/强烈」与三路合研「克制类压 A–B」。

### B4 时序与首帧纪律

- 24 fps；4–6 s 镜＝96–144 f。慢起 0.8–1.5 s（f19–36）、停 0.5–1.0 s、回落 0.6–1.2 s。
- **首帧（P-A）只给预备态 ≤B，绝不给峰顶**；尾帧（P-B）落峰顶或落点，**同底图只改一处**；视频（P-C/H3）写「起→峰→落」一拍。
- 「秋波」类眼先于头 **6–10 帧（0.25–0.4 s）**，眼起→头随→目光落→收回；这是时序差，不是静态 AU 组合。

---

## C. 完整表情库（36 条，7 列写满）

> 说明：P-A/P-B 列 `<br>` 前为首帧、后为尾帧；P-C/H3 列为视频句。英文一律**一个主动作、无情绪抽象名词、无 AU 编号、无极度副词**，可直接嵌入 D3 的 `Moment:` 或 H3 `integrated_multimodal_description`。身体承载若涉及手部，须与该镜现有道具/束带核对，不得凭空新增动作（B2 硬条件）。

| # | 条目 | 内部码（CARD v1） | B2 中文母稿 | D3 P-A / P-B 英文 | D3 P-C / H3 英文 | 身体承载／视线 | 禁现 |
|---|---|---|---|---|---|---|---|
| 1 | 莺莺·平静守礼 | `1A+7A`（常态）≤B | 眉头舒展，眼尾微垂，目光平静停在前方，嘴唇自然闭合 | `Her brow rests smooth, her eyes steady and lowered at the outer corners, lips naturally closed.`<br>`Her chin draws in a fraction; nothing else changes.` | `She holds still, her gaze steady; one slow breath, no turn of the head.` | `下巴收`／平视前方 | 12≥B、6≥B、25、5≥C |
| 2 | 莺莺·压着话 | `1A+4A→24B→64` ≤B | 两眉内端轻轻抬起又收拢，刚到嘴边的话轻轻抿住，目光落回手边 | `Her brow rests quiet, lips softly closed, gaze fixed a little ahead.`<br>`The inner ends of her eyebrows draw barely together, her lips press gently once, and her gaze drops to her hands.` | `The inner ends of her eyebrows draw gently together; she presses her lips once, then lowers her gaze to her hands and holds.` | `呼吸停`、`手稳`／对方眼→袖口／手边 | 12≥B、6≥B、15≥C、25 持续 |
| 3 | 莺莺·临去秋波 | `61小→51小→12A→64` ≤B | 眼珠先向侧后寻到他，头随后略转，嘴角只起一点，随即垂目收回 | `Her profile holds still, eyes lowered, lips at rest.`<br>`Her eyes move first toward the side behind her, her head follows a fraction later, the corners of her lips lift just a touch.` | `Her eyes shift toward the side behind her first; a beat later her head turns a little, the corners of her lips lift barely, then her gaze drops and she moves on.` | `下巴收`／侧后一点→收回 | 12≥C、6≥B、25 持续、46、全身急转 |
| 4 | 莺莺·望墙外像在听 | `64+7A` ≤B | 目光放低一线，不追不躲，像在听而不是在看 | `Her gaze rests lower than the horizon, quiet, neither seeking nor avoiding.`<br>`Her lower eyelids tighten a shade; her gaze stays where it is.` | `She keeps her gaze lowered and still, listening rather than looking; only the gauze at her shoulder stirs.` | `手稳`／墙外低处 | 5≥C、12、25、头转 |
| 5 | 莺莺·扶病入厅 | `7A+24A` ≤B | 眼睑略收，唇线轻轻压住，礼数周全，不加咳喘扶额 | `Her eyelids rest slightly lowered, lips softly closed, posture upright.`<br>`Her lower eyelids draw in a fraction and her lips press together lightly.` | `She enters upright, eyelids slightly lowered, lips briefly pressed together; no cough, no hand to her brow.` | `下巴收`／正前方 | 15≥C、26、咳喘/扶额原创动作 |
| 6 | 莺莺·忍泪 | `1B+4A→7A+24B→64` ≤B | 两眉内端略抬、眉心轻收，下眼睑稍紧，唇轻轻抿住，目光落下；眼眶湿润、呼吸短停另记 | `Her eyes stay open and steady, lips softly closed, brow quiet.`<br>`The inner ends of her brows lift slightly and draw together, her lower eyelids tighten and her lips press gently.` | `The inner ends of her brows lift and draw gently together; her lower eyelids tighten, she presses her lips once and lowers her gaze. Her breathing pauses briefly.` | `呼吸停`、`气息抖`／对方眼→手边 | 15≥C、12、27、持续闭眼、哭腔 |
| 7 | 莺莺·无声落泪 | `7A+24A+64` ≤B | 表情无夸张变化，一滴泪从眼角滑落，眼神仍看着对方 | `Her face stays composed, eyes resting on the person before her, lips closed.`<br>`One tear slips from the outer corner of her eye; her gaze does not move.` | `She holds the same quiet gaze; a single tear runs down from the outer corner of her eye, lips pressed lightly, no sound.` | `手稳`／对方眼不动 | 崩溃大哭、15、12、27、出声 |
| 8 | 莺莺·释然浅笑 | `6A+12A→24A` ≤B | 紧绷的眉头慢慢舒展，面颊轻提，嘴角只起一点，随即轻轻抿住 | `Her brow is smooth, lips naturally closed, eyes calm.`<br>`Her cheeks lift barely and the corners of her lips rise just a touch, then settle.` | `Her brow eases, her cheeks lift slightly and the corners of her lips begin to rise, then gently press closed again.` | `肩落`／对方眼 | 12≥C、6≥C、25 露齿 |
| 9 | 莺莺·赖婚当场 | `5A+24A→64` ≤B | 眼睑轻抬一瞬即垂下，粉颈低垂，不接盏，不做反驳动作 | `Her eyes are lowered, hands resting quietly, the cup held steady before her.`<br>`Her upper lids lift for one beat, then lower again; her chin dips and her lips press together.` | `Her upper lids lift briefly, then lower; she drops her chin a little, keeps her lips pressed and does not reach for the cup.` | `手稳`、`下巴收`／盏→地面 | 4≥C、15≥C、摔盏/拂袖、回头争辩 |
| 10 | 莺莺·长亭送别 | `1A→7A→24B→64` ≤B | 两眉内端轻抬，下眼睑稍紧，唇轻轻压住，目光落在车辙/远处又收回 | `Her gaze rests on the road ahead, lips softly closed, posture upright.`<br>`The inner ends of her brows lift slightly, her lower eyelids tighten and her lips press once.` | `The inner ends of her brows lift barely; her lower eyelids tighten, she presses her lips and lowers her gaze toward the road, then holds.` | `手稳`、`呼吸停`／远处→车辙 | 12、15≥C、27、哭喊、大幅前倾 |
| 11 | 莺莺·梦醒 | `5A+25A→64` ≤B | 眼略睁、双唇微张一线，随即垂目，脸上没有哭相 | `Her eyes rest half-lowered, lips softly closed, still in the bedding.`<br>`Her upper lids lift a little and her lips part a narrow line, then her gaze drops.` | `Her lids lift slightly and her lips part a thin line for one beat; then her gaze lowers and she lies still.` | `呼吸停`／帐顶→枕边 | 5≥C、27、惊坐起、哭喊 |
| 12 | 红娘·候命静听 | `5A+61→64` ≤B/C | 目光亮而收着，侧耳朝门内，身体微前倾，不东张西望 | `She waits with her shoulders turned gently toward the doorway, gaze steady, hands lowered.`<br>`Her eyes shift a little toward the doorway and hold; her chin lifts a fraction.` | `She holds still, listening; her eyes glance once toward the doorway, then stay there, no lip movement.` | `前倾`／门内 | 12≥C、头乱转、看镜头 |
| 13 | 红娘·捂嘴偷笑 | `6B+12B→24A→72(下脸 NA)` ≤C | 面颊轻提、嘴角上牵，随即以手/袖掩住下半脸，下脸记不可见 | `Her eyes brighten slightly, shoulders turned toward the side, hands lowered.`<br>`Her cheeks lift and the corners of her lips rise, then she raises a hand to cover the lower half of her face.` | `Her cheeks lift and the corners of her lips rise; she brings her hand up over her mouth, the lower half of her face hidden, shoulders shaking once.` | `手掩下脸`／侧目一眼 | 12≥D 持续、27、46、9；下脸 NA 不记 0 |
| 14 | 红娘·俯身叮咛 | `6A+12A→25A` ≤C | 俯身约 20°，面颊轻提，嘴角带一点笑，低语时双唇自然分开一线 | `She leans slightly toward the boy, hands lowered, gaze on his collar.`<br>`Her cheeks lift and the corners of her lips rise a touch as she leans in, lips parting for the low words.` | `She leans in, gently steadies his shoulder and smooths his collar, the corners of her lips lifting slightly as she speaks in a low voice, never looking into the lens.` | `前倾`、`手稳`／衣领→眼 | 12≥D、25 持续大张、看镜头 |
| 15 | 红娘·被训收笑 | `12A→24B→64` ≤B | 嘴角刚起的一点笑轻轻抿住，目光落回地面，肩略收 | `She stands with her hands lowered, gaze forward.`<br>`The corners of her lips press closed, her gaze drops and her shoulders draw in a little.` | `The smile at the corners of her lips fades as she presses them together, drops her gaze and draws her shoulders in slightly.` | `下巴收`／地面 | 15≥C、辩解抢话、转身背对 |
| 16 | 红娘·定计 | `5A+51小→12A` ≤C | 上眼皮略抬，头稍偏向张生，嘴角一侧轻起，眼神亮而有数 | `She stands composed, gaze resting on the scholar, hands lowered.`<br>`Her upper lids lift slightly, her head turns a little toward him, one corner of her lips lifts.` | `Her eyes brighten slightly, her head tilts toward the scholar and one corner of her lips lifts as she listens; she does not step forward.` | `头偏`／张生 | 12≥C、大笑、拍肩 |
| 17 | 红娘·赖婚怔住 | `5A+25A` ≤B | 上眼皮略抬、双唇分开一线，一瞬不动，随即垂目退半步 | `She stands behind her mistress, lips closed, eyes lowered.`<br>`Her upper lids lift and her lips part a narrow line; she holds still for one beat.` | `Her lids lift and her lips part slightly for a beat; then she lowers her gaze and shifts half a step back.` | `后撤`／席间 | 27、惊呼、捂脸 |
| 18 | 张生·惊艳看呆 | `5B+25A` ≤B | 上眼皮略抬、目光落定不飘，双唇自然分开一线，不眨眼 | `He stands halted, eyes fixed off-frame right, lips closed, a rolled scroll loose in his right hand.`<br>`His upper lids lift slightly and his lips part a narrow line; his gaze does not move.` | `He stops, his upper lids lift slightly, lips parting a thin line; his gaze holds on the same off-frame point without blinking.` | `手稳`（书卷）／画右固定点 | 5≥D、27、12≥C、4、张口结舌 |
| 19 | 张生·目光落定 | `45+5A→7A` ≤B | 说话前先慢慢眨一次眼，再定住，下眼睑稍收，唇仍闭 | `He stands still, eyes fixed off-frame right, lips closed.`<br>`His eyelids close and lift once in a slow blink, the gaze settling a shade harder on the same point.` | `He stands still; one slow blink, then his gaze settles and holds on the same point, lips parting at the very end as if about to speak.` | `手稳`／画右固定点 | 5≥C、头转、疾眨眼 |
| 20 | 张生·借厢被怼 | `4A+24A→64` ≤B | 眉心轻压、唇抿一下，目光短暂落下，不回嘴不拂袖 | `He stands before the monk, posture upright, lips closed.`<br>`His brow draws slightly inward, his lips press once and his gaze drops for a beat.` | `His brow draws together a little, he presses his lips and lowers his gaze briefly, then lifts it again; he does not step back or answer sharply.` | `下巴收`／法聪→地面 | 4≥C、15≥C、拂袖/转身走 |
| 21 | 张生·相思失神 | `64+7A+26` ≤B | 目光放低不聚焦，下眼睑稍紧，唇间一线微松，呼吸轻浅 | `He sits with his eyes lowered, the scroll resting on the table.`<br>`His gaze drifts a little lower and his lips part a narrow, slack line.` | `He sits still, gaze lowered and unfocused, lips parting slightly; one slow breath, no change of posture.` | `呼吸停`／桌面 | 12、15、27、趴桌/叹气出声 |
| 22 | 张生·决意留下 | `4A→24A→63` ≤B | 眉心轻收、唇闭紧，下巴微抬，只抬眼看向廊角一次 | `He stands turned slightly toward the doorway, lips closed, gaze ahead.`<br>`His brow draws together slightly, his lips press firm, and he lifts his gaze once toward the corridor corner.` | `His brow settles, his lips press closed, and he lifts his eyes once toward the empty corridor; his chin rises a fraction and he stays where he is.` | `手稳`、`下巴收`／廊角 | 4≥C、握拳、大步跨出 |
| 23 | 老夫人·不怒自威 | `4A+7B→24A` ≤B | 两眉向眉心略收，下眼睑收紧，唇轻轻压住，视线平视不游移 | `She sits upright before the screen, gaze level, lips closed.`<br>`Her brow draws slightly inward, her lower eyelids tighten and her lips press together lightly.` | `She holds her level gaze; her brow draws a shade inward, her lower eyelids tighten and her lips press once. Nothing else moves.` | `手稳`（茶盏）、`下巴收`／平视 | 4≥D、5≥C、9、12≥B、26、拍案 |
| 24 | 老夫人·审视 | `4A+7A+64` ≤B | 眉峰不动、下眼睑略紧，目光从茶盏移到对方脸上，停住 | `She holds the celadon cup above the table, eyes lowered toward it.`<br>`Her lower eyelids tighten a shade and her gaze lifts from the cup to the person before her, holding there.` | `Her eyes lift slowly from the cup to the person before her and hold; her lower eyelids tighten slightly, lips closed.` | `手稳`／盏→对方脸 | 4≥C、5≥C、12、头来回扫 |
| 25 | 老夫人·施压 | `4B+7B→24A` ≤C | 眉心明显收拢，下眼睑收紧，唇压成一线，仍不抬高声音 | `She sits upright, gaze level, lips closed, one hand resting on the table.`<br>`Her brow draws clearly inward, her lower eyelids tighten and her lips press into a thin line.` | `Her brow draws clearly together, her lower eyelids tighten and her lips press flat; she holds the same level gaze without raising her voice.` | `手稳`、`下巴收`／对方眼 | 4≥D、5≥C、9、12、摔盏、起身 |
| 26 | 老夫人·自叙落点 | `24A→63` ≤B | 把茶盏放回桌面正中，手不离盏，下巴微抬，抬眼向前 | `She holds the cup a hand's breadth above the table, eyes lowered toward it.`<br>`The cup rests at the exact centre of the table, her hand still on it, her chin lifted with her eyes raised toward the camera side.` | `She lowers the celadon cup onto the centre of the table, then lifts her chin and raises her eyes to the lens side; her hand stays on the cup.` | `手稳`／盏→镜头侧 | 5≥C、12、大幅转身 |
| 27 | 郑恒·心虚 | `61R→64+24A` ≤C | 目光先避开半步，眉梢不动，唇轻抿，语速反而放慢 | `He stands with his shoulders slightly in, gaze resting ahead.`<br>`His eyes shift aside for a beat, then drop, and his lips press together lightly.` | `His eyes slide aside, then lower; he presses his lips and slows his speech, one hand settling on the cup.` | `手稳`／避开→桌面 | 4≥C、27、掩面、夺路 |
| 28 | 郑恒·被拆穿 | `4A+24B→61R` ≤C | 眉心轻压、唇抿紧，先把目光挪开半步，不做认错姿态 | `He stands composed, one hand at his cuff, gaze forward.`<br>`His brow draws inward, his lips press firm, and his gaze shifts half a step aside.` | `His brow draws together, his lips press tight, and he moves his gaze aside before turning his shoulder a little; no dramatic recoil.` | `头偏`／对方→侧方 | 4≥D、15≥C、后退撞物、失态 |
| 29 | 郑恒·倨傲 | `17A+7A` ≤C | 下唇略上推、下巴略抬，眼皮略收，进门先看袖口再看人 | `He stands with his chin slightly raised, eyes half-lowered, looking at his own sleeve.`<br>`His chin lifts a fraction, his lower eyelids tighten, and his gaze moves from his sleeve to the room.` | `He glances at his sleeve, lifts his chin slightly and lets his gaze move over the room with narrowed lids.` | `下巴收`／袖口→众人 | 4≥C、12、大笑、弓背 |
| 30 | 杜将军·端严 | `7A+24A` ≤B | 下眼睑略收、唇轻闭，定点远看不眯眼，身形挺拔 | `He stands upright, shoulders level, gaze fixed into the distance, lips closed.` | `He holds his steady distant gaze, lower lids slightly tightened, lips closed; only the cloak edge stirs.` | `下巴收`／远处定点 | 眯眼、12、4≥C、多余手势 |
| 31 | 法本·从容 | `12A→24A` ≤B | 嘴角只起一点，随即收住，目光平缓落在来人身上 | `He stands facing the scholar, gaze calm, lips closed.`<br>`The corners of his lips lift barely, then settle; his gaze stays where it is.` | `He greets with the smallest lift at the corners of his lips, then settles his lips and keeps his gaze steady.` | `前倾`（半寸）／来人 | 12≥C、6≥B、25、合十过猛 |
| 32 | 欢郎·少年不好意思的笑 | `6A+12A→64` ≤C | 面颊轻提、嘴角略扬，仰头回望红娘一瞬即垂目，13 岁少年不做成缩小成人 | `He sits on the low stool, chin lifting toward the maid, lips closed.`<br>`His cheeks lift and the corners of his lips rise slightly, then his gaze drops for a beat.` | `He looks up at the maid with a shy, small smile, his cheeks lifting slightly, then lowers his gaze and presses his lips lightly.` | `下巴收`（仰头 15–20°）／红娘→衣襟 | 12≥D、25、僵笑、成人化表情 |
| 33 | 店小二·殷勤 | `6A+12A→25A` ≤C | 面颊略提、嘴角轻扬，侧身让路时双唇自然分开应声 | `He stands at the door, turned slightly toward the newcomer, hands lowered.`<br>`His cheeks lift, the corners of his lips rise a touch and his lips part to answer.` | `He turns a little, lifts the corners of his lips and answers with a short, ready phrase, never stepping into the scholar's path.` | `前倾`／来人 | 12≥D、点头哈腰过火、挡路 |
| 34 | 通用·欲言又止 | `25A→24B→64` ≤B | 唇微微张开又停住，眉心不动，视线短暂闪烁后落回手边 | `He stands with lips closed, gaze steady ahead.`<br>`His lips part a narrow line, press gently closed again, and his gaze drops a shade.` | `His lips part as if to speak, then press gently closed; his gaze drops for a beat and stays there.` | `呼吸停`／对方→手边 | 25 持续、15、手势抢话 |
| 35 | 通用·强装镇定 | `7A+24B` ≤B | 面部保持平静，下眼睑稍紧，唇轻压，手指慢慢收紧 | `His face is quiet, lips closed, gaze level.`<br>`His lower eyelids tighten a shade, his lips press lightly and his fingers close a little tighter.` | `He keeps his face quiet while his lower eyelids tighten and his lips press once; his fingers tighten slowly at his side.` | `攥紧`、`呼吸停`／平视 | 4≥C、5≥C、27、明显发抖 |
| 36 | 通用·下定决心 | `4A→24A→63` ≤B | 眉心微收，唇闭紧，头缓慢抬起，目光定住不再移开 | `He stands with his head slightly lowered, lips closed.`<br>`His brow draws slightly inward, his lips press firm and his gaze lifts to hold steady ahead.` | `His brow settles, his lips press closed, and he lifts his chin slowly, his gaze fixing ahead and staying there.` | `下巴收`／前方定点 | 4≥C、握拳、猛转身 |

---

## D. 三种提示词与两条产品线的写法规范

### D1 插入位置（不动 bright02 一字）
- **B2**：在对应 Beat 行下加 `表情锚：…`（七段语法）。
- **D3 P-A**：插在 `Mapping:` 之后、`Scene and light exactly as …` 之前，或直接用 `Moment:` 行承载**预备态**（≤B，一句，不写峰顶）；绝不加在 `global_style_head` 之后。
- **D3 P-B**：`Change only this:` 后只写**一处**表情/视线变化，句式 `Her/His + 部位 + verb + a fraction / once`，其余 `Everything else identical` 不动。
- **D3 P-C**：接在 `Static … locked camera, no move, no cut. X s.` 之后，写「起→峰→落」一拍；OS 镜结尾保留 `No one speaks.`；A1 说话镜不写口型细节（交干声驱动）。
- **H3**：表情/视线动作进 `integrated_multimodal_description` 或参考模式 `detailed_description`，带 `At 00:0X.XXX` 给节奏倾向；**呼吸短停/气息抖/衣料摩擦**进 `overall_soundscape`；`non_diegetic_music: N/A` 不动。

### D2 三条产品线
| 线 | 表情锚写法 |
|---|---|
| F1（首+尾+视频） | P-A 预备态 ≤B；P-B 落点/峰顶（≤C）；P-C 起→峰→落；首尾差分 RMSE ≤0.10 仍适用 |
| F2（仅首帧+视频） | P-A 预备态 ≤B；P-C 一拍起落，**无 P-B，不写峰顶特写** |
| A1（说话镜） | P-A 「开口前一刻：唇闭（或刚张口）、视线与机位对齐」；P-C 只写眉眼/头/身体承载，**不写台词原文与口型** |

---

## E. 角色表情天花板（接 A2；要改 A2 需用户明批）

| 角色 | 习惯动作 | 允许最高档 | 绝对禁现 | 身体承载偏好 |
|---|---|---|---|---|
| 崔莺莺 | 眼尾微垂、目光放低一线、手稳 | **B**（个别原著明写可报批 C） | 12≥C、6≥C、15≥C、25 持续、27、46、哭腔、甜笑露齿 | `手稳`、`呼吸停`、`气息抖`、`下巴收` |
| 红娘 | 眼神亮转得快、笑起来梨涡、捂嘴 | **C** | 12≥D 持续、27、46、9、僵笑、成人化 | `手掩下脸`、`前倾`、`头偏` |
| 张生 | 目光落定不飘、说话前先眨一次 | **B** | 5≥D、27、12≥C、4、瞪眼失态 | `手稳`（书卷）、`下巴收` |
| 老夫人 | 高眉峰+略垂眼睑=审视、平视不游移 | **B**（施压可 C） | 4≥D、5≥C、9、12≥B、26、拍案起身 | `手稳`（茶盏）、`下巴收` |
| 郑恒 | 眼神游移、说谎放慢语速、目光挪开半步 | **C** | 4≥D、15≥C、失态后退、大笑 | `手稳`、`头偏` |
| 杜将军 | 定点远看不眯眼、肩线平直 | **B** | 眯眼、12、4≥C、多余手势 | `下巴收` |

---

## F. 盲判与复盘

### F1 先看戏、再对表（四查）
1. **对不对**：主动作出现没？到档没？禁现偷跑没？
2. **稳不稳**：首帧 vs 2 s vs 4 s——脸/眉形被重绘没？起落连贯没？抽搐/眼神飘走/瞬移复位没？
3. **笑过头 / 苦相**：12 持续抬高＋6 跟随＋25 露齿 → 退回；15＋4 持续加深 → 苦相退回。
4. **身体一起演没**：手/肩/呼吸/重心是否承载；只动脸不动身体 → 记「表情悬空」。

**五项各 0–2（共 10，建议 ≥8 通过）**：动作正确｜强度正确｜时间正确｜稳定性｜人物一致性；遮挡记 `NA`，不记 0。**否决红线**：关键禁现偷跑、身份/五官破坏、文字水印、3D 白模墙或色码假人。

**失败四因归位（每笔返工必填一项）**：`角色图`（身份母版/参考图问题）｜`表情词`（过强/过弱/歧义/禁现偷跑）｜`镜头距离`（远景小脸读不出）｜`场景情绪`（光/调度/剧情状态与表情冲突）。

### F2 EP01 零成本纸面试点（5 镜，全部已有现成正文可对照）
| 镜 | 档 | 试点表情锚 |
|---|---|---|
| `S01-C01-P1` 老夫人抬眼（F1） | F1 | `24A→63｜手稳｜f96–120→120–144｜≤B｜禁 5≥C、12｜盏→镜头侧｜自叙落点` |
| `S01-C05-P1` 老夫人垂眼唇线收（F1） | F1 | `64+24A｜手稳、呼吸停｜f24–48→48–72｜≤B｜禁 15≥C、27｜盏→手｜气息一沉` |
| `S04-C10-P1` 张生目光落定（F1） | F1 | `45+5A→7A｜手稳｜f24–40 慢眨/40–96 定住｜≤B｜禁 5≥C、头转｜画右定点｜惊艳停步` |
| `S04-C18-P2` 莺莺临去秋波（F1，已有试镜成片基线） | F1 | `61小→51小→12A→64｜下巴收｜眼先于头 6–10f｜≤B｜禁 12≥C、6≥B、25、46｜侧后→收回｜临去回顾` |
| `S01-C03b-P1` 红娘＋欢郎叮咛（新设计） | F1 | 红娘 `6A+12A→25A｜前倾、手稳｜≤C｜禁 12≥D｜衣领→眼`；欢郎 `6A+12A→64｜下巴收｜≤C｜禁 12≥D、成人化` |

**有效性判据（零成本）**：给两版稿（旧形容词版 vs 新表情锚版）做**盲读**——只给 B2+D3 文本，让盲判者写出「这一镜脸该怎么动、身体怎么动、不能出现什么」，对比原稿意图的命中率与歧义数；命中率上升、歧义下降即系统纸面层成立。需额度时再挑 `S04-C18-P2` 做单变量 A/B（仅改表情段，机位/参考/风格锁全不动）。

---

## G. 落地件清单（最小侵入）

| 动作 | 文件 | 内容 |
|---|---|---|
| 新增 | `_ledger/reviews/raw_research_20261229_expression_system/SYSTEM_表情提示词系统_v1.md` | 三路裁定定稿 |
| 新增 | `…/CARD_表情提示词卡_v1.md` | 一页可用版（12＋4 码、七段语法、A–E 措辞、身体词表、盲判四查） |
| 新增 | `…/LIB_表情库_36条_v1.md` | 本文件 §C 全表，写稿直查 |
| 可选回写（草稿，不动 approved） | `EP01/drafts/B2_表演设计_v1.md`、`D3_提示词包_v1.md` 等 | 试点 5 镜加表情锚行与英文动作句；**需用户批准后执行** |
| **不动** | `00_全剧/approved/`、bright02 风格锁、正本锁 24 段、D3 双围栏、参考位分工、A2 人物文件 | 零改动 |

---

## H. 反对意见与风险（8 条）

1. **过机械风险**：七段语法若逐镜硬填，会把表演写成检查表。**缓解**：只在 5–8 个近景/特写写，其余镜沿用一句话动作；主 AU ≤3，身体承载可留空。
2. **闭源模型不按档位走**：`slight` 与 `barely perceptible` 在 H3/即梦上是否有稳定差异，**无公开对照证据**；A–E 目前是**内部记法与复盘刻度**，不是模型旋钮。**缓解**：不承诺降返工，先盲读＋小样本 A/B 验证。
3. **词表过拟合**：36 条覆盖不了 21 集全部情绪；**缓解**：把 B 语法与 C 库当「活文档」，新情境按同一 7 列登记，不临时口头改词。
4. **身体承载与白模/调度冲突**：P-A 若加了白模没有的手势，会违反「白模＝第一权威」与 B2「不新增原文没有的动作」。**缓解**：身体承载只从 A2 已写行为与 10 词受控表取，写前核对白模与道具。
5. **小脸/侧脸/遮挡不可判**：侧脸、背影、远景强行做表情锚与盲判会制造假失败；**缓解**：记 `NA`，不记 0，不打分。
6. **与戏曲身段的关系**：FACS 描述「脸怎么动」，不描述「秋波」的头眼异步与水袖节奏；**缓解**：时序段承担眼先于头，身体/水袖交给 B2 与 B3 调度，不硬塞进 AU。
7. **禁现清单膨胀**：每镜列 4–6 条禁现已很长，且负面词可能诱发模型（A2 折扇教训）。**缓解**：禁现写在 B2 内层，**绝不进 D3 送图串**；D3 只用肯定句动作，场景道具黑名单继续由 D3 原有分组黑名单管。
8. **知乎 60 条的诱惑**：60 条读起来很顺，容易整包复制进稿；**缓解**：只做「中文母稿校准＋身体承载＋失败四因」三项借鉴，高戏剧幅度条目（失控暴怒、崩溃大哭、冷笑反击、瞳孔微缩、脸色发白、被吓一跳、战斗前狠劲等）列为本剧禁用/降级，已在本表禁现列逐条锁住。
