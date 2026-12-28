# Gemini 独立评估报告：3D 古寺直出渲染 → `nano-banana-3` Image2Image 变量延展

> **立论边界声明**：本报告严格区分三类信息——
> - **【已事实核实】**：来自共同事实包及本轮对 4 张 `src_*.jpg` 的直接目检；
> - **【工程推断】**：基于多模态图像编辑模型（Gemini 图像系列 / `nano-banana-3`）的条件重渲染机理与影视摄影提示词工程推演；
> - **【待验证假设】**：尚未实跑 OpenArt `nano-banana-3` 通道、需本轮矩阵出图验收后方能确认的结论。

---

## 零、源图目检补正（【已事实核实】）

实际审阅 4 张缩略图后，发现若干会影响提示词与变量设计的**关键视觉事实**（含对背景摘要的 3 处细部纠偏）：

1. **[src_wide.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_banana/src_wide.jpg)**（1280×691，1.852:1）
   - **灯笼真实数量**：大殿正檐下实际为 **6 只**红灯笼（左 3 右 3，空出正中明间），而非 8 只；另左廊露出 3 只、右廊近景 3 只，全画面共 **12 只自发光红灯笼** + **4 座发光石灯笼**（前景左/右各 1 大，台基左 1 中，右下草丛 1 小）。
   - **隐藏 CG 破绽（格扇门亮黄背光）**：大殿全部格扇门的菱花格内均呈现**均匀明黄透光**，白天视觉上如同殿内开了强暖光灯箱，必须在白天/阴天指令中与灯笼一并熄灭。
   - **空间口袋极佳**：香炉左侧及左前方的青石板院面非常开阔无遮挡，是全景加人物的最佳落点。
2. **[src_middle.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_banana/src_middle.jpg)**
   - **香杆 CG 破绽**：青铜香炉内插着十几根极粗、高饱和鲜红的香杆（观感偏塑料红棒），需在重绘时顺带修正为纤细暗红/棕木香枝与自然灰烬。
   - **前景遮挡与比例尺**：最左侧有半座近景石灯笼切入画框；香炉（约 1.2–1.4m）与身后石栏望柱（约 0.95m）构成极精准的人物身高参照系。
3. **[src_detail.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_banana/src_detail.jpg)**
   - **纠偏**：画面中**并无铜铃**（铜铃位于 `src_eaves.jpg` 右下角）。
   - **最显著材质破绽**：灯笼垂穗呈硬质塑料管状；梁枋上的八瓣金花浮雕完全复制粘贴；弧形雀替与红柱漆面偏光滑均匀。此图最适合测试「微材质去 CG」与「戏剧侧光」。
4. **[src_eaves.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_banana/src_eaves.jpg)**
   - **纠偏**：缩略图中未见明显飞鸟；右下角悬有一枚铜风铃。
   - **模型复用痕迹**：5 只脊兽明显由两套偏卡通圆润的低模交替复刻（1/3/5 同款、2/4 同款），瓦当八瓣莲花机械全等，背景远山呈程序化锯齿松林剪影。

---

## Q1｜机制与可控性

### 1. `nano-banana-3` 在 image2image 中的几何保留机理与破损预判（【工程推断】）

与传统扩散模型外挂 ControlNet（显式像素级 Canny/Depth 硬锁）不同，`nano-banana-3` / Gemini 图像系列属于**原生多模态联合注意力条件重渲染（Soft Structural Anchoring）**：它将原图编码为视觉 Token，在语义与空间布局层与文本指令对齐，再从头合成新像素。由此决定其「强语义重打光、弱高频像素硬锁」的双面性：

| 画面元素 | 典型表现（保留 / 重画 / 易弄坏） | 机理成因与对策 |
| :--- | :--- | :--- |
| **大殿屋顶轮廓、红柱阵列、石阶与香炉中轴、角塔位置** | **强保留**（只要不改动镜头焦段与构图词） | 低频全局结构占据最高跨模态空间注意力权重，是模型最稳的骨架锚点。 |
| **木纹/漆面风化、砖石苔藓、天空云层、大气散射、水面湿反光** | **高质量重画（核心红利区）** | 属于语义级微观表皮与光学属性，模型用真实摄影先验覆盖 3D 均质着色器，去 CG 效果最显著。 |
| **重复瓦当、格扇菱花、八瓣金花彩画** | **易弄坏（轻度融化/错位）** | 1K 分辨率下高频周期网格超出视觉 Token 精细编码带宽，重绘易出现格数漂移、花瓣粘连或糊成网点。需用 `crisp fine carved details` + 禁过度失焦来托底。 |
| **悬空红灯笼串与细铁链** | **高危（数量增减 / 断链 / 白天仍亮）** | 细链像素极窄易断裂；且源图灯笼亮度极高，若仅写「daytime」而不显式命令熄灭，视觉亮度先验会迫使灯笼继续自发光。 |
| **细密石栏杆与望柱** | **中高危（暗部/遮挡下歪斜错位）** | 镂空菱形栏板在夜间低照度或前景叠加人物时，极易发生柱距不均或与人物腿部融边。人物务必远离栏杆。 |
| **脊兽（`src_eaves.jpg`）** | **两难区（要么留卡通剪影，要么变数量/换造型）** | 源图轮廓本身偏圆滑低模。强锁轮廓会保留玩具感；放开材质重雕又可能让 5 只变成 4 或 6 只。需显式声明 `exact count of five weathered terracotta ridge beasts`。 |
| **远山与天空** | **易过度重画（仙侠化）** | 原图远山低模且信息稀疏，模型倾向用「桂林奇峰/仙侠云海」填补。必须约束为朴素低缓的写实林山薄雾。 |
| **地面已有落黄叶** | **换季必穿帮区** | 做春樱时，若只改树不指令清空地面黄叶，模型大概率输出「树上粉樱 + 地上铺满秋黄银杏叶」的季节错乱。 |

---

### 2. 锁几何 + 改变量的提示词模块顺序与句式规范（【工程推断】）

因 `autoEnhancePrompt: false`，每词直通模型，**必须使用精确英文摄影与物理光照语言**，按以下 **5 段固定模块顺序**组织（前置权重最高，不可倒置）：

1. **`[M1 参考图角色与任务声明]`**：先定性这是「基于参考图实景的真实摄影重拍/重打光」，而非自由创作。
2. **`[M2 KEEP / 几何与机位硬锁]`**：**必须显式写出**保留原机位、焦段、建筑布局、柱位、屋顶轮廓、石阶与香炉位置——在原生多模态模型里，明确枚举关键刚性锚点（anchor inventory）能显著降低模型重绘时的结构漂移。
3. **`[M3 变量注入指令（Delta Only）]`**：只写「发生了什么变化」（时段/光线/天气/季节/灯笼开关/人物），且**严控单图核心变量 ≤ 2 个**。
4. **`[M4 材质去 CG 与光学胶片语言]`**：用真实相机光学与物理风化词汇，自然替代 3D 塑料感。
5. **`[M5 负向边界约束]`**：置于文末，使用客观剔除句式（`No ...`），严禁触发反向视觉词（见 Q3-3）。

#### 可直接抄用的通用提示词积木（英文母版）

```text
[M1 - ROLE & MODE]
Photorealistic live-action film still re-photographing the exact ancient Chinese temple scene from the reference image.

[M2 - GEOMETRY & CAMERA LOCK]
Strictly preserve the exact camera angle, focal length, framing, and architectural geometry of the reference image: keep the exact roof silhouette, upturned eaves, column spacing, painted bracket sets (dougong), lattice doors, stone balustrade posts, central stone staircase, bronze incense burner placement, stone lanterns, side corridors, and background pagoda/mountain placement unchanged.

[M3 - VARIABLE DELTA]
{在此插入具体变量模块：白天熄灯 / 黄昏蓝调 / 深夜主光 / 春樱换季 / 雨后青冷 / 人物动作}

[M4 - MATERIAL REALISM & OPTICS]
Upgrade all surfaces to authentic weathered physical materials: aged timber with fine wood grain and flaking mineral pigment, patinated oxidized bronze, hand-carved lichen-dusted limestone, irregular handmade clay roof tiles with subtle moss and soot, and natural organic foliage with varied leaf translucency. Shot on 35mm anamorphic cinema lens (ARRI Alexa 35 aesthetic), natural film grain, subtle optical vignetting, realistic atmospheric depth haze, physically plausible global illumination and contact shadows.

[M5 - NEGATIVE BOUNDARIES]
No changes to architectural layout or camera perspective, no modern clothing or objects, no oversaturated neon glow, no text, no watermarks, no borders, no logos.
```

---

### 3. 参考图数量与分辨率/比例预处理（【工程推断】+【已事实核实】）

1. **参考图数量：本轮必须坚持「单图参考（1 张对应机位源图）」**
   - **绝对禁止把多机位源图（如 `src_wide` + `src_detail`）混传进 `visualReferences`**。
   - **原因有二**：
     - **机位与尺度串扰（Viewpoint/Scale Bleed）**：多参考图下模型会混合注意力，把特写图里的大灯笼、粗斗拱或 `src_eaves` 的铜铃错误注入全景画面，导致焦段前冲、构图变形。
     - **CG 质感自增强**：其余 3 张源图同样带有 3D 塑料光泽与重复贴图，喂给模型不仅不能「教它什么是真实材质」，反而会双倍锁死 CG 感。
   - **唯一例外（【待验证假设】）**：未来若接入特定古装角色定妆图，才采用 `2 张异构参考（图1纯场景 + 图2纯人物服装）` 并用索引声明隔离；本轮独立探究不涉及既有角色资产，全批次单图最纯净。

2. **分辨率与比例预处理：必须先无损居中裁成 16:9，绝不让模型硬套**
   - 【已事实核实】源图 PNG 为 `2400×1296`（`1.852:1`，约 15MB），而 OpenArt 输出锁定 `16:9`（`1.778:1`），横向差值约 **4.17%**。
   - 若直接上传 `1.852:1`，`nano-banana-3` 要么轻微横向挤压（柱子与香炉变瘦），要么在上下边缘自由脑补天空/地砖，破坏机位对齐，甚至超出通道上传体积限制。
   - **操作规范**：上传前离线对原始 2400×1296 PNG 做**精确居中裁切至 `2304×1296`（精确 16:9，左右各仅裁 48px / 2%，零几何拉伸）**，再导出为高画质无压缩感 JPG（quality 95，约 2–3MB）或 1920×1080 PNG 上传拿 handle。

---

### 4. 白天熄灯 vs 夜晚主光的可控写法（【工程推断】）

#### A. 白天熄灭灯笼（破解源图最大 CG 破绽）
不能只写 `turn off lanterns`，必须执行**「灯笼断电 + 石灯笼掏空 + 格扇门去黄光」三联动**：

```text
[DAYLIGHT UNLIT OVERRIDE]
All hanging red silk lanterns are completely UNLIT and turned off in daylight, appearing as matte deep crimson woven silk with subtle ribs, natural fabric creases, and dark unlit interiors — zero internal light emission or glow. All stone garden lanterns have dark, empty shadow-filled firebox chambers with no candles. The wooden lattice doors reveal the deep shaded darkness of the temple interior through weathered, unlit off-white mulberry paper panels, eliminating any artificial yellow backlight.
```

#### B. 夜晚点亮灯笼并成为主光（防全图重画 & 防赛博霓虹红）
核心秘诀：**锁定 2300K–2500K 烛火暖琥珀光谱 + 平方反比急衰减 + 7000K 冷蓝月光对冲**，避免红通道过饱和溢出：

```text
[NIGHT CANDLELIT PRIMARY LIGHT]
Deep tranquil night under cool silver-blue moonlight (7000K) filtering from upper left, casting soft dark indigo ambient fill across the gray clay roof tiles and distant misty hills. The hanging silk lanterns and stone garden lanterns are now the primary warm practical light sources, lit from within by flickering real candles (2300K–2500K warm amber-gold cores softening into rich deep vermilion through textured silk, strictly natural candlelight — never neon, harsh red, or oversaturated). Soft warm pools of light spill downward onto the painted dougong brackets, red lacquered columns, carved stone railings, and courtyard flagstones with rapid, physically realistic inverse-square falloff into deep velvet shadows. Subtle uneven warm candlelight glimmers softly from deep inside the central lattice doors, illuminating wispy gray incense smoke rising from the bronze burner.
```

---

### 5. 大场景加人物的风险与最稳写法（【工程推断】）

#### 5 大高频翻车模式
1. **尺度崩坏（巨人/矮人）**：模型误判台基纵深，常把人画成比 1.3m 香炉矮一截，或站石阶上快顶到檐口。
2. **接地漂浮（贴纸感）**：鞋底缺接触阴影（Contact AO）或投影方向与建筑主太阳光相反。
3. **直视镜头 & 小脸崩坏**：人物转头盯相机破坏电影感，且 1K 全景里几十像素的人脸必然五官扭曲。
4. **服饰朝代穿帮**：混入现代游客外套/运动鞋、日式和尚笠袍、或廉价仙侠亮片纱衣。
5. **复杂遮挡融边**：人物站在石栏杆后或石灯笼缝隙里时，身体边缘与镂空石雕粘连畸变。

#### 最稳人物写法（2 套可直接抄用配方，单图无需额外人物参考）

- **最稳配方 1（中近景 `src_middle` — 单人僧侣上香，3/4 背侧影）**：用香炉与栏杆做硬身高锚点，彻底避开正脸。
  ```text
  [CHARACTER - MONK OFFERING INCENSE]
  Add one middle-aged Chinese Buddhist monk standing naturally on the open stone flagstones just to the left of the bronze incense burner, seen in a three-quarter rear-side profile facing the burner and hall (not looking at the camera). Scale anchor: his shoulder height aligns roughly with the top rim of the bronze incense burner, and the crown of his shaved head sits slightly above the stone balustrade posts behind him. Wearing a weathered, faded ash-grey coarse linen monk robe (sengyi) with natural heavy fabric folds and worn cloth shoes, bowing slightly with hands pressed together holding three thin burning incense sticks. Full feet cleanly planted on the stone tiles with crisp contact shadows and directional ground shadow matching the temple columns.
  ```

- **最稳配方 2（全景 `src_wide` — 远景 1 名扫叶僧人，尺度克制、留白开阔）**：验证大场景人类比例尺与空间空气感。
  ```text
  [CHARACTER - DISTANT SWEEPING MONK]
  Add one lone Buddhist monk in the open stone courtyard to the left-front of the bronze incense burner, positioned well clear of the stone lanterns and stairs. Scale anchor: small human scale proportional to the monumental hall, roughly 1.7 meters tall relative to the 1.3-meter bronze burner and 3-meter central doors. Seen from a three-quarter rear angle, wearing a plain faded ochre-grey linen robe, gently sweeping fallen leaves with a rustic bamboo broom. Natural grounded feet, matching directional morning shadow across the flagstones, unobtrusive candid documentary moment.
  ```

---

## Q2｜变量矩阵方案（推荐 8 张核心 = 240 credits，可扩展至 10 张 = 300 credits）

### 关键策略决策回答

1. **必须留 1 张「控制组」（`V01`）吗？——必须，且是整批实验的基石。**
   - 原因：没有同场景、同季节、同白昼的控制组，就无法区分「模型去 CG 写实化与几何锁定本身的能力」和「强变量（夜景/换季/加人）带来的结构漂移」。`V01` 同时承担**验证白天熄灯 + 格扇门去黄光**这一最关键纠偏任务。
2. **「落樱」与金黄银杏的冲突取舍：做「彻底春樱换季（整树换樱 + 地叶换瓣 + 飘落）」，不做「秋树配粉樱」混搭。**
   - 原因：银杏金黄（深秋）与樱花盛放（仲春）存在不可调和的物候与色彩冲突（高饱和黄+粉白易显脏乱 AI 廉价感）。真正科学的正交对照是 **`V01（秋日白天控制组）` vs `V04（同机位彻底春樱版）`**，并增配 **`V05（`src_eaves` 翼角特写春樱飘瓣）`** 兼顾宏观换季稳健性与微观落樱氛围美感。
3. **夜晚/蓝调选哪张源图？要不要黄昏过渡态？——双张分工，一定要有黄昏过渡态！**
   - **黄昏蓝调初亮灯（`V02`）用 `src_wide`**：全景能完整呈现暮紫渐变天际、远山剪影、角塔与刚点亮的暖灯之间的冷暖平衡，是最容易出大片且风险低于全黑夜的黄金时段。
   - **深夜冷月暖灯主光（`V03`）用 `src_middle`**：中近景把 6 只灯笼、斗拱彩画、格扇微光、香炉与青烟推到视觉中心，能最严苛检验局部光源衰减、彩画受光与暗部保真。
4. **色彩变量怎么测才有意义？——绝不测「无光硬套滤镜」，必须绑定真实气象与胶片光学动机。**
   - 与 `V01`（中性自然秋日晴光）构成三点色温光谱对照：
     - **`V06`（青冷低饱和 — 雨后阴天漫射光，`src_wide`）**：测试青灰湿瓦、湿石板镜面倒影、宋画低饱和青黛+暗朱砂色调；
     - **`V07`（暖金高反差 — 日落斜阳侧逆光，`src_detail`）**：测试 3200K 暖金光刀扫过贴金斗拱与斑驳红柱的微距质感与冷暖阴影张力。
5. **人物放哪张、几人、何身份动作？**
   - 主测 **`V08`（`src_middle`，1 名灰袍僧人于香炉左侧 3/4 背侧上香，清早微光）**：既有香炉/石阶双比例尺，又无前景石灯笼遮挡，且「上香动作 + 烟雾逆光」可一步验透人物尺度、落地影、衣褶光影与场景互动。
   - 若预算允许增至 9–10 张，补充 **`V09`（`src_wide` 远景 1 名扫叶僧人）** 验广角大尺度人物，以及 **`V10`（`src_detail` 深夜灯笼近景）** 验极近距丝绸透光与彩画反光。

---

### 完整 8 张核心矩阵（240 credits）+ 2 张可选扩展（总 300 credits）

> 全部基于「预处理居中裁切 16:9 的单张源图」+ `autoEnhancePrompt: false` + 上述 `[M1]+[M2]+[M4]+[M5]` 骨架拼接下表 `[M3]` 变量配方。

| 编号 | 源图 | 核心变量（≤2） | 实验目的（要测什么） | 预期最高风险 | 核心评分要点 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **V01（控制组）** | `src_wide` | 白天熄灯 + 纯去 CG 写实化（不改季/光向/人） | 基线标定：几何锁定率、白天灯笼/格扇熄灭成功率、去塑料感上限 | 灯笼仍有微弱发光残留；远山被擅自改成奇峰 | 几何 1:1 吻合、12 灯笼全暗、格扇无黄光、银杏叶变自然 |
| **V02（黄昏过渡）** | `src_wide` | 暮色蓝调黄昏 + 灯笼初亮 | 测冷暖双光源过渡态与全景天际/建筑剪影氛围 | 天空过度紫红网感；栏杆暗部糊成一片 | 暮蓝天光与初亮暖灯平衡、石灯笼微亮、角塔与远山空气透视 |
| **V03（深夜主光）** | `src_middle` | 深夜冷月 + 暖灯为主光源 | 测极限重打光（白天翻黑夜）、局部光照衰减、香烟逆光与彩画受光 | 灯笼炸成赛博霓虹红；全图死黑无暗部；栏杆变形 | 2400K 真实烛光衰减、斗拱彩画暖反光、香烟通透、格扇内微弱佛灯 |
| **V04（春樱全换季）** | `src_wide` | 银杏→盛放春樱 + 地面换瓣飘樱（柔和春光熄灯） | 测大面积跨季植被替换时，建筑几何能否纹丝不动 | 地上仍留秋黄银杏叶（季节穿帮）；樱花太粉像塑料假花 | 树冠+地面全换自然淡粉白樱、飘瓣稀疏克制、建筑/石灯笼零位移 |
| **V05（落樱特写）** | `src_eaves` | 背景换春樱 + 前景飘瓣 + 脊兽/瓦当去 CG 写实 | 测长焦浅景深落樱美感、微距材质重塑、5 只脊兽保真度 | 脊兽数量变 4/6 只或保留卡通玩具感；瓦当花纹融化 | 5 只脊兽写实陶雕化且数量不乱、瓦片苔藓真实、风铃与樱瓣景深自然 |
| **V06（青冷雨后）** | `src_wide` | 阴雨后漫射光 + 青冷低饱和湿润质感（熄灯） | 测去掉晴天硬投影、全地面湿润倒影、宋画级低饱和青黛色彩控制 | 原图太阳向右硬投影去不干净（幽灵影）；画面发灰发闷 | 硬投影彻底消失、青石板湿润镜像倒影自然、红柱变湿润暗朱砂 |
| **V07（暖金斜阳）** | `src_detail` | 低角度 3200K 暖金侧逆光 + 强冷暖光影（灯笼熄灭） | 测微距级木作/彩画/贴金/丝绸材质去 CG 上限与电影高反差色彩 | 灯笼仍像内部通电；八瓣金花粘贴感未打破 | 夕阳斜切金光与檐下冷蓝阴影层次、漆面斑驳粉化、灯笼呈自然丝绸半透 |
| **V08（人物融合）** | `src_middle` | 加 1 名灰袍僧人上香（3/4 背侧）+ 清早柔斜光（熄灯） | 测大场景塞人物的尺度比例、接地阴影、服饰考据与建筑遮挡融合 | 人物过矮/过高；脚底漂浮；脸转过来崩坏；香杆依然粗红 | 身高严合香炉/栏杆比例、接地影与柱影同向、粗麻僧袍真实、香杆改细 |
| *V09（可选扩展）* | `src_wide` | 全景加 1 名远景扫叶僧人 + 晨雾清光（熄灯） | 测广角小尺度人物不崩坏与薄雾纵深 | 小人糊成剪影或漂浮 | 远景比例克制真实、晨雾自然分层 |
| *V10（可选扩展）* | `src_detail` | 深夜特写：2 只灯笼主光照亮斗拱彩画 | 测极近距烛光穿透蚕丝纹理与木作暗部材质 | 灯笼骨架网格扭曲、丝穗融化 | 灯笼丝绸经纬与烛芯热区真实、无霓虹溢出 |

---

### 每张核心图可直接抄用的完整 `[M3]` 变量模块（拼接通用 `[M1]+[M2]+[M4]+[M5]` 即可直发）

- **V01（`src_wide` 控制组）**
  ```text
  Maintain crisp, natural late-autumn late-afternoon sunlight coming from the left matching the reference shadow direction, with natural pale blue sky and subtle high wispy clouds over realistic misty pine mountains. Replace the rigid golden leaves with authentic varied autumn ginkgo foliage and organic scattered leaves on weathered uneven stone flagstones. All hanging red silk lanterns are completely UNLIT and turned off in daylight, appearing as matte deep crimson woven silk with dark unlit interiors — zero internal glow. All stone garden lanterns are unlit with dark empty fireboxes. The wooden lattice doors show dark shadowed hall interiors behind weathered unlit off-white mulberry paper, with zero yellow backlight.
  ```
- **V02（`src_wide` 黄昏蓝调过渡）**
  ```text
  Transform lighting to tranquil twilight blue hour just after sunset: the sky grades from deep dusty indigo above to a muted pale amber-rose glow low behind the distant misty mountain ridge. Ambient cool twilight fills the courtyard and softens shadows on the damp gray roof tiles and autumn ginkgo trees. All hanging red silk lanterns and stone garden lanterns have just been freshly lit by warm flickering candles (2400K warm amber-gold cores softening through deep crimson silk, never neon), casting gentle nascent warm pools onto the eaves, red columns, and stone railings. Faint warm altar candlelight softly glimmers through the central lattice doors.
  ```
- **V03（`src_middle` 深夜冷月主光）**
  ```text
  Transform the scene into deep peaceful night under cool silver-blue moonlight (7000K) from upper left. The six hanging silk lanterns and stone lanterns serve as the primary warm practical lights, lit from within by real candles (2300K–2500K warm amber-gold centers tapering to rich deep vermilion silk, strictly natural candlelight — never neon red). Soft warm light spills onto the carved painted dougong brackets, aged red columns, balustrade tops, and dark courtyard stones with realistic rapid falloff into deep velvet shadows. Subtle uneven warm candlelight emanates from deep inside the central lattice doors. Refine the incense in the bronze burner into realistic thin dark-brown incense sticks with glowing ember tips and delicate illuminated smoke curling into the night air.
  ```
- **V04（`src_wide` 春樱全换季）**
  ```text
  Transform the season completely from autumn to mid-spring: replace both large golden ginkgo trees on the left and right entirely with mature blooming pale pink-and-white cherry blossom (sakura) trees with gnarled dark bark and layered translucent blossoms. Remove all golden autumn leaves from the stone courtyard and replace them with naturally scattered pale pink cherry petals resting on the gray flagstones, plus a sparse, gentle drift of soft-focus petals floating in a light spring breeze. Soft clear morning spring sunlight from the left illuminates the temple under a luminous pale spring sky. All hanging red silk lanterns and stone lanterns are completely UNLIT in daylight (matte dark crimson silk, no internal glow), and the lattice doors show dark shadowed interiors behind unlit off-white paper.
  ```
- **V05（`src_eaves` 翼角春樱特写）**
  *(注：此张 `[M2]` 需额外加入：`Keep the exact count of five ridge beasts along the upturned roof ridge, the row of round eaves tiles, and the single hanging bronze wind bell at the lower right.`)*
  ```text
  Transform the out-of-focus background golden trees into lush blooming pale pink-and-white spring cherry blossom canopies bathed in soft luminous morning sunlight, with delicate distant mountain mist. Add a few airy, gently drifting pale cherry blossom petals crossing the foreground and mid-ground with subtle natural motion blur and creamy telephoto bokeh. Upgrade the five ridge beasts from smooth shapes into authentic hand-carved weathered dark gray terracotta sculptures with subtle mineral patina, fine chips, and dry lichen; add subtle hand-crafted variation, age cracks, moss in tile crevices, and tarnished verdigris patina to the hanging bronze corner bell.
  ```
- **V06（`src_wide` 雨后阴天青冷低饱和）**
  ```text
  Transform weather and color palette into a quiet, misty overcast morning right after light spring-autumn rain, inspired by understated Song-dynasty cinema aesthetics (cool slate-teal, desaturated wet moss, and deep damp cinnabar tones). Eliminate all harsh direct sunlight and hard directional shadows completely; illuminate the scene with soft, cool diffused overcast sky light (6800K) and pale misty fog shrouding the distant mountains and pagoda. Every stone flagstone, roof tile, and stone railing is dark and wet, showing subtle natural sheen and soft reflections of the darkened eaves and wet muted amber-bronze foliage. All hanging silk lanterns and stone lanterns are completely UNLIT in daylight, hanging damp and dark crimson with zero glow; lattice doors show dark shadowed hall interiors.
  ```
- **V07（`src_detail` 暖金斜阳高反差微距）**
  *(注：此张 `[M2]` 锁两只灯笼位置、铁链、斗拱、红柱、雀替与格扇门构图)*
  ```text
  Transform lighting to dramatic late golden hour: low-angle raking warm sunlight (3200K) from the lower left slices across the red lacquered columns, carved wooden corbels, chipped gilded floral reliefs, and peeling mineral blue-green pigments, while the deep recessed eaves above fall into rich cool slate-blue ambient shadow. Both hanging red silk lanterns are UNLIT from inside, showing authentic woven crimson silk fibers with fine bamboo ribs and soft frayed silk tassels (not stiff tubes), gently rim-lit and partially translucent only where the warm sun grazes their left edges. Lattice doors show deep cool interior shadows behind weathered unlit paper.
  ```
- **V08（`src_middle` 僧人上香人物融合）**
  ```text
  Set the lighting to crisp serene early morning sunlight from the left with delicate mist in the shaded eaves. All six hanging silk lanterns and stone lanterns are completely UNLIT in daylight (matte crimson silk, dark empty stone fireboxes), and lattice doors reveal dark unlit interior shadow. Refine the incense in the bronze burner into realistic thin brown incense sticks with wispy sunlit smoke. Add one middle-aged Chinese Buddhist monk standing naturally on the open stone flagstones just to the left of the bronze incense burner, seen in a three-quarter rear-side profile facing the burner and hall (never facing the camera). Scale anchor: his shoulder height aligns roughly with the top rim of the bronze burner and the crown of his shaved head rises slightly above the stone balustrade posts behind him. Dressed in a plain weathered ash-grey coarse linen monk robe (sengyi) with realistic heavy drape and cloth shoes, gently bowing while holding thin burning incense sticks. Both feet rest firmly on the stone tiles with crisp contact shadows and directional ground shadow strictly matching the hall columns.
  ```

---

## Q3｜验收与路线判断

### 1. 6 维量化验收评分体系（每维 1–5 分）

| 维度 | 1 分（彻底失败） | 3 分（可用底线/概念级） | 5 分（电影级可交付） |
| :--- | :--- | :--- | :--- |
| **D1 去 CG 写实度** | 一眼 Blender/游戏截图，塑料高光与复制贴图明显 | 整体像实拍但放大仍见灯笼/彩画/树叶微塑料感 | 媲美 35mm 实景电影剧照，木石瓦漆风化经得起 100% 检视 |
| **D2 几何与机位保真** | 换机位/焦段、大殿结构重组、香炉或栏杆消失 | 宏观骨架一致，但灯笼少 1 只或栏杆/瓦当局部轻微漂移 | 相机视角与刚性建筑骨架近似像素级对齐，零数量增减 |
| **D3 变量命中与物理逻辑** | 没改出要求变量，或白天灯笼仍亮/春樱配秋叶 | 核心变量明确到位，存在 1 处轻微物理违和（如残留淡投影） | 变量完全精准且全局物理自洽（光影、地面落物、空气介质全联动） |
| **D4 光学、介质与色彩** | 霓虹色溢出、死黑/死白过曝、滤镜感廉价 | 氛围成立但暗部发灰或局部光照衰减不够真实 | 色温层次与平方反比衰减可信，烟雾/湿反光/散景具影视级影调 |
| **D5 人物融合度** *(仅人物图)* | 比例错乱、脚底悬空、正脸崩坏或服饰穿帮 | 比例与朝代基本对，但边缘微虚或投影略弱 | 尺度严合锚点、接地影精准、衣褶与环境光完全咬合，零拼贴感 |
| **D6 完整度与瑕疵率** | 出现文字水印、断链悬浮、严重结构畸变/融边 | 边缘存在 1–2 处细微高频融化（如角落瓦当微糊），不影响观感 | 全图无任何明显 AI 瑕疵、断链、伪影或违规元素 |

---

### 2. 路线成立判定标准与生产分工边界（【工程推断】+【待验证假设】）

#### A. 判定红线
- **判定「路线成立（可进入实景化/关键帧重绘管线）」**（【待验证假设】，待 8 张实测检验）：
  - 8 张核心图中 **≥ 6 张综合均分 ≥ 4.0**；
  - `V01（控制组）` 的 **D1 ≥ 4、D2 ≥ 4.5**，且白天 12 只灯笼 + 格扇门黄光 100% 熄灭；
  - 至少 1 张夜景（`V02/V03`）无霓虹化过曝且 D4 ≥ 4；
  - `V04` 无季节穿帮且 D2 ≥ 4；
  - `V08` 人物融合 D5 ≥ 4（一次或两次抽卡内稳定命中）。
- **判定「仅可作概念设定/LookDev 参考，不可直入连续生产」**：
  - 若 D1 极惊艳（4.5+）但 **D2 普遍 ≤ 3.5**（每次重打光都悄悄改斗拱/柱距/望柱数/灯笼数），说明模型在做「语义重绘」而非「受控重打光」，跨镜头切机位必然穿帮；
  - 或人物图必须抽卡 5 次以上才能不崩比例/落地影，单位镜头成本与不可控性过高。

#### B. 若成立：它在「3D 完整搭景 → Banana 重打光/换季/加人 → 成片」中的分工与边界

| 环节 | 3D 管线（Blender / Cycles）不可替代的职责 | Banana（`nano-banana-3`）真正擅长的边界 |
| :--- | :--- | :--- |
| **空间与透视** | **绝对主权**：定死建筑拓扑、多机位透视一致性、精确镜头运动轨迹与景别调度 | **严禁越权**：不得用 Banana 脑补建筑背面或自行换机位 |
| **表面与光学** | 做到「大形准确、材质分区明确、基础光向对」即可停手（**无需死磕百万扫描材质与超长采样降噪**——省下 70% 3D 资产打磨时间！） | **主力降维打击区**：把中等写实度 3D 灰白/基础着色渲染一键提升为电影实景质感、换时辰、换季节天气、补自然烟雾与花瓣 |
| **人物与连续动画** | 远景群像或需要严格多帧口型/肢体连续的镜头，需靠 3D 绑定或独立角色管线控帧 | **适合**：静态空镜、漫剧定格关键帧、远/中景背侧氛围人物、图生视频（I2V）的**高质量首帧输入**；**不适合**：同一主角跨 10 个连续正反打镜头的直接单图重绘（仍会脸漂/衣漂） |

#### C. 若不成立：最可能的 3 个工程瓶颈（【工程推断】）
1. **无硬几何锁带来的高频纹理漂移**：`src_wide` 与 `src_middle` 分别喂给 Banana 重打光后，两张图里同一个大殿的彩画花纹、瓦片苔藓甚至脊兽细节会各长各的（跨机位资产一致性瓶颈）。
2. **源图「错误高亮先验」污染**：3D 渲染阶段把白昼灯笼和格扇门做成了自发光，会迫使 Banana 耗费大量注意力去「对抗原图像素」（**关键逆向优化结论**：如果后续真走 3D→Banana 管线，**Blender 端白天渲染应直接关掉灯笼自发光与格扇背光、把香杆做细、甚至输出极净的中性灰晴光底图**，喂给 Banana 的上限会再暴涨一档！）。
3. **1K 分辨率瓶颈**：`nano-banana-3` 1K 输出在全景 `src_wide` 上对细密斗拱、格扇与远景人脸像素预算偏紧，进成片大屏仍需二次无损超分（Upscale）配合。

---

### 3. 必须严格遵守的禁止项清单（红线）

1. **禁止在提示词里出现反向触发词**：严禁写 `remove CG look`、`not a 3D render`、`fix Blender Cycles artifacts`、`no plastic shader`——多模态模型对否定词敏感度弱，提及 `3D render / CG / Blender` 反而会激活 CG 视觉分布；必须用**正向物理摄影词汇**（`35mm film still, weathered mineral pigment, natural optical vignetting`）覆盖。
2. **禁止单图塞入 ≥ 3 个强变量**：例如绝不要在一张图里同时要求「深夜 + 暴雨 + 换春樱 + 三个古装人打伞」——变量叠加超过 2 个后，模型为满足语义必然大幅放宽对参考图几何的约束，导致大殿走形。
3. **禁止同批次混传多张不同机位的 3D 源图作参考**：避免尺度/机位串扰与 CG 质感自增强。
4. **禁止不裁剪直接把 1.852:1 源图硬塞给 16:9 通道**：必须先离线无损居中裁成 16:9（2304×1296），杜绝隐性压缩或边缘脑补。
5. **禁止给大场景新加人物写「面向镜头 / 微笑 / 精致五官特写」**：1K 大景里强制画正脸几乎必崩，一律锁定 3/4 背影或纯侧影 + 明确场景物件身高锚点。
6. **禁止跨季硬混搭**：不把源图的金黄秋银杏与飘落粉樱强行并存；若做春樱，指令必须同步替换树冠与地面全部落叶。
7. **禁止脱离光照动机使用滤镜词**：不写 `cyberpunk neon`、`teal and orange filter`、`HDR ultra-vivid`、`anime style`，避免摧毁古寺庄严写实基调。
8. **禁止与主线资产混流**：严禁引入西厢记既有角色定妆/风格锁，严禁将本批探索图直接标记为已验收资产（保持 `approved_by: null` 与独立研究目录隔离）。
