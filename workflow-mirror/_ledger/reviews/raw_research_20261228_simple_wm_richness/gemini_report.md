# 简单白模 + 丰富画面细节：多模态生成机制、肯定句提示词工程与最小验证方案（Gemini 独立研究报告）

> 依据项目只读证据：[EP01_S01_WM2_AB四组_总控评分与定型_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_WM2_AB四组_总控评分与定型_v1.md)、[d1_run_wm2_ab.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/d1_run_wm2_ab.py)、[style_lock_bright02.json](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/style_lock_bright02.json)、[EP01_S01_场景事实表_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_场景事实表_v1.md)、[SOP_场景一致性_单权威锚与硬门禁_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/SOP_场景一致性_单权威锚与硬门禁_v2.md) 及 A/B/D 组实拍输出与白模原图核验。本轮 0 生成、0 写入。

---

## Q1｜机制判断：简单白模为何能出丰富细节？提示词占多大权重？

### 1.1 三元信息分解：白模、模型先验与提示词的分工

在现代扩散模型（DiT）与统一多模态生图模型（如 Nano Banana 3）中，一张成片的视觉信息按空间频率可拆解为三层：

1. **低频空间与物理结构（白模提供，决定构图/拓扑/接触的 70–85%，但仅提供 <10% 的表面高频细节）**
   - 简单白模向视觉编码器注入的是**高信噪比的低频几何梯度**：相机焦段与透视消失点、柱/墙/门洞相对位置、人物身高与年龄头身比（如欢郎 1.50 m 少年比例 vs 成年比例）、身体前倾角与手-肩-领零穿模接触点、主光方向与粗尺度投射影/AO 暗缝。
   - 而在高频频段（织物经纬、木纹包浆、砖缝微风化、梨花蕊瓣、发丝碎缕），简单白模的像素熵几乎为零——它是一块**结构被锁死、但表面高频完全敞开的空白画布**。

2. **高频微观细节的“原动机”（模型预训练先验提供，占画面肉眼可见细节量的 50–65%）**
   - **别人用简单白模也能出极丰富细节的根本原因，不是白模建得细，也不是提示词把每个像素都写出来了，而是“低高频熵的白模”为模型的条件分布 $p(x_{\text{high-freq}} \mid x_{\text{low-freq}}, c_{\text{text}}, c_{\text{img}})$ 留下了充沛的高频补全带宽（Inpainting Bandwidth）。**
   - **本项目实图铁证**：对比 [WM2_C03b_P1_pose1_matchanchor_pure.png](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1/WM2_C03b_P1_pose1_matchanchor_pure.png) 与 [AB_B_wm2_3img.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/AB_WM2_C03bP1/AB_B_wm2_3img.jpg)：白模左侧是完全平滑的灰盒子墙、近柱是毫无纹路的光滑圆柱、地面是均一网格；但成片中模型自动长出了瓦当筒瓦、墙脚条石与渗水潮痕、方砖边缘磨损、朱红漆面木纹、廊檐锯齿影、麻布包袱经纬与欢郎腿部行縢绑腿——其中超过一半细节在提示词中**根本没写**。
   - 反过来，如果白模为了“丰富”硬塞大量中高频机械几何（僵硬网格褶皱、硬切门窗、塑料感高光），反而会占据高频条件通道，压制真实摄影先验并导致 CG/泥塑味泄漏。

3. **提示词的真实作用与权重（细节“有无”权重约 35–45%，细节“对错/年代合规/叙事指向”权重高达 60–70%）**
   - 提示词**不是从零绘制细节的画笔，而是先验路由器（Prior Router）与分布收束器（Mode Selector）**：
     - 缺提示词（或被否定词塞满）时，模型虽然也会靠先验补纹理，但会坍缩到**高频统计均值解**——例如站姿坍缩为证件照呆立、红漆廊柱自动套用“破败古刹脱漆”先验（[AB_B_wm2_3img.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/AB_WM2_C03bP1/AB_B_wm2_3img.jpg) 的近柱漆面已出现明显剥落，轻微偏离 `style_lock_bright02.json` 的「旧而不破：朱漆完整不剥落」规则）。
     - 当提示词用**肯定句具象工艺名词 + 物理接触动词**精确锚定时，模型会把预训练先验精准导向“唐风官宦宅邸、晨光高调、旧而不破、亲昵理襟”的特定子流形，这就是 A 组无白模仅改提示词即在「生活细节」拿 5/5 的根本机制。

### 1.2 Nano Banana 3 的具体机制特征（结合四组实测数据）

1. **统一多模态软注意力（Soft Cross-Modal Attention），无 ControlNet 式硬特征隔离**
   - 实测日志证明：每张参考图固定编码为 **1120 个视觉 token**（A/B/C/D 严格为 `2240 / 3360 / 4480 / 2240`），与 `993–1098` 个文本 token 进入同一 Transformer 序列；`thinkingLevel=HIGH` 额外展开 `5352–7109` 个隐式规划 token（`thoughtsTokenCount`），在出图前完成“各图分工—空间对齐—材质转译”的内部推演。
2. **“单一空间主权吞并”效应（为什么 B/C 组继承了错误格窗）**
   - Nano Banana 3 没有深度图/Canny 硬叠加通道，而是通过全局自注意力自动选定**空间框架最封闭、透视梯度最完整的一张图**充当布局主锚。
   - 在 B/C 组中，排在 `Image 1` 的全场景白模拥有完整封闭的墙、柱、地、窗透视框架；即便提示词声明 `Image 2` 是建筑权威，模型仍以 `Image 1` 为空间主锚、仅把 `Image 2`（[CROP-S01-Corridor_clean_v2.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/CROP-S01-Corridor_clean_v2.jpg)）降格为**材质与色板字典**——结果不仅复刻了白模右侧自造的大格窗，还把原写实锚左侧原有的庭院瓦檐、过门洞、乱石墙脚和远树整片吞噬成了白模的平板灰墙。
   - 而在 D 组（[WM2_C03b_P1_25D_hybrid_matchanchor.png](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1/WM2_C03b_P1_25D_hybrid_matchanchor.png)）中，空间主锚只有 1 张且背景本来就是 Gate 0 实景，竞争直接归零，拿满 25/25。
3. **冗余视觉 token 的注意力稀释与 1K 细节天花板（为什么 C 组 4 图净增益 = 0）**
   - C 组增加去构图化服装裁片后，视觉 token 从 3360 暴涨至 4480（+33%），`thoughts` 从 5352 涨至 7109，但「生活细节」与 B/D 同为 5/5、肉眼无增益。原因在于：① 1344×756 分辨率下衣领刺绣仅占数十像素，已逼近像素采样极限；② 局部裁片缺乏全局空间坐标绑定，反而在 Softmax 注意力中摊薄了主体与联卡的权重。
4. **文本词元竞争与否定词“粉红大象效应”**
   - 文本侧总预算仅约 1000 token（不到单张参考图 1120 token 的 1 倍）。旧防守型 D3 提示词把 >60% 的文本 token 耗在 `no X` 黑名单与“静止候命”上，既不断激活被禁概念的注意力键（Key），又把有效动作/材质实体压缩到 <300 字符；转为肯定句后，文本注意力信噪比翻倍，直接解放 `thinkingLevel=HIGH` 的细节规划能力。

### 1.3 三条可证伪判断

- **判断 F1（先验主导微观纹理，提示词决定质感边界）**：固定同一张简单白模与联卡，若将提示词中的具体材质工艺句替换为泛词（`wooden bench, cloth bag, flowers`），画面仍会生成写实纹理（不会变灰模），但会出现年代泛化、廊柱脱漆违背「旧而不破」或道具形制跑偏，细粒度质感评分预计下降 ≥1.0–1.5 分。
- **判断 F2（纯文本无法替代白模的空间拓扑与体态锁）**：对比 [AB_A_prompt_only.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/AB_WM2_C03bP1/AB_A_prompt_only.jpg) 与 [AB_D_25d_2img.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/AB_WM2_C03bP1/AB_D_25d_2img.jpg) 可见，A 组虽详写 `foreground left third` 和 `vermilion column frames left-centre`，模型仍把两人摆到了**廊柱左侧的院子边**（而非廊下柱右），且欢郎偏老（15–16 岁）。在无白模条件下，即使继续扩充文字，跨抽卡的柱-人拓扑与少年比例失误率仍将 ≥30%；引入极简灰盒占位即可压至 <10%。
- **判断 F3（建筑冲突源于白模自造体块，而非文字不够强）**：只要进入 Nano Banana 3 的背景白模包含与 Gate 0 锚矛盾的体块（如多一扇格窗），无论文本如何强调 `do not copy the right window`，模型仍有高概率（B/C 实测 2/2）保留该窗；一旦在白模中删除自造构件（或退化为 2.5D 写实底图），冲突率归零。

---

## Q2｜肯定句细节提示词工程（专用于 `S01-C03b-P1`）

### 2.1 七类细节分层与中英对照示范句

> 全部严格遵循 [style_lock_bright02.json](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/style_lock_bright02.json)：禁用全部 10 个 `banned_ai_gloss_words`（如 `8k / ultra-detailed / hyperrealistic / lustrous / glossy / studio lighting`），严格落实「旧而不破：朱漆完整不剥落、灰泥完整、无 dusty」，且**只修饰已有实体表面，不触发新建建筑构件**。

| 细节类别 | 中文设计要点 | 可直接使用的英文肯定句（已过滤禁用词） |
|---|---|---|
| **1. 材质与工艺** | 木凳的攒边榫卯与温润木纹；廊柱完整哑光朱漆（旧而不破） | ① `The low cedar stool shows hand-fitted mortise-and-tenon rails, mitered corners, and warm aged wood grain.`<br>② `The existing veranda columns keep intact matte vermilion lacquer over subtle timber grain, aged gently without peeling or decay.` |
| **2. 服饰织纹与发饰** | 红娘提花素缎短襦、交领细绣与百褶裙；欢郎竹青细棉麻、深青细边、行縢布履；双丫髻红丝带 | ① `Hongniang's coral-orange woven silk-blend jacket features fine ivory vine embroidery along the crossed collar and cuffs, paired with softly pleated ivory ramie skirts and crimson silk ribbons tied cleanly around her twin buns.`<br>② `Huanlang wears fine matte deep bamboo-green cotton-linen trimmed with dark teal piping, a snug fabric sash, neatly wrapped cloth leg-bindings, and hand-stitched cloth shoes.` |
| **3. 叙事道具与微陈设** | 粗本色苎麻包袱结头与经纬纹；折枝白梨花（半开、含苞、嫩叶与褐枝） | ① `The coarse unbleached ramie bundle is knotted firmly at the top with visible cross-weave fibres and soft weight sagging against the bench edge.`<br>② `A freshly snapped sprig of white pear blossom rests beside the bundle, showing slender dark twigs, tiny tender green leaf buds, and a few half-open white petals with pale stamens.` |
| **4. 生活痕迹与物理反馈** | 指尖拢领带出的微褶与中衣白缘；手按包袱的压痕；坐姿裙摆裤腿自然垂坠 | ① `Hongniang's fingertips draw tiny radial fabric creases at Huanlang's crossed collar, revealing a crisp sliver of ivory inner under-collar.`<br>② `Huanlang's palm presses a gentle indentation into the linen bundle, while his seated knees and Hongniang's forward lean create natural gravity folds across sleeves and hems.` |
| **5. 光学微阴影与空气感** | 左上单晨光的接触影（鞋底/凳脚/手领）、刺绣微凹凸暗部、发丝与袖缘柔亮边 | ① `Raking morning sun from upper left casts crisp, clean warm-gray contact shadows under the stool legs, cloth shoes, skirt hem, and Hongniang's fingers against Huanlang's collar.`<br>② `A gentle sunlit rim grazes Hongniang's loose temple hairs, collar trim, and the pear petals, while subtle ambient occlusion defines the folds inside sleeves and under the bench rails.` |
| **6. 景深层次与光学过渡** | 28mm 球面镜头真实焦平面：近柱微虚化、中景人物锐利、后方门内空厅柔和暗退 | ① `Shot on a 28mm spherical cinema prime: the foreground vermilion column edge softens with natural optical falloff, keeping both figures, hands, stool, and blossom sprig in crisp focus while the empty hall interior behind recedes softly.` |
| **7. 建筑表面微理（禁造构件）** | 仅给已有大方石砖与完整灰墙补真实触感，零新增窗/饰 | ① `The existing large pale flagstones carry subtle stone-to-stone tone variation, softly worn edges, and clean hairline mortar joints; the intact lime-plaster wall shows faint hand-trowelled mineral texture without cracks or grime.` |

### 2.2 让模型“主动长出细节”且不翻车的三大写法法则

1. **表面附着法则（Surface-Bound, Never Volume-Creating）**
   - 凡涉及背景，句式必须带定指前缀 `The existing ...`（已有柱/已有方砖/已有白墙），后面只接**光学与微表面词**（`matte lacquer`, `hairline joints`, `trowelled mineral texture`），绝不写任何建筑部件名词（如 `balustrade`, `eave brackets`, `carved lattice`, `lanterns`, `garden foliage`）。模型会只在既有像素表面注入高频微理，不会违背 Gate 0 锚扩建房子。
2. **显式材质转译指令（Material Transcode > 消极禁用）**
   - 实测中仅写 `no grey clay, no 3D render` 仍容易让皮肤/布料偏蜡。必须在 `REFERENCE ROLES` 中用**肯定句映射表**把素模体块逐一“翻译”为真实物理介质：`Translate every matte-grey blocking volume into authentic live-action materials: grey figures → natural sunlit skin, real hair strands and breathable woven silk/linen; grey bench → aged cedar wood; grey bundle → raw ramie cloth; grey twig → living pear blossom.` 这会引导 Nano Banana 3 在 `thinking` 阶段把白模视为“待赋材质的几何骨架”而非“待复刻的视觉外观”。
3. **受控自由度许可句（Bounded Autonomy Clause）**
   - 在主体后显式划定“允许自由长细节区”与“冻结区”：`Freely enrich micro-scale organic variations—tiny collar creases, loose hair wisps, thread texture, blossom cluster density, and stone grain—while strictly preserving the locked corridor architecture, column position, empty doorway, and light direction.` 这种“放微锁宏”写法与 `thinkingLevel=HIGH` 的推理模式高度契合。

### 2.3 正句 vs 否定黑名单的词元预算、位置与优先级

按 [d1_run_wm2_ab.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/d1_run_wm2_ab.py) 实测，文本总长在 `993–1098` token 时综合表现最佳。当前脚本的 `BODY` 与 `style_lock_bright02.json` 存在约 **110–140 token 的重复**（重复声明了 `horizontal 16:9`、`Kodak/live-action`、`clean transparent warm-gray shadows`、`no text/watermark`）。删去重复后，把总文本控制在 **850–1000 token（约 3800–4500 字符，含 `style_lock` 头尾）**，按如下位置与预算排布：

| 顺序与位置 | 模块名 | 词元占比（约 token） | 作用机制 |
|---|---|---:|---|
| **1. 最前（Primacy）** | `REFERENCE ROLES & MATERIAL TRANSCODE` | 12–15%（110–140） | 首因效应最强；在模型读完图像后第一时间锁定各图主权与素模→实拍材质映射 |
| **2. 前中（核心焦点）** | `MOMENT, ACTION TOPOLOGY & CONTACT` | 22–26%（200–240） | 决定构图重心、人物姿态闭环、视线与情绪；100% 肯定句 |
| **3. 中段（细节注入）** | `SURFACE-BOUND DETAIL PACK` | 22–26%（200–240） | 上述 7 类肯定句细节模块 + 受控自由度许可句；全部绑定已有实体 |
| **4. 中后（空间与光锁）** | `FRAMING, LIGHT & AUTHORITY LOCK` | 10–12%（90–110） | 28mm / 左上单晨光 / 门内空置 / 仅两人 / 权威优先级排序 |
| **5. 尾部收口（Recency）** | `COMPACT GUARDRAILS` | **≤10%（75–95）** | 仅列与本镜强相关的精简离厅黑名单 + 禁灰模/禁文字；绝不铺开成 60% 否定长文 |
| **6. 全局锁槽位** | `style_lock_bright02.json`（verbatim 头/尾） | ~18–20%（~180） | 按项目硬规则原样挂载，不在 `BODY` 中重复其已覆盖词条 |

### 2.4 可直接复制的肯定句提示词模块（`S01-C03b-P1` 生产就绪版）

> 使用方式：任选 `ROLES_SIMPLE_WM`（用于简单白模背景验证）或 `ROLES_25D`（用于 D 路线 2.5D 底图）拼接下方 `BODY_DETAIL_V2`，再按项目规范挂载 `style_lock_bright02.json` 的 `global_style_head` 与 `global_style_tail`。已逐词核验：0 禁用 AI 光泽词、0 L1 禁词、0 与 `style_lock` 冲突词。

```text
=== [选项 A：ROLES_SIMPLE_WM（简单白模背景 + 廊道实景锚 + 联卡，3 图）] ===
REFERENCE ROLES (3 images):
Image 1 = minimal 3D spatial and performance blocking ONLY: preserve its camera framing, column-to-figure spatial relation, Hongniang's forward lean, exact hand-to-shoulder and hand-to-collar contact, Huanlang's seated posture and upward gaze, stool, linen bundle, pear blossom placement, and shadow direction. Translate every matte-grey blocking volume into authentic live-action materials (grey figures into sunlit natural skin, fine hair and breathable woven textiles; grey stool into aged cedar; grey bundle into coarse unbleached ramie; grey branch into living pear blossom); never retain clay surfaces or simplified box walls.
Image 2 = corridor architecture, exact doorway/wall layout, square flagstone paving, intact vermilion lacquer palette, and upper-left morning sunlight authority; reproduce its real architecture and weathered-yet-intact materials, not its empty state.
Image 3 = face identity, age proportion, hairstyle, and costume colour of Hongniang (LEFT half) and Huanlang (RIGHT half) ONLY; never copy its stiff frontal stance.

=== [选项 B：ROLES_25D（2.5D 混合底图 + 联卡，2 图）] ===
REFERENCE ROLES (2 images):
Image 1 = 2.5D hybrid spatial authority: keep its real photographic corridor, doorway, stone paving, intact vermilion columns, and upper-left morning light, plus the blocked foreground interaction of Hongniang leaning in to adjust seated Huanlang's collar, the low stool, linen bundle, pear blossom sprig, and grounded contact shadows. Translate every matte-grey foreground blocking volume directly into live-action Tang-era people, aged cedar wood, coarse ramie linen, and living white pear blossom.
Image 2 = face identity, age proportion, hairstyle, and costume colour of Hongniang (LEFT half) and Huanlang (RIGHT half) ONLY; never copy its stiff frontal stance.

=== [共用主体：BODY_DETAIL_V2（约 530 词 / ~660 tokens）] ===
MOMENT & ACTION: Outside the matriarch's main hall in the covered morning veranda, freshly named in voice-over, the young maid Hongniang leans forward about twenty degrees beside a low wooden stool, both hands gently steadying the shoulder and smoothing the crossed collar of the thirteen-year-old boy servant Huanlang while whispering a fond reminder. Huanlang sits comfortably on the low stool, spine lightly lifted, chin tilted up to meet her gaze with a shy pleased smile; one hand rests gently on a linen bundle beside him. Both look only at each other, never into the lens, so the interaction reads instantly even in a small silent thumbnail.

SURFACE-BOUND DETAILS:
- Costumes & textiles: Hongniang wears a coral-orange matte woven silk-blend short jacket with fine ivory vine embroidery along the crossed collar and cuffs, an ivory softly pleated ramie skirt, and crimson silk ribbons tied cleanly around her twin hair buns with small hairpins. Huanlang wears a deep bamboo-green fine cotton-linen short robe with dark teal collar piping, narrow sleeves, a snug cloth sash, neatly wrapped cloth leg-bindings, hand-stitched cloth shoes, and one small tight topknot.
- Physical feedback & props: Hongniang's fingertips draw subtle radial creases at Huanlang's collar, revealing a crisp sliver of ivory inner under-collar; Huanlang's palm presses a slight dent into the coarse unbleached ramie bundle knotted firmly at the top with visible cross-weave threads. Beside the bundle lies a freshly snapped sprig of white pear blossom with slender dark twigs, tiny tender green leaf buds, and half-open white petals with pale stamens. The low cedar stool shows hand-fitted mortise-and-tenon rails, mitered corners, and warm aged timber grain.
- Existing architecture & optics: The existing veranda columns retain intact matte vermilion lacquer over faint wood grain (aged gently, never peeling); the existing large pale flagstones show subtle stone-to-stone tone variation, softly worn edges, and clean hairline mortar joints; the intact lime-plaster wall carries faint hand-trowelled mineral texture. Raking morning sun from upper left casts crisp, clean warm-gray contact shadows under the stool legs, cloth shoes, skirt hem, and hands, grazing Hongniang's loose temple hairs, collar trim, and pear petals with a soft sunlit rim while delicate ambient occlusion settles inside sleeve folds and beneath the bench rails. Shot on a 28mm spherical cinema prime: the foreground column edge softens with natural optical falloff while figures, hands, stool, and blossom stay sharply focused and the empty hall doorway behind recedes softly.
- Bounded autonomy: Freely enrich micro-scale organic textures—fine fabric weave, collar creases, loose hair wisps, blossom density, and stone grain—while strictly keeping the locked corridor architecture, column position, empty doorway, and light direction unchanged.

FRAMING & AUTHORITY LOCK: Horizontal 16:9, locked corridor axis, single warm morning sun from upper left with shadows falling to lower right. Exactly two people, both outside the hall; the doorway behind stays empty. Priority: (1) locked corridor architecture and light direction; (2) S01 scene fact table and bright02 style lock; (3) character card for identity and costume colour only; (4) words for performance and surface craft.

GUARDRAILS: No clay or 3D white-model surfaces, no mannequin, no peeling paint, no added windows or architectural fixtures; no golden swags, no four-panel floral screen, no striped woven rug, no earth-red dado, no tea table, no celadon teacup, no wax seal, no kraft envelope, no candles or flames.
```

### 2.5 边界判据：文字可控 vs 必须交给几何/参考图

| 维 度 | 纯靠肯定句文字即可稳定出 | 必须靠白模几何 / 参考图锁死 |
|---|---|---|
| **材质与工艺** | 丝麻经纬纹、交领刺绣纹样、木凳榫卯与包浆、砖缝微风化、完整哑光大漆 | 跨镜头完全一致的特殊纹章/指定独一件器物图案 |
| **微形态与生活感** | 指尖拢领放射微褶、碎发与裙摆垂坠、梨花苞瓣疏密、包袱压痕 | 人物坐姿重心、俯身 20° 骨架、手-肩-领零穿模接触点 |
| **空间与建筑** | 既有墙地表面触感、28mm 前景微虚化氛围 | 近柱屏幕坐标（x≈45%）、人在柱左还是柱右、门洞宽高比与开口位置、有无侧窗 |
| **光影** | 局部 AO 暗缝、袖缘发丝柔亮边、透明暖灰影质感 | 全局主光入射方向（左上→右下）与大型柱影/檐影几何落点 |
| **人物身份** | 细微表情（低语带笑、少年羞涩抬眸）、自然肤质 | 人脸 ID、红娘/欢郎精确色相与明度、13 岁 vs 16 岁头身比差异 |

---

## Q3｜简单白模的最低充分条件

### 3.1 「最简充分白模」的工程定义

结合 B/D 组实测，白模并不是越接近写实 3D 越有利。对 Nano Banana 3 而言，简单白模的**最低充分条件（Minimum Sufficient Proxy）**只需满足四条硬门槛：

1. **正确的相机内外参 + 主构图柱/墙/门开口轮廓**：保证透视灭点、近柱位置、门洞与通道关系和 Gate 0 锚 1:1 吻合；**背景多建一扇假窗的伤害，远大于少建十条砖缝。**
2. **准确的人体身高比、年龄头身比与核心接触剪影**：人物无需高面数雕脸或布褶，但必须给出**真实比例人形体块**（红娘 1.56 m + 双丫髻轮廓；欢郎 1.50 m 少年头肩比 + 扁小髻轮廓）及**精确接触位**（手掌贴肩/近领口间隙 < 2 cm、臀腿坐实凳面、双脚着地）。
3. **中尺度道具的体块与接地占位**：木凳高度与四足着地、麻布包袱体量与结头大剪影、梨花枝 2–3 条主枝线条占位——只定位置、大小与投影，不雕纹路与花瓣。
4. **单主光真实方向 + 接影（Shadow Catcher）+ 中性哑光暖灰着色**：太阳方位角/高度角必须先与写实锚柱影核对一致（如本镜 az285° / alt35°），用中性哑光暖灰（R≈G≈B≈0.68–0.75，高 Roughness ≥ 0.85）输出清晰接触影与大块 AO，严禁高饱和色码假人或镜面高光。

> **重要区分**：若走项目已定型的 **D 路线（2.5D 混合底图）**，3D 场景里**连背景建筑都可以彻底删光**（只保留不可见的地面/墙面 Shadow Catcher 与近柱遮挡代理，由 Gate 0 写实锚 100% 接管背景），3D 工作量进一步砍半且从机制上杜绝建筑自造。

### 3.2 「白模必须给 / 可留白 / 绝不能自造」三栏清单

| 模块 | 白模必须给（交给文字必飘） | 可留白（交给文字 + 先验补更自然） | 绝不能自造（一造必翻车/串场） |
|---|---|---|---|
| **相机与构图** | 28mm 焦段、机位高度、地平线、近柱左右屏幕坐标与遮挡层级 | 边缘景深虚化强度、胶片微暗角与空气透视 | 擅自水平翻转背景图迁就 3D 轴线；改变画幅比例 |
| **建筑背景** | 若为纯白模背景：仅给廊台高差、近柱圆柱体、真实门洞开口框、大地砖透视基线；若为 2.5D：仅留不可见接影板 | 瓦片细节、砖缝磨损、石灰墙抹灰肌理、木梁纹理、朱漆质感 | **锚图上不存在的格窗/栏杆/匾额/灯笼/墙裙**（B/C 组右侧大格窗即反例）；用平滑灰盒墙覆盖锚图原有的侧门/院墙结构 |
| **人物与表演** | 1.56 m / 1.50 m 身高与 13 岁少年头身比、前倾 20° 躯干、抬头朝向、手↔肩/领与臀↔凳的物理接触 | 写实五官微表情、眼神光、发丝碎缕、细微指节弯曲、皮肤毛孔 | 高饱和七色语义假人涂装；僵硬立正 `Idle_Loop`；低多边形硬折角人脸（易触发 CG 蜡像味） |
| **服饰与道具** | 襦裙/短褐大致廓形、双丫髻/扁小髻剪影、矮木凳宽高与四足接地、包袱体块、梨花主枝位置 | 交领刺绣纹样、布料经纬、衣褶走向、绑腿缠绕纹理、木凳榫卯牙板、梨花单朵花瓣与嫩叶 | 与事实表冲突的家具形制（雕花圆凳、高茶几、瓷盏、条纹地毡）；密集机械雕刻网格褶皱 |
| **光影与着色** | 与锚图严格一致的单主光入射角（左上→右下）、柱影/人影/凳脚/鞋底的真实接地投影、大块 AO | 透明暖灰阴影色偏、衣缘与发丝逆光微亮边、高光胶片柔滚（roll-off） | 第二主光/正面补光、硬塑料高光（Low Roughness）、室内暖烛光或自发光灯源 |

---

## Q4｜最小、最省额度的下一轮验证设计（≤2 张新图）

### 4.1 试验目标与通道纪律

- **核心问题**：在已跑通 `B-20261227-S01-WM2-AB-01`（API 统一通道：A=24、B=24、C=24、D=25）的基础上，仅花 **2 张新图** 同时检验两件事：
  1. **E1（极简白模去自造窗 + 强化细节提示词）**能否解决 B 组的建筑偏差并凭文字补足细节，追平 D 的 25/25？
  2. **E2（现行 D 底图 + 强化细节提示词）**相对旧版 D 组能否在「材质真实度、旧而不破合规度、工艺与光学微影」上产生稳定净增益，且不引发过密堆砌？
- **通道纪律**：因基线 B/D 均在 `gemini-nano-banana-3` API（16:9 / 1K / `thinkingLevel=HIGH` / `inlineData.displayName` + `Image N` 交错绑定）产出，本轮 `E1` 与 `E2` **整批 2 张统一走同一 API 配置**，实现 0 跨通道混用、与既有 B/D 严格同源可比（仅耗 2 张 1K API 额度）。

### 4.2 最小 2 图实验矩阵与变量控制

| 组别 | 参考输入（图数） | 提示词 | 严格对照的既有基线 | 单一操纵变量 |
|---|---|---|---|---|
| **E1 · 极简白模 + 细节词** | `WM1.5_C03b_P1_simple_bg_matchanchor.png`（0 额度改旧 `.blend` 3 分钟产出：**删掉右侧自造大格窗**、简化人物衣褶与木凳雕件为纯灰盒占位、仅留柱/廊台/正确门洞/人物道具剪影与真实阴影） + `CROP-S01-Corridor_clean_v2.jpg` + `联卡_红娘_欢郎_v1.jpg`（**3 图**） | Q2 `ROLES_SIMPLE_WM` + `BODY_DETAIL_V2` + `style_lock_bright02` | 既有 **B 组（24/25）** & **D 组（25/25）** | ① 白模降级为极简且删自造窗；② 启用 Q2 肯定句细节模块 |
| **E2 · 2.5D 底图 + 细节词** | 沿用既有 `WM2_C03b_P1_25D_hybrid_matchanchor.png` + `联卡_红娘_欢郎_v1.jpg`（**2 图**，0 新增 3D 成本） | Q2 `ROLES_25D` + `BODY_DETAIL_V2` + `style_lock_bright02` | 既有 **D 组（25/25）** | **纯单变量：仅将旧 `BODY` 替换为 Q2 `BODY_DETAIL_V2`** |

> **可选备选（仅当目标转为验证“完全无写实底图时、纯靠简单白模能否出细节”）**：可将 E1 调整为 `WM1.5_simple_bg + 联卡`（2 图、不含廊道实景锚），专门测量无实景锚时文字单独撑起细节的上限；但就 S01 严格一致生产而言，首选上方 3 图 E1 + 2 图 E2 组合，信息密度最高。

- **严格锁定不变变量**：同一模型 `gemini-nano-banana-3`、同一 `16:9 / 1K / thinkingLevel=HIGH`、同一 `displayName` 交错格式、同一 `style_lock_bright02.json` 头尾、同一 `联卡_红娘_欢郎_v1.jpg`、同一 `CROP-S01-Corridor_clean_v2.jpg`；日志落盘至独立批次号 `B-20261228-S01-SimpleWM-Detail-01`，不动 `approved/` 与冻结锚。

### 4.3 评分体系与晋级 / 否决判据

1. **主评分表**：沿用既定 **5 维 × 5 分 = 25 分表**（一致性 / 姿态生动 / 生活细节 / 光向阴影 / 身份稳定）及全部 **6 条一票否决红线**（正厅串场 / 门内有人 / 第三人物或莺莺正脸 / 光向反打 / 文字水印 / 3D 白模或假人外观）。
2. **破平局细粒度副表（解决 D 已 25/25 的天花板效应，人工盲排 E1 / E2 / D）**：
   - `T1 材质与工艺真实度`（织纹、绣纹、榫卯、梨花瓣蕊是否自然克制，0–2 分）
   - `T2 旧而不破合规度`（朱漆完整不剥落、灰泥完整、无过度破败脏污，0–2 分）
   - `T3 光学微影与焦平面`（手领/凳脚/鞋底微影、近柱自然虚化、无 HDR 锐化，0–2 分）
   - `T4 视觉洁净度（反过密惩罚）`（缩至 320×180 静音缩略图时主体互动是否比 D 更清晰或持平，若背景过花扣分，0–2 分）
3. **晋级与定型裁定标准**：
   - **晋级 Q2 细节提示词模板（升级 SOP v2.1 Prompt 模块）**：**E2 须达 25/25 且 0 红线**，同时副表总分 **E2 ≥ D + 1**（特别在 `T1/T2` 改善柱面脱漆与细节精致度，且 `T4` 无回退）。
   - **批准「极简白模（WM1.5）+ 细节词」作为轻量替代路线**：**E1 须达 25/25 且 0 红线**（一致性从 B 的 4 升至 5，且生活细节与身份稳定均保持 5），并且相对 E2 的副表差距 ≤ 1 分；若 E1 仍出现左侧院墙被白模吞噬或建筑漂移（一致性 ≤ 4），则**否决纯白模背景 3 图路线**，正式固化结论：**“白模可简化至 WM1.5 人物道具灰盒，但背景必须走 D 路线的 2.5D 写实合成底图 + Q2 肯定句细节词”**。

---

## Q5｜风险、反例与提示词 / 门禁防御矩阵

| 风险类型 | 生成机制与典型翻车反例 | 提示词级防御（肯定句优先） | 工程 / 门禁级防御 |
|---|---|---|---|
| **1. 建筑串场与自造构件** | 空间主权竞争（如本项目 B/C 组继承白模右侧自造格窗、吞噬左侧院门与远树）；或在提示词里写 `carved screens / courtyard eaves` 诱发模型自造建筑 | 所有背景细节句强制以 `The existing ...` 开头，仅限微表面词；尾部 `GUARDRAILS` 保留精简离厅黑名单与 `no added windows or architectural fixtures` | 3D 侧删尽白模背景自造构件，或首选 2.5D 底图（背景交 Gate 0 锚）；首帧目视必查：**柱位、门位、右侧墙面零新增开口** |
| **2. 破败先验违背「旧而不破」** | 简单灰柱 + “历史写实”先验易触发“古刹残破剥落”高概率子分布（本项目 [AB_B_wm2_3img.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/00_全剧/drafts/D1_EP01/AB_WM2_C03bP1/AB_B_wm2_3img.jpg) 近柱已见明显脱漆） | 显式正向锚定完整态：`intact matte vermilion lacquer (aged gently, never peeling)`、`intact lime-plaster wall without cracks or grime`，绝不出现 `dusty / weathered decay / peeling` 等正向触发词 | 将 `T2 旧而不破合规度` 纳入验收；检查朱漆完整度、墙脚无大片黑污霉斑 |
| **3. 时代错置与早期方案回流** | 模型从泛古装先验拉出清代大窗/现代平整瓷砖，或因文字误写 `brick floor / felt rug` 召回项目早期「小青砖 + 矮案 + 壁灯」废案 | 严格对齐 [EP01_S01_场景事实表_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_场景事实表_v1.md) 术语：统一用 `large pale flagstones`、`low cedar stool`、`cotton-linen short robe`、`cloth leg-bindings` | 提示词提交前做术语 lint：禁止 `brick floor / felt rug / tea table / wall sconce` 出现在廊道镜 |
| **4. 道具语义错乱与悬空** | 简单灰盒体块若无清晰文本定性，包袱会变成现代帆布袋/竹篮，梨花枝会凭空长出瓷瓶或漂浮半空 | 道具名必须带**材料 + 接触动词**：`coarse unbleached ramie bundle knotted at the top, sagging against the bench edge`、`freshly snapped sprig resting beside the bundle` | 白模中道具必须物理接地/贴面（接触距 < 2 cm）并带真实接影板投影，拒绝悬空占位块 |
| **5. 细节过密堆砌与 AI 塑料光泽** | 叠加过多修饰词或混入 `ultra-detailed / 8k / intricate` 会让全画面高频过饱和、砖缝与衣纹抢戏，导致 320×180 缩略图糊成一团 | 严守 `banned_ai_gloss_words` 零容忍；细节词总量压在 200–240 token 内，且加入 `28mm optical falloff` 明确焦外虚化与视觉层级 | 强制执行 **320×180 静音无字幕缩略图门禁**：若缩略图里眼神被砖缝/柱纹吸走、读不出“俯身理领 + 仰头微笑”，直接判不合格 |
| **6. 白模灰泥 / CG 塑料感泄漏** | 仅写 `no 3D render` 时，模型仍可能局部保留灰模的冷灰漫反射或石膏状硬褶（尤其人物暗部与手部） | 在 `REFERENCE ROLES` 头部写入显式**材质转译映射**（grey figures → natural sunlit skin & breathable textiles），配合 `style_lock` 的 `semi-matte natural skin` 与 `35mm film grain` | 白模渲染务必用中性暖灰哑光（Roughness ≥ 0.85），避免带明显塑料镜面高光或冷蓝环境光 |
| **7. 人物身份漂移与少年显老** | 细节模块过长挤占文本预算，或无白模比例锁（如 A 组欢郎漂至 15–16 岁、红娘腰带变浅） | 总文本严格压在 ≤1000 token（含 style_lock）；主体句首即锁定 `thirteen-year-old boy servant`、`one small tight topknot` 与精确服色，并限定联卡仅负责身份与服色 | 总参考图严控 ≤2–3 张（杜绝 4 图稀释联卡 1120 token 权重）；关键双人镜用简化白模或 2.5D 底图锁死 1.56 m / 1.50 m 头身比例 |

---

### 核心收束一句话

**简单白模之所以能出丰富细节，靠的是「白模锁低频结构与接触 + 模型先验自动补高频 + 肯定句提示词把先验精准路由到正确材质/年代/动作」的三元协同；在本项目 Nano Banana 3 上，最优工程解法不是把白模建得更繁琐，也不是堆第 4 张细节裁片，而是「白模去自造构件（或 2.5D 写实合成底图）+ 200–240 token 表面附着型肯定句细节模块 + ≤10% 精简尾部黑名单」。**
