# 古寺完整 3D 搭景 → Banana 变量延展技术评估报告

**日期** 2026-12-28  
**研究对象** 独立程序化古寺场景，四机位 Cycles 直出渲染  
**目标通道** OpenArt MCP `nano-banana-3`，image2image  
**研究性质** 独立能力探究、只读技术评估  
**执行状态** 已核对四张源图缩略图及上一轮渲染报告，未运行 Blender，未调用生图，未写入任何文件，消耗 0 credits。  
**审批状态** `approved_by: null`

---

# 一、核心结论

**我对这条路线持明确乐观、但有条件的判断。建议实际投入第一轮 8 张、240 credits 的实验。**

这套古寺已经具备非常适合图像模型重绘的条件。大殿、侧廊、屋脊、斗拱、栏杆、香炉、庭院、树木均具有完整的空间关系和真实投影基础。Banana 可以把更多生成能力用于材质表现、环境光照、空气介质和人物融合。

但这里存在一个容易被忽略的问题。

**3D 场景做得越精细，需要在重绘过程中保护的东西也越多。**

一张乍看更像实拍照片的生成结果，可能已经悄悄改变了柱网、台阶数量、灯笼悬挂位置、栏杆镂空形式，甚至屋顶结构。对于单张概念图，这可以接受；对于可复用、可转机位、可连续剪辑的影视场景，这是核心风险。

我的建议如下。

| 决策项 | 推荐方案 |
|---|---|
| 第一轮数量 | 8 张，240 credits |
| 扩展实验 | 再加 2 张，总计 300 credits |
| 参考图 | 每次只上传一张对应机位的原始渲染 |
| 输入分辨率 | 优先使用原始 PNG，预裁为 2304×1296 |
| 输出 | 16:9、1K、`autoEnhancePrompt: false` |
| 控制组 | 必须留，推荐 wide 和 eaves 各一个 |
| 白昼 | 首轮直接测试熄灯，生产阶段优先使用 3D 灭灯底图 |
| 夜晚 | wide 做完整夜景，middle 做黄昏初灯 |
| 春樱 | 完整换季，树冠、地面落叶和空中花瓣联动 |
| 人物 | middle，单名背向镜头的灰衣僧人 |
| 天空 | 首轮保留，暂不提前替换 |
| 最重要验收 | 建筑几何、机位、构件拓扑与真实感同时达标 |
| 生产定位 | 3D 保管空间事实，Banana 提升视觉表现，后期负责精确合成 |

---

# 二、事实核对与判断边界

以下采用三类标记。

- **【已核实】** 本轮查看的源图或上一轮报告明确支持。
- **【工程推断】** 根据图像重绘、三维渲染及影视合成原理提出的判断。
- **【待验证】** 针对本次 Banana 通道的具体表现，需要实际出图确认。

## 2.1 已核实的工程基础

上一轮报告记载：

| 项目 | 数据 |
|---|---:|
| Blender | 5.2.2 LTS |
| 渲染引擎 | Cycles |
| 场景物体 | 2,801 |
| 独立 Mesh | 56 |
| 独立面数 | 568,868 |
| 实例放置面数 | 2,177,538 |
| 材质 | 54 |
| 灯光 | 10 |
| 原始分辨率 | 2400×1296 |
| 采样 | 40 samples |
| 色彩管理 | AgX High Contrast |
| 四机位合计渲染时间 | 779.32 秒，约 13 分钟 |

【已核实】以上来自上一轮报告。本轮没有重新打开 `.blend`，也没有重新运行验证脚本。

四张 1280×691 JPG 缩略图均已实际查看。原始 PNG 的逐像素细节、实际噪声水平及色彩文件信息，本轮没有重新检查。

## 2.2 源图目检存在的三处重要差异

这些差异会直接影响提示词和验收。

### ① wide 正面灯笼数量

在当前 `src_wide.jpg` 中，大殿主立面可以清楚辨认出 **6 只红灯笼**，左右侧廊另有灯笼。

共同事实包将其描述为正面 8 只。

本轮建议直接使用可见画面的悬挂位置作为依据，避免把“正面八只”写进提示词，否则反而可能诱导模型补灯。

### ② detail 的铜铃

`src_detail.jpg` 中，可以清楚看到两只灯笼、链条、流苏、斗拱、彩画和格扇。右下角未清楚辨认出共同事实包所述的铜铃。

角铃在 `src_eaves.jpg` 中非常明确。

因此 detail 不主动要求保留铜铃，防止凭空新增构件。

### ③ eaves 的飞鸟

`src_eaves.jpg` 中可以明确辨认五只脊兽、角铃、灰瓦、银杏与远山，未清楚辨认出一行飞鸟。

首轮不主动增加飞鸟，也不把飞鸟作为几何验收项。

---

# Q1｜机制与可控性

# 三、Banana 重绘时，哪些东西能保住

## 3.1 先明确这条链路真正传递了什么

【工程推断】

尽管源场景拥有 217 万余放置面，传入 Banana 的依然是一张二维图像。

它能看到建筑轮廓、遮挡、透视、阴影、色彩与纹理，却没有直接获得以下信息：

- Blender 相机矩阵与真实焦距。
- 柱子之间的实际空间距离。
- 每片瓦、每只脊兽、每个斗拱的独立身份。
- 灯笼的挂接约束与光源参数。
- 地面的真实深度和人物站立平面。
- 当前机位背后不可见的建筑结构。

因此，3D 精度最终能传递多少，取决于这些精度在二维画面中留下了多少清晰、稳定、可辨认的视觉证据。

**宏观结构通常比构件数量容易保留，构件数量又比构件内部纹样容易保留。**

这是我对本轮实验最重要的工程预判。

## 3.2 各类构件的风险分级

下表为【工程推断】，尚未经过本轮 Banana 实测。

| 构件 | 预计保真度 | 最可能发生的问题 | 保护策略 |
|---|---|---|---|
| 大殿整体轮廓 | 高 | 屋面坡度细微变化 | 明确锁屋脊与檐线 |
| 歇山顶起翘形状 | 中高 | 翼角被夸张或拉平 | 明确两端轮廓与原图一致 |
| 柱列和门窗开间 | 中高 | 柱位偏移、柱子合并 | 锁柱网、开间、柱础 |
| 台阶与平台 | 中 | 增减踏步、改变宽度 | 锁首末级和两侧边界 |
| 香炉位置与尺度 | 中高 | 造型变化、炉耳增减 | 锁炉体、底座、位置 |
| 红灯笼主体 | 中高 | 灯体变圆、变大、数量变化 | 锁挂点、尺寸、间距 |
| 灯笼链条与流苏 | 低至中 | 断链、悬空、流苏消失 | 单列约束并局部验收 |
| 石栏板与望柱 | 中 | 石栏连续性破坏 | 检查立柱与孔洞 |
| 格扇菱花 | 低至中 | 菱形变方格、花窗融化 | 锁基本图案与分区 |
| 彩画与贴金团花 | 低至中 | 花纹重编、伪文字 | 限制纹样创造 |
| 瓦当与滴水 | 低 | 圆形瓦当粘连、纹样消失 | 保留节奏与圆形端面 |
| 筒瓦纵向排列 | 中 | 瓦垄断裂、方向漂移 | 保留坡面方向和连续性 |
| 五只脊兽 | 中低 | 数量变化、变成动物或龙 | 明确数量、朝向、底座 |
| 角铃 | 中低 | 吊线消失、铃体变灯笼 | 指定单只铜铃与连接 |
| 银杏树 | 中 | 树种重写、树冠扩张 | 分季节决定保留范围 |
| 远山天空 | 较易重绘 | 山形变化、增加云霞和高峰 | 锁天际线，放开空气介质 |
| 地面落黄叶 | 低 | 消失、堆积、变成花瓣 | 只锁季节和分布密度 |
| 青烟 | 低 | 变浓雾、火焰或烟柱 | 锁来源与透明度 |

## 3.3 哪些细节最容易被抹平

我认为风险最高的是以下五类。

### 第一类，连续重复且尺寸很小的细节

例如瓦当莲花纹、彩画团花、门窗菱花。

在 wide 的缩略图中，部分瓦当已经只有几到十几个像素的量级。转换到 1K 输出以后，内部纹样的可辨认空间进一步缩小。

即使结果在视觉上仍然是一排精致瓦当，也可能已经完全换了一套纹样。

这里需要区分两种保真。

- **图案语义保真**——仍然是中式灰瓦、圆形瓦当、传统装饰。
- **几何与纹样保真**——每个瓦当的位置、数量与花纹都对应原图。

前者有较好的测试价值，后者不能预设 Banana 能够完成。

### 第二类，细长且承担连接关系的物体

包括灯笼吊链、铜铃吊线、线香、流苏、栏杆边缘。

这些物体一旦丢失，往往形成非常明显的物理错误。

例如灯笼看起来更漂亮，放大后却漂浮在空中。

### 第三类，局部极其相似的独立物体

包括脊兽、石望柱、斗拱、成列灯笼。

模型可能保留“这里有一排东西”的整体印象，同时重新决定其中到底有几个。

### 第四类，透明和半透明介质

包括香烟、纸灯笼透光、远山薄雾、空气尘埃。

这些区域也是 Banana 最有可能提升视觉效果的地方，但透明度一旦失控，就会遮掉原有几何证据。

### 第五类，高反差交界位置

比如：

- 屋檐与明亮天空的交界。
- 发光灯笼与深色斗拱的交界。
- 金黄银杏与灰黑屋脊的交界。
- 香炉青烟与后方格扇的交界。

容易出现边缘融化、光晕吞边、虚假轮廓和物体连接错误。

---

# 四、四张源图的前置处理建议

这是本报告最希望优先落实的部分。

## 4.1 通用分辨率与裁切

【已核实】

原图比例为：

\[
2400 / 1296 = 1.85185
\]

目标比例为：

\[
16 / 9 = 1.77778
\]

保持高度 1296 不变，目标宽度为：

\[
1296 \times 16 / 9 = 2304
\]

所以可以直接从横向裁掉 96 像素，总计仅损失原图宽度的 4%。

**建议统一建立 2304×1296 的无损输入母版。**

| 参数 | 建议 |
|---|---|
| 文件来源 | 原始 PNG |
| 输入尺寸 | 2304×1296 |
| 裁切方式 | 仅水平裁切 |
| 色彩 | 保持现有显示用 sRGB 观感 |
| 锐化 | 不提前锐化 |
| 降噪 | 仅在原图确实存在可见噪点时轻度处理 |
| JPEG | 不使用本轮讨论缩略图作为正式输入 |
| 黑边 | 不添加 |
| 拉伸 | 禁止 |
| 颗粒 | 暂不添加 |
| 镜头畸变 | 暂不添加 |
| 水印、标注 | 不添加 |

【工程推断】输入使用 2304×1296，有利于向服务端提供尽可能完整的纹理证据，也能事先固定构图。

【待验证】OpenArt 实际如何缩放、编码、内部使用参考图分辨率，本轮没有验证。上传高分辨率输入不能保证内部按同等分辨率处理，更不能保证 1K 输出保留全部纹样。

如果通道确实存在输入限制，第二选择为 1920×1080 的优质缩小版。

---

## 4.2 `wide` 正面全景

### 目检判断

这是整条路线最重要的测试图。

画面同时包含屋顶、立面、角塔、廊道、庭院、香炉、石灯、银杏、地面落叶与天空，能够一次检查模型对完整空间的理解。

当前画面中，香炉略偏画面左侧，右侧廊柱形成了明显的近景框景。这个不完全对称的构图需要保护。

### 前处理建议

| 项目 | 推荐处理 |
|---|---|
| 裁切 | 左裁 64 px，右裁 32 px |
| 输出底图 | 2304×1296 |
| 顶部天空 | 保留 |
| 下方庭院 | 完整保留 |
| 右侧廊柱 | 尽量保护 |
| 白天灯笼 | 首轮保留原图，另测试熄灯 |
| 夜晚灯笼 | 保留现有灯体及亮灯状态 |
| 青烟 | 保留 |
| 银杏 | 秋景保留，春景联动替换 |
| 天空 | 首轮不替换 |
| 远山 | 保留山形，可改变空气透视 |

裁切数字属于根据缩略图提出的【工程建议】，正式执行时应以原图边缘检查为准。

### 白天是否应该先渲灭灯版

**首轮实验可以直接测试，生产阶段强烈建议准备灭灯版。**

需要在 3D 中同时处理：

1. 灯笼纸罩的自发光。
2. 灯笼内部实际光源。
3. 石灯内部暖光。
4. 灯具在柱子、石板与檐下产生的暖色反光。

只把纸罩调暗而保留环境暖光，仍会留下矛盾。

### 是否需要无灯笼版

暂时不需要。

古寺的红灯笼已经成为这张图的重要构图元素。白昼熄灯即可保留造型，夜晚点灯又能形成跨时间的连续性。

无灯笼版只推荐用于后续以下需求：

- 改变寺院陈设。
- 制作完全素净的寺院场景。
- 查验 Banana 自行增加灯笼时的可信度。

### 是否应该提前换天空

第一轮不换。

当前天空面积相对有限，左后角塔、屋顶轮廓与树林遮挡关系较多。提前换天空容易引入边缘问题，也会使实验无法区分天空改善究竟来自哪一步。

**建议用途** 控制组、自然白昼、完整夜景、春樱、色彩实验。

---

## 4.3 `middle` 中近景

### 目检判断

这是四张图中最适合测试人物的一张。

香炉、石阶、栏杆、柱础和石灯共同提供了大量比例参照，而且香炉位于右侧，中央偏左存在较好的站人空间。

它也有极高的几何压力。六只灯笼、格扇、斗拱和石栏均占据较明显的画面面积。

### 前处理建议

| 项目 | 推荐处理 |
|---|---|
| 裁切 | 左裁 32 px，右裁 64 px |
| 输出底图 | 2304×1296 |
| 左侧半只石灯 | 保留原有切边关系 |
| 右侧香炉 | 保留完整炉耳、炉脚与底座 |
| 台阶 | 完整保留，不裁底部 |
| 红灯笼 | 保留六只挂点 |
| 青烟 | 保留现有来源 |
| 地面 | 避免提前制造湿地和强反射 |
| 天空 | 无需处理 |

### 是否先渲灭灯版

取决于用途。

- 白昼人物版，建议灭灯底图。
- 黄昏人物版，现有底图已经具有良好基础。
- 夜间香火版，可以考虑后续专门渲染暗环境底图。

### 是否需要提前处理人物位置

首轮不建议在参考图上绘制人物轮廓、箭头或文字标记。

可以先使用纯文字指定人物位置。若人物比例失控，再回到 3D 中放置有明确身高的简化人物代理，输出自然着色的参照底图。

这一做法还能提前解决落脚位置、相机视角、遮挡和投影方向。

**建议用途** 黄昏初灯、人物融合、香火氛围。

---

## 4.4 `detail` 灯笼与斗拱细部

### 目检判断

这张图是最适合测试材质改善的源图，也是最适合揭露“局部看起来精致，实际结构已经改变”的压力测试图。

图中两只灯笼尺寸足够大，可以检查纸张纤维、竹篾、横向骨架、上下金属圈、吊链与流苏。

其背后的斗拱、彩画、贴金和格扇，又能检查模型是否以改变传统装饰形式来换取写实度。

### 前处理建议

| 项目 | 推荐处理 |
|---|---|
| 裁切 | 左右各 48 px |
| 输出底图 | 2304×1296 |
| 两只灯笼 | 完整保留 |
| 吊链 | 不允许裁断新的位置 |
| 流苏 | 完整保留 |
| 阴影 | 不进一步压黑 |
| 彩画 | 不额外提高饱和度 |
| 贴金 | 不预先增加辉光 |
| 天空 | 无需处理 |

### 最值得提前准备的版本

**如果未来只允许为一个机位追加灭灯渲染，我会优先考虑 detail。**

原因是当前亮灯纸罩占据较大面积。让图像模型直接将高亮发光材质恢复为普通红纸，需要它推断原图已经弱化或丢失的反射、纤维和阴影。

如果 3D 直接提供一只结构完整、颜色正确、未点亮的红纸灯笼，Banana 需要补足的主要是纸张质感与环境光照。

这个差异很适合做一次严格 A/B 验证。

### 是否需要更高采样

【工程建议】若未来重新渲染，可优先提升 detail 的采样和暗部质量。尤其是斗拱深处、灯笼骨架与格扇交界。

第一轮无需为此等待重新渲染。

**建议用途** 白昼灭灯、纸张与木作材质、彩画保真。

---

## 4.5 `eaves` 翼角特写

### 目检判断

这是四张图中最适合检验几何保真上限的一张。

五只脊兽具有清晰可辨认的独立轮廓，瓦当逐枚排列，角铃具有细长的挂接关系，背景又有明显的景深分离。

这张图非常适合观察 Banana 是否能改善陶质和风化，同时保住原始建筑构件。

### 前处理建议

| 项目 | 推荐处理 |
|---|---|
| 裁切 | 左裁 72 px，右裁 24 px |
| 输出底图 | 2304×1296 |
| 翼角尖端 | 优先完整保护 |
| 五只脊兽 | 全部保留 |
| 角铃 | 保留吊线、铃体与下方垂件 |
| 前景瓦当 | 不额外裁紧 |
| 银杏背景 | 首轮保留 |
| 远山 | 保留原有山峰位置 |
| 景深 | 保持前实后虚 |
| 锐化 | 不提前增强瓦片边缘 |

### 是否应该先换天空和远山

不建议。

这张图的背景当前承担了衬托脊兽轮廓的作用。若加入极具戏剧性的云霞、光束和浓雾，很容易损失前景轮廓。

更合理的第一轮目标是：

- 灰陶表面出现细小烧制差异。
- 瓦当存在轻微磨损与积灰。
- 脊兽表面摆脱过度规整的塑料感。
- 背景具备更自然的空气透视。

同时保持五只脊兽仍然是原来的五只。

**建议用途** 材质控制组、几何压力测试、后续阴雨天气实验。

---

# 五、提示词如何锁住建筑与机位

## 5.1 是否需要显式声明保留构图

**必须写。**

尤其建议明确写出保留原构图、相机位置、透视、柱位、屋顶轮廓、台阶和香炉位置。

但应注意，提示词只是约束表达，不能提供硬性几何锁定。

【待验证】本次通道对于长提示词、否定词、构件计数和区域指令的遵循程度，目前没有实测结果。

## 5.2 推荐模块顺序

```text
A. 参考图角色声明
B. KEEP：固定机位与建筑几何
C. 当前机位专属构件锁定
D. 本次唯一主要变量
E. 材质、光照与光学要求
F. 禁止事项与输出限制
```

建议每张只保留真正相关的描述。不要把另外三个机位的物体也塞入同一提示词。

以下提供可直接组合使用的英文模块。选用英文是为了便于统一技术描述，尚无证据表明本通道英文一定优于中文。

### A｜参考图角色声明

```text
Edit the supplied reference photograph in place.
It is the sole source of truth for the architecture,
camera viewpoint, framing, spatial layout and object placement.
Preserve the exact same location and the same shot.
```

### B｜全局机位与几何锁定

```text
Keep the original camera position, viewing angle, perspective,
vanishing points, framing and field of view.

Preserve the existing architectural silhouette, roof curvature,
ridge lines, eave heights, structural columns, door openings,
stonework and all visible foreground objects in their original
positions and proportions.

Make no architectural redesign.
```

### C1｜wide 专属锁定

```text
Keep the main hall, the pagoda behind it on the left,
both side corridors, the stone stairs and balustrades,
the bronze incense burner and all stone lanterns
in their exact existing positions.

Retain every visible hanging lantern at its original suspension
point, with its original scale, spacing and height.
Preserve the foreground paving lines and courtyard layout.
```

### C2｜middle 专属锁定

```text
Preserve the six hanging red lanterns, their individual chains,
the existing column spacing, diamond-pattern lattice doors,
stone railing openings and stair geometry.

Keep the bronze incense burner on the right foreground,
including its handles, feet, pedestal and incense sticks.
Preserve the partially cropped stone lantern on the left edge.
```

### C3｜detail 专属锁定

```text
Preserve exactly two hanging paper lanterns,
their individual metal chains, upper and lower rings,
fine ribs and hanging tassels.

Keep the existing interlocking wooden brackets,
painted beams, gilded ornaments, vermilion columns
and diamond-pattern lattice doors in the same arrangement.
```

### C4｜eaves 专属锁定

```text
Preserve exactly five separate ceramic ridge figurines,
each in its original position, size, orientation and silhouette.

Keep the upturned roof tip, the continuous curved ridge,
the parallel rows of grey roof tiles, circular decorated tile ends,
painted eave fascia and the single suspended bronze bell.

Keep the existing attachment of the bell and its hanging cord.
```

### E｜通用写实材质模块

```text
Render the existing surfaces with natural photographic detail:
subtle variations in aged timber, fine wood grain beneath
the lacquer, restrained wear along exposed edges, uneven
mineral deposits on stone, realistic fired ceramic surfaces
and delicate accumulated dust in sheltered joints.

Keep the temple well maintained.
Use physically believable light falloff, natural shadow softness,
restrained highlights and realistic atmospheric depth.
Preserve fine architectural edges and surface detail.
```

这里特意使用 `well maintained`，防止模型把“真实风化”理解为破败寺院、满墙裂缝、苔藓覆盖和废墟。

### F｜通用禁止模块

```text
No changes to camera position or composition.
No additional buildings, columns, roof tiers, ornaments,
lanterns or decorative objects.

No invented inscriptions, readable writing, signs,
watermarks, logos, borders or graphic overlays.

Avoid exaggerated glow, excessive bloom, artificial HDR,
heavy haze, oversharpening and excessive background blur.
```

无人版本追加：

```text
Keep the entire scene unoccupied.
No people or animals.
```

如果目标图需要人物，则删除无人约束。

---

# 六、参考图数量与多机位问题

## 6.1 第一轮建议单图输入

**一张源图对应一次生成。**

| 组合 | 推荐度 | 原因 |
|---|---|---|
| wide 单图 | 高 | 构图和空间事实明确 |
| middle 单图 | 高 | 人物比例参照充分 |
| detail 单图 | 高 | 材质和构件证据充足 |
| eaves 单图 | 高 | 独立几何验收方便 |
| wide + middle | 首轮不推荐 | 摄影位置和香炉投影不同 |
| wide + detail | 首轮不推荐 | 可能放大灯笼、重组立面 |
| wide + eaves | 不推荐 | 翼角视角、构图权重相互冲突 |
| middle + 独立服装参考 | 第二阶段可测 | 有助于限定服饰，但引入人物参考权重问题 |

【工程推断】多机位参考图不能默认等价于三维多视图重建。模型可能解释成需要综合两张画面的内容，也可能借用第二张图的摄影角度与局部比例。

首轮需要建立清晰的单图基线。

若后续确实发现材质无法跨机位保持，再测试第二张材质参考，并明确其角色：

```text
Image 1 exclusively determines the shot, camera,
composition, geometry and object placement.

Image 2 is a material reference only.
Use it solely for the appearance of the existing painted timber.
Do not transfer its viewpoint, framing, objects or proportions.
```

仍然应按实验结果决定是否长期采用。

---

# 七、白天熄灯与夜间点灯

## 7.1 白天直接熄灯

最危险的简写是：

```text
Remove the lights.
```

它可能让模型直接删除所有灯笼或灯具。

更合理的描述需要同时定义灯具形状、纸张颜色、透光状态和环境照明。

### 可直接使用的白昼模块

```text
Keep every existing red paper lantern physically present,
with exactly the same shape, hanging position, ribs and tassels.

All lanterns are completely unlit in natural daylight.
Their red paper shades reflect ambient daylight and show
subtle transmitted sunlight through the paper fibers.

There is no internal illumination, no bright luminous center,
no halo and no artificial warm light cast onto nearby wood.

The existing stone lanterns are also unlit.
Preserve their original stone structures and openings.

Illuminate the courtyard with believable natural daylight,
consistent directional sunlight and soft skylight in the shadows.
```

### 验收时必须看四个地方

1. 灯笼是否仍然存在。
2. 纸罩是否从发光体恢复为红色实体材质。
3. 柱子、门窗、石灯周围是否仍残留异常暖光。
4. 石灯是否真正关闭。

如果灯笼只是从亮红变成暗红，但周围暖色光斑没有消失，熄灯测试不能算完整通过。

## 7.2 夜晚让灯笼成为主光

夜景的重点是光源层级与空间衰减。

### 可直接使用的夜景模块

```text
Change only the time of day to a clear, quiet autumn night.

Preserve the exact existing lanterns and their suspension points.
The red paper lanterns are lit from within by small warm
traditional light sources, with visible paper fibers and ribs.

They provide the primary local illumination beneath the eaves.
Warm amber light falls naturally onto the nearest columns,
door frames and sections of stonework, fading rapidly
with distance from each lantern.

The existing stone lanterns emit a softer, weaker warm light.

A dim cool blue night sky provides subtle ambient illumination
on the roofs, trees and courtyard. The distant mountains
remain faintly visible through natural atmospheric haze.

Retain deep but readable shadows and controlled lantern
highlights. Keep the courtyard darker than the illuminated
under-eave areas.

No daylight shadows, no neon red lighting, no glowing outlines,
no oversized halos, no additional lanterns and no fantasy lighting.
```

### 灯笼不能变成霓虹灯的关键

- 暖光集中于灯笼附近。
- 红纸仍可见细格与骨架。
- 灯笼附近的柱子有暖色反光。
- 屋顶与远山主要受冷色环境光影响。
- 庭院中部允许存在较大的暗区。
- 原来的日照方向与太阳硬影应消失。

如果灯笼照亮了整片屋顶、远处树冠和远山，说明模型对局部光源的处理失控。

## 7.3 黄昏初灯

我非常建议设置这个中间状态。

它具有两个价值：

- 在保留建筑细节可见度的情况下，测试冷暖混合照明。
- 为后续人物融合提供更容易观察的接触阴影和局部暖光。

```text
Set the scene during late autumn twilight,
shortly after sunset.

Soft cool skylight still reveals the architecture,
the grey roof tiles, stone steps and courtyard.

The existing red paper lanterns have just been lit,
providing gentle localized amber illumination beneath the eaves.
Their warm reflections are subtle and limited to nearby surfaces.

Keep recognizable detail in both the sky-lit shadows
and the illuminated lantern paper.
Preserve the thin translucent incense smoke.
```

---

# 八、人物融合的风险与推荐方案

## 8.1 大场景加人的主要失败模式

| 失败模式 | 具体表现 |
|---|---|
| 人物比例错误 | 僧人接近门扇全高或只有香炉一半高 |
| 站立平面错误 | 脚踩在台阶立面、底座边缘或悬空 |
| 缺少接触阴影 | 人物像后期贴纸 |
| 阴影方向错误 | 人影与柱影、石灯影明显冲突 |
| 遮挡关系错误 | 衣摆穿过香炉、栏杆或台阶 |
| 脸部抢戏 | 自动转身面向镜头、出现现代写真姿态 |
| 年代错误 | 现代鞋、运动鞋底、拉链、现代发型 |
| 动作过度 | 自动增加合十、举香、跪拜等复杂姿态 |
| 人数扩散 | 要一人却出现远处其他香客 |
| 构图被重排 | 模型为了突出人物而自动推近镜头 |

## 8.2 最稳方案 A，单名僧人

**首选 middle，人物位于香炉左侧、台阶前的空地，背向镜头。**

建议使用原图归一化位置作为辅助描述：

- 脚底中心约在画面宽度 45%–48%。
- 脚底接近画面高度 89%–92%。
- 人物位于庭院平地。
- 与香炉之间保持可见间隙。
- 身高服从当前透视，与门扇和栏杆比例一致。

以上位置属于根据缩略图估算的构图方案，实际尺度应以后续 3D 相机和人物代理校验为准。

```text
Add exactly one adult Chinese Buddhist monk
standing on the flat courtyard paving to the left
of the existing bronze incense burner,
just in front of the bottom stone step.

Show him from behind, facing the main hall.
He has a shaved head and wears a plain,
muted grey traditional monastic robe and simple cloth shoes.

His arms rest naturally within his sleeves.
His posture is quiet and relaxed.

Both feet are firmly planted on the same stone paving plane.
Match his scale to the existing doorway, steps,
stone balustrades and incense burner.

Give him a subtle contact shadow beneath both shoes,
a physically consistent cast shadow and the same ambient
and lantern illumination as the surrounding architecture.

Keep the incense burner fully recognizable.
Do not move any existing object or change the framing.
No additional people. No modern clothing or accessories.
```

选择僧人的理由很直接。身份与场景高度匹配，服装结构简单，背身避免了脸部生成和身份连续性的额外问题，同时依然可以验证人物尺度、衣料、落脚、照明和遮挡。

## 8.3 备选方案 B，远处书生

使用 wide，在台阶前侧加入一名小比例书生。

```text
Add exactly one distant adult Chinese scholar
wearing a restrained pale grey-blue traditional Chinese
long robe, a dark cloth head covering and cloth shoes.

Place him on the courtyard paving near the lower steps,
slightly to the right of the incense burner,
seen from behind in a quiet three-quarter rear view.

He is walking slowly toward the temple entrance.
Keep him small within the wide architectural composition,
with believable human scale, natural fabric folds
and a grounded shadow consistent with the sunlight.

Preserve the original camera and every architectural feature.
No other people or modern objects.
```

这张适合第二阶段测试人物远景调度。

### 是否需要人物服装参考

第一轮不需要。

本轮目标是验证人物能否自然融入空间。角色身份一致性、精确朝代考据和服装复现可以另设实验。

---

# Q2｜变量矩阵

# 九、推荐第一轮 8 张实验

## 9.1 总体设计

我建议采用 **两张控制、三张时间光照、一次完整换季、一次人物、一张细部灭灯** 的组合。

每一次都从对应的原始 3D 渲染出发，避免将上一个 Banana 结果继续作为下一张的唯一底图。

| ID | 源图 | 变量 | 核心测试 | 主要风险 | 评分重点 |
|---|---|---|---|---|---|
| A01 | wide | 原光照写实化 | 建立全景控制组 | 建筑被重新设计 | 结构、材质、机位 |
| A02 | wide | 自然白昼、灭灯 | 局部光源移除 | 删除灯笼、残留暖光 | 灯具、日照、阴影 |
| A03 | wide | 完整秋夜 | 大范围重打光 | 霓虹化、丢失建筑 | 光源层级、屋顶、暗部 |
| A04 | wide | 春樱、落花 | 完整换季 | 秋春混杂、树冠吞屋 | 季节一致性、轮廓 |
| A05 | middle | 黄昏初灯 | 冷暖混合照明 | 光源泛滥、烟雾失控 | 灯光衰减、石材、香烟 |
| A06 | middle | 同黄昏＋单名僧人 | 人物融入 | 比例、悬空、错遮挡 | 人体尺度、脚影、衣料 |
| A07 | detail | 白昼灭灯 | 纸张恢复与微结构 | 灯体变形、断链 | 两灯、骨架、彩画 |
| A08 | eaves | 原光照写实化 | 微几何控制组 | 脊兽增减、瓦当融化 | 五兽、角铃、陶质 |

**合计 8 张 × 30 credits = 240 credits。**

---

## 9.2 每张图的具体配方

以下模块与第五章的 A、B、对应机位 C、E、F 组合使用。

### A01｜wide 原始光照写实控制组

**目的** 单独测定 Banana 能否改善真实感，同时保护原图。

```text
Keep the existing autumn season, daylight direction,
shadow placement, sky brightness, golden foliage,
incense smoke and current lantern illumination unchanged.

Improve only the photographic realism of the existing
wood, stone, ceramic, bronze, paper and vegetation surfaces.

Introduce subtle natural material variation without
changing any object's shape, location or identity.
```

注意，控制组故意保留现有白昼亮灯问题。

否则无法区分“基础写实能力”和“修正灯光能力”。

**最重要的检查**

- 有没有擅自改屋顶。
- 有没有将规则格扇换成另一种花窗。
- 银杏有没有更自然。
- 原有石板拼缝、香炉位置和侧廊有没有保持。

---

### A02｜wide 自然白昼灭灯

**目的** 验证在不重渲底图的情况下，Banana 能否修复最明显的白昼亮灯破绽。

采用第七章白昼熄灯模块，再追加：

```text
Preserve the original warm autumn sunlight direction,
the golden ginkgo foliage and scattered yellow leaves.
Keep the same weather and the same time-of-day brightness.

Only remove artificial illumination from the existing fixtures
and improve natural material response to daylight.
```

不要同时换天空、换季、加人。

**关键判定** 如果这张比 A01 明显自然，且灯具数量与立面几何未变，直接使用亮灯底图改白天便具有实际价值。

---

### A03｜wide 月色秋夜

**目的** 验证完整场景重打光能力。

使用第七章夜景模块。

追加色彩要求：

```text
Use a restrained blue-grey night palette in the sky,
roof tiles and stone paving, balanced by localized
warm amber lantern light and deep natural red paper.

Keep the original golden autumn trees recognizable
under low ambient illumination.
```

不增加月亮实体、大量星星、雨、水面、人物或萤火虫。

**关键判定** 从白天变成夜晚以后，仍能一眼确认是同一座寺院、同一个摄影机位置。

---

### A04｜wide 春樱落花

**目的** 验证季节、植物类型和散落物的联动替换。

建议沿用 A02 的自然白昼和熄灯要求，以 A02 为季节对照。

```text
Change the season from autumn to early spring.

Replace the existing golden ginkgo canopies on both sides
with naturally shaped flowering cherry trees,
rooted in the same locations, maintaining similar canopy
boundaries and the existing visibility of the temple.

Use delicate pale blush pink and ivory blossoms
on naturally branching dark wood, with a few fresh green leaves.

Replace the scattered yellow autumn leaves on the paving
with a sparse scattering of small pale cherry blossom petals.

A gentle breeze carries a small number of individual petals
diagonally through the courtyard at varied depths.

Keep the original architecture, roof silhouette, sunlight
direction and courtyard geometry clearly visible.

No golden autumn foliage, no yellow fallen leaves,
no dense pink fog, no petal storm and no flowers
covering the architectural surfaces.
```

**关键判定**

- 左右树冠是否真正成为合理的樱花树。
- 地面黄叶是否消失。
- 花瓣是否具有合理尺度。
- 树木是否遮挡原来的屋顶和角塔。
- 画面是否出现不自然的粉色滤镜。

---

### A05｜middle 黄昏初灯

**目的** 测试冷色天光与暖色灯笼能否可信地共同存在。

使用第七章黄昏模块，追加：

```text
Preserve the six red paper lanterns and the visible
thin incense sticks in the bronze burner.

The translucent incense smoke rises gently and disperses
against the darker doorway, without becoming thick fog.

Subtle warm reflected light reaches the closest columns,
while the stone steps remain predominantly cool.
```

此图同时作为 A06 的无人对照。

---

### A06｜middle 黄昏僧人

**目的** 验证在相同场景光照配方中增加人物的边际影响。

使用 A05 完整提示词，删除无人限制，追加第八章僧人模块。

继续上传原始 `middle`，不要将 A05 成图作为唯一底图。

这样可以观察增加人物后，建筑和灯光是否也一起变化。由于两次独立生成存在随机性，A05 与 A06 的差异不能全部归因于人物指令，验收时需要保留这一限制。

**关键判定**

- 人物有没有站在石板平地。
- 双脚是否真实落地。
- 是否出现接触阴影。
- 人物身高是否符合门窗尺度。
- 僧人的衣服是否同时受到冷天光与局部暖光影响。
- 增加人物后，香炉、栏杆和台阶有没有被重新排列。

---

### A07｜detail 白昼熄灯

**目的** 最严格地验证局部材质重绘能力。

```text
Change the two existing illuminated lanterns into
the same two unlit red paper lanterns in natural daylight.

Retain their exact size, slightly different apparent scale,
curved profiles, internal ribs, metal rings,
individual chains and hanging red tassels.

The red paper is matte and slightly translucent,
with subtle visible fibers, fine construction seams
and gentle shading from the surrounding roof.

No internal glow or luminous core.
Preserve the original painted wooden brackets,
green and vermilion beams and fine gilded ornamentation.

Keep the same close-up camera angle and cropping.
```

**关键判定**

放大检查两只灯笼的下缘、吊链连接、灯体骨架、彩画与雀替。

这张若做得好，说明 Banana 在具有充分像素证据的近景上，存在较强的材质恢复潜力。

---

### A08｜eaves 写实控制组

**目的** 检验陶瓦微表面改善与几何保真能否同时达成。

```text
Keep the existing daylight, season, camera,
background foliage and mountain silhouettes unchanged.

Improve only the natural photographic appearance
of the existing grey fired-clay roof tiles
and five ceramic ridge figurines.

Add subtle differences in ceramic roughness,
fine mineral weathering, restrained dust in tile seams
and small natural variations from firing and exposure.

Preserve every figurine's existing posture and silhouette,
the circular decorated tile ends and suspended bronze bell.

Keep the foreground roof sharply resolved
and the distant autumn trees and mountains softly out of focus.
```

**关键判定** 五只脊兽数量必须保住，且不能由原本的陶塑变成活体动物或另一套雕塑。

---

# 十、如果预算允许增加至 10 张

## A09｜wide 独立色彩变量

**额外 30 credits。**

色彩最好设置一张真正有对照价值的独立样本。

以 A01 为基线，保持时间、光照方向、灯具状态、季节和构图不变，只调整色彩表现。

```text
Keep the exact same time of day, sunlight direction,
shadow positions, weather, autumn foliage
and existing lantern illumination.

Apply a restrained photographic color treatment:
slightly cooler neutral shadows, softer golden highlights,
moderately reduced saturation in the foliage
and natural deep vermilion wood tones.

Maintain realistic neutral grey stone and roof tiles.
Preserve the original exposure relationships.
Do not change the season or introduce new light sources.
```

这张用于判断 Banana 能否进行相对独立的色彩调整。

如果色彩一变，天空、天气、屋顶和树木也随之大改，说明精确调色应该留给后期。

## A10｜detail 灭灯底图 A/B

**额外 30 credits，需后续另行准备 3D 灭灯底图。**

使用与 A07 完全相同的提示词和输出参数，只改变输入源。

| 对照 | 输入 |
|---|---|
| A07 | 原亮灯 detail |
| A10 | 3D 原生灭灯 detail |

重点比较：

- 纸张真实度。
- 灯笼剩余自发光。
- 吊链与流苏保真。
- 彩画完整性。
- 灯笼附近的环境反光。

如果不准备追加渲染，第十张建议直接重复 A03 或 A06 的完全相同输入与提示词，观察结果稳定性。

**10 张总预算为 300 credits，不含未来本地重渲时间。**

---

# 十一、关于落樱的明确取舍

我推荐首轮直接做完整春樱版。

| 方案 | 优点 | 风险 | 首轮建议 |
|---|---|---|---|
| 秋树＋飘樱 | 改动区域少 | 季节冲突、像撒纸片 | 暂不做 |
| 整树换春樱＋落花 | 具有完整视觉逻辑 | 植被重绘范围较大 | 优先 |
| 两种各一张 | 可测试局部与整体修改 | 多消耗一次预算 | 第二轮考虑 |

秋季金黄银杏与粉白樱花瓣同时出现，除非具有明确的梦境或超现实叙事，否则很难用自然环境解释。

首轮采用完整春樱版，也能检验一个非常重要的工程问题：

**Banana 能否理解季节变化需要同时作用于树上、空中和地面。**

如果模型只把树冠染粉，地面仍然满是黄叶，这张就应判定为季节变量没有完全命中。

---

# 十二、预算压缩方案

| 总张数 | 建议保留 | 费用 |
|---|---|---:|
| 6 张 | A01、A02、A03、A04、A05、A06 | 180 credits |
| 8 张 | A01–A08 | 240 credits |
| 9 张 | A01–A09 | 270 credits |
| 10 张 | A01–A10 | 300 credits |

**我的首选仍然是 8 张。**

6 张能够回答用户点名的大部分视觉变量，但缺少对斗拱、灯笼和脊兽等重绘极限的直接验证。

对于已经投入精细建模的场景，A07 与 A08 的工程价值很高。

---

# Q3｜验收与路线判断

# 十三、七维评分体系

建议采用双重验收。

第一层检查画面是否值得使用，第二层检查它是否仍然属于原来的三维空间。

## 13.1 评分定义

各维度采用 1–5 分。

| 维度 | 1 分 | 2 分 | 3 分 | 4 分 | 5 分 |
|---|---|---|---|---|---|
| 几何与机位保真 | 已换场景 | 主要结构改变 | 整体相似，局部明显漂移 | 核心结构稳定，少量细节变化 | 可与原图高精度对应 |
| 去 CG 写实度 | 塑料感加重 | 改善很小 | 部分材质可信 | 正常观看接近摄影 | 放大仍具有可信微表面 |
| 变量命中 | 完全未执行 | 执行方向错误 | 主变量出现但存在矛盾 | 目标基本完整 | 所有关联状态一致 |
| 光照与空气介质 | 明显违反物理 | 多处光源冲突 | 整体合理，局部错误 | 光影关系可信 | 光源、反射、阴影、介质高度统一 |
| 人物融合 | 严重畸形或悬空 | 比例与遮挡明显错误 | 基本可辨但有贴图感 | 比例、落脚、光影自然 | 放大检查也可信 |
| 构图与视觉层次 | 主体失控 | 视觉明显杂乱 | 基本可用 | 层次清楚且有氛围 | 构图完整、视线引导稳定 |
| 瑕疵控制 | 严重不可修 | 多处明显错误 | 有数处需要修补 | 少量局部瑕疵 | 正常及放大观看均无明显破绽 |

控制组的“变量命中”按原有状态保持程度和写实化指令完成程度评分。

## 13.2 权重建议

| 维度 | 无人图 | 人物图 |
|---|---:|---:|
| 几何与机位 | 30% | 25% |
| 去 CG 写实度 | 20% | 15% |
| 变量命中 | 15% | 10% |
| 光照与介质 | 15% | 15% |
| 人物融合 | — | 20% |
| 构图与层次 | 10% | 5% |
| 瑕疵控制 | 10% | 10% |
| 合计 | 100% | 100% |

加权总分换算为百分制：

\[
总分 = \sum_i 权重_i \times \frac{单项得分_i}{5}
\]

其中权重按百分数计。

无人图不应在人物项自动获得满分，直接按照无人图权重计算。

---

# 十四、几何保真必须单独验收

## 14.1 四机位检查清单

### wide

- [ ] 大殿屋脊两端位置一致。
- [ ] 左右翼角高度和起翘方向没有明显变化。
- [ ] 左后角塔未移动、未增层。
- [ ] 正面柱列与门窗开间对应。
- [ ] 主立面六个可辨认的灯笼挂点保持。
- [ ] 香炉与台阶的相对位置一致。
- [ ] 石灯数量与位置保持。
- [ ] 右侧廊道透视方向一致。
- [ ] 庭院地砖主要透视线一致。

### middle

- [ ] 六只红灯笼保持。
- [ ] 左侧石灯仍处于原来的裁切关系。
- [ ] 香炉左右炉耳与底座完整。
- [ ] 台阶边界、主要踏步与栏杆对应。
- [ ] 石栏望柱没有大范围增减。
- [ ] 格扇维持菱形基本结构。
- [ ] 烟从线香位置产生。
- [ ] 人物版没有重排香炉和台阶。

### detail

- [ ] 仍然只有两只灯笼。
- [ ] 吊链连接至原来的梁下位置。
- [ ] 灯笼上下圈完整。
- [ ] 纵横细骨架逻辑连续。
- [ ] 流苏自然下垂。
- [ ] 斗拱没有变成随意堆叠的木块。
- [ ] 青绿色彩画与贴金区域没有生成伪文字。

### eaves

- [ ] 五只脊兽逐一存在。
- [ ] 脊兽相对顺序和朝向保持。
- [ ] 翼角尖端没有改变形状。
- [ ] 筒瓦排列方向连续。
- [ ] 瓦当保持圆形端面和重复节奏。
- [ ] 单只角铃仍然连接在原挂点。
- [ ] 远山和树木没有吞掉前景轮廓。

## 14.2 建议增加量化叠图检查

【工程建议】未来正式出图后，将输入裁切母版缩放到与输出完全相同的画布，选择每个机位约 12–20 个不可随意改变的结构锚点。

例如：

- 屋脊端点。
- 翼角最高点。
- 柱础中心。
- 台阶左右端点。
- 香炉底座中心。
- 灯笼挂点。
- 角铃挂点。

计算结构锚点的归一化位移：

\[
d_i = \frac{\sqrt{(x'_i-x_i)^2+(y'_i-y_i)^2}}{W}
\]

其中 \(W\) 为输出画幅宽度。

建议初始门槛如下，属于本报告提出的验收标准，并非实测行业标准。

| 指标 | 优秀 | 可用 | 警告 |
|---|---:|---:|---:|
| 锚点位移中位数 | ≤0.5% 画宽 | ≤1% | >1% |
| 锚点位移 P95 | ≤1.5% | ≤2.5% | >2.5% |
| 核心构件增减 | 0 | 0 | 任一发生 |
| 主体透视变化 | 无明显变化 | 轻微局部偏差 | 明显重新取景 |

先进行同画幅直接叠图，避免通过自由变形先把构图漂移校正掉，再误判为高保真。

同时，不建议直接使用整图像素差异来判断几何质量。昼夜切换、换季与色彩变化本身就会造成大面积像素差异。

---

# 十五、哪些结果算这条路线成立

## 15.1 单张通过标准

建议同时满足：

- 加权总分 ≥80。
- 几何与机位 ≥4 分。
- 写实度 ≥4 分。
- 变量命中 ≥4 分。
- 光照与介质 ≥4 分。
- 人物图的人物融合 ≥4 分。
- 没有核心结构硬伤。

## 15.2 首轮路线分级

以下是建议采用的决策门槛。

| 等级 | 实验结果 | 工程判断 |
|---|---|---|
| S | 8 张中至少 7 张通过，控制组及关键变量均表现稳定 | 值得进入重复性与连续性测试 |
| A | 8 张中至少 6 张通过，核心机位和昼夜可用 | 路线初步成立，可承担部分静帧生产 |
| B | 8 张中 4–5 张通过，漂亮结果较依赖挑选 | 适合概念图、气氛图、部分背景 |
| C | 8 张中不超过 3 张通过，或控制组持续破坏几何 | 暂不适合以整图重绘承担生产 |

还需要增加三个独立判断：

1. A01、A08 都失败，说明单纯写实化已经难以保护三维成果，应降低对整图重绘的依赖。
2. 仅 A04 失败，说明换季能力不足，不能据此否定昼夜重打光路线。
3. 仅 A06 失败，说明人物融合应独立拆分，环境路线仍可能成立。

**8 张单次样本足以决定是否继续投入，无法证明长期生产成片率。**

若进入第二阶段，建议针对夜景、人物与高风险细部，用相同输入和提示词各重复至少三次，记录有效结果比例、修补工时与实际消耗。

---

# 十六、什么情况只能用于概念图

以下情况即使画面很漂亮，也不推荐作为严格连续性的生产镜头。

- 大殿从原来的开间结构变成另一套柱网。
- 屋顶高度与相机透视发生明显变化。
- 灯笼从原有挂点迁移或大量增减。
- 香炉和台阶的空间位置被修改。
- 换季后树木吞掉原有侧廊与角塔。
- 翼角五只脊兽变成四只、六只或不同造型。
- 人物与地砖、石灯、香炉发生错误遮挡。
- 每次重绘都生成不同的门窗装饰体系。
- 同一场景不同机位之间看起来像不同寺院。

最后一项尤其重要。

即使 wide、middle、detail 三张分别都很漂亮，如果它们的斗拱配色、灯笼形式、门扇纹样和柱子装饰已经不同，仍然很难组成可信的连续镜头。

---

# 十七、完整工程路线建议

## 17.1 推荐生产链路

```text
完整 3D 场景
    ↓
固定建筑、真实尺度、摄影机和陈设
    ↓
为目标时间准备基础灯光状态
    ↓
输出高分辨率底图与必要的辅助通道
    ↓
统一画幅、色彩与边缘检查
    ↓
Banana 单机位、受约束的视觉重绘
    ↓
几何叠图检查与变量验收
    ↓
局部合成、结构恢复与人物修补
    ↓
跨机位一致性检查
    ↓
最终调色、颗粒、光学处理与交付
```

## 17.2 各阶段的职责

| 工作 | 3D | Banana | 后期 |
|---|---|---|---|
| 建筑结构 | 主责 | 保留 | 检查、修复 |
| 摄影机位置 | 主责 | 保留 | 检查 |
| 人物空间尺度 | 提供参照 | 生成外观 | 校正 |
| 灯笼挂点 | 主责 | 保留 | 修复 |
| 基础日夜状态 | 推荐提供 | 增强 | 统一 |
| 材质微表面 | 提供基础 | 主力改善 | 局部修补 |
| 空气透视 | 基础 | 增强 | 精确调整 |
| 换季 | 控制主要空间 | 重绘植被和氛围 | 清除残留冲突 |
| 人物服装与神态 | 代理定位 | 主要生成 | 合成、修补 |
| 精确 color grading | 基础色彩 | 探索方向 | 主责 |
| 胶片颗粒与暗角 | 暂不添加 | 少量或不添加 | 主责 |
| 多镜头连续性 | 空间基准 | 待验证 | 最终管理 |

## 17.3 推荐长期保留的三套 3D 灯光底图

如果第一轮有效，我建议下一步为重要机位建立三种基础状态。

| 底图 | 状态 | 用途 |
|---|---|---|
| DAY_OFF | 正常日照，所有灯具熄灭 | 白昼、春樱、白天人物 |
| DUSK_ON | 低强度冷天光，灯笼初亮 | 黄昏、氛围、人物 |
| NIGHT_ON | 无太阳直射，低强度环境光，灯笼点亮 | 晚间、夜雨、灯火镜头 |

是否需要三套，应根据 A02、A03 与 A10 的结果决定。

上一轮四机位总计约 13 分钟的渲染记录说明，补充针对性底图具有现实可行性。具体耗时仍取决于重新布光、采样和机器状态。

### 我特别建议未来保留的辅助通道

以下属于未来工程建议，本轮没有生成。

- Depth，深度。
- Normal，表面方向。
- Object ID 或 Cryptomatte，对象遮罩。
- Emission，自发光贡献。
- Direct / Indirect Light，直接与间接光照贡献。
- 独立天空或透明背景版本。
- 人物代理与接触阴影版本。

这些通道主要用于后期合成、局部保护与修复。当前已知 OpenArt 通道没有提供本报告可以确认的深度硬约束能力，不能将它们直接当作 Banana 已支持的控制输入。

---

# 十八、最有价值的进阶路线

如果 Banana 的写实化能力很好，但反复破坏小构件，我建议转向“保留原始结构的分层合成”。

例如 eaves：

1. Banana 输出更真实的陶瓦与环境。
2. 保留 Banana 的大面积材质变化。
3. 使用原始 3D 遮罩保护脊兽轮廓和角铃。
4. 必要时恢复原始瓦当边缘和陶塑结构。
5. 根据新光照调整恢复区域的明暗与色彩。
6. 最后统一景深、颗粒和光学特征。

例如 wide 夜景：

1. 用 Banana 获得夜色、植被、天空和空间氛围。
2. 用原始 3D 灯具遮罩限制高亮范围。
3. 恢复被错误改动的柱列、门窗、栏杆。
4. 通过夜间基础渲染补充可信的局部照明。
5. 后期统一颜色与灯光衰减。

这条路线具有重要意义。

**只要 3D 工程始终存在，就可以把 Banana 当作受空间基准约束的视觉增强工具，并在它出错时恢复精确构件。**

这也是完整 3D 搭景相较于只有单张生成底图最值得保留的工程优势。

---

# 十九、必须遵守的禁止项

## 19.1 输入与实验设计

1. 不使用 1280×691 的讨论缩略图代替正式原始 PNG。
2. 不将 2400×1296 强行拉伸为 16:9。
3. 不向同一次首轮实验输入多个相互冲突的机位。
4. 不将 wide、middle、detail、eaves 拼成参考图拼贴。
5. 不提前加入胶片颗粒、强锐化、重暗角或夸张畸变。
6. 不在首轮同时更换天空、灯具、季节、建筑和人物。
7. 不将连续多次 Banana 重绘当作默认工作方式。
8. 不在实验中途更换生成通道或自动提示词增强设置。

## 19.2 提示词

建议避免在生产提示词中主动使用：

```text
CG
CGI
Cycles
3D render
Unreal Engine
game environment
concept art
digital painting
fantasy temple
epic magical scene
```

这里属于【工程建议】。这些词可能强化模型对数字渲染、幻想美术或游戏场景的理解，具体影响仍需实测。

同时避免：

- `Redesign the temple`
- `Make it more majestic`
- `Add intricate architectural details`
- `Transform it into an epic ancient palace`
- `Thousands of floating petals`
- `Every surface glowing`
- `Strong cinematic volumetric light everywhere`

此类指令会鼓励模型扩大创作范围，与空间保真目标冲突。

## 19.3 变量控制

推荐一张图一个主要变量，最多附带一个与其自然相关的变量。

以下组合可以作为一个完整状态处理：

- 夜晚＋灯笼点亮。
- 春樱＋地面落花。
- 黄昏＋初灯。
- 黄昏基线＋一名人物。

不推荐首轮直接组合：

```text
夜晚＋大雨＋落樱＋多人＋浓雾＋月光＋地面积水
```

这种图可能很惊艳，却几乎不能定位具体能力边界。

## 19.4 验收与交付

- 不因画面更漂亮而忽略几何错误。
- 不将新增建筑构件视为自动丰富细节。
- 不把 1K 输出直接视为已经恢复 2400×1296 原始细节。
- 不以单次成功证明稳定生产能力。
- 不以一张人物图证明角色连续性。
- 不以静帧之间的相似性证明视频时序稳定。
- 不添加文字、水印、边框、logo 或虚构牌匾。
- 不接入现有 21 集工作流、资产、角色定妆与风格锁。

---

# 二十、最终裁定

基于这四张实际源图，我对各项能力的优先判断如下。全部属于【待验证假设】。

| 能力 | 预期潜力 | 最大瓶颈 |
|---|---|---|
| 材质去 CG | 高 | 重复纹样被重新编造 |
| 白昼自然化 | 高 | 灯笼与石灯残留自发光 |
| 黄昏混合光 | 很高 | 局部暖光过量 |
| 完整夜景 | 高 | 日照残影、霓虹化、暗部丢失 |
| 季节替换 | 中高 | 树种、地面落叶与花瓣不统一 |
| 单名背身人物 | 中高 | 人物尺度、落脚和阴影 |
| 精确传统纹样保留 | 中低 | 1K 输出与局部重绘 |
| 跨机位精确一致 | 有风险 | 各机位独立生成导致细节分歧 |
| 完整替代后期 | 低 | 缺少精确可控的局部调整 |

**我最推荐观察的三张是 A03 夜景、A06 黄昏僧人、A08 翼角控制组。**

三张分别回答这条路线最关键的三个问题。

1. 能否在一个已经完整搭好的空间里，可信地改变整套照明？
2. 能否让一个人真正站进这个空间？
3. 能否在提升真实感的同时，保住已经花费建模成本得到的精细构件？

如果这三个问题均取得良好答案，完整 3D 搭景的投资价值会明显提高。一次搭景可以持续提供准确的机位、空间、陈设和遮挡关系，后续时间、光照、季节、人物与气氛则可以通过受约束的重绘与合成进行扩展。

**最终建议批准第一轮 8 张独立实验，预算 240 credits。暂不要求重新运行 Blender，直接使用现有四张原始 PNG 的预裁版本。待第一轮结果出现后，再决定是否投入灭灯底图、夜间基础灯光、人物代理及辅助通道。**

本报告仅提供实验设计与工程判断，尚未取得任何本轮 Banana 输出，不主张已有实测成片率或生产级保真结论。
