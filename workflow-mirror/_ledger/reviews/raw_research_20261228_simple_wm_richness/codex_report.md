# EP01 S01｜简单白模承载丰富画面细节的工程研究报告

**研究对象**　`S01-C03b-P1` 廊下红娘与欢郎互动镜头  
**研究方向**　Blender 白模精度分配、几何约束、提示词细节生成与验证设计  
**研究日期**　2026-12-28  
**报告性质**　独立研究，仅供技术决策，未执行生成，未修改项目文件

> **核心判断：完全可以降低白模的建模复杂度，同时维持较高的画面细节丰富度。最值得降低的是表面细节的建模成本，最不能降低的是空间关系、遮挡关系、接触关系和光影关系的准确度。**
>
> 对本项目而言，我建议下一步研究方向是「低复杂度、高几何准确度的白模 + 高信息密度的肯定句细节模块 + 单一场景权威锚」。

本次本地文件读取受环境权限故障阻止，以下依据提供的共同事实包独立分析。未读取其他研究者的结论，未调用生图或三维生成工具。报告中的数值阈值属于建议采用的工程验收标准，尚未经过新一轮实验校准。

---

# Q1｜机制判断：为什么简单白模也能生成丰富细节？

## 1.1 白模与生成模型实际上承担了两种不同的工作

从传统三维渲染管线理解，一张完整画面可以拆成以下几层信息。

| 信息层 | 具体内容 | 主要责任来源 |
|---|---|---|
| Camera | 相机位置、透视、画幅、视平线、景别 | 白模、冻结锚 |
| Geometry | 柱体、墙面、地面、门洞、人物和道具体积 | 白模、冻结锚 |
| Visibility | 谁挡住谁，什么部分应该可见 | 白模 |
| Contact | 手搭肩、手碰衣领、足底落地、物件承重 | 白模、动作文本 |
| Lighting | 主光方向、投影方向、受光面与背光面 | 冻结锚、白模 |
| Material | 木材、麻布、丝织物、石材、皮肤的外观 | 文本、参考图、模型先验 |
| Craftsmanship | 攒边、牙板、缝线、刺绣、织纹、发饰工艺 | 文本、参考图、模型先验 |
| Lived-in details | 褶皱、磨损、系带、使用痕迹、花簇疏密 | 文本、模型先验 |
| Optical details | 微阴影、反光、透光、景深、边缘柔度 | 文本、参考图、模型先验 |
| Narrative | 人物正在做什么，为什么这样做 | 动作文本、表演设计 |

传统三维渲染要人工提供所有这些信息。

生成式工作流允许我们只提供其中最需要精确控制的部分，其余部分由生成模型依据已有画面、文本和训练形成的视觉知识补全。

可以把本项目的目标抽象成：

\[
I=\operatorname{Generate}(G,C,V,L,R,T;\xi)
\]

其中：

- \(G\) 为几何体积。
- \(C\) 为镜头和构图。
- \(V\) 为遮挡和接触关系。
- \(L\) 为光照结构。
- \(R\) 为参考图提供的视觉约束。
- \(T\) 为文本提供的语义、动作与外观要求。
- \(\xi\) 为生成过程中的随机差异。

这是工程分析模型，并非对当前 API 内部架构的断言。

**所谓简单白模能够生成复杂画面，本质上是允许模型在已经确定的几何条件下，补全尚未确定的外观信息。**

例如，Blender 中一个经过适当倒角的长方体木凳，已经可以提供：

- 凳面高度。
- 凳面透视。
- 凳腿所在位置。
- 与人物的距离。
- 对地面的投影。
- 与包袱的承重关系。

至于木纹、攒边接缝、牙板浅浮雕、边缘磨光、榫接处细小暗线，可以交给文本和模型补全。

但如果白模中连凳面高度、腿的位置、包袱放在哪里都没有确定，生成模型就需要同时发明结构和外观。此时更容易产生跨镜头漂移。

---

## 1.2 提示词到底占多大权重？

我的判断是，**提示词对画面丰富度有很高的影响，对精确空间一致性的控制能力相对有限。**

不能根据目前四组结果直接给出诸如“提示词贡献70%”的统计结论。

现有实验存在三个重要限制：

1. 四组共用同一个生动剧情 `BODY`，没有同条件下的弱细节文本对照。
2. A 组具有写实廊道参考，不能等同于纯灰白模。
3. 四组生活细节已经全部达到5分，存在明显的评分上限效应。

但是，现有结果足以支持更有价值的工程判断。

| 观察结果 | 能够支持的判断 | 尚不能证明的事情 |
|---|---|---|
| A 无精细白模，生活细节5分 | 精细白模并非获得丰富生活细节的必要条件 | 纯白模也必然达到5分 |
| B、C生活细节相同 | 当前镜头增加服装裁片的边际收益有限 | 所有服装参考都没有价值 |
| A身份4分，D身份5分 | 前景人物空间控制值得保留并继续验证 | 身份提升完全由白模造成 |
| D一致性5分 | 混合底图路线具备良好的工程可用性 | D在所有镜头、所有随机输出中都最优 |
| 新旧剧情文本表现差异明显 | 肯定句动作目标值得优先投入 | 可以精确计算否定句造成多少分损失 |

### 建议采用的控制权分配

下表表示下一轮制作资源应该优先投入在哪里，属于**工程预算建议**，并非实测模型权重。

| 画面目标 | 几何与参考图投入 | 文本与生成自由度投入 |
|---|---:|---:|
| 建筑空间、透视、门柱位置 | 90% | 10% |
| 人物位置、体积、遮挡 | 80% | 20% |
| 复杂接触动作 | 70% | 30% |
| 身份、发型、服色 | 80% | 20% |
| 主光方向与主要投影 | 80% | 20% |
| 材质质感 | 30% | 70% |
| 道具局部工艺 | 30% | 70% |
| 衣料褶皱与生活痕迹 | 20% | 80% |
| 微阴影、局部反射 | 30% | 70% |

这里的参考图包括 Gate 0 锚和人物联卡。

对于这个镜头，继续增加木纹、布纹、砖缝模型的投入优先级，明显低于完善人物接触、空间锚定和细节文本。

---

## 1.3 四条可以被下一轮实验推翻的假设

### H1：几何复杂度可以下降，细节丰富度仍可维持

在保持相机、轮廓、遮挡、接触和光照结构不变的情况下，删除高频表面几何，使用强化细节文本，生活细节仍然能够达到5分。

**证伪条件**：简化后，即使强化文本，反复出现明显的平板表面、塑料布料、道具结构缺失，且与D存在可辨差距。

### H2：提示词主要提高细节的内容与组织质量

在完全相同的简化白模底图上，强化细节文本应增加可辨认的材质、工艺和动作相关细节，同时维持建筑一致性。

**证伪条件**：强化文本只增加杂物数量，或者没有增加有效细节。

### H3：精确接触关系无法完全依赖文本得到保障

如果删除手指与衣领的接触位置、人物肩部相对高度、脚底支撑等几何信息，文本仍可能生成漂亮画面，但接触错误的风险会上升。

**证伪条件**：后续多个镜头、重复样本中，删除这些约束后接触正确率仍然与精细白模相当。

### H4：当前镜头出现了细节参考收益饱和

在人物联卡、写实锚和充分的材质文本已经存在时，额外提供服装微观纹理图片，对1K中景的肉眼收益较小。

**证伪条件**：在相同条件下，额外参考稳定提高了可见工艺、服装连续性或角色辨识度。

---

# Q2｜提示词工程：具体该怎么写？

## 2.1 最重要的改法：将开放式丰富，改为限定对象的细节补全

以下写法风险很高：

> Extremely detailed ancient Chinese corridor, rich traditional decorations, exquisite objects, intricate architecture, cinematic masterpiece, abundant environmental details.

这段话要求模型寻找任何能够体现“丰富”的东西。

可能出现：

- 新门窗。
- 新屏风。
- 新灯笼。
- 新壁灯。
- 新家具。
- 新挂画。
- 新植物。
- 自行变化的建筑装饰。

对于已有 Gate 0 冻结锚的镜头，这种丰富度很昂贵，因为它直接损害连续性。

建议把提示词的自由度限制在已经存在的对象内部。

> Develop rich, physically believable surface detail on the existing architecture, costumes, and named props. Preserve their established positions, silhouettes, and spatial relationships.

中文：

> 在既有建筑、服装和指定道具表面补充丰富、符合物理规律的细节，保持已经确定的位置、轮廓和空间关系。

这是本轮最重要的一条提示词原则。

**让模型丰富已有对象的内部信息，同时限制它改变对象集合的权限。**

---

## 2.2 细节分类及中英对照提示词

以下模块针对 `S01-C03b-P1` 编写。

英文可以直接作为提示词使用。中文用于审阅，不建议实际发送时中英文重复堆叠。

### 模块 A｜白模解释与材质转换

**作用**　避免模型继承灰泥、石膏、树脂、玩具模型质感。

**A1**

中：

> 白模部分精确规定三维体积、透视、人物姿态、遮挡与接触关系。将这些表面完整呈现为真实建筑材料、真实织物、自然皮肤和历史生活器物。

英：

```text
The neutral model regions define precise volumes, perspective,
poses, occlusion and physical contact. Fully resolve these surfaces
into authentic architectural materials, natural fabrics, living
skin and period-appropriate everyday objects.
```

**A2**

中：

> 保留白模的空间形状，为每类物体赋予独立、符合其材质的颜色变化、粗糙度、反射和细微表面结构。

英：

```text
Preserve the spatial forms while giving each object its own
material-specific colour variation, roughness, reflectance
and fine surface structure.
```

工程注意事项：

这两句比单纯写 `no clay, no plastic, no gray model` 更有价值，因为它们明确给出了灰色表面的目标外观。

---

### 模块 B｜建筑材质与表面层次

**作用**　丰富现有廊道，避免建筑改造。

**B1**

中：

> 沿用参考图中廊柱的原有颜色与表面处理，在受光处呈现细腻的漆面光泽变化和隐约的木质肌理。

英：

```text
Retain the established colour and finish of the corridor columns,
with restrained variations in lacquer sheen and faint underlying
wood character revealed by the morning light.
```

**B2**

中：

> 地面严格沿用场景锚中既有的铺装尺寸、方向、颜色和接缝布局，以克制的表面颗粒和受光变化表现材质。

英：

```text
Follow the anchor's existing floor units, scale, colour,
orientation and joint layout, revealing restrained surface grain
and subtle variations in the reflected morning light.
```

这里故意不重新指定砖的品种和尺寸。

项目已有铺装权威，重新增加另一套材料名称会形成不必要的语义竞争。

---

### 模块 C｜木作工艺与道具细节

**作用**　用有结构含义的词代替笼统的“精致”。

**C1**

中：

> 矮木凳在现有轮廓内呈现清晰的攒边凳面、克制的牙板细节和自然衔接的榫接暗线。

英：

```text
Within the established stool silhouette, resolve a framed wooden
seat, restrained apron detailing and fine joinery seams where
the wooden members meet.
```

**C2**

中：

> 木凳的木纹沿各自构件的长度方向生长，常被触碰的边角具有轻微圆润的磨光感。

英：

```text
The stool's wood grain follows the length of each member, with
gently rounded, lightly polished edges at frequently touched areas.
```

关键边界：

- 攒边的视觉接缝可以交给文本。
- 凳腿的数量、落点、高度和主要承重结构应由底图确定。
- 如果牙板会明显改变凳子下方负空间，应先给出简化轮廓。

---

### 模块 D｜陈设与生活痕迹

**作用**　让物件表现出真实使用状态。

**D1**

中：

> 麻布包袱因内部物品的重量自然下坠，底部贴合支撑面，系带在收紧处形成放射状褶皱。

英：

```text
The linen bundle settles naturally under the weight of its
contents, flattening against its support, with folds radiating
from the tightened cloth tie.
```

**D2**

中：

> 麻布表面具有清晰但适度的粗纤维交织，在折叠处、系带边缘和受压区域形成不同密度的细节。

英：

```text
The linen shows a restrained coarse weave, with distinct
variations at folded edges, compressed areas and the cloth tie.
```

这类描述有两个优点。

第一，解释了褶皱为什么出现。

第二，把细节限制在包袱本身，不需要增加新的生活用品。

---

### 模块 E｜白梨花与自然疏密

**作用**　提供局部轻盈感和自然变化。

**E1**

中：

> 既定的白梨花枝沿原有方向自然伸展，花朵在细枝上形成疏密不均的小簇，间有少量含苞花蕾。

英：

```text
The established white pear blossom branch follows its existing
direction, with small uneven clusters of open flowers and a few
unopened buds along the slender twigs.
```

**E2**

中：

> 晨光轻轻穿过薄白花瓣，花瓣重叠处保留柔和的层次与细小阴影。

英：

```text
Morning light passes softly through the thin white petals,
revealing gentle tonal separation and tiny overlapping shadows.
```

只开放既定花枝内部的花簇变化。

花枝从哪里伸入画面、是否遮挡人物、占据多大面积，仍然属于构图约束。

---

### 模块 F｜服装、布料与动作受力

**作用**　将服装细节与人物表演绑定。

**F1**

中：

> 红娘前倾时，袖管在肘部和腕部产生自然堆叠，衣料顺着手臂的用力方向垂落。

英：

```text
As Hongniang leans forward, her sleeves gather naturally at the
elbows and wrists, and the fabric hangs in response to the
direction of her arms.
```

**F2**

中：

> 欢郎的交领在红娘指尖整理的位置产生轻微受压折痕，领缘刺绣、衣带和衣褶随身体动作自然衔接。

英：

```text
Huanlang's crossed collar compresses subtly beneath Hongniang's
fingertips, with the established embroidered edging, sash and
garment folds responding naturally to his posture.
```

这一组是我认为**最值得投入提示词预算的部分**。

因为它能同步改善：

- 人物动作。
- 指尖接触。
- 衣料真实性。
- 生活细节。
- 叙事可读性。

同样的词元投入，收益通常高于增加几件背景摆设。

---

### 模块 G｜发型、发饰与人物微观细节

**作用**　强化人物质感，同时保护身份。

**G1**

中：

> 严格沿用双人联卡中各自的发型轮廓与既有发饰，发丝按束呈现，在晨光下形成细腻、有方向性的光泽。

英：

```text
Preserve each character's exact hairstyle silhouette and existing
hair ornaments from the identity reference, with naturally
grouped strands and fine directional highlights in the morning light.
```

**G2**

中：

> 既有发饰在转折处具有克制的反光，鬓边少量细发自然贴合面部轮廓。

英：

```text
The existing hair ornaments catch restrained highlights along
their edges, while a few fine temple hairs follow the contours
of the face.
```

不额外指定金钗、玉簪、珠花等种类。

只有当联卡中已经确定这些物件时，才值得使用对应名称。

---

### 模块 H｜接触阴影与微观光学

**作用**　消除人物贴图感、悬浮感和道具拼贴感。

**H1**

中：

> 指尖与衣领、手掌与肩部、鞋底与地面以及凳脚落地处，都形成与实际接触面积相符的细小柔和暗部。

英：

```text
Fine, soft contact shadows appear beneath fingertips on the
collar, the hand on the shoulder, shoe soles on the floor and
the stool feet at their points of support.
```

**H2**

中：

> 左上方晨光在衣褶、木作接缝与花瓣重叠处形成细腻的明暗层次，所有局部阴影服从既定光向。

英：

```text
Morning light from the upper left reveals delicate shading
inside fabric folds, timber joints and overlapping petals,
with all local shadows consistent with the established light direction.
```

注意区分两种影子。

- 廊柱投影的位置、方向和大致长度，应由冻结锚或白模保证。
- 衣褶内部的暗部、花瓣微影、缝线的小投影，适合由文本补全。

---

### 模块 I｜景深、空间层次与视觉主次

**作用**　避免细节提高之后整张画面变得平、乱、锐。

**I1**

中：

> 保持近处廊柱、人物互动区域和右侧门洞三个空间层次，人物面部、整理衣领的手势与交领细节最清晰。

英：

```text
Maintain distinct depth layers between the near column, the
interacting figures and the doorway on the right, with the
clearest detail on the faces, hands and crossed collar.
```

**I2**

中：

> 前景廊柱边缘适度柔化，背景建筑保留可核对的结构轮廓，细节对比度随空间距离自然减弱。

英：

```text
Allow gentle softness along the near column edge, keep the
background architecture structurally legible, and reduce fine
detail contrast naturally with distance.
```

这里不建议强加 `extreme bokeh`、`ultra shallow depth of field`。

它们可能直接破坏建筑锚可核验性。

---

### 模块 J｜允许自由发挥的边界

**作用**　给模型保留创造细节的空间。

**J1**

中：

> 可以自然发挥既有物体表面的织物褶皱、木纹变化、细小接缝、花簇疏密、边缘磨光和微观光影。

英：

```text
Allow natural variation in fabric folds, wood grain, fine seams,
blossom spacing, gently worn edges and subtle light response
across the established objects.
```

**J2**

中：

> 所有丰富度集中于既定人物、服装、建筑表面和已指定道具，保持原有物件集合、空间布局和建筑轮廓。

英：

```text
Concentrate all added richness within the established characters,
costumes, architectural surfaces and named props, preserving
the existing object inventory, spatial layout and architectural contours.
```

建议把这两句作为长期可复用的场景细节模块。

---

## 2.3 可直接复制的整合版英文模块

上述十类模块构成一个细节词库，不建议每次全部逐字拼接。

下面是针对本镜头压缩整合后的实用版本。

**适用输入**

- Image 1 为保留 Gate 0 写实廊道、使用简化白模人物和道具的混合底图。
- Image 2 为红娘与欢郎双人联卡。
- 继续使用现有 `BODY` 中经验证的动作描述，以及现有 `style_lock`。
- 此段用于替换重复的材质、丰富度和细节描述。避免与原有同义段落机械叠加。

```text
REFERENCE ROLES

Image 1 is the authority for the corridor architecture, camera,
framing, morning light and spatial relationships.

Its photographic regions establish the finished environment.
Its neutral model regions establish the volumes, poses,
silhouettes, occlusion and physical contact of the figures
and props.

Fully resolve the neutral surfaces into natural skin, authentic
fabrics, finished timber and period-appropriate materials.

Image 2 is the authority for the identities, facial features,
hairstyles, existing hair ornaments and established costume
colours of Hongniang and Huanlang.

Use the acting instructions for their expressions, gestures
and interaction.


PERFORMANCE AND PHYSICAL CONTACT

Hongniang leans forward about twenty degrees, gently steadying
Huanlang's shoulder with one hand while smoothing his crossed
collar with the other.

Huanlang lifts his chin and turns his face upward to meet
Hongniang's gaze with a shy, pleased smile.

Their hands, shoulders, sleeves and collar form a continuous,
physically believable interaction.


MATERIAL AND LIVED-IN DETAIL

Develop rich, physically believable detail within the existing
objects and surfaces.

Preserve the corridor's established finishes and floor layout.
Let the morning light reveal subtle variations in lacquer sheen,
surface grain and the existing floor joints.

Resolve the low wooden stool with a framed seat, restrained
apron detailing, fine joinery seams and gently polished edges.
The wood grain follows the direction of each wooden member.

The linen bundle settles under its own weight against its support.
Its tightened cloth tie creates radiating folds, with visible
coarse weave and compressed fabric along the gathered edges.

The established white pear blossom branch carries naturally
spaced clusters of delicate white flowers and a few buds.
Thin petals catch soft transmitted morning light.


COSTUME AND CHARACTER DETAIL

Hongniang's sleeves gather naturally at her elbows and wrists
as she leans forward.

Huanlang's crossed collar compresses slightly beneath her
fingertips. The established embroidered edging, sash, garment
folds and footwear respond naturally to his posture.

Preserve the established hairstyles and hair ornaments.
Resolve naturally grouped hair strands, subtle highlights
and fine temple hairs.


LIGHT, CONTACT AND DEPTH

Preserve the morning light from the upper left and the established
column shadows extending toward the lower right.

Fine contact shadows connect the fingertips to the collar,
the hand to the shoulder, the shoes to the floor and the stool
feet to their support.

Maintain the transparent warm-grey, high-key morning atmosphere.

Keep the faces, hands and crossed collar most clearly resolved.
Allow gentle foreground softness and readable background structure.


DETAIL FREEDOM AND CONTINUITY

Allow natural variation in fabric folds, wood grain, fine seams,
blossom spacing, gently worn edges and local light response.

Concentrate all added richness within the established characters,
costumes, architectural surfaces and named props.

Preserve the existing architectural contours and object inventory,
the near column at approximately 45% of the frame width,
the doorway on the right, the empty doorway interior,
and exactly two visible characters.
```

### 建议保留的短硬约束尾段

```text
HARD EXCLUSIONS

No additional people, architectural elements, furniture,
decorative fixtures or unlisted props.

No changes to established identities, hairstyles or costume colours.

No exposed clay, plaster, grey proxy or toy-like plastic surfaces.

No modern objects, readable text or watermarks.
```

上述硬约束还需要与现有事实表的不可妥协项去重合并。

尤其需要注意，禁止新增家具不能误伤已经明确指定的矮木凳。英文使用 `additional` 和 `unlisted` 正是为了区分这个边界。

### 如果未来使用完整灰色廊道白模

若未来另行获准采用三图测试，参考职责应改成以下形式，后面的细节模块可以复用。

```text
Image 1 defines the camera, visible geometry, spatial layout,
occlusion, human poses and contact relationships.

Image 2 is the sole authority for the corridor's finished
architecture, materials, colours, existing architectural details
and morning illumination.

Image 3 establishes the two characters' identities, hairstyles,
facial features and costume colours.

Interpret neutral model surfaces as geometric guides and resolve
their appearance according to the corresponding visual authority.
```

这个版本仅说明技术边界。本轮建议的两张验证图仍然执行现有两图路线。

---

## 2.4 肯定句与否定句的预算怎么分配？

建议按照语义功能分配词元，避免用简单字符数判断提示词优劣。

| 模块 | 建议占比 | 位置 |
|---|---:|---|
| 参考图职责、权威分工 | 15% | 前部 |
| 镜头、人物动作及接触关系 | 25% | 前部至中部 |
| 材质、工艺、服饰和生活细节 | 25% | 中部 |
| 光影、景深、视觉层次 | 12% | 中后部 |
| 全局风格锁 | 10% | 沿用现行头尾结构 |
| 自由度和连续性边界 | 5% | 后部 |
| 必要否定硬约束 | 8% | 尾部 |
| **合计** | **100%** | |

建议范围：

- 肯定句和职责描述合计占 **85%–92%**。
- 必要否定句占 **8%–15%**。
- 否定句超过20%时，进行人工复查。
- 不再采用以否定句占据正文主体的写法。

这是一套可测试的编写预算，并非模型官方规定的最佳比例。

对于现有约4600–5100字符的提示词，建议先在接近当前长度的范围内做内容替换，暂不以增加总长度为目标。

### 最推荐的排列顺序

```text
STYLE LOCK HEAD

REFERENCE ROLES

SHOT AND PERFORMANCE

PHYSICAL CONTACT

MATERIAL AND LIVED-IN DETAIL

LIGHT AND DEPTH

DETAIL FREEDOM AND CONTINUITY

HARD EXCLUSIONS

MOMENT / STYLE LOCK TAIL
```

### 为什么采用这个顺序？

先说明每张图片负责什么。

然后确定这一瞬间发生什么。

再告诉模型这些物体具体呈现什么质感。

最后说明哪些信息必须保持不变。

这个顺序的工程价值是减少语义冲突，并方便逐段排查问题。当前没有证据证明某个固定词元位置一定获得更大的内部注意力权重。

---

## 2.5 哪些细节交给文字，哪些必须交给几何？

建议采用以下分工表。

| 内容 | 文本补全可靠性预期 | 需要白模或参考图的程度 | 本镜头建议 |
|---|---|---|---|
| 木纹方向、轻微磨光 | 较高 | 低 | 文本 |
| 漆面细小明暗变化 | 较高 | 低 | 文本 |
| 麻布纤维与织纹 | 较高 | 低 | 文本 |
| 包袱受压形成的褶皱 | 较高 | 中 | 粗体积＋文本 |
| 系带具体的连接方式 | 中 | 中至高 | 给出结的位置 |
| 攒边木作细节 | 较高 | 中 | 凳面体积＋文本 |
| 牙板改变负空间的轮廓 | 中低 | 高 | 简化几何 |
| 白梨花花瓣、花蕾 | 较高 | 低 | 文本 |
| 花枝进入位置与遮挡 | 低 | 高 | 简化几何或锚 |
| 衣袖自然褶皱 | 较高 | 中 | 大轮廓＋文本 |
| 交领左右关系 | 中 | 高 | 联卡＋轮廓 |
| 腰带颜色和基本样式 | 中 | 高 | 联卡 |
| 精确刺绣纹样复现 | 较低 | 高 | 已批准参考 |
| 细碎发丝 | 较高 | 低 | 文本 |
| 发髻轮廓与发饰数量 | 中低 | 高 | 联卡＋必要几何 |
| 指尖与衣领接触位置 | 较低 | 极高 | 白模 |
| 柱子位置与门洞宽度 | 低 | 极高 | 冻结锚 |
| 门洞内部是否为空 | 中 | 高 | 锚＋硬约束 |
| 柱影方向 | 中 | 极高 | 锚或白模 |
| 衣褶内部微阴影 | 较高 | 低 | 文本 |
| 精确人物身份 | 较低 | 极高 | 联卡 |

这里的可靠性是根据任务性质提出的预期，需要后续样本验证。

### 一个非常实用的判断方法

问三个问题：

1. 这个细节变化后，物体的外轮廓会不会改变？
2. 这个细节变化后，谁遮挡谁会不会改变？
3. 这个细节变化后，人物的动作或者物体的承重关系会不会改变？

只要其中一个回答为“会”，就优先考虑白模或权威参考。

如果三个回答均为“不会”，通常可以尝试交给提示词。

另有一个独立例外。即使不影响几何，只要它属于角色身份、建筑连续性、剧情关键物证，仍需参考图或事实表约束。

---

# Q3｜简单白模的最低充分条件

## 3.1 本项目应该怎样定义“简单”？

建议将白模精度拆成三个维度分别管理。

| 维度 | 能否降低 | 原因 |
|---|---|---|
| 网格复杂度 | 可以显著降低 | 大量面数只服务表面外观 |
| 几何准确度 | 不宜降低 | 决定透视、位置、遮挡、接触 |
| 外观完成度 | 白模区域可以降低 | 可由模型根据文本和参考图补全 |

最理想的简化状态：

> 一张表面非常朴素，但摄像机、轮廓、位置、支撑、遮挡和主要光影都非常准确的空间控制图。

建议内部暂称为 `WM-L`，即简化白模实验版本，方便和现有 `WM2` 区分。该名称仅用于本报告，不涉及修改工程命名。

---

## 3.2 白模必须给 / 可留白 / 绝不能自造

下表中的“必须给”是指必须由几何控制底图或者冻结锚明确提供。如果 Gate 0 已经准确给出，Blender 无须重复重建。

| 白模必须给 | 可留白，交给文本或既有参考 | 绝不能自造 |
|---|---|---|
| **相机**　画幅、视平线、透视、镜头位置、取景范围 | 镜头微弱光学柔度 | 为了画面好看擅自换机位、改视角 |
| **近柱**　横向位置、投影宽度、垂直轮廓、遮挡范围 | 木纹、漆面变化、细微反光 | 新增廊柱、移动柱位、改变柱径 |
| **柱脚**　既有柱脚外轮廓及接地位置 | 表面细小纹理、局部磨损 | 自造石雕柱础、增加台阶 |
| **地面**　支撑平面、透视、与人物的高低关系 | 石材颗粒、细小粗糙度 | 重新设计铺装、引入旧版小青砖 |
| **地面接缝**　锚中有连续性意义的方向与间距 | 细缝深浅、局部软影 | 发明另一种砖缝布局 |
| **门洞**　右侧位置、开口大小、洞口轮廓和空间深度 | 原有表面的细小纹理 | 新增门扇、改开合、改变门洞形制 |
| **门内空间**　保持既定可见区域和空置状态 | 轻微环境反光 | 添加人物、家具、陈设和光源 |
| **墙面与窗格**　现有分界、开口、主要窗格轮廓 | 边缘细小反光、光斑柔度 | 自造窗户、镂空纹样和装饰构件 |
| **垂幔**　冻结锚中可见的既有位置、体量和遮挡 | 布纹、局部褶皱、边缘透光 | 删除既有垂幔、增设新帷帐 |
| **其他建筑**　只保留本镜头实际可见的必要轮廓 | 已有表面的材质变化 | 额外梁架、斗拱、栏杆、雕饰 |
| **红娘身体**　身高、站位、躯干前倾、肩胯关系 | 衣料小褶皱、皮肤细节 | 为填补背景改变站位和姿势 |
| **欢郎身体**　身高比例、站位、抬头方向、肩部高度 | 表情微变化、面部细节 | 改年龄比例、改角色关系 |
| **两人头部**　头部大小、朝向、相互距离 | 睫毛、毛发、细微神态 | 新增角色或复制人脸 |
| **双手接触**　一手扶肩、一手理领的接触位置 | 指甲纹理、细小皮肤褶皱 | 无依据改成牵手、拥抱或其他动作 |
| **手指**　可见指组主要方向、抓握轮廓、手腕连接 | 每根手指的微小关节纹理 | 随意增加手指、孤立手部 |
| **衣领**　交领位置、朝向、关系、与手指重叠 | 绣线、针脚、局部压痕 | 改领型、增加新的服装层次 |
| **袖口**　整体体积、落点、遮挡手臂的范围 | 细褶、缝边、织物光泽 | 增设宽度异常的飘袖 |
| **裙摆和衣摆**　大轮廓、主要落点、与双腿关系 | 褶皱密度和纤维 | 改服装剪裁或增加额外披风 |
| **鞋与足底**　位置、朝向、地面接触 | 鞋面布纹、袜口细节 | 改鞋型导致动作支点变化 |
| **发型**　影响外轮廓的头发体积，或由联卡明确提供 | 发丝、局部反光 | 自造新发髻、金钗、珠串 |
| **矮木凳**　凳面、腿、主要牙板轮廓、落地支点 | 木纹、榫缝、细小攒边工艺 | 将凳子改成旧版矮几或新增家具 |
| **麻布包袱**　整体体积、支撑面、重心、系带结位置 | 纤维、细褶、系带表面细节 | 新增包袱、散落物品、现代包装 |
| **白梨花枝**　主枝走向、画面占比、遮挡边界 | 单个花瓣、花蕊、花簇疏密 | 新增花瓶、盆栽或其他花木 |
| **主光**　左上来光、明暗分区、主要受光方向 | 布料透光、局部高光 | 添加壁灯、烛光和相反方向强光 |
| **柱影**　右下方向、主要投影边界、落区 | 半影边缘微小柔度 | 重新发明投影方向及光源 |
| **接触影**　足底、凳脚、主要支撑的空间依据 | 指尖、缝线、花瓣等微阴影 | 脱离物体的假影和悬浮阴影 |
| **景深**　前中后三层实际空间位置 | 自然虚实、细节对比度衰减 | 用过度虚化遮掩结构错误 |

### 最重要的三条解释

**第一，已由 Gate 0 给出的建筑，不需要为了使用白模而重新建一遍。**

尤其对于D路线，背景写实锚已经承担了建筑外观、主要几何和光照权威。

**第二，简单白模仍然需要提供精确的人物互动。**

本镜头属于手部接触驱动的剧情镜头，不能把人物简化成两个直立胶囊体，然后期待文本稳定补出整理衣领的动作。

**第三，不能为了提高丰富度，在白模里提前摆入未经批准的小物件。**

白模里的板片、方块和圆柱，即使看起来很简单，也可能被生成模型解释为真实物体。它们都具有语义风险。

---

## 3.3 Blender 建模精度建议

### L0｜相机与空间骨架，必须保留

- 锁定16:9画幅。
- 沿用现有28mm镜头设定。
- 保持原相机的传感器尺寸、Sensor Fit、Shift、分辨率和像素宽高关系。
- 保持与冻结锚一致的视平线、消失点和裁切。
- 固定近柱、右侧门洞、地面支撑和主要明暗分区。

特别注意，单独填写28mm不能保证透视匹配。

只有相机内参、外参和裁切共同一致，白模才具有可复现性。

### L1｜影响轮廓与遮挡的体积，必须保留

| 对象 | 建议简化方法 |
|---|---|
| 廊柱 | 16–32边圆柱起步，按最终轮廓检查增加分段 |
| 墙体 | 平面或简单盒体 |
| 门洞 | 准确的负空间与必要侧壁 |
| 地面 | 单平面，必要时提供已有接缝定位 |
| 木凳 | 凳面盒体、四腿、必要牙板体积 |
| 包袱 | 低细分软体轮廓、受压底面和系带结 |
| 花枝 | 主枝曲线和有限花簇占位体 |
| 人物身体 | 简化身体网格，保留姿态和衣服大轮廓 |
| 头发 | 发髻、刘海等主要外轮廓 |
| 衣袖 | 保留体积和受力方向，删除细褶 |

圆柱分段数仅为起步建议，真正的验收依据是最终镜头投影轮廓。

### L2｜交互区域，局部保持较高精度

对本镜头而言，以下区域值得保留WM2较高精度：

- 红娘的肩、肘、腕连接。
- 扶肩手掌。
- 整理衣领的手指。
- 欢郎肩颈与交领。
- 两人视线方向。
- 袖口与手部的遮挡。
- 足底接地。
- 包袱与支撑面的贴合。

这些区域占全场景面积不大，却决定镜头能否成立。

### L3｜高频外观细节，优先删除

建议从白模中去掉：

- 程序化木纹几何。
- 单根麻布纤维。
- 逐条刺绣线。
- 细碎发丝几何。
- 不改变外轮廓的衣服微褶。
- 单片梨花花瓣。
- 木材微小划痕。
- 表面颗粒。
- 极小的接缝凹槽。
- 纯装饰性的小倒角堆叠。

除非这些元素承担特写叙事任务。

---

## 3.4 一套分辨率驱动的建模判据

建议先观察最终交付分辨率，再决定模型要不要精建。

按当前1K、16:9镜头，如果输出实际宽度为1024像素，可采用以下试行标准。

| 最终画面投影尺寸 | 建议处理方式 |
|---|---|
| 小于2 px | 通常留给材质文本与生成模型 |
| 2–5 px | 普通表面细节交给文本，关键接触保留 |
| 5–15 px | 根据轮廓、遮挡、身份需求判断 |
| 15–40 px | 主要结构和关键道具应提供简化几何 |
| 大于40 px | 原则上明确体积、位置与轮廓 |

可以使用归一化图像坐标进行核对。

\[
w_{px}=W\cdot |u_2-u_1|
\]

其中 \(W\) 为实际画面宽度，\(u_1,u_2\) 为投影边缘的归一化横坐标。

例如：

- 廊柱横向位置占45%，1024宽画面约为461px。
- 一条0.1%画幅宽度的缝线只占约1px。
- 一段3%画幅宽度的牙板轮廓约为31px。

显然，缝线和牙板轮廓不应该使用相同的建模策略。

**例外优先于像素尺寸。** 手指与衣领之间哪怕只有2px的离缝，也可能使整个动作失去可信度。

---

## 3.5 简化白模的交付门禁

建议简化之前先从现有WM2和冻结锚取得二维基准，再比较简化版本。

以下为建议试行阈值。

| 检查项目 | 建议通过标准 |
|---|---|
| 画幅与裁切 | 完全一致 |
| 相机参数 | 保持原配置 |
| 近柱中心或既定定位边 | 相对冻结锚偏移≤画幅宽度1% |
| 近柱投影宽度 | 相对锚变化≤5% |
| 门洞左右边缘 | 各自偏移≤画幅宽度1% |
| 主要建筑轮廓 | 关键检测点偏移≤画幅宽度1% |
| 人物头部中心 | 相对WM2偏移≤画幅宽度1% |
| 头部投影大小 | 相对WM2变化≤5% |
| 人物足底支撑 | 无可见悬浮或明显穿地 |
| 扶肩、理领接触 | 1K下可见间隙建议≤2px，且无明显穿插 |
| 遮挡顺序 | 关键区域100%一致 |
| 柱影方向 | 相对锚建议偏差≤5° |
| 新增建筑构件 | 0 |
| 新增未列名道具 | 0 |

测量时，柱子位置必须统一采用同一基准。

如果冻结锚的45%表示柱中心，就始终比较柱中心。如果表示某条可见柱边，就始终比较那条柱边。

不能混用。

---

## 3.6 白模光照应该做到什么程度？

我的建议是保留**低频真实光照，适度保留接触阴影，减少过强的人工AO效果**。

### 应保留

- 左上主光。
- 主要受光和背光关系。
- 柱影向右下。
- 人物投影落区。
- 木凳落地影。
- 包袱承重暗部。
- 手掌与肩部的大致接触关系。

### 可以简化

- 织物微表面反射。
- 发丝散射。
- 木纹凹凸。
- 单个花瓣透光。
- 绣线阴影。
- 微弱的材质间反射。

### 白模材质建议

- 使用中性、偏亮的漫反射材质。
- 保留可读的明暗层次。
- 避免大面积高光溢出。
- 避免纯白无层次。
- 避免黑色描边。
- 避免重AO形成雕塑缝隙。
- 避免为了简化而把所有物体照成同样亮度。

白模的主要任务是让模型读懂空间。

过强的灰塑材质表现会使模型额外承担去除灰塑风格的工作。

---

# Q4｜下一轮最小验证设计

## 4.1 建议最多生成两张

实验暂定名：

`S01-C03b-P1 / WM-L Detail Prompt Pilot`

本轮只给实验设计，不执行任何生成。

### 核心实验

| 项目 | S0 简化白模对照 | S1 简化白模强化 |
|---|---|---|
| Image 1 | 简化白模混合底图 | 完全相同的底图 |
| Image 2 | 原双人联卡 | 完全相同的联卡 |
| 建筑背景 | Gate 0原锚 | 同一原锚 |
| 白模精度 | WM-L | WM-L |
| 动作文本 | 原已验证BODY动作 | 完全一致 |
| 风格锁 | 原版 | 完全一致 |
| 参考职责 | 同一版 | 同一版 |
| 硬约束 | 同一版 | 同一版 |
| 基础道具对象清单 | 原清单 | 原清单 |
| 强化材质、工艺、物理细节模块 | 不添加 | 添加 |
| 新生成数量 | 1张 | 1张 |

原D作为历史成品基线，直接参加盲评，不重新生成。

总共进行三张画面的比较，只新增两张。

---

## 4.2 实验变量必须严格控制

建议保持以下配置完全一致。

```text
Model                 gemini-nano-banana-3
Aspect ratio          16:9
Resolution            1K
Thinking level        HIGH
Reference count       2
Reference order       Identical
Image binding         Existing interleaved binding
Style lock            Existing approved configuration
Camera                Existing locked camera
Scene authority       Gate 0 corridor anchor
Identity reference    Existing paired character card
Output status         Draft
approved_by           null
```

继续保留 `inlineData.displayName` 与 `Image N` 交错绑定。

如果现有接口确实支持固定随机种子且实际生效，两张使用同一随机种子。若不支持，则记录为不可控随机因素，不虚构种子控制能力。

底图、联卡、公共提示词以及参数建议记录校验值，确保两次输入只有目标文本模块发生变化。

### 一个关键细节

S0仍然保留当前已经成功的剧情描述。

不能把S0故意退化成呆立、无互动、无道具的弱提示词。

否则只能证明完整剧情文本比残缺文本好，无法判断强化细节模块是否产生额外价值。

---

## 4.3 S1唯一新增的实验模块

为控制变量，建议这次先使用较短版本。

```text
MATERIAL AND PHYSICAL DETAIL

Develop rich, natural detail within the established objects
and surfaces, preserving the existing inventory and silhouettes.

Resolve the stool's framed wooden seat, restrained apron,
fine joinery seams and gently polished edges.

The linen bundle settles against its support, with coarse weave
and tension folds radiating from the tightened tie.

The existing pear blossom branch carries uneven clusters of
translucent white petals and a few buds.

Hongniang's sleeves gather at the elbows and wrists.
Huanlang's embroidered crossed collar compresses slightly
beneath her fingertips.

Reveal subtle variations in the existing timber finish and
floor surfaces under the established morning light.

Fine contact shadows connect hands, collar, shoulder, shoes,
stool feet and their supporting surfaces.

Preserve the established hair ornaments and costume colours.
Resolve fine hair strands and natural fabric folds.

Keep the highest detail contrast on faces, hands and collar,
with restrained detail elsewhere.
```

白模解释段、人物身份段、硬约束段应作为S0与S1的共同输入。

这样S1真正新增的内容就只有材质、生活、工艺与局部光学细节。

---

## 4.4 继续使用现有25分表

| 原评分项 | 满分 | 本轮主要观察内容 |
|---|---:|---|
| 一致性 | 5 | 近柱、门洞、铺装、构件、空间连续性 |
| 姿态生动 | 5 | 扶肩理领、抬头对视、动作受力 |
| 生活细节 | 5 | 木作、麻布、梨花、服饰及使用痕迹 |
| 光向阴影 | 5 | 左上主光、柱影右下、接触影 |
| 身份稳定 | 5 | 五官、年龄、发型、服色 |
| **总分** | **25** | 沿用现有评分体系 |

### 额外增加一个不计入25分的细节检查表

现有生活细节已经达到5分，单纯继续使用5分制，很难判断新增文本是否有效。

建议只增加辅助诊断，不改变正式评分。

| 编号 | 可观察的有效细节 | S0 | S1 | 历史D |
|---|---|---|---|---|
| D01 | 木凳攒边、牙板或合理榫接 | 待评 | 待评 | 待复核 |
| D02 | 木纹方向和边缘磨光符合构件 | 待评 | 待评 | 待复核 |
| D03 | 包袱重量感与底部受压 | 待评 | 待评 | 待复核 |
| D04 | 系带与褶皱存在合理联系 | 待评 | 待评 | 待复核 |
| D05 | 白梨花具有自然疏密和层次 | 待评 | 待评 | 待复核 |
| D06 | 衣袖褶皱响应肘腕动作 | 待评 | 待评 | 待复核 |
| D07 | 衣领在指尖处出现合理受压 | 待评 | 待评 | 待复核 |
| D08 | 交领、腰带、鞋袜有自然细节 | 待评 | 待评 | 待复核 |
| D09 | 发丝和既有发饰具有真实层次 | 待评 | 待评 | 待复核 |
| D10 | 手、肩、衣领、足底微阴影可信 | 待评 | 待评 | 待复核 |
| D11 | 建筑表面有材质变化且未改结构 | 待评 | 待评 | 待复核 |
| D12 | 前中后景细节密度有主次 | 待评 | 待评 | 待复核 |

每项采用：

- `1`　清晰可见且物理合理。
- `0`　缺失、明显错误或依靠脑补才能成立。
- `NA`　原构图确实不可见。

三张采用统一可见区域和相同的有效检查项。

计算：

\[
D_{\text{detail}}
=\frac{\text{通过项数}}{\text{有效检查项数}}\times100\%
\]

不奖励额外出现的未授权物件。

不奖励为了展示细节而改变构图的输出。

---

## 4.5 晋级、保持与否决判据

| 实验结果 | 工程结论 | 处理建议 |
|---|---|---|
| S1达到25分，所有硬门禁通过，细节不低于D | 简化方案在本镜头初步成立 | 晋级候选 |
| S1达到25分，且比S0多通过至少2项细节检查 | 强化文本显示出可见增益 | 保留该模块 |
| S0和S1均达到25分，细节基本相同 | 简化白模可用，强化文本额外收益有限 | 优先较短文本 |
| S0达到25分，S1下降 | 强化文本可能引入干扰 | 删除或收窄模块 |
| S1达到24分，损失来自身份或一致性 | 尚未达到D基线 | 不替换D |
| S1达到25分，但出现新构件或旧资产 | 硬门禁失败 | 否决 |
| 两张均出现明显接触错误 | 检查简化白模是否删除关键几何 | 恢复局部精度 |
| 两张均出现明显灰塑质感 | 检查白模材质和参考解释 | 暂不晋级 |

### 怎样理解“超过D的25/25”？

正式评分最高只有25分，不能得到26分。

因此，超过D应定义为以下任一情况：

1. 同样25分，辅助细节检查通过项目更多，且无新增错误。
2. 同样25分，辅助细节质量相当，但白模制作时间明显降低。
3. 同样25分，白模返修次数更少，其他镜头复用更方便。

我建议为工程效率设定一个试行目标：

**维持25分的前提下，镜头相关白模制作及修改工时降低30%以上。**

记录实际人工操作时间、返修时间和渲染时间，分别比较。不要只用面数下降证明生产效率提高。

---

## 4.6 两张实验能够证明什么？

能够初步判断：

- 当前镜头能否使用简化白模。
- 强化细节模块是否存在肉眼可辨的收益。
- 是否值得进行下一阶段测试。
- 哪些几何信息被过度简化。

不能证明：

- 所有镜头都能放弃精细白模。
- 提示词的稳定成功率。
- 纯灰色建筑白模能够独立替代Gate 0。
- 强化文本必然导致分数变化。

特别需要说明，这次为遵守已定型两图路线，验证对象是**简化白模混合底图**。

它仍然使用写实Gate 0背景。对于“完整灰色廊道白模能否仅凭提示词恢复冻结建筑”的问题，本轮两图实验不具有充分证明力。

---

# Q5｜风险、反例与防御手段

## 5.1 建筑串场

### 常见诱因

```text
Richly decorated traditional Chinese architecture.
Elaborate courtyard ornaments.
Intricate historical interior.
```

这些描述可能诱发模型重新设计场景。

### 建议替代

```text
Reveal fine material variation within the established
architectural surfaces, preserving every existing opening,
column position and architectural boundary.
```

### 门禁

- 新增建筑构件为0。
- 新增门窗为0。
- 近柱和门洞位置通过几何检查。
- 既有垂幔保持。
- 门内维持空置。

---

## 5.2 时代错置与旧资产回流

### 常见诱因

同时堆入过多朝代、宫廷、寺院、古典园林等宽泛风格词。

例如把唐风服装、明式家具、豪华宫廷装饰和古建筑想象混成一个自由发挥空间。

### 建议替代

```text
Follow the established period design and approved furnishings
of this specific location. Develop detail through the existing
materials, craftsmanship and everyday use.
```

重点以本项目事实表和风格锁解释画面。

### 门禁

逐项检查旧版小青砖、矮几、壁灯及无垂幔方案是否回流。

不建议把这些旧资产名称反复写入正向主体。

---

## 5.3 道具语义错误

### 典型问题

- 矮木凳变成小桌。
- 麻布包袱变成现代手提包。
- 白梨花枝变成瓶插花。
- 花枝变成一整棵树。
- 系带变成硬质金属扣。

### 防御方式

每个道具明确四件事：

1. 它是什么。
2. 它在哪里。
3. 它和谁发生关系。
4. 它表面有什么细节。

例如：

```text
The existing low wooden sitting stool retains its seat height,
leg positions and compact proportions, with visible timber
joinery and a gently worn seat edge.
```

这里使用 `sitting stool` 能更明确地传达坐具用途。

涉及位置时，必须沿用当前底图的实际位置，避免文本自行创造新的空间关系。

---

## 5.4 画面过密、主次消失

如果每个区域都要求：

```text
ultra detailed
extremely intricate
razor sharp
high contrast
8K microtexture
```

生成结果可能出现整幅画面同等锐利、背景抢戏的问题。

建议设置三级细节密度。

| 级别 | 区域 | 细节目标 |
|---|---|---|
| 一级 | 两人面部、手指、衣领 | 最高可辨识度 |
| 二级 | 袖口、腰带、木凳、包袱、梨花 | 可读、有生活感 |
| 三级 | 廊柱、地面、远处门洞 | 材质可信、结构清晰、对比克制 |

推荐提示词：

```text
Concentrate the strongest fine-detail contrast around the
characters' faces, hands and collar. Keep supporting objects
readable and the wider corridor visually quiet.
```

### 门禁

将画面缩小至约25%观察。

如果第一眼看到的是花朵、木凳或者背景纹理，随后才注意到人物互动，说明细节分配可能失衡。

---

## 5.5 灰泥塑料质感泄漏

### 典型表现

- 人物皮肤呈灰白树脂感。
- 织物没有纤维和受力变化。
- 木凳像一次成型的塑胶玩具。
- 所有物体具有相同反射率。
- 阴影像雕塑模型的黑色缝隙。

### 提示词防御

```text
Each surface has a distinct physical material response:
soft woven fabric, naturally varied skin, finished timber,
coarse linen and delicate translucent petals.
```

### 白模防御

- 中性明亮材质。
- 避免严重曝光过度。
- 避免过强AO。
- 保留关键明暗分区。
- 保持人物与背景光照兼容。

### 门禁

抽查五个区域：

1. 人脸。
2. 手。
3. 袖口。
4. 木凳。
5. 包袱。

出现明显未完成的白模表面就判定转换失败。

---

## 5.6 人物身份漂移

### 典型诱因

为追求细节而新增大量面貌形容词：

- 更漂亮。
- 更精致。
- 更年轻。
- 更华丽的发饰。
- 更复杂的发型。

这些要求可能改变角色设计。

### 建议采用

```text
Preserve the established facial proportions, apparent age,
hairstyle, hair ornaments and costume colours of each character.
Develop fine surface detail within those established identities.
```

### 门禁

身份检查优先于美观评价。

人物更漂亮但不再像联卡，不能获得身份5分。

---

## 5.7 动作与接触失真

### 典型表现

- 手悬在衣领前方。
- 两个人的手互相融合。
- 手指穿过衣服。
- 扶肩手压在脖子上。
- 欢郎视线偏离红娘。
- 袖口与手腕断开。

### 防御措施

白模明确：

- 两只手分别承担什么动作。
- 手腕的来向。
- 手掌的实际接触区域。
- 指尖与交领的前后关系。
- 头部朝向。

提示词补充：

```text
One hand gently supports his shoulder while the other
smooths the crossed collar, creating a small visible
compression in the fabric beneath the fingertips.
```

这里的受压褶皱可以成为接触是否成立的视觉证据。

---

## 5.8 光向正确但画面仍然假

主光方向正确并不足以保证人物融入环境。

常见问题包括：

- 人物脚下缺少支撑阴影。
- 包袱漂浮。
- 人脸有另一个方向的强光。
- 柱影正确，人物影子却向反方向延伸。
- 人物对比度明显高于背景。

### 防御措施

```text
The figures and props share the corridor's established morning
illumination, shadow direction, ambient fill and surface contact.
```

验收时同时核对主光、投影、接触影和环境填充光。

---

## 5.9 消融实验出现虚假结论

即使S1比S0得分高，也有可能来自随机抽样。

另外，S1提示词更长，因此变化可能与文本长度、表达方式及随机性共同有关。

本轮两张图片可以用于筛选生产方案，不能用于估计统计意义上的稳定提升。

后续若需要将简化白模升级为全项目标准，应增加不同镜头类型的验证，尤其是：

- 无人物建筑空景。
- 两人接触镜头。
- 多人物遮挡镜头。
- 手部特写。
- 服装和道具特写。
- 同一场景反打镜头。

这些属于未来验证方向，不计入当前两张额度。

---

# 综合结论与执行建议

## 一、对白模制作的建议

以后不需要把所有对象都精建到同一个等级。

优先保留：

- 相机和场景空间。
- 人物姿态。
- 外轮廓。
- 前后遮挡。
- 接触与承重。
- 主光与主要投影。
- 剧情关键道具体积。

优先省掉：

- 木纹。
- 纤维。
- 刺绣针脚。
- 细小衣褶。
- 花瓣。
- 表面磨损。
- 高频装饰几何。
- 不改变结构的微观工艺。

## 二、对提示词制作的建议

后续每个镜头，在动作剧情之外增加四类可复用模块：

| 模块 | 解决的问题 |
|---|---|
| `MATERIAL RESOLUTION` | 白模表面应该转化成什么真实材质 |
| `LIVED-IN DETAIL` | 物件如何体现生活和使用状态 |
| `PHYSICAL RESPONSE` | 衣褶、重力、受压、接触如何体现动作 |
| `DETAIL FREEDOM` | 哪些细节允许模型自主补全 |

其中，本镜头最值得投入的是 `PHYSICAL RESPONSE`。

红娘指尖整理衣领所产生的压痕，比背景额外增加三件物品更能提升画面的生活感与可信度。

## 三、对当前D路线的建议

**保留D作为当前生产基线，不立即更换。**

下一轮只验证一个方向：

```text
现行 D

Gate 0 写实背景
＋ WM2 精细人物道具
＋ 双人联卡
＋ 现行剧情文本

            ↓ 局部简化

候选简化方案

Gate 0 写实背景
＋ WM-L 简化人物道具
＋ 双人联卡
＋ 强化材质与动作细节文本
```

输入仍然只有两张参考图，继续在同一混合底图内完成前景与背景的空间组织。

---

## 最终回答用户最初的问题

**是的，提示词上非常值得做文章，而且现有实测已经提供了足够的理由去验证这个方向。**

别人用比较简单的白模依然能生成丰富画面，很可能是因为他们把模型擅长补全的材质、工艺、褶皱、生活痕迹和微观光影留给了生成阶段，同时用白模控制了真正决定画面空间关系的内容。

对于《西厢记》这个项目，我最推荐的原则是：

**白模负责物体在哪里、形状如何、谁挡住谁、谁碰到谁、光从哪里来。**

**提示词负责物体是什么材质、怎样制作、怎样使用、怎样受力、怎样呈现生活细节。**

**冻结锚和人物联卡负责保证这一切仍然属于同一个场景、同一批人物。**

只要这三者的职责划分准确，就有机会同时降低白模制作成本、提高画面丰富度，并维持现有的场景一致性。
