# 电影颗粒感与「陈设型」画面可行性研究报告（Gemini 独立视角）

> **研究属性**：只读技术讨论，未执行任何生图/3D 生成，未修改任何项目文件。  
> **切入视角**：多模态图像生成机制、多参考图注意力权重、提示词工程与影视色彩/质感语言（聚焦亮 02 高调美学与 Nano Banana 3 行为特征）。  
> **证据分级标注**：全文严格区分 `【已事实核实】`（来自共同事实包及只读核验的工作区文件）、`【工程推断】`（基于模型架构、光学物理与既有实测规律的推演）、`【待验证假设】`（需通过最小验证方案实测确认的论断）。

---

## 核心结论摘要

1. **我们目前几乎没有肉眼可见的电影颗粒感**`【已事实核实】`：现有成图平坦区高频残差 MAD 仅 **1.23–2.04 / 255**，处于 JPEG 量化与微纹理底噪量级。原因并非提示词漏写，而是**高调亮 02 语义稀释 + 参考图低噪锚定 + 扩散/VAE 末端去噪低通效应 + 1K JPEG 编码**四重机制共同把生成端颗粒抹平`【工程推断】`。
2. **颗粒补强的最优解是「首帧轻净直出（喂 I2V） + 视频成片后期端物理颗粒管线」**`【工程推断】`：绝不能为追求颗粒去改动 `bright02-v2` 风格锁，也不要在喂给图生视频（I2V）的首帧里预烤重颗粒（否则触发纹理粘滞/糊脸）；后期端按**亮度钟形曲线**叠加有机簇状颗粒无需人物抠像蒙版，0 额度且不会重演 S04C12P1 柔雾后期蒙版穿帮事故。
3. **「陈设型」画面破局的关键是打破「空景实景锚的留白惯性」**`【工程推断】`：直接把素净廊道实景图作 Image 1 再靠文本加家具，极易与参考图空白像素冲突导致加不上去或浮空无影。现有条件下最小可控路径是**平行分支 + Blender 0 额度低多边形陈设占位（`2.5D-Prop` 2 图 或 `WM1.5-Prop` 3 图） + 「一对一灰盒材质转译 & 三层纵深陈设」提示词模块**，兼容内置 ≤3 图 0 光豆通道与统一 API 通道。

---

## Q1｜电影颗粒感

### 1.1 物理与感知定义，及与四类高频干扰的本质区别

**电影颗粒感（Film Grain）**在物理上源于胶片乳剂中随机分布的卤化银微晶（黑白片）或经显影偶合生成的 **CMY 染料云（Dye Clouds，如风格锁锚定的 Kodak Vision3 250D 彩色负片）**`【工程推断】`。它在视觉感知上具备四个不可替代的物理指纹：

1. **亮度非线性响应（钟形/倒 U 形曲线）**：颗粒在中灰影调（约 25%–70% IRE）最清晰，在深黑趾部与极亮高光肩部（白墙受光、高光反光）自然回落——这与亮 02 的高调洁净感天然相容。
2. **非周期性有机簇状尺度（Spatial Autocorrelation）**：染料云在光学扫描后不是孤立的 1×1 单像素噪点，而是呈 **1.2–2.0 px 级别的微弱软簇团聚**，频谱能量主要落在中高频而非奈奎斯特极限单像素尖刺。
3. **亮度主导、色度克制**：在彩色电影负片扫描中，颗粒能量以亮度（Luma）起伏为主，三原色染料云虽有微小错位，但不会呈现刺眼的红绿蓝彩虹彩噪。
4. **时域独立刷新（Temporal Decorrelation）**：在 24 fps 动态影片中，每一帧胶片物理载体都是全新的，颗粒逐帧独立随机刷新，在大脑中融合成「流动的有机空气质感」，而非粘在人脸或墙面上的脏渍。

| 类别 | 物理/算法来源 | 空间分布与亮度依赖 | 形态与频谱特征 | 动态视频表现 | 对电影感的影响 |
|---|---|---|---|---|---|
| **电影颗粒（Film Grain）** | 卤化银微晶 / 偶合染料云 | **中灰最强，暗部与极亮自然回落** | 1.2–2.0 px 非周期有机软簇，亮度主导、微弱色度差 | 逐帧独立刷新，画面通透有「呼吸感」 | 正向（媒介统一层与质感厚度） |
| **数字传感器噪点** | 光子散粒噪点、读出噪点、暗电流 FPN | **暗部与阴影集中爆发** | 1×1 单像素高频尖刺，易出现紫/绿彩噪与固定条纹 | 暗部蠕动发灰，阴影浑浊 | 负向（廉价数字机感、违背透明暖灰阴影） |
| **JPEG / 视频块噪** | 8×8 DCT 量化、4:2:0 色度子采样、帧间预测残差 | 沿强边缘（蚊式噪点）与平滑渐变区（色块）出现 | 规则网格块状、阶梯状伪影 | 块状闪烁、拉丝拖影 | 强烈负向（网大低码率廉价感） |
| **锐化噪声 / 振铃** | Unsharp Mask、HDR 局部对比度过拉 | 严格寄生于边缘高梯度两侧 | 亮/暗双边白边（halo/ringing）、刺毛感 | 边缘闪烁锯齿 | 强烈负向（违反 `Avoid: HDR over-sharpening`） |
| **场景高频微纹理** | 织物经纬、皮肤毛孔、木纹、灰泥砂粒、石缝 | 严格绑定于物体表面材质属性 | 具有方向性与结构语义 | **锁死在物体表面随主体运动** | 属内容真实度（SOP v2.1 细节词解决的是这一项，不是颗粒） |

---

### 1.2 为何能「增加电影感」？在哪些画面有效、哪些画面有害？

#### 为什么颗粒感能显著提升电影感？
1. **统一多源材质的「光学胶水」（Optical Glue）**：AI 生成画面的皮肤、丝绸、木柱、焦外背景往往由不同隐空间先验拼接，高频锐度并不一致，容易出现「局部塑料光滑 + 局部过锐」的 3D 拼贴味。一层物理规律一致的全局颗粒能将所有物体统一到同一块 35mm 感光介质之下。
2. **心理清晰度增益与抗色带（Perceptual Dithering）**：在 8-bit sRGB 与 1K（1344×756）分辨率下，大面积亮白灰泥墙和浅青天空容易显得「平、薄、塑料感」。细微中高频随机起伏能打破平涂区域的视觉空洞，触发人眼边缘补偿机制，产生「比实际分辨率更有厚度与锐度」的心理错觉。
3. **类型语境锚定**：对《西厢记》这类追求「实拍古装胶片电影」而非「3D 渲染漫剧」的项目，微弱 35mm 颗粒是观众 0.5 秒内建立「实拍实景」心理预期的关键暗号。

#### 在本项目条件下的「有效区」与「有害区」

| 维度 | **正向有效场景** | **负向有害 / 高风险场景（必须避坑）** |
|---|---|---|
| **16:9 漫剧分发与编码** | 高码率母版、静帧电影海报/概念样张、大银幕/高清播放端。 | **低码率流媒体 H.264/H.265 强压缩**：逐帧随机强颗粒会剧烈吞噬编码器码率，导致码率不足时编码器把背景和人脸压成马赛克块噪与糊片。 |
| **高调亮 02 风格** | 中灰木柱、青绿植物、丝绸阴影面、人脸肤色过渡区——增强油润与层次。 | **白墙/象牙白衣裙高光区过强颗粒**：若未做高光肩部衰减，亮 02 大面积 70%–90% 亮调区会立刻显脏、发灰、像陈旧发霉墙面，直接违背 `material_rule` 的「旧而不破、清透明亮」`【已事实核实】`。 |
| **1K 静帧（1344×756）** | 作为最终静态审片图或动态漫画定格帧叠加轻度后期颗粒，掩盖 1K 细节上限。 | **将强颗粒直接烤进喂给 I2V（图生视频）的首帧！** I2V 视频模型会把首帧里的静态颗粒当成「皮肤雀斑/墙面斑点」，在运动中带着颗粒一起平移（**纱窗效应 / Texture Sticking**），或者在前 5 帧被时域降噪突然抹平，造成首帧与后续帧质感断层`【工程推断】`。 |
| **景别与陈设密度** | 近景/特写情感戏、中景柔焦背景、大面积留白构图（最需要微纹理防塑料感）。 | **极度细碎的高密度陈设远景 + 320×180 静音缩略图**：细密格窗/枝叶与强颗粒叠加产生空间频率混叠（视觉噪乱），反而降低人物轮廓可读性。 |

---

### 1.3 诊断「我们目前有颗粒感吗」：为何生成端被抹平 + 可执行补强路径

#### 现状诊断`【已事实核实】`
* `_ledger/style_lock_bright02.json`（[style_lock_bright02.json](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/style_lock_bright02.json)）的 `global_style_head` 确实逐字写入了 `spherical cinema prime lens optics with fine organic 35mm film grain and gentle natural halation on sunlit edges.`。
* 但 2026-12-28 实测 1344×756 成图平坦区 σ=1.0 高通残差 MAD 为：`CROP-S01-Corridor_clean_v2.jpg` = **1.23**，`E1_Dbase_detail.jpg` = **1.38**，`AB_D_25d_2img.jpg` = **1.45**，`AB_A_prompt_only.jpg` = **1.56**，`E2_WM15_detail.jpg` = **2.04**（0–255 灰阶）。
* **明确判断**：**目前几乎没有肉眼可见的电影颗粒感**。1.38–2.04/255 仅占满量程的 **0.54%–0.80%**，在正常观影距离及视频编码后低于人眼对比敏感度阈值，仅相当于轻微微纹理底噪与 JPEG 量化残差。
* 有趣的佐证：`E2_WM15_detail.jpg`（2.04）略高于 `E1_Dbase_detail.jpg`（1.38）`【已事实核实】`，因为 E1 使用了平滑底噪仅 1.23 的 2.5D 实景底图作 Image 1，而 E2 换成了 WM1.5 灰模，模型在重绘表面时带入了略多的高频微理，但仍远未达到可见胶片颗粒量级`【工程推断】`。

#### 为什么提示词写了 35mm 颗粒，生成端依然把它抹平？`【工程推断】`
从多模态生图（含 Nano Banana 3）与扩散/解码底层机制看，存在四重结构性抹平：
1. **扩散去噪目标与 VAE 解码器的天然低通偏置**：图像生成模型在训练中将「高频无语义随机扰动」定义为待消除噪声；潜空间 VAE 解码器对非结构化的亚像素/单像素随机颗粒具备天然低通平滑效应。只要提示词不是极具侵略性的 `heavy pushed ISO 1600 coarse grain`，微弱的 `fine organic grain` 在去噪末步与 VAE 解码时会被自动「清理干净」。
2. **高调亮 02 词元拮抗与尾部位置衰减**：只读核验 [d1_run_e1e2_pilot.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/d1_run_e1e2_pilot.py) 可知，脚本采用 `p = body_only + style` 拼接，`global_style_head` 位于 3500–4500 字符之后，且其内部充斥 `bright airy`, `clean transparent`, `open luminous high-key`, `gentle natural highlight roll-off` 等高权重净度词，加上 `global_style_tail` 里的 `Avoid: ... HDR over-sharpening`，使处于倒数第二句的 `fine organic 35mm film grain` 在交叉注意力中被严重稀释。这与 [EP01_S04C12P1_特写级柔雾AB_生成端与后期端对照_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S04C12P1_特写级柔雾AB_生成端与后期端对照_v1.md) 核实的现象一致——即使生成端追加 775 字符强柔雾颗粒句，受亮 02 锁与参考图约束，仍只出微弱效果且伴随景别漂移`【已事实核实】`。
3. **低噪参考图的视觉统计锚定（Reference Texture Locking）**：多参考图生图时，Nano Banana 3 会高保真复制 Image 1/Image 2 的局部频谱分布。`CROP-S01-Corridor_clean_v2.jpg` 平坦区 MAD 仅 **1.23**，直接把模型拉回「干净无噪」的高频分布区间。
4. **1K 输出与 JPEG 压缩削峰**：核验 `d1_run_e1e2_pilot.py` 可知，API 返回图像以 `JPEG quality=94` 落盘`【已事实核实】`。4:2:0 色度抽样与高频 DCT 量化表会进一步抹除低于 ~1.5 灰阶的微弱颗粒起伏。

#### 可执行补强路径：生成端 vs 后期端 / 静帧 vs 视频

**总体工程裁定**：**不动 `style_lock_bright02.json`；放弃「在生成端硬拉重颗粒」路线；确立「首帧洁净直出（供 I2V） + 最终成片后期端物理颗粒层」双阶段管线**`【工程推断】`。

* **为什么不该强攻生成端？** 生成端颗粒强度不可控、易与参考图低噪统计冲突、易引发画面发灰/变脏/景别漂移，且一旦烤死在 I2V 首帧会严重破坏后续视频的时域一致性。
* **为什么后期端加颗粒不会重演 S04C12P1 后期端 C 判废的覆辙？** 核验 [EP01_S04C12P1_特写级柔雾AB_生成端与后期端对照_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S04C12P1_特写级柔雾AB_生成端与后期端对照_v1.md) 第 5 节，当时后期端 C 判废的唯一原因是**选择性景深虚化依赖手绘人物蒙版**，把红娘切成了「一半虚一半实」`【已事实核实】`。而**电影颗粒是全局光学胶片媒介层，完全不需要人物抠像蒙版**，只依赖像素自身亮度值做平滑权重映射，不存在任何边缘穿帮风险。

| 环节 | 推荐路线 | 具体策略 | 成本 |
|---|---|---|---|
| **D1 静帧首帧（输入 I2V）** | 保持现行生成端 | 维持平坦区 MAD **1.3–2.2 / 255**，确保给视频模型喂入干净无粘滞噪点的底片。 | 0 新增成本 |
| **静帧审片 / 电影感样张** | 本地后期端（OpenCV / Pillow / NumPy） | 在原图副本上执行「Kodak 250D 亮度钟形加权有机颗粒」离线脚本（只读不改原首帧）。 | **0 额度** |
| **视频最终成片（I2V 剪辑调色之后）** | 本地后期端（FFmpeg / Python 逐帧处理） | 在全部视频镜头拼完并统一调色后的最终阶段，叠加**逐帧独立随机**的亮度加权有机簇状颗粒（可选配极轻高光窗沿 Halation），导出高码率母版再转分发码率。 | **0 额度** |

#### 推荐颗粒物理配方与量化验收指标`【工程推断 / 待验证假设】`
（全部指标按工作区现有口径定义：1344×756 8-bit 灰阶平坦无边缘区 σ=1.0 高斯高通残差 MAD，单位 0–255）

1. **物理算法要点（避免丑陋数字白噪）**：
   * **簇状尺度模拟**：先在原图 **65%–75% 分辨率**生成零均值高斯噪声场，再经双三次（Bicubic）上采样回 1344×756（或做 σ≈0.6–0.8 px 轻模糊），制造 **1.3–1.8 px** 的有机染料云软簇，严禁直接叠 1×1 单像素白噪声。
   * **亮 02 专属钟形亮度包络（Luma Envelope）**：中灰区（$Y \in [60, 185]$）权重为 1.0；极亮高光区（$Y > 210$，如白墙受光、象牙白衣领）平滑衰减至 **0.35–0.45**，确保高调亮 02 绝不显脏；深暗部（$Y < 35$）衰减至 **0.50–0.60**，避免阴影发浑。
   * **亮度/色度解耦**：以单通道亮度颗粒为主（占总能量 ≥75%），叠加微弱独立的红/蓝通道扰动（振幅 ≤ 亮度颗粒的 **25%–30%**），模拟三层乳剂但不出彩虹彩噪。
   * **视频时域防粘滞**：逐帧使用独立随机种子，确保相邻帧平坦区颗粒空间相关系数 $< 0.10$。

2. **验收量化标尺（待最小样本目视校准）**：

| 档位 / 状态 | 适用场景 | 中灰平坦区 MAD（Y∈[60,185]） | 高光平坦区 MAD（Y>210） | 暗部平坦区 MAD（Y<35） | 色度差 MAD（\|R-G\|） | 视觉预期 |
|---|---|---|---|---|---|---|
| **现状基线** | I2V 输入首帧 | 1.2–2.0 | 1.0–1.6 | 1.0–1.8 | < 0.8 | 干净平滑，肉眼无颗粒 |
| **L1 轻雅档（推荐亮 02 成片）** | 正片高调日常 / 陈设型画面 | **3.2 – 4.2** | **1.5 – 2.2** | **1.8 – 2.5** | **≤ 1.2** | 100% 放大见细腻有机胶片呼吸感，白墙清亮不脏，压缩耐受好 |
| **L2 中强档（推荐特写/静帧对照）** | 情绪近景特写 / 强胶片样张 | **4.6 – 5.8** | **2.0 – 2.7** | **2.3 – 3.0** | **≤ 1.5** | 常规观看距离即有鲜明 35mm 胶片影调质感 |
| **红线拒收阈值** | 全部画面 | **> 7.0** | **> 3.5** | **> 4.0** | **> 2.0** | 白墙显脏/发灰、人脸起砂、违背亮 02 与旧而不破 |

---

## Q2｜「陈设型」画面在现有条件下如何生成

### 2.0 机制前提：为什么之前 Gemini 视频很丰富，而现行 S01 廊道显素净？

* `【已事实核实】`：S01 现行正厅定稿母版 `崔寓母版_正厅陈设版_EP01_v1_ref1920.jpg` 本身已有屏风、圈椅、条纹地毡、金黄垂幔、榻、衣架、挂画与木箱小几；而近期 E1/E2/WM2 实验集中于 **C03b 廊道**（基准锚 `CROP-S01-Corridor_clean_v2.jpg` 是完全清空的廊道），且 SOP v2.1 的 `SURFACE-BOUND DETAILS` 明确要求「只修饰已有实体、绝不新增建筑部件与体块」（[SOP_场景一致性_单权威锚与硬门禁_v2_1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/SOP_场景一致性_单权威锚与硬门禁_v2_1.md)）。
* `【工程推断】`：**「空锚粘性（Empty-Plate Preservation Prior）」是多模态生图的底层机制**：
  当 Nano Banana 3 接收一张大面积留白的写实实景照片作为 Image 1 时，视觉编码器会把空白石板、空白白墙编码为「高置信度待保留像素区域」。即便你在文本里写满家具、盆景、灯笼、屏风，模型在图像条件与文本条件博弈中，要么**拒绝在空地上生造大物件**（只在角落勉强挤出一小盆草），要么**为了服从文本而推翻整个透视和建筑结构**。旧版无强锚视频之所以丰富，是因为摆脱了「空景像素锚」的约束，模型自由调用了其内置的「古装电影三层纵深置景先验」。

---

### 2.1 最小可行路径：在不替换 S01 主线的前提下另出一版「陈设型」样张

#### 推荐的最小可行方案（首选 **2.5D-Prop / WM1.5-Prop 轻量几何占位**，辅以纯文本对照）

根据 SOP v2.1 已经验证的「三问判据」`【已事实核实】`——**凡是会改变外轮廓、前后景遮挡关系或接地承重接触的元素，必须交给白模几何占位，不能单靠文本硬喊**。中大型陈设（花几、条案、垂幔、宫灯、缸栽植物、屏风）三项全中。因此，想真正看到「电影级美术置景、不浮空、不穿帮、不违背亮 02」的陈设型样张，**建议新建 1 个极简低多边形陈设白模（WM1.5-Prop，Blender 0 额度，预计耗时数分钟级建模 + <10 秒出图）**，而不只是拿空景锚干喊提示词。

#### 多参考图分工方案（严格 ≤3 图，兼容内置 0 光豆通道与统一 API，绝不碰未批准的 4 图分层）

| 方案分支 | 参考图张数 | 参考图精确分工（`displayName` 绑定） | 通道 | 是否需新白模/锚 | 适用目的与核心优缺点 |
|---|---|---|---|---|---|
| **方案 1（极速探风·对照）** | **2 图** | `Image 1`: 既有建筑壳体锚（如 `CROP-S01-Corridor_clean_v2`，**显式降级为建筑壳体与光向底板，解除空景锁**）<br>`Image 2`: 角色联卡（或纯空景测试时改放 `B0-STYLE` `orig_b02_jiangnan_cool_ivory.jpg`） | 内置 `generate_image`（11:10 后 0 光豆）或 API | **否** | 最快出图，但受「空锚粘性」制约，陈设可能放不开或位置飘忽（作对照基线极有价值）。 |
| **方案 2（2.5D-Prop 混合底图·最稳推荐）** | **2 图** | `Image 1`: **`2.5D-Prop` 合成底图**（以 `CROP-S01-Corridor_clean_v2` 实景作背景，叠入 Blender 渲染的人物 + 4 组中大尺度陈设灰盒 + 同向线性比值接地投影）<br>`Image 2`: `联卡_红娘_欢郎_v1.jpg`（仅身份与衣色） | 内置（0 光豆）或 API | **需 1 个派生极简白模（0 额度）** | **综合最优**：仅 2 图（NB3 注意力最集中），沿用 SOP v2 已验证 25/25 的 R4 架构，建筑 0 漂移 + 陈设位置/阴影锁死。 |
| **方案 3（WM1.5-Prop 纯素模 + 材质锚·最高陈设自由度）** | **3 图** | `Image 1`: **`WM1.5-Prop` 极简白模**（含廊柱门洞壳体 + 人物 + 4 组陈设低模灰盒 + 统一单主光影）<br>`Image 2`: `CROP-S01-Corridor_clean_v2.jpg`（**仅作建筑材质与亮 02 晨光色温参考，严禁复制其空旷状态**）<br>`Image 3`: `联卡_红娘_欢郎_v1.jpg`（仅身份与衣色） | 内置（0 光豆）或 API | **需 1 个派生极简白模（0 额度）** | **彻底解除空锚像素锁**！陈设与建筑之间光影互反射、植物/垂幔边缘融合最自然；唯一风险是建筑微细节比 2.5D 略松。 |

> **关键分工纪律（针对 Nano Banana 3 多参考图权重特性）**`【工程推断】`：
> 1. **禁止混入早期不兼容场景锚**：绝不能把 `资产/02_场景/` 中早期的 6 张「小青砖+矮案+壁灯」图塞进来当陈设参考（`【已事实核实】`与 S01 定稿不同源），否则 NB3 会直接把地板砖型和建筑形制一起污染。
> 2. **不要为了陈设增加第 4 张「器物拼贴参考图」**：SOP v2/v2.1 的 R3 实测已证明 4 图细节分层在 NB3 上无净增益且分散注意力`【已事实核实】`；中式宋明雅致器物（青瓷、老杉木、素纱、山茶/梨花、竹石）属于 Nano Banana 3 训练先验极强的领域，只需**灰盒定体量 + 肯定句精准路由材质工艺**即可出极高质感。
> 3. **人物与陈设解耦**：若首轮只想纯粹评估「陈设型景观与美学方向」，甚至可以**先出纯空景陈设样张（去掉联卡，仅 2 图：`WM1.5-Prop 空景` + `B0-STYLE` 或 `Corridor 材质锚`）**，避免人物身份权重抢占陈设渲染预算；若要评估「人在陈设里的电影感」，再挂载联卡。

#### 可直接复用的「陈设型」提示词模块（严格合规 `bright02-v2`）

> 校验说明：以下模块 **0 禁用光泽词**（不含 `8k / masterpiece / ultra-detailed / hyperrealistic / lustrous / gilded / unretouched pores / cinematic perfection / glossy / studio lighting`），**0 `dusty / peeling / decay`**，否定句占比 **< 12%**，并强制在末尾原样挂载 `_ledger/style_lock_bright02.json` 的 `global_style_head` 与 `global_style_tail`。

##### 模块 A：`REFERENCE ROLES`（一对一灰盒材质转译，专治 NB3 灰模残留与空锚粘性）
```text
REFERENCE ROLES (3 images — SET-DRESSED EXPLORATION):
Image 1 = spatial, camera, lighting, performance, and set-dressing blocking authority ONLY. Preserve the exact architecture shell, column positions, doorway, two-figure interaction, and the silhouette, scale, and floor-contact shadows of every grey set-dressing block. Translate EVERY matte-grey volume into authentic live-action Song-Ming Jiangnan materials with zero clay remaining:
- foreground right tall stand + foliage block → weathered dark-cedar waisted flower stand holding a pale celadon glazed basin with living white camellia branches and matte dark-green leaves;
- midground wall-side long narrow block + tabletop blocks → slim aged cedar altar-side console table holding one pale celadon long-neck vase with a fresh pear-blossom bough, two tied ivory-paper scroll volumes, and a small matte-bronze censer (unlit);
- upper-beam draped plane + hanging hexagon block → translucent unbleached sheer ivory silk veranda valance softly stirred by morning air, plus one hand-framed pale-silk hexagonal palace lantern (unlit in daylight) with a muted cedar frame and simple celadon tassel;
- far courtyard low blocks → restrained Taihu garden scholar-rock beside slender fresh green bamboo culms catching soft morning sky light.
Image 2 = architectural material, vermilion lacquer finish, stone flagstone tone, and bright upper-left morning daylight colour authority ONLY; DO NOT reproduce its empty bare floor or bare eaves.
Image 3 = identity, age proportion, hairstyle, and costume colour of Hongniang (LEFT) and Huanlang (RIGHT) ONLY; never copy its stiff frontal stance.
```
*(若走方案 2 的 `2.5D-Prop` 2 图版，只需把 Image 2 合并进 Image 1 说明并删除 `DO NOT reproduce its empty bare floor`，保留一对一灰盒映射清单即可。)*

##### 模块 B：`THREE-DEPTH SET DRESSING & BRIGHT02 HARMONY`（三层纵深置景 + 亮 02 防暗防杂护栏）
```text
THREE-DEPTH SET DRESSING (rich lived-in Jiangnan elegance without clutter):
- Foreground soft frame: the dark-cedar flower stand and overhanging white camellia sprigs enter softly from the lower-right frame edge, slightly out of focus to create foreground optical depth without blocking the doorway or the figures.
- Midground inhabited layer: behind the figures along the white lime-washed veranda wall sits the slim cedar console table dressed with restrained scholar-household objects—celadon vase, folded linen runner, rolled scrolls, and matte-bronze censer—while a translucent pale-ivory silk valance softens the upper timber eaves and a single unlit pale-silk hexagonal lantern hangs cleanly in the upper-left bay.
- Background garden breathing depth: beyond the veranda posts, sunlit pale bamboo fronds and a weathered pale-grey Taihu stone anchor the bright courtyard, casting delicate dappled leaf shadows onto the far flagstones.
- BRIGHT02 PALETTE & BREATHING-SPACE RULE: every added furnishing strictly obeys the bright airy Jiangnan ivory-and-celadon palette (pale celadon, weathered warm cedar, unbleached ivory silk, matte antique bronze, muted natural leaf greens). Never introduce heavy black-lacquer bulk, ornate gold leaf, crimson-red drapes, or crowded antique-shop clutter; preserve at least 35% open sunlit wall and flagstone breathing space so the frame remains luminous, airy, and three-dimensional.
```

##### 模块 C：`OPTICAL SEPARATION & BOUNDED AUTONOMY`（景深层次分离 + 精简黑名单 ≤12%）
```text
OPTICAL SEPARATION & BOUNDED AUTONOMY:
28mm spherical prime lens focuses crisply on Hongniang's hands, Huanlang's smiling upturned face, and the linen bundle; the foreground camellia sprigs soften gently at the right edge while the midground console objects and background bamboo recede with natural optical falloff. Single warm morning sun from upper left casts unified transparent warm-gray contact shadows under stool legs, console legs, flower stand, and shoes. Freely enrich micro-scale organic craft—wood joinery grain, celadon crackle glaze, sheer silk weave, natural leaf veins, scattered fallen petals—while strictly preserving the locked column axis, doorway, light direction, and two-figure action.

GUARDRAILS: No grey clay or 3D white-model surfaces, no floating furniture lacking floor contact shadows, no dark gloomy black-wood walls, no lit candles or glowing night lanterns in daylight, no ornate gold leaf, no cluttered bazaar props blocking the two characters.
```

---

### 2.2 冲突分析、平行分支隔离与陈设「单点权威 vs 自由增生」分级表

#### 陈设密度上升与既有体系的 4 大结构冲突`【工程推断】`
1. **跨机位连戏复杂度呈指数级上升**：空景廊道只需跨镜对齐「柱、门、砖、光向」4 项；陈设型一旦放入 10+ 件器物，正打/反打/过肩/近景每一镜都必须遵守同一套三维世界坐标，否则极易出现「上镜有灯笼花几、下镜神秘消失」的穿帮。
2. **与 Gate 0 已冻结事实直接冲突**：`Plate-D`（反打门洞 + 石板空带站位）、`Plate-Coffin`（偏殿分离）、`CROP-S01-Corridor_clean_v2` 以及「C01–C09 唯一无盖青瓷盏」均已由用户签核冻结`【已事实核实】`。直接在主线廊道或正厅加陈设，会污染既有批次连续性。
3. **320×180 静音缩略图与主体剪影竞争**：SOP v2 将「缩至 320×180 静音能否一眼读出动作」列为硬验收判据`【已事实核实】`。过密陈设尤其在人物身后高对比度器物会吃掉人物肩头与手部动作剪影。
4. **Nano Banana 3 提示词预算与属性串色（Attribute Bleeding）**：NB3 在同一段文本里并列描述超过 6–8 个独立物体及其材质色彩时，容易出现颜色/材质张冠李戴（例如把红娘衣上的珊瑚色串到宫灯或花瓣上），并挤占本就紧张的 850–1150 TEXT token 表演指令预算`【工程推断】`。

#### 零污染「平行分支」工程规范
* **目录物理隔离**：独立建立试验分支目录（如 `00_全剧/drafts/D1_EP01/_explore_setdressed/`），所有派生 `.blend`、灰模渲染图、生图样张、后期颗粒对照图与评测表全部封存在内；**零触碰** `approved/`、`shots/`、既有 `manifest.yaml`、D1/D2/D3 正片包、`_ledger/style_lock_bright02.json` 以及既有冻结锚。
* **元信息标记**：所有产物标注分支代号 `BRANCH=EXP-SETDRESS-v1`、`approved_by: null`、`replaces_s01_baseline: false`。
* **晋升单向闸门**：仅当用户看过样张并明确决定「某个**新场次**采用陈设型」或「正式重启某场次 Gate 0」时，才按 SOP 补建该场次的「陈设版三维布局平面图 + Gate 0 陈设母版锚」，**绝不在同一场次内半批素净、半批陈设混拼**。

#### 陈设权限分级表（延展 SOP v2.1「三问判据」+ 跨机位可见性）

| 分级 | 治理方式 | 包含的陈设类型 | 原因与底线 |
|---|---|---|---|
| **Tier 1：必须单点权威**（进 3D 平面图/白模 + Gate 0 事实表） | 几何体块锁死坐标、高度、遮挡关系与投影 | 屏风、条案、花几、榻、圈椅、矮凳、大缸盆栽、悬挂垂幔、宫灯/落地灯架、门窗格心/挂落、大型太湖石、剧情互动道具（茶盏/包袱/香炉） | 改变外轮廓、遮挡、承重或跨机位连戏，自由发挥必穿帮 |
| **Tier 2：受控簇群**（事实表定区域与色系，允许小幅微调） | 提示词限定摆在哪个 Tier 1 家具上、件数上限与色盘 | 桌面中小摆件（素瓶折枝、卷轴 1–2 卷、笔洗、镇纸、素巾垫布）、廊外远景竹影/柳梢疏密 | 依附于已锁定的大件家具表面，不改变大剪影与透视，但须限色防杂乱 |
| **Tier 3：可自由增生**（纯交给 `SURFACE-BOUND` 词 + 模型先验） | 禁止在白模硬捏，仅由提示词放权 | 花瓣开合度与零星落瓣、纱幔褶皱、木纹/釉面冰裂纹、砖缝浅苔、丝绸织纹、流苏垂度、叶片透光脉络与斑驳影边 | 高频微理，交给 NB3 先验出图最自然且 0 建模成本 |
| **Tier 0：亮 02 陈设禁区**（默认黑名单） | 显式禁止 | 大面积漆黑重木屏墙、金碧辉煌浮雕金箔、高饱和大红/艳粉挂饰、日间点亮的明火蜡烛/发光灯笼、堆满小碎物的古玩杂货摊感 | 直接摧毁 `bright02` 高调通透青白美学与主体聚焦 |

---

### 2.3 四条技术链路综合对比（兼顾「白模一致性」与「陈设型丰富度」）

| 路线 | 成本（建模 + 生图） | 场景与跨镜一致性 | 陈设丰富度与自然融合度 | 核心风险 | 成败关键（针对 NB3） | 综合推荐 |
|---|---|---|---|---|---|---|
| **1. 纯文本 + 多参考图**（无新白模） | 建模 0 / 生图 2–3 图 | 低（跨镜家具必漂移） | 中偏低（受空锚粘性压制，易只加角落小摆件或推翻原构图） | 空景锚与增物文本打架，易出浮空无影物体 | 必须弱化 Image 1 像素权重，但弱化后建筑又会跑偏 | 仅作 **A/B 对照组** 或纯概念情绪板 |
| **2. 精细白模（`WM1.5-Prop` / `WM2-Prop`）+ 陈设提示词（3 图）** | Blender 0 额度（低模灰盒 5–15 分钟，渲染 <10s）/ 生图 3 图 | **高**（相机/家具/遮挡/单主光全由同一 `.blend` 多机位导出） | **极高**（彻底解除空锚像素粘性，垂幔/植物/木案与空间光影自然互融） | 灰模未具名映射时 NB3 易保留水泥灰质感；建筑微细节略逊 2.5D | **100% 一对一灰盒材质映射表** + 保留 ≥35% 亮调呼吸空间 | **【首选推荐·新场景/全套陈设化生产】** |
| **3. 2.5D 混合底图 + 陈设层（2 图）** | Blender 0 额度（仅渲染人物+陈设透明层+比值接影层合成）/ 生图 2 图 | **极高**（原冻结实景建筑零改动，仅叠入陈设与人） | **中高**（陈设精准落地且带同向阴影；受原底图构图限制，难大改远景园林结构） | 前景大陈设与原实景背景光照色温偶有轻度拼贴缝，需 NB3 统一重绘 | 线性空间接影比值调制精准对齐原柱影方向 + 明确指令 NB3 融合接缝 | **【首选推荐·S01 廊道原锚平行样张对比】** |
| **4. Blender 完整搭景（高模+PBR 贴图）再转绘** | 建模与资产成本**极高**（数小时~数天） | 极高 | 中偏低（极易产出「僵硬 CG 味 / 塑料高光」，反而限制 NB3 实拍胶片先验发挥） | 落入 SOP v2 警告的「低价值黑洞」，触发 `3D CGI rendering` 禁忌观感 | 需要电影级资产库与物理灯光，远超当前轻量验证投入产出比 | **不推荐**（除非未来立项全剧核心主殿重资产 3D 化） |

#### Nano Banana 3 在「丰富陈设 + 场景一致性」上的 4 个关键行为特征`【工程推断】`
1. **体块驱动强于词元堆砌**：NB3 对 Image 1 中的灰盒剪影与遮挡关系响应极敏锐，但对纯文字凭空造出的第 4、5 件家具空间关系容易模糊。给它「粗糙但准确的灰盒体块 + 精准材质名」，远胜给它「空图 + 1000 字家具位置描述」。
2. **高密度触发「自动降曝光」陷阱**：当画面内中大型物体占比超过 ~60% 时，NB3 为保证物体间边缘可读性，会自发压低暗部并提高局部对比度，导致成图从 `bright02` 亮调青白滑向「阴沉古风厚重调」。因此在白模摆景阶段就必须**硬性预留 ≥35% 的受光白墙/空地/天光负空间**。
3. **1K 分辨率（1344×756）的最小可辨陈设尺度**：在 1K 规格下，占画幅宽度 `< 2%`（约 `< 25 px`）的复杂镂空摆件极易塌陷为扭曲 AI 伪影。陈设丰富感必须靠**大中尺度的纵深层次叠压（前景枝叶/花几 → 中景条案/垂幔/灯笼 → 远景竹石）**实现，而不是塞满几十个迷你小摆件。
4. **单物件显式绑定防串色**：NB3 支持交错 `displayName` + `Image N` 强绑定`【已事实核实】`，且在 `thinkingLevel=HIGH` 下推理空间遮挡能力突出；但必须在 `REFERENCE ROLES` 里用破折号逐一声明「哪个方位的灰块转译成什么材质与颜色」，避免灰块漏转成石墩或与人物服装串色。

---

### 2.4 颗粒感与陈设型风格：互相加强还是互相干扰？

**核心判断：在「层次分明 + 后期轻度 L1 颗粒」条件下强烈互相加强；在「陈设碎杂 + 重颗粒/生成端噪点」条件下显著互相干扰**`【工程推断】`。

* **为何会互相加强**：陈设型画面同时包含瓷釉、老木、粗麻、素纱、绿叶、青铜、灰泥、人皮肤七八种迥异材质。AI 生成图在多材质同框时最容易露馅的地方是「各物件锐度与光泽不在同一物理平面上（贴图拼贴感）」。后期叠加一层统一的 **L1 轻雅胶片颗粒**，能瞬间把所有陈设和人物粘合进同一台 35mm 电影机的光学介质里，极大拔高「电影置景」真实度。
* **为何可能互相干扰**：陈设型画面自带更多中高频边缘（枝叶、器物轮廓、垂幔褶皱、格栅），若颗粒过重（中灰 MAD > 5.5）或落在单像素尖刺频率上，会与细碎陈设发生**高频混叠**，导致画面显得「噪、糊、脏」，在视频低码率压缩后尤其灾难。
* **黄金搭配法则**：
  1. **中灰占比补偿（陈设型颗粒强度应比素净型低 10%–15%）**：陈设型画面的木器、绿植、器物暗面大幅提高了中灰像素比例（而胶片颗粒恰好在中灰区最显眼）。因此素净留白画面用 MAD ~4.0–4.2 才够味，陈设型画面降到 **MAD ~3.2–3.8** 就能达到同等主观电影感且保持通透`【待验证假设】`。
  2. **光学景深先行、颗粒殿后**：先在生成端借 28mm/50mm 光学景深把前景陈设与远景植物柔化，让画面有「实焦区 + 柔焦区」的频率留白，再加全局后期颗粒——柔焦区的颗粒最出电影味，焦内人物与主器物则干净利落。

---

### 2.5 最小验证方案（3 张生图 + 2 张 0 额度后期颗粒对照）

#### 实验设计总览（严格平行分支 `_explore_setdressed/`，0 污染 S01 主线）
沿用 **C03b 廊道同一机位与人物动作**（可直接与既有 `E1_Dbase_detail.jpg` / `E2_WM15_detail.jpg` 同机位横向对比，信息增益最大；若用户希望看正厅或其他空景视角，可同等替换）。

* **第 0 步（0 生图额度 · 需批准新建平行脚本）**：从现有 `wm15_simple.py` 只读派生新副本 `wm15_setdress_exp.py`，在保持柱位/门洞/相机/太阳角 285°/35°/红娘欢郎交互完全不变的前提下，仅新增 **4 组低多边形中大尺度陈设灰盒**（前景右花几+山茶、中景靠墙窄条案+瓶卷香炉、廊顶素纱垂幔+一盏素绢宫灯、远景庭院竹影太湖石），并确保画面留白 ≥35%；分别渲染 1 张 `WM1.5-Prop` 素模与 1 张 `2.5D-Prop` 混合底图（带线性接影比值调制，总渲染耗时约 <15 s）。
* **第 1 步（3 张生图对照组 · 严守单通道禁止混用）**：

| 组别 | 参考图组合 | 张数 | 提示词 | 验证目标 |
|---|---|---|---|---|
| **G1（纯文本破空锚对照）** | `CROP-S01-Corridor_clean_v2` + `联卡_红娘_欢郎_v1` | 2 图 | 陈设型提示词模块（无灰盒映射段）+ `bright02-v2` 头尾 | 验证不改白模、仅靠文字解除空景锁的真实上限与漂移风险 |
| **G2（2.5D-Prop 核心组 A）** | `2.5D-Prop` 合成底图 + `联卡_红娘_欢郎_v1` | 2 图 | 完整陈设型提示词模块（2 图版）+ `bright02-v2` 头尾 | 验证「既有实景锚 0 漂移 + 陈设精准落地带影」的最佳平衡点 |
| **G3（WM1.5-Prop 核心组 B）** | `WM1.5-Prop` 素模 + `CROP-S01-Corridor_clean_v2`（仅材质光色）+ `联卡_红娘_欢郎_v1` | 3 图 | 完整陈设型提示词模块（3 图版）+ `bright02-v2` 头尾 | 验证「彻底解除空锚像素锁」后陈设自然融合度与电影置景上限 |

* **第 2 步（0 额度后期颗粒对照）**：对 G1–G3 中目视胜出图（及 `E1_Dbase_detail.jpg` 素净基线），离线生成 **Raw（原图）/ Post-L1（中灰 MAD ~3.5）/ Post-L2（中灰 MAD ~5.2）** 两组对比图，并拼出「全图 + 白墙/人脸/木案 100% 裁切 + 320×180 静音缩略图」审片联板，同步回测 MAD 实测数值。

#### 打分维度与裁定标准（25 分主表 + 颗粒盲测表）
1. **陈设层次与美学格调（0–5）**：前/中/后三层纵深清晰、宋明江南雅致感强、无堆砌杂货摊感。
2. **物理落地与零灰模残留（0–5）**：所有陈设接地投影方向统一（左上→右下）、无浮空、无水泥灰块残留、旧而不破合规。
3. **亮 02 影调通透度守恒（0–5）**：加陈设后整体依然明亮通透，未滑向黑重暗沉，保留 ≥35% 呼吸负空间。
4. **人物聚焦与 320×180 缩略可读性（0–5）**：缩至 320×180 静音时，红娘理襟与欢郎抬头微笑的互动仍是一眼焦点，不被陈设吞没。
5. **建筑与身份一致性（0–5）**：廊柱/门洞/光向/方砖及红娘欢郎脸型衣色与既有锁定事实零冲突。
* **颗粒盲测加评项（Raw vs L1 vs L2）**：①电影胶片感提升；②白墙高光与皮肤洁净度（红线：白墙不发灰显脏）；③细节边缘未发生混叠发糊。

#### 必须先获用户明确批准的动作清单（红线门禁）
1. **【须批准 1】开启平行分支**：批准新建独立只读探索目录（如 `_explore_setdressed/`），明确本轮仅作效果评估，**不替换 S01 已冻结的素净留白定调与 Gate 0 锚**。
2. **【须批准 2】确认测试机位与是否带人物**：确认沿用 C03b 廊道（便于与 E1/E2 严格同机位对比）还是改用纯空景/其他机位。
3. **【须批准 3】批准 0 额度 Blender 派生脚本与后期颗粒脚本写入**：允许在平行目录内派生 `wm15_setdress_exp.py`（只读引用、不改原 `.blend`）与后期颗粒对照脚本。
4. **【须批准 4】批准 3 张生图执行与唯一通道选择**：
   * **选项 A（0 光豆推荐）**：待内置 `generate_image` 429 冷却（约 12-28 11:10）解除后，3 张全部走内置通道（≤3 图全兼容）；
   * **选项 B（付费 API）**：经批准后 3 张全部走统一 API `gemini-nano-banana-3`（1K, `thinkingLevel=HIGH`, 交错 `displayName`）。
   * **硬纪律**：严禁半批跨通道混用；严禁改动 `style_lock_bright02.json`、`approved/`、`shots/`、既有 `manifest.yaml` 与冻结锚；不启用未获批的 4 图分层路线。

---

## 证据分级汇总索引

* **已事实核实**：`bright02-v2` 风格锁全文与禁用光泽词（[style_lock_bright02.json](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/style_lock_bright02.json)）；平坦区高频 MAD 实测 `1.23–2.04 / 255`；`d1_run_e1e2_pilot.py` 末尾拼接风格锁、`JPEG quality=94`、API 1K + `thinkingLevel=HIGH` 配置（[d1_run_e1e2_pilot.py](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/d1_run_e1e2_pilot.py)）；S01 场景事实表与 Gate 0 冻结锚、早期 6 张母版不同源（[EP01_S01_场景事实表_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S01_场景事实表_v1.md)）；S04C12P1 生成端 775 字符弱响应及后期端因手绘蒙版切半红娘而判废（[EP01_S04C12P1_特写级柔雾AB_生成端与后期端对照_v1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/EP01_S04C12P1_特写级柔雾AB_生成端与后期端对照_v1.md)）；SOP v2/v2.1 的 R4 2.5D 25/25、WM1.5 6.15s/0 额度、三问判据与 4 图分层未获批（[SOP_场景一致性_单权威锚与硬门禁_v2.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/SOP_场景一致性_单权威锚与硬门禁_v2.md)、[SOP_场景一致性_单权威锚与硬门禁_v2_1.md](file:///D:/漫剧/03_西厢记/21集_工作流/_ledger/reviews/SOP_场景一致性_单权威锚与硬门禁_v2_1.md)）。
* **工程推断**：VAE/扩散末步低通与多参考图低噪统计锚定共同抹平生成端颗粒；I2V 首帧预烤重颗粒诱发纹理粘滞；「空锚粘性」导致纯文本在空实景锚上难以稳定生造大型陈设；NB3 在高陈设占比下的自发降曝光倾向与一对一灰盒材质映射必要性；陈设型与后期 L1 颗粒的互补/混叠机制。
* **待验证假设**：亮 02 在 1344×756 下 L1（中灰 MAD 3.2–4.2，陈设型偏低端 3.2–3.8）与 L2（4.6–5.8）的具体主观最佳观感点；G1 纯文本破空锚在 NB3 上的实际陈设产出率；G2（2.5D-Prop 2 图）与 G3（WM1.5-Prop 3 图）在陈设自然融合度与建筑零漂移之间的实测胜负。
