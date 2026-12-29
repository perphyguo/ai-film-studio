# 总控独立调研笔记：动作／运动系统（2026-12-29）

> 独立上网检索（未读 Codex／Gemini 报告），用于三路合研时的独立一票。所有数字与能力口径均附来源。

## 1. 事实层：真正成熟的是「三层分离」，不是一套万能动作系统

| 层 | 代表体系 | 核实要点与来源 |
|---|---|---|
| **符号／质性层** | Laban Movement Analysis（LMA／人体动律学，BESS：Body-Effort-Shape-Space）＋Labanotation（拉班舞谱） | Effort「力效」4 要素＝**重力 Weight／时间 Time／空间 Space／流畅度 Flow**，两两组合成 **8 种基本力效动作**（冲击 Punch、抽打 Slash、压动 Press、扭绞 Wring、点打 Dab、弹动 Flick、滑动 Glide、浮动 Float）；空间和谐基于二十面体、**27 个方向点／12 方向**、三门平面（门/桌/轮）。舞谱 1928 年创立。[澎湃·舞蹈影像运动中的「力」](https://thepaper.cn/newsDetail_forward_33246741)、[百度百科·拉班舞谱](https://baike.baidu.com/item/%E6%8B%89%E7%8F%AD%E8%88%9E%E8%B0%B1/10315570) |
| **符号→计算桥梁** | MoRTELaban（ACM UMAP Adjunct '25）／LabanLab（Eurographics 2025） | MoRTELaban 把 Labanotation＋LMA 与 AMASS／MediaPipe／Kinect 的 SMPL 格式做双向转换；LabanLab 用 LLM 把舞谱符号翻成自然语言再驱动 text-to-motion，明确写明**尚无公开可用的 Labanotation-motion 数据集**。[ACM DOI](http://portal.acm.org/doi/full/10.1145/3708319.3734180)、[Eurographics PDF](https://diglib.eg.org/bitstream/handle/10.2312/egs20251046/egs20251046.pdf) |
| **戏曲身段层** | 四功五法、程式、身段 | 四功＝唱念做打；五法＝**口手眼身步**（一说手眼身法步，存在争议）；身法八字「起落进退侧反收纵」；身段含台步、圆场、云手、山膀、抖袖、指法、亮相；「亮相」＝上下场或舞蹈结束时的短暂停顿塑像式姿势，用以突出精神状态；水袖功＝抖掸撩抓；做功「以腰为中枢」。[中国戏曲学院·京剧身段与特技](https://jingju.baixi.nacta.edu.cn/4_%E8%A1%A8%E6%BC%94/4.3_%E8%BA%AB%E6%AE%B5%E4%B8%8E%E7%89%B9%E6%8A%80/4.3_%E8%BA%AB%E6%AE%B5%E4%B8%8E%E7%89%B9%E6%8A%80.html)、[中国侨报·京剧的五法](https://cnpoc.cn/cnpoc/gjkt/201608/2924cedbd0764271a4728073674eaa65.shtml)、[中国戏曲网·29 名词](https://www.zhongguoxiqu.cn/nd.jsp?fromColId=2&id=2350) |
| **动画运动规律层** | 迪士尼 12 原则（Thomas & Johnston, 1981《The Illusion of Life》） | 12 条：挤压伸展、预备动作、演出布局、连贯/关键动作、跟随与重叠、渐快渐慢、弧形、附属动作、时间控制、夸张、立体造型、吸引力。[Wikiwand 中文条目](https://www.wikiwand.com/zh-cn/articles/%E5%8B%95%E7%95%AB%E7%9A%8412%E9%A0%85%E5%9F%BA%E6%9C%AC%E6%B3%95%E5%89%87) |
| **计算表征层** | OpenPose／COCO／SMPL／AMASS | OpenPose 官方：**15/18/25 身体关键点（含 6 足点）＋2×21 手＋70 面＝总计 135 关键点**；ControlNet 常用 18 点或 full 130/135 点。[CMU OpenPose Docs](https://cmu-perceptual-computing-lab.github.io/openpose/)。AMASS：15 套光学动捕统一为 SMPL，**>40 小时、344 人、11265 段动作**；SMPL-H 用 **52 关节（22 身体＋30 手）**，SMPL 网格 6890 顶点；每帧含 shape 16 维、DMPL 8 维、pose 159 维。[AMASS ICCV'19 论文](https://files.is.tue.mpg.de/black/papers/amass.pdf) |

## 2. 工具可得性：必须区分「精确骨骼控制」与「文字运动提示」

- **文字→3D 骨骼动作**：T2M-GPT（HumanML3D 英文，ModelScope 权重标 Apache 2.0）、MotionGPT（NeurIPS 2023／AAAI 2024，代码 MIT，输出 `.npy` 形状 `(帧,22,3)`，可 t2m／m2t／pred／inbetween，但依赖 SMPL／SMPL-X 等各自独立许可）。论文自承：复杂文本→复杂动作仍不足，HumanML3D 14,616 段／KIT 3,911 段数据规模有限。**中文输入与古装身段均无可靠证据**。[ModelScope T2MGPT](https://modelscope.cn/models/zhongchongyang/T2MGPT_text-driven_motion_generation/summary)、[MotionGPT 项目页](https://gitcode.com/gh_mirrors/mo/MotionGPT/overview)
- **姿态条件图→图像**：ControlNet OpenPose（ICCV 2023 Marr 奖）以骨架图约束扩散，多条件可叠加（OpenPose＋Depth＋Canny），但需版本匹配（SD1.5／SDXL／FLUX ControlNet 不可混用）、条件图质量决定上限；这是**唯一能把 3D 白模／骨架精确传给生图的成熟路线**。[Ultralytics ControlNet 词条](https://www.ultralytics.com/zh/glossary/controlnet)、[可控生成技术谱系](https://docs.ifdog.com/generative-ai/02-image-editing/controlnet)
- **首尾帧＋参考→视频（本项目现用链路）**：MiniMax H3 官方文档：768P/2K、4–15 s；首/尾帧 0–2 张、参考图≤9／视频≤3（每段 2–15 s，总≤15 s）、混合≤12 文件；支持「参考角色、动作、镜头、风格、声音或剪辑节奏」，文生视频可用 `[pan]` `[zoom]` `[static]` 类镜头标记；Hailuo 02 首尾帧功能 2025-08-28 上线（768p/1080p，仅尾帧也可）。**官方使用建议明确写着「把主体动作与镜头动作分开描述」「若主体漂移先减小动作与镜头运动，而不是堆更多描述」**——这与我们 X-FES 负收益的实测教训高度一致。[MiniMax 视频生成文档](https://platform.minimax.cn/docs/guides/video-generation)、[H3 发布博客](https://www.minimax.io/blog/minimax-h3)、[Hailuo 02 首尾帧公告](https://www.minimax.io/news/minimax-hailuo-02-start-end-frames-feature-is-now-live)、[H3 I2V 使用指引](https://minimax-h3.app/image-to-video)

## 3. 对本项目融入的独立判断

1. **应该建动作规范层，但不应该建「动作生成管线」**：
   - 我们已实测：胶囊体 0/96 遮挡 vs 通用双足骨架 10/96 真遮挡；走位／穿模／净空是**几何问题**，用白模＋IK＋`obstacle_clear≥0.16` 解决最稳；表情侧已经证明「往生图提示词里堆精细表演细描」是可控性负收益。因此动作侧的精细骨骼控制应留在 Blender 几何层，D3 只承载**一句话动作＋禁现**。
2. **现成的编码骨架可直接借用，不必从零发明**：
   - 用 **LMA 力效 4 要素**做动作质感档位（如「重／慢／直接／控制＝压动」对应老夫人端严，「轻／慢／曲延／流畅＝浮动」对应莺莺缓步），把模糊形容词压成 8 选 1；
   - 用**戏曲五法（口手眼身步）＋身法八字（起落进退侧反收纵）**做身体承载与相位检查，把「临去秋波」拆成「眼先→身随→步不停→落定」而非舞台腔；
   - 用**迪士尼 12 原则中的 5 条**做动作质量自检：预备动作、跟随重叠、渐快渐慢、弧线、附属动作（水袖／披帛／步摇）。
3. **建议的 X-MOS v1 八槽内部锚（只进 B2，不进 D3 围栏）**：`条目·剧情状态｜主动作(动词＋力效档)｜身体承载(手眼身步)｜起止姿态与朝向｜路径与障碍(净空/遮挡)｜时序节拍(24fps 起→峰→落)｜强度上限(≤单变化)｜禁现(穿模/滑步/抢相位/看镜/多人物)`。与 X-FES 对称，但强调**几何可验项自动化、身韵项盲判**。
4. **验收分工**：几何层自动量（遮挡像素、IK 误差、穿地穿墙、桌/门净空、首尾帧 RMSE ≤0.10）；表演层两路盲判（相位、力效、身韵、禁现）。按 SOP §9 同类止损：分差 <1 或穿模/抢相位 → 退回「一句话动作＋白模走位」，不做提示词堆砌。
5. **证据边界**：LMA／迪士尼原则／戏曲程式的价值属**成熟表演理论与工程经验**；「LMA 8 力效词汇能稳定提高中文古装图生视频可控性」**无公开证据**，须 EP01 试点；text-to-motion 模型目前不适合直接投产（中文＋古装＋无精确起止姿态）。

## 4. 一句话结论
动作领域**不存在**能直接套用的成熟「AI 动作提示词系统」，但存在可直接借用的成熟**动作编码理论（LMA＋戏曲五法＋迪士尼运动规律）**与**几何控制路线（白模/IK/OpenPose 骨架）**；正确做法是建一套轻量的 X-MOS 规范层，与已归档的 X-FES 规范层并列，而把精确动作交给几何与首尾帧，不交给文字细描。
