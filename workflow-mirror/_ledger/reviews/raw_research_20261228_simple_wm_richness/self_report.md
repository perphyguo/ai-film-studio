# 总控独立研究报告 · 简单白模如何长出丰富画面细节

- 研究者：总控（未阅读 Codex / Gemini 本轮报告，独立成文）
- 日期：2026-12-28
- 范围：只读研究与提示词设计；本轮 0 生图、0 改稿、0 额度

## Q1 机制判断：不是白模给细节，是白模「让出」细节

别人用很简单的白模背景仍能出很多细节，本质是**条件通道分工**，不是那个白模建得多好：

| 信息类型 | 白模/灰模提供 | 文本 + 模型先验提供 |
|---|---|---|
| 空间比例、柱位、门洞、透视、机位、遮挡关系、人物接触与落点、主光方向 | **强条件**（必须给，低熵） | 不该自由发挥 |
| 木纹走向、朱漆剥落、砖缝、麻布织纹、衣领刺绣、发丝、包袱褶皱、光斑边缘、微阴影 | 主动留白（不给或中性灰） | **主来源**（高熵，文本只需点名） |

业界 ControlNet 白模转实拍的常用经验值可直接作为量化类比：Canny 权重 0.6–0.8、Depth 0.3–0.5；权重拉满画面僵硬死板，留有余量才有材质与光影的生成空间。我们用的 Nano Banana 3 虽不是 ControlNet，但「低熵几何锚 + 高熵文本外观」的分工逻辑一致。

**所以：是的，主要要在提示词上做文章，但「做文章」不是堆形容词，而是三件事：**
1. 把防守型否定句改成**可指认的物理事实肯定句**（「手工质感」→「壶身留一道拇指印」；「细节丰富」→「攒边牙板、麻布系带、白梨花簇」）；
2. 明确**哪些块允许模型生长、哪些块锁死**，并让每条例外都有归属对象；
3. 让细节**有因果**（服务动作与光线），而不是随机撒道具。

本项目自己的 A/B 已给出硬证据：A 组只有 2 张参考图、白模细节为 0，仅改肯定句互动 Prompt 就拿到「生活细节 5/5、总分 24/25」；C 组额外加一张服装织纹细节裁片，相对 B 组「姿态生动 + 生活细节」增益 **0**。说明我们过往「细节不够」的主要瓶颈不是缺几何、也不是缺细节参考图，而是**提示词把词元预算花在了防守上，且没有点名具体可生成的物理细节**。C 组之所以零增益，是因为细节图带来的构图/分布熵抵消了它补充的纹理信息，而模型本来就具备唐风服饰材质先验。

## Q2 提示词工程：细节层模块（可直接拼入 A/D 组 BODY）

保持现有 `REFERENCE ROLES` + `BODY` + `style_lock` 骨架不变，只在 `FRAMING LOCK` 之后插入一段约 550–700 字符的 **DETAIL GROWTH** 肯定句层，并把末尾 `VISIBLE HARD RULES` 压缩到约 400–500 字符。

### 分层词库（每类 1–2 句，中英对照）

**① 织物与工艺细节（绑定已有人物服饰，不新增服装件）**
- 红娘珊瑚橘短袄的领缘刺绣以细密平针沿交领走向排布，袖口有轻微自然垂坠与折痕，腰带系结处布面微微起皱。
  `Fine flat-stitch embroidery follows the crossed collar of Hongniang's coral-orange jacket; the cuffs hang with soft natural drape and creases, and the sash knot gathers faint fabric wrinkles.`
- 欢郎竹青短褐的深青滚边在肩线处略经磨软，窄袖口露出一线素白中衣。
  `The dark teal piping on Huanlang's bamboo-green robe is slightly softened at the shoulder seam, with a hairline of plain ivory inner sleeve showing at the narrow cuff.`

**② 中尺度道具与手作痕迹（只补白模已摆的 3 件，不新增大件）**
- 矮木凳为攒边牙板结构，木纹顺长轴延伸，凳面边缘有经年摩挲的温润包浆，四脚紧贴方石砖并压出窄而实的接触影。
  `The low wooden stool shows mortised apron joinery and grain running along each member's long axis, a softly burnished edge from years of use, and four feet seated squarely on the stone slabs with tight contact shadows.`
- 麻布包袱以粗织亚麻扎紧，绳结松紧不一、布角有压折；白梨花枝花簇疏密不均，一两瓣微垂。
  `The linen bundle is tied in coarse woven flax with an uneven knot and pressed corner folds; the white pear blossom sprig has irregular clusters and one or two drooping petals.`

**③ 建筑表面与岁月痕迹（只在锚已有的柱、砖、门槛上长，绝不新增构件）**
- 朱漆廊柱可见极细的竖向木纹与下缘轻微磨损，柱脚石础边缘有薄灰与浅色水痕，但不斑驳、不剥落成大块。
  `The vermilion columns carry faint vertical grain and subtle wear near the base, with a whisper of dust and pale water mark at the stone plinth edges, never heavy peeling.`
- 方石砖缝隙深浅不一，砖面有细微石粒质感与晨光擦过形成的柔和明暗边，不出现反光镜面。
  `The pale square stone slabs show slightly uneven mortar lines and fine mineral grain, with soft grazing-light edges along the seams and no mirror-like sheen.`

**④ 光学微层次与景深（把场景事实表的光向变成细节生成器）**
- 左上单束晨光擦过柱身与衣领刺绣形成细窄高光，柱影、凳脚影、鞋底影与手指接触影统一向右下延伸，透明暖灰不压黑。
  `One warm morning sun from upper left grazes the column and collar embroidery with narrow highlights; column, stool-foot, shoe and fingertip contact shadows all fall consistently to the lower right in transparent warm gray.`
- 前景朱柱保留极浅的景深虚化以拉开纵深，人物手部与面部保持实焦。
  `The foreground vermilion column carries only a very shallow depth-of-field softening for depth, while hands and faces stay in crisp focus.`

**⑤ 约束与收尾（把硬规则从 >60% 压到 ≤12%）**
- 位置：放在最后一段，先写 1 句 `KEEP CLAUSE`（Nano Banana 3 官方推荐写法）：
  `Keep the corridor columns, doorway, square stone paving, camera axis, two-figure interaction and upper-left morning light identical to Image 1.`
- 再列 5–8 条真正会串场的高危禁止项（金黄垂幔 / 四扇花鸟屏风 / 条纹地毡 / 土红墙裙 / 茶桌青瓷盏 / 额外门窗格窗 / 文字水印 / 3D 灰塑质感）。其余旧黑名单全部删除。

### 词元与顺序排布（针对 4600–5000 字符 prompt）
1. `REFERENCE ROLES`（约 600 字符）：逐张职责 + 禁止继承项，明确「建筑光向 > 事实表风格锁 > 身份服色 > 文字负责瞬间与动作」。
2. `SCENE + INTERACTION`（约 1200 字符）：肯定句主体与精确接触、人物视线闭环。
3. `FRAMING LOCK`（约 500 字符）：16:9 / 28mm / 光向 / 门内空 / 两人。
4. **`DETAIL GROWTH`（新增约 650 字符）**：按「人物织物 → 接触道具 → 既有建筑表面 → 光学微影」排列；每条必须绑定一个已存在的具体对象。
5. `KEEP CLAUSE + 精简硬禁`（约 450 字符）。
6. `Moment` 一句话情境 + `style_lock`。

## Q3 简单白模的最低充分条件（三栏清单）

| 白模必须给（不可交给文本） | 可以留白（交给文本生长） | 绝不能由白模自造 |
|---|---|---|
| 近柱位置与粗细、门洞位置、廊道纵深与消失点、方砖铺装边界 | 木纹方向、漆面磨损、砖缝深浅与石粒 | 右侧大格窗、额外开间、檐下挂落 |
| 两人的相对位置、身高差、前倾角度、手—肩/衣领接触点、坐凳与臀腿接触 | 刺绣针法、袖口折痕、发丝、系带松紧 | 垂幔、四扇屏风、条纹地毡、土红墙裙 |
| 矮木凳、麻布包袱、白梨花枝 3 件的轮廓、比例与落地点 | 攒边牙板细部、麻布织纹、花瓣疏密 | 茶桌、青瓷盏、蜡烛、额外人物 |
| 单主光方向与投影落向、前景纵深分层 | 阴影边缘柔度、接触影浓度、柱面极浅景深 | 自造建筑构件（B/C 组扣分根因） |

一句话：**白模给「骨架 + 接触 + 光向」，纹理/工艺/生活痕迹/微光学全部留白**；白模越只做这三件事，文本越容易长出丰富细节，且越不容易引入建筑串场。

## Q4 最小验证设计（1–2 张新图，统一 API）

- **E 组（1 张，核心对照）**：与已定型 D 组**完全同输入**（`WM2_C03b_P1_25D_hybrid_matchanchor.png` + `联卡_红娘_欢郎_v1.jpg`，2 图），仅把 Q2 的 `DETAIL GROWTH` + `KEEP CLAUSE + 精简硬禁` 换入 prompt；同 `gemini-nano-banana-3`、16:9、1K、`HIGH`，不混通道。
- **F 组（可选第 2 张）**：`CROP-S01-Corridor_clean_v2.jpg` + 联卡（A 组输入）+ 同一 `DETAIL GROWTH`，验证「连 2.5D 都不用、纯简单白模/实景锚 + 强化细节提示词」能到多少分。
- **变量控制**：参考图、图数、displayName 绑定、主体互动句、光向、评分表全部不变；只变细节层与黑名单长度。
- **判据**（沿用 25 分表）：
  - E ≥ 25 且一致性 5、0 否决红线 → 采纳为 D 的提示词升级版（不新增参考图、不增额度）；
  - E = 24 且仅因身份稳定扣 1（非一致性/建筑串场）→ 与 D 合并取长；
  - E 任一项一致性 < 5 或出现新建筑构件/灰塑泄漏 → 否决该细节层，逐类回退（先回退建筑表面类，再回退道具类）。
  - F 若 ≥ 24 且细节 5 → 证明「简单白模背景 + 提示词」即可满足生产，不必为细节升级 WM2/2.5D。

## Q5 风险与防御

| 翻车模式 | 触发原因 | 防御 |
|---|---|---|
| 细节堆砌压过叙事 | 细节句多于主体句、每类写 4–5 句 | 每类 ≤2 句、总增 ≤700 字符、保留 320×180 静音缩略判据 |
| 建筑串场（新增格窗/垂幔） | 细节句出现「窗棂/帷幔/屏风」泛词 | 建筑细节句只许指向锚已有的柱/砖/门槛，末尾 KEEP CLAUSE 点名锁定 |
| 时代错置（蕾丝、纽扣、皮革、玻璃） | 用现代材质形容词 | 只用麻、丝、木、漆、石、竹、棉；工艺词限平针/滚边/攒边/系带 |
| 光向细节自相矛盾 | 写了「边缘高光」却未点名左上单光源 | 光学句统一带 `upper-left sun → lower-right transparent warm-gray shadow` |
| 灰塑/塑料质感泄漏 | 白模灰度被当成材质而非布局 | `REFERENCE ROLES` 明确「treat grey clay as neutral blocking only」+ 硬禁末条 |
| 4 图细节裁片零增益 | 裁片含布局/姿态熵，与文字先验抵消 | 不增加参考图；细节优先用肯定句点名，避免把 C 组已证零增益的做法扩大 |

## 结论
**提示词是主杠杆，且是性价比最高的杠杆**：A 组 24/25 已证明「2 图 + 对肯定句」就够生动有细节；补一段「绑定既有对象、服务动作与光线、每类 ≤2 句」的 `DETAIL GROWTH` 层并压缩黑名单，是有明确物理依据、可单变量验证的下一步。简单白模只要守住「骨架 + 接触 + 光向」三件事，其余完全可以让文本与模型先验去长。
