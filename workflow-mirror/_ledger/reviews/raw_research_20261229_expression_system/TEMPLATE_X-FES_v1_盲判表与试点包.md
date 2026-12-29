# X-FES v1 成稿模板与 EP01 五镜纸面试点包

> 随 `SOP_X-FES_v1_表情提示词与表演控制系统.md`（2026-12-29）；`approved_by: null`，不改 `approved/`、不改风格锁。
> 用法：① B2 表情锚按「模板 1」追加在关键 Beat 下；② D3 只把「模板 2」的表情句**嵌入既有正文对应位置**，`global_style_head/tail` 与双围栏逐字不动；③ 盲判直接复制「模板 3」；④ 五镜纸面试点按文末表执行（0 积分、0 生图）。

---

## 一、B2 表情锚追加段（以 EP01 `S04-C18-P2` 为例，Gemini 成稿）

```markdown
## 3 关键近景 / 特写表情锚（仅限近景/特写；AU 码仅限本表与盲判，严禁入 D3 提示词）

| 片段号 | 角色 | 档位 | 四轨并行与表情锚（剧目状态｜主动作｜身体承载｜视线目标｜24fps时序｜上限｜禁现｜遮挡与附加） | B2 中文母稿（D3 直抄源） |
|---|---|---|---|---|
| S04-C18-P2 | 崔莺莺 | F1/A0 | `[Y01·临去秋波]`｜主动作：`61小→51小→12A→64`｜身段：步未停、肩不晃、手稳执花枝、步摇轻摆落定｜视线：廊角→画左外（张生）→地面｜时序：f0–23 走/24–47 眼先转/48–71 头微回停/72–107 唇痕即收垂目（4.5s/108f）｜上限：`≤B`｜禁现：`12≥C、6≥B、25露齿、46单眼眨、停步正面直视`｜遮挡/附加：无遮挡 | 她脚步未停，眼珠先向左寻到他，头随后只转过一点，目光停了短短一瞬，嘴角似有若无地动了一下，便垂眼继续走。 |
```



### B2 通用插入行与四列表实例（Codex G3）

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


---

## 二、D3 表情段成稿（EP01 `S04-C18-P2` 四段示范，Gemini 成稿）

*仅展示表情相关段落与完整嵌位写法；实际制作须放回该镜既有场景正文，不得独立替代完整 P-A。*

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



### 围栏外审核块 ＋ 围栏内可见动作（Codex G4：EP01 S04-C10-P1 示范）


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


---

## 三、独立表情盲判表（直接粘贴进各 EP 盲判单）

```markdown
### 表情盲判记录单（片段：________｜角色：________｜产线：F1 / F2 / A1｜条目：____）

- **第一轮·静音无表盲看戏（1 句）**：________________________________________________
- **第二轮·6 维打分**（0=不合格 / 1=偏差 / 2=精准 / `NA`=遮挡或静帧不适用）：
  - [ ] 目标动作到位：___｜[ ] 强度守档：___｜[ ] 禁现守界：___
  - [ ] 时序与稳定性：___｜[ ] 身体承载与视线：___｜[ ] 身份锚与妆面稳定：___
  - **有效得分率**：___ / ___ ＝ ___%（≥80% 且 0 红线＝PASS）
- **否决红线核查（有勾选即 FAIL）**：
  - [ ] 甜笑/苦相越界　[ ] 关键禁现偷跑　[ ] 身份漂移/痣疤丢失
  - [ ] A0 镜乱动嘴 / A1 错口　[ ] 眼神穿帮看镜　[ ] 新增遮挡或违背 bright02 风格锁
  - [ ] 关键反应早于触发事件　[ ] F1 尾帧出现第二项未授权变化
- **失败七因归位（仅 FAIL 时勾 1 项主因，一次只改一项）**：
  - [ ] `E-1` 角色图/底图（首帧给满/尾帧超差） → 退回 D1
  - [ ] `E-2` 表情词（副词过演/粉红大象/多拍打架） → 退回 D3
  - [ ] `E-3` 景别/遮挡（脸太小/侧脸/遮挡过重） → 退回 B7/D2 改大动作
  - [ ] `E-4` 场景情绪/声画冲突（抢光色/A1 下脸冲突） → 清洗氛围词或释放 A1 下脸
  - [ ] `E-5` 时序/相位（首帧演完/次序反/尾态错） → 修 P-A/P-B/P-C 相位；上游冲突报 D2
  - [ ] `E-6` 身体承载（手脸打架/与白模冲突/新增动作） → 核对 A3/B7/白模并删无依据句
  - [ ] `E-7` 通道能力（时长/干声/参考不符） → 退回 D4 通道选型
```

---

## EP01 五镜零成本纸面试点执行表（详见 SOP §7）

| 镜 | 产品线 | 表情锚要点 | 附带登记的上游冲突（交 D2 裁定，表情系统不改） |
|---|---|---|---|
| `S01-C01-P1` 老夫人放盏抬眼 | F1/A0 | 先放盏→微抬颌→平视不游移，`≤B` | — |
| `S01-C05-P1` 老夫人垂眼沉气 | F1/A0 | `64+24A｜手稳、呼吸停｜≤B｜禁 15≥C、27` | D2 与重构包同时要求「眼睑更低＋唇线收」，与 F1 单变化冲突 |
| `S04-C10-P1` 张生看呆 | F1/A0 | `45×1→定视｜手稳｜≤B｜禁 5≥C、二次眨眼` | P-B 闭唇 vs P-C 片尾张唇 |
| `S04-C18-P2` 莺莺临去秋波 | F1/A0 | `61小→51小→12A→64｜眼先于头 6–10f｜≤B` | D2 尾帧「落到张生」vs 出切「收回目光」 |
| `S01-C03-P1` 老夫人说话 | A1/F2 | 上脸归锚、下脸归干声 | 3 s 段不在 H3 4–15 s 规格内 |

**判据（0 积分约 45 分钟）**：旧稿对照组 vs X-FES 实验组（只改表情句）匿名交独立复核 → ①形容词/黑名单词漏网 ②缺禁现或首帧越档 ③缺视线/头眼先后/身体承载 ④违反 bright02/双围栏/A1 下脸让渡 **全部归零**；⑤ 读英文反推表演一致率 **5/5**；每镜新增英文 **≤260 字符**；**无来源动作 0、AU 编号进围栏 0、既有文本矛盾全登记**。通过只证明描述一致性提升，不证明生成端效果。
