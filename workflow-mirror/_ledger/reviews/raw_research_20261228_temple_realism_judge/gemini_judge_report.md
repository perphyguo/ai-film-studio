# 独立评判报告：古寺 3D → `nano-banana-3` 10 张成图的「实拍 vs 动画」光谱定位与工程诊断

---

## 核心结论先行

1. **制片人的直觉完全准确**：这 10 张成图整体落在 **1.9–3.3 分**（5 分为实拍电影静帧，3 分为高端游戏 CG / 动画电影静帧），全批平均约 **2.6 分**——本质上是**「带轻度后期润饰的 3D 渲染 / 高端游戏 CG」**，尚未跨过「实拍真人电影」的门槛（≥4.0 分）。
2. **整批最接近实拍的是 `08_middle_day_monk`（3.3 分）与 `07_middle_day_unlit`（3.1 分）**，其次是 `10_eaves_spring_sakura`（2.9 分，缩略图很唬人，100% 放大立刻露馅）；最偏动画/合成假感的是 `04_wide_night`（1.9 分）与 `03_wide_dusk_blue`（2.2 分）。
3. **最关键的机制发现（来自 [08_monk_center100.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/08_monk_center100.png) 的铁证）**：**不是 `nano-banana-3` 画不出实拍质感**——图 08 里模型从零新生成的**僧人本身达到 4.2/5 实拍水准**（光头肤色、耳廓次表面透光、粗麻僧袍织纹与重力垂坠感极像 35mm 实拍），但他身后紧挨着的台阶、格栅门、铜香炉却仍是 **2.6/5 的 Blender CG**，呈现出明显的「实拍演员抠像进 3D 虚拟棚」割裂感。
4. **病根权重**：这是三者叠加的结果，但主矛盾是 **`(a)` 源 3D 的低中频几何与光影先验（~45%）+ `(b)` `nano-banana-3` `image2image` 的「最小扰动像素保留/残差编辑」机制（~40%）形成死锁**；`(c)` 提示词缺少实拍介质词且强锁几何占次因（~15%），并把 `(b)` 的复制倾向推到了极限。
5. **诚实上限判定**：继续沿用「全彩 3D 成图 + 单图参考 + 几何强锁」喂 Banana，天花板在 **3.5–3.8 分**，**「完全现实风格（4.8–5.0 分）」不可达**。若要冲破 4.0 分，必须打破像素级风格继承（3D 改出无纹理灰模/素模物理灯底 + 挂真实古寺实拍图作双参考，或改走 3D Depth/Clay → 高重绘 Diffusion 管线）。

---

## 一、逐张「实拍 ←→ 动画/CG」光谱定位与排序

> **标尺定义**：`5.0` = 实拍真人电影静帧（经得起 100% 定格审视）；`4.0` = 准实拍/轻度 VFX 实拍；`3.0` = 高端游戏 CG（UE5 级）/ 写实三维动画电影静帧；`2.0` = 明显 3D 渲染/常规 CG 动画场景；`1.0` = 强风格化三维动画。

### 1.1 逐张打分与看图依据（01–10）

| 编号 | 文件 | 光谱分 (1–5) | 核心定位 | 一句话视觉依据（具体区域） |
|---|---|---:|---|---|
| **01** | [01_wide_day_control.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/01_wide_day_control.jpg) / [100%裁片](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/01_ctrl_center100.png) | **2.4** | 明显 3D 渲染 | 与源图 [wide.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/wide.png) 几乎像素级一致：白昼自发光红灯笼与明黄格栅门、平滑如橡皮泥的脊端鸱吻与墙脚青苔圆石、硬纸片状银杏叶、后山锯齿三角形松林、笔直如尺的瓦垄与柔糊柱状香火烟，全盘保留了 CG 感。 |
| **02** | [02_wide_day_unlit.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/02_wide_day_unlit.jpg) | **2.5** | 明显 3D 渲染 | 熄灭檐下红灯笼与石灯后略减一层塑料感，但大殿格栅门内部依旧发出不合白昼物理的均匀黄光；屋顶、台阶、栏板莲花望柱、银杏树冠和远山仍是未重绘的 CG 底图。 |
| **03** | [03_wide_dusk_blue.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/03_wide_dusk_blue.jpg) | **2.2** | CG + 假天色合成 | 天空压成了蓝紫黄昏，但左右银杏树冠、石阶、庭院地砖的硬边斜射阳光与高亮度毫无衰减，「黄昏天 + 午后直射日光」的光源矛盾让动画/贴片感比 01 更重。 |
| **04** | [04_wide_night.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/04_wide_night.jpg) / [100%裁片](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/04_night_center100.png) | **1.9** | 典型 CG 昼改夜穿帮 | 全批最假：深蓝星空下，两侧银杏树、大殿立面与庭院地砖仍维持白昼日光亮度与日光投影；灯笼亮着却没在红柱和石板上投出真实暖光池，[04_night_center100.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/04_night_center100.png) 与 [01_ctrl_center100.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/01_ctrl_center100.png) 殿面光比几乎无异。 |
| **05** | [05_wide_spring_sakura.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/05_wide_spring_sakura.jpg) | **2.7** | 中高档游戏 CG | 左侧重绘出的粉白樱花比原塑料黄银杏柔和自然，但右侧树冠仍可见原 3D 扇形叶面片染粉的尖硬轮廓；庭院地面仍残留大量金黄秋叶混着花瓣，侧廊与石灯仍在白昼亮灯，主体建筑 CG 感未变。 |
| **06** | [06_wide_rain_cool.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/06_wide_rain_cool.jpg) | **2.6** | 中高档游戏 CG | 湿润青石板反光与偏冷阴天略微压低了 01 的艳丽塑料味，但地面仍留有干地晴天的清晰方向影，银杏树叶依旧干爽高饱和暖黄、灯笼格栅仍发光，属于半截雨后调色。 |
| **07** | [07_middle_day_unlit.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/07_middle_day_unlit.jpg) | **3.1** | 高端游戏 CG（环境最佳） | 中景裁掉了最露馅的天空、后山锯齿树与塑料银杏；挂灯、石灯、格栅门黄光三处全灭，且铜香炉内原本粗红塑料感香杆被修成细暗棕香枝，物理可信度显著上升；但台阶棱角、菱形栏板、右下方圆鼓青苔石、香炉金属高光与柔糊香烟仍是典型 UE5 建筑漫游感。 |
| **08** | [08_middle_day_monk.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/08_middle_day_monk.jpg) / [100%裁片](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/08_monk_center100.png) | **3.3** | 局部实拍 + CG 场景（全批最高） | 第一眼最像真人电影：僧人光头、皮肤、手部持香、粗麻僧袍衣褶与落地影达到 **4.2 分实拍水准**；但 [08_monk_center100.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/08_monk_center100.png) 紧邻其右侧的香炉依然插满粗红亮棒、香烟如高斯模糊烟团，身后格栅门与石阶仍是规整 CG 材质，存在肉眼可见的「实拍人+CG 景」材质断层。 |
| **09** | [09_detail_day_unlit.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/09_detail_day_unlit.jpg) | **2.6** | 写实动画电影特写 | 两盏熄灭后的暗红哑光丝绸灯笼质感不错，但近景特写反而把 3D 资产的合成破绽全部放大：完全复制粘贴的八瓣贴金花、刀切般干净的红青蓝彩绘分界、程序化竖向拉丝红柱木纹、毫无灰尘积垢与漆裂的斗拱榫卯，叠加 1K 变软，酷似高预算三维动画电影特写。 |
| **10** | [10_eaves_spring_sakura.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/10_eaves_spring_sakura.jpg) / [100%裁片](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/10_eaves_center100.png) | **2.9** | 缩略图准电影 / 100% 露 CG 骨相 | 浅景深虚化、风化灰瓦、铜绿风铃与前景飘瓣在缩略图观感极佳（约 3.3 分）；但看 [10_eaves_center100.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/10_eaves_center100.png) 立刻回落：五只脊兽的硕大圆鼓眼、锯齿背鬃、圆点臀饰与规整圆底座是**典型的卡通/手办级三维建模造型**，兽头背后的粉樱甚至保留了原 3D 银杏叶面片的**尖锐三角形多边形几何切边**。 |

### 1.2 实拍接近度总排序（从最接近实拍 → 最偏动画/CG）

> **第一梯队（中近景，靠构图遮丑或新生成人物拉高真实感）**：`08 (3.3)` ＞ `07 (3.1)` ＞ `10 (2.9)`
> **第二梯队（标准游戏 CG / 动画背景质感）**：`05 (2.7)` ＞ `06 (2.6)` ≈ `09 (2.6)` ＞ `02 (2.5)` ＞ `01 (2.4)`
> **第三梯队（严重物理光影矛盾，呈假合成/动画片感）**：`03 (2.2)` ＞ `04 (1.9)`

**规律一目了然**：排名前三全部不是 `wide` 全景。只要大远景把「天空、后山锯齿树、整片卡片银杏、平滑鸱吻、整排大屋顶与平整石板地」全露出来，CG 感就会全面压倒实拍感。

---

## 二、病根归因：为什么看起来像动画/CG？

结论是 **(d) 三者叠加，但并非均分**，而是 **`(a) 源 3D 先验 (~45%)` + `(b) Banana i2i 像素保留机制 (~40%)` 构成核心死锁**，`(c) 提示词写法 (~15%)` 起到了推波助澜的锁死作用。

### 2.1 `(a)` 源 3D 本身的「低中频动画骨相」与物理破绽（~45%）
人眼判定「实拍 vs 动画」不是只看表层有没有脏迹或噪点，而是按**低频光影 → 中频轮廓熵增 → 高频微材质**自顶向下扫描的。对照四张源渲染（[wide.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/wide.png)、[middle.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/middle.png)、[detail.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/detail.png)、[eaves.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/eaves.png)），源 3D 在这三个频段都带着明显的 CG/动画特征：
- **中频几何过于规整且局部资产卡通化**：
  - [eaves.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/eaves.png) 五脊兽造型明显偏向 Q 版/手办雕塑；[wide.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/wide.png) 屋脊两端鸱吻过于平滑简洁。
  - [wide.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/wide.png) 与 [middle.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/middle.png) 栏板下方的苔藓石像光滑的绿褐色橡皮泥球（Metaball 感）；石阶每级棱线笔直如刀裁，毫无古寺百年踩踏的中央圆润凹磨；栏板望柱莲花头、瓦当花纹、斗拱与 [detail.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/detail.png) 的八瓣金花全部数学全等，零沉降、零歪斜、零缺角。
  - 植被与远景：[wide.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/wide.png) 后山山脊的锯齿三角形松林、银杏树的低模片状叶簇，以及悬浮感强的扁平地面落叶，一眼暴露游戏引擎/程序化散点。
- **低频光影与介质偏 CG**：白昼天空无真实大气散射层次与云微结构；暗部环境补光过于均匀、缺高对比阴影挤压；白昼全亮红灯笼 + 明黄格栅门背光制造了典型游戏自发光着色器假感；香炉升起的香烟是模糊团块，而非实拍中由层流转为湍流的细缕青烟。

### 2.2 `(b)` `nano-banana-3` `image2image` 的编辑机制：保像素、承风格、做残差（~40%）
与传统 Diffusion `img2img`（靠拉高 `denoise 0.65–0.80` 炸毁源图像素再用写实先验重画）不同，`nano-banana-3` 属于**指令驱动的多模态精准编辑模型**。它的核心训练目标是**最小扰动编辑（Minimal-Perturbation Editing）**：
1. **自动继承参考图的渲染域先验（Style Prior Inheritance）**：当输入 `Image 1` 是一张完整的 Blender CG 渲染图时，模型会先判断「这是一张高精 3D CG 图」，于是为了保证编辑区域与未编辑区域无缝融合，它默认**保留原图 90% 以上的低中高频像素与渲染风格**，只在提示词明确要求改动的地方做局部残差覆盖。
2. **四个不容置疑的图上证据**：
   - **证据一（[01_wide_day_control.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/01_wide_day_control.jpg) vs [wide.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/wide.png)）**：地面每一片银杏叶的位置、每一块石板的反光、香炉高光带乃至香烟形状几乎零位移复制——模型把「纯写实化控制」当成了近乎恒等映射（Identity Passthrough）。
   - **证据二（[08_monk_center100.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/08_monk_center100.png)）**：这是全批最具诊断价值的单张裁片。**僧人所占区域原本没有 3D 像素遮挡**，模型被迫从零调用自身摄影先验生成，结果画出了 4.2 分的真实人类皮肤、发茬、粗麻布纹与手部光影；而紧挨着僧人的石阶、格栅门与铜香炉因为底下有现成 3D 像素，模型直接照抄，保留在 2.6 分 CG 态！这铁证了**「不是模型不懂实拍，而是参考图像素锁死了模型不让它重画」**。
   - **证据三（[10_eaves_center100.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/10_eaves_center100.png)）**：哪怕换季成春樱，脊兽背后的樱花依然紧贴原 3D 银杏叶的**硬边三角/扇形面片**做像素级换色，并未按真实樱花枝簇重构几何。
   - **证据四（[04_wide_night.jpg](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/04_wide_night.jpg)）**：模型把「秋夜」执行成了「对天空区域做语义蒙版压暗+加星点」，完全没有重新推演全局光传输，导致阳光照亮的树冠和庭院日光投影原封不动。

### 2.3 `(c)` 本轮提示词策略的负反馈（~15%）
1. **过强的 `GEOMETRY & CAMERA LOCK` 把编辑幅度压死了**：本轮提示词逐机位详尽枚举了所有刚性锚点并强锁结构。对指令编辑模型而言，这种强约束等于显式下达「绝不要改原图像素结构」的信号，直接扼杀了模型修正 CG 刀切边缘、破损风化、瓦片微错位、树叶轮廓重构的自由度。
2. **摄影词汇流于标签，未下达「跨域重拍」与「物理光比/色比约束」**：只写 `35mm cinema prime`、`weathered mineral pigment`、`natural halation` 等修饰词，在强大 CG 视觉参考面前权重极低；且未明确要求**降低彩绘饱和度、加大暗部反差光比、引入真实镜头光学缺陷与建筑老化破损**。
3. **模型自身带「商业高清去噪洁癖」**：实测天空平坦区高频 MAD 仅 `0.0–1.0/255`，说明 Banana 默认倾向输出极度干净平滑的数码商业图，天然放大 CG 的「无菌光滑感」。

---

## 三、本质判断：模型上限还是输入/流程决定？哪条路真能跨过实拍线？

### 3.1 本质判断
**70% 由「输入形态 + 编辑流程」决定，30% 受 `nano-banana-3` 模型机制上限约束。**
- [08_monk_center100.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_temple_realism_judge/view/08_monk_center100.png) 的僧人证明 Banana 的视觉先验里**确实存在高水准实拍分布**；但它的 `image2image` 架构天然是为「保底图做编辑」而非「洗掉 CG 皮肤彻底重渲染」设计的——只要底图还是全彩、带完整着色与光泽的 3D 渲染图，模型就会被参考图的像素先验牢牢拽回 CG 域。

### 3.2 四条升级路径能否跨过实拍线（从最有效 → 最无效排序）

| 排序 | 方案 | 能否跨过 4.0+ 实拍线 | 预期上限 | 机制原理解析 |
|---:|---|---|---:|---|
| **1** | **换更强的实拍参考（且 3D 底图降格为素模/灰模光影图，双图解耦）** | **最有可能跨线** | **4.0–4.4** | 多模态模型对**视觉参考的风格服从度远高于纯文本**。把 3D 源图剥离合成纹理/光泽/自发光（只给灰模或低饱和哑光物理灯底作为 `Image 1` 控空间），再传入一张**真实古寺实拍电影剧照/纪实照片**作 `Image 2`（锁死褪色木漆、风化青砖、真实光比与 35mm 镜头感），才能切断 CG 风格继承，逼模型把真实材质统计学迁移到 3D 空间上。（*注：若仍直接喂全彩 3D 成图 + 实拍参考，两张参考图会打架，只能到 ~3.6 分。*） |
| **2** | **换提示词（解除像素锁 + 显式跨域重拍 + 硬核摄影光比/瑕疵模块）** | **单靠它跨不过，但性价比最高** | **3.4–3.8** | 把指令从「保图微调」改为「以纪实摄影重新拍摄此场景、压低彩绘饱和度、拉大 6:1 阴影光比、破坏刀切边」，可让中近景（07/08）明显更接近实拍；但文本权重压不过 `Image 1` 的强像素条件，无法洗掉卡通脊兽、卡片树叶和锯齿远山。 |
| **3** | **换成图生视频 / 文生视频模型（I2V / T2V）** | **直接拿现有 CG 图做 I2V 跨不过** | 静态底子仍 **2.8–3.3**（动态体感 +0.5） | 主流 I2V 模型会强锁定首帧画风：喂一张 2.6 分 CG 图进去，只会得到一段**会动的 UE5 游戏宣传片/三维动画过场**。真实风吹树叶、自然卷曲的青烟与手持呼吸运镜确实能靠「时间维度真实感」欺骗人眼、掩盖僵硬感，但停帧仍是 CG；除非彻底放弃 3D 成图首帧、走纯实拍锚点或极弱引导 T2V。 |
| **4** | **换更高分辨率（2K/4K）或更多采样（Blender / Banana 高分）** | **完全不能，甚至起反作用** | **≤3.0（可能倒退）** | **高清 CG 只会暴露更多 CG 破绽（俗称「8K 塑料感」）**。原图 [detail.png](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/raw_research_20261228_gpt63_temple_3d/detail.png) 已有 2.4K 且 Cycles 采样干净，问题根本不是噪点或清晰度不够，而是几何太完美、材质太程序化、光比太平均。在 Banana 端升 2K 只能解决 `09` 变软的问题，无法把动画变实拍。 |

> **体系外对照**：若允许跳出 Banana，当前真正能稳跨 **4.5+ 实拍线**的「3D → 实拍」工业管线是：**Blender 只出 Depth + Normal + 素模粗光底 → Flux / SDXL + ControlNet（中低控制权重、高重绘幅度 `denoise 0.68–0.82`）+ 真实摄影参考（IP-Adapter/风格 LoRA）**。因为高重绘幅度从数学上彻底销毁了源 CG 像素，只保留 3D 的空间深度骨架。

---

## 四、可执行修补方案（仍走「3D 控几何 → 图像模型出成片」路线，按性价比排序）

以下 5 条按投入产出比排序，单次 OpenArt `nano-banana-3` 1K 仍按 **30 credits/张** 计价。

### 修补 1（最高性价比｜先跑 3 张 = 90 credits）：在 `middle` 上验证「松绑像素锁 + 实拍摄影介质/光比/熵增」提示词模块
- **先测哪张**：优先拿 `middle`（对应 `07`、`08`）开刀——它没有后山锯齿松、没有卡通脊兽、几乎没有卡片银杏，是最干净的「材质与摄影质感压力测试场」。
- **具体提示词改造（可直接替换原五段中的锁图与材质段）**：
  1. **将原强像素锁降级为「布局与透视锁」**：删掉逐件列举瓦当/八瓣花/栏板细节的写法，改为：
     > `Preserve only the camera perspective, building proportions, and spatial placement of major structures from Image 1. Do NOT copy the smooth surface rendering or uniform lighting of Image 1; completely re-materialize and re-photograph the entire scene as raw, unretouched 35mm on-location cinema photography.`
  2. **注入可被图像模型执行的实拍五要素模块（光源硬度/光比/色比/介质/镜头缺陷）**：
     > - **Optics & Camera**: `Shot on ARRI Alexa Mini LF with vintage Cooke Panchro 40mm lens at T2.8, candid location still, natural 35mm optical depth falloff softening the deeper colonnade.`
     > - **Light Hardness & Ratio (光比与阴影硬度)**: `Asymmetric raking late-afternoon sunlight from upper right; harsh specular graze on sun-struck stone edges contrasted against deep, crushed 6:1 cool ambient shadows beneath the eaves; zero artificial fill light under the portico; natural highlight roll-off without HDR flattening.`
     > - **Color Ratio & Gamut Discipline (去饱和真实色比)**: `Muted, sun-bleached historic mineral palette: faded dusty oxblood-red lacquer weathered to chalky matte, oxidized dull slate-green and dark charcoal patina on roof beams and bronze censer, desaturated weathered granite; strictly avoid bright primary colors or glossy showroom finish.`
     > - **Material Entropy & Imperfections (真实老化与瑕疵)**: `Authentic centuries-old wear: center-worn rounded granite step edges with fine hairline cracks, dust and spiderweb residue tucked into dark dougong joints, peeling paint exposing raw dry gray timber grain, irregular chipped mortar, thin curling wisps of translucent blue-gray incense smoke breaking into turbulence.`
     > - **Optical Imperfections (镜头物理不完美)**: `Subtle natural edge-of-frame chromatic aberration, mild lens vignetting, delicate warm halation bloom along high-contrast sunlit roof and stone edges.`
- **试验组设计（3 张一组，90 credits）**：
  - `T1`：原 `middle.png` + 上述新提示词（无人物，直接对比 `07`）。
  - `T2`：原 `middle.png` + 新提示词 + 僧人（并显式指定铜香炉内为细暗棕天然竹香、细缕青烟，直接对比 `08` 能否消除「人实景假」断层）。
  - `T3`：`T1` 同样设置但把原提示词里的所有锚点清单彻底删除（对照测试「松绑几何锁」到底换来多少实拍增量、代价多大）。
- **预期能改善什么**：显著压低彩绘艳俗感、拉开暗部光比、增加木石粉化与旧化、改善香烟与香杆、缩小 `08` 人物与背景的质感割裂。
- **预期不能改善什么**：无法修正 `wide` 的后山锯齿松/卡片树叶、`10` 的卡通脊兽骨相，也无法让 Banana 吐出真胶片颗粒。

### 修补 2（冲破 4.0 分的关键实验｜4 张一组 = 120 credits）：「3D 去材质素模光影底 + 真实古寺实拍参考」双图解耦
- **做法**：
  1. **Blender 本地（0 额度，~5 分钟）**：用脚本一键把古寺场景材质覆写为**极简哑光基础色/灰模素模（Clay / Flat Albedo Matte）**，关闭所有灯笼与格栅门自发光，仅保留真实的单向低角度太阳硬光与天空天光，渲染 `middle_clay.png` 与 `wide_clay.png`（2304×1296）。
  2. **准备 1 张真实实拍风格锚图**：找一张**真实唐宋木构古寺（如佛光寺、南禅寺或真实古装电影实景剧照）的 35mm 实拍图**（要求：同为自然日光、真实褪色红柱青瓦、真实树叶与石阶、无网红滤镜）。
  3. **OpenArt `nano-banana-3` 双图输入**：`Image 1` = 3D 素模物理灯底（只定空间和光向）；`Image 2` = 真实古寺实拍剧照（只定材质、色比、老化与镜头质感）。提示词写明：
     > `Use Image 1 exclusively for exact camera angle, architecture layout, and sunlight shadow geometry. Transfer the real-world photographic texture, weathered timber/stone materials, muted color gamut, exposure contrast, and 35mm film optics strictly from Image 2 onto Image 1.`
- **试验组设计（4 张，120 credits）**：`middle` 素模+实拍锚（无人 / 有僧各 1 张）、`wide` 素模+实拍锚（1 张）、`detail` 素模+实拍锚（1 张）。
- **预期能改善什么**：**彻底斩断 CG 贴图与光泽先验的像素继承**，有望把材质与镜头真实度推升一个大台阶（冲到 3.8–4.3 分），并把 `09 detail` 的塑料贴金花和木纹彻底「洗成实木」。
- **预期不能改善什么**：构件级的绝对 0 偏移保真会松动（例如斗拱花纹、雕花细节会有重绘变化）；若 `eaves` 仍保留原卡通五脊兽网格，素模照样会暴露卡通剪影。

### 修补 3（3D 源头精准止血｜0 生图额度，本地脚本改动 30 分钟）：专修 4 处「一眼动画穿帮」资产与三套物理灯底
不必重做全套 2801 个模型，只改收益最高的 4 项：
1. **预渲三套物理正确灯底（`DAY_OFF` / `DUSK_ON` / `NIGHT_ON`）**：白昼把全部灯具与格栅黄光彻底关掉；夜景把太阳光和白昼天空环境贴图完全置零，让灯笼和石灯成为真实的局部点光源/面光源，在柱面、栏板、地砖上自然投出衰减暖光池——根治 `02/03/04` 的光源穿帮。
2. **给规整构件加微随机熵增（Blender 脚本批处理）**：对屋顶瓦片、石板地砖施加 `±0.5°–1.5°` 微小随机倾角与 `2–5mm` 高度错落；给石阶踏面加轻微噪声置换（打破笔直刀切棱线）。
3. **清理最出戏的 3 类 CG 穿帮物**：删掉或替换为尖锐碎石块来取代墙脚的「橡皮泥青苔圆球」；`wide` 远景后山加真实高度雾/空气透视遮蔽锯齿松树轮廓；用更细密的实拍透明贴图/高模枝叶替换硬片银杏叶。
4. **开启物理相机景深与 AgX 低饱和直出**：给 `middle/detail/eaves` 加轻微真实光圈景深，降 15–20% 红漆与绿彩绘饱和度，不要让 Cycles 吐出高饱和游戏色。
- **预期能改善什么**：从源头消除 70% 的「第一眼动画感」，让 `04` 夜景和 `03` 黄昏真正成立。
- **预期不能改善什么**：若不替换五脊兽网格，`10` 的脊兽特写依然偏雕塑手办感。

### 修补 4（镜头语言避短｜0 成本，立即可用）：用「电影机位纪律」绕开 3D 静态全景短板
- **做法**：停止使用建筑效果图式的「正中对称大广角无遮挡定机位」（`wide` 是最容易暴露 CG 感的机位）。改用 **50mm–85mm 中长焦、3/4 斜侧人眼机位、前景廊柱/虚化真树枝遮挡构图**，并用 Banana 生成真实人物（如 `08` 僧人、扫地沙弥、香客背影）占据视觉焦点。
- **预期能改善什么**：人的注意力被真实人物与纵深层次锁住，整帧的「电影实拍体感」立刻提升 `0.5–0.8` 分。
- **预期不能改善什么**：无法解决剧本必须交代的「大广角对称建立镜头」在定格细看时的 CG 感。

### 修补 5（后期光学介质闭环｜0 生图额度，复用现有 Python 后期脚本）：升级为「实拍光学四件套」
在已验证有效的 L1 有机颗粒（MAD ~3.8）之前，给脚本补齐 3 个极轻量的实拍光学物理步骤：
1. **极轻微光学 MTF 柔化**（在加颗粒前对极高频硬边做 `0.3–0.5px` 镜头微散射，消除 CG 像素刀锋感，并顺手抹平 `08` 僧人与 CG 背景之间的锐度断层）；
2. **胶片红橙色高光光晕（Highlight Halation）**：仅对画面最亮 3%–5% 的高反差边缘（亮天与深色屋脊交界、受光石阶亮边、亮灯边缘）叠加极柔和的暖红扩散光晕；
3. **边缘微色散（Lateral CA 0.5–1px）+ 电影高光滚降/暗部微抬黑曲线（Film Highlight Roll-off）**，最后再叠 L1 颗粒。
- **预期能改善什么**：把全图统一进同一块光学感光介质，大幅削弱「数码渲染图」的冰冷光滑感。
- **预期不能改善什么**：后期光学滤镜救不了假光影（`04`）和假几何（`10` 脊兽）。

---

## 五、诚实结论：天花板在哪里？要不要换路径？

1. **目前这条链的真实天花板**：
   - **维持现状（全彩 3D 成图 → 单图 Banana i2i）**：当前实测均值 **2.6 分**、最高 **3.3 分（08）**；即使做满修补 1（提示词重构）+ 修补 3（物理灯底）+ 修补 5（光学四件套），中近景天花板在 **3.6–3.9 分**，全景在 **3.2–3.5 分**。
   - **升级到修补 2（3D 素模物理灯底 + 真实实拍图双参考）**：中近景有望摸到 **4.0–4.3 分**（动态视频播放时极接近实拍剧照），但会损失一部分建筑纹样与微雕的像素级锁死。
2. **「完全现实风格（4.8–5.0 分，定格细看也像真人在真实古寺实拍）」是否可达？**
   - **诚实答案：在这条链上不可达。**
   - 这不是调参不够努力，而是底层结构矛盾：**像素级锁住程序化 3D 模型** 与 **拥有真实世界几百年风化/自然生长的无限细节熵增** 本身互斥；而 `nano-banana-3` `image2image` 的强项是「精准保底图做局部语义编辑（加人、换季、熄灯）」，不是「彻底重渲染几何与全局光照」。
3. **三条务实的战略替代路径（供制片人拍板）**：
   - **选项 A｜若铁心要「完全现实风格（4.5–5.0 分）」且必须用 3D 控多机位空间**：放弃 Banana 直接吃 3D 成图，改走 **「3D 只输出 Depth / Normal / 素模粗光底 → 高重绘 Diffusion 管线（Flux / SDXL + ControlNet，`denoise 0.70+` + 实拍摄影参考）」**，用牺牲微观构件像素一致，换取 100% 真照片的材质与光影重绘。
   - **选项 B｜若铁心要「完全现实风格（4.5–5.0 分）」且机位可围绕真实场景设计**：**把流向倒过来——用真实古寺实拍照片/实拍素材做底图锚点，再交给 Banana 做加人、换季、微调光色**。`08` 的僧人已经反向证明：只要输入底图本身是真照片，Banana 的强像素保留机制反而会变成最大红利——它能死死锁住底图的实拍质感不掉回 CG。
   - **选项 C｜若面向漫剧/剧集工业化量产，且多机位空间 0 穿帮优先级高于「伪装真纪录片」**：**主动确立「高规格写实 CG 电影 / 顶级国风 3D 实感（3.6–4.0 分）」的成片定位**。走「Blender 补三套物理灯底 + 修补 4 处穿帮资产 → Banana 做加人/换季/局部气氛 → 光学四件套 + L1 颗粒统一介质」——这是目前空间一致性最稳、产能最高、单镜返工成本最低的落地方案，不必为强求不存在的「单图 Banana 变 5.0 实拍」空耗预算。
