# 总控校对 — Disney GMR 调研（v1）

日期：2026-12-29　｜　对象：`out/REPORT_DisneyGMR_Codex调研.md`（167 行 / 50.6 KB）、`out/sources_checked.md`（约 60 KB / 356 条抓取记录）
运行：Codex 新会话 `01a2bf54-2773-72d2-9bf9-75281f70058a`（gpt-6.3-astra --effort high），14 分 39 秒，45 次模型调用（另有一个 8 次调用的子会话），输入 3,019,516（主 2,783,710＋子会话 235,806；合计缓存 95.3%）／输出 28,593；**0 credits、0 生图**。

## 1. 我独立复核了什么

| 项 | 我的做法 | 结果 |
|---|---|---|
| 论文原文 | 我本人下载 PDF（12,223,769 B）并用 pypdf 抽文逐行读完（3 页） | Codex 对 A 节（作者、机构、DOI、架构、六种操作、22 s/2 天、1.5 h/45 s、局限）的转述与原文一致 |
| 项目页有无代码/插件 | 我抓 Disney 项目页 HTML，只找到 PDF 链接 | 与报告一致：**无代码、无插件、无权重、无申请入口** |
| GitHub 官方/第三方 | 我查 GitHub Search API：`generative motion rig`（6 条，全无关，含 CVPR 2026 RigMo 等）、`SKEL-Betweener`（0 相关）、`GMR blender motion`（1 条无关）、`ProtoRes`（含非官方 PyTorch 复现） | 与报告一致：**截至 2026-12-29 无官方或第三方 GMR 实现** |
| 报告点名的三个新入口存在性 | curl HEAD：animatica.ai/pricing、github.com/animatica-ai/animatica-blender-plugin、github.com/nv-tlabs/kimodo、youtube UvA4QdsxWjg、rokoko pricing、cascadeur plans | 全部 **200**，链接不假 |
| 同名碰撞提醒 | 论文原文与报告均把 GMR=Generative Motion Rig 与 General Motion Retargeting 分开 | 一致 |

## 2. 我没逐条复验的

- 商业产品（Animatica、Rokoko、Cascadeur、Plask、DeepMotion、Move.ai、Autodesk Flow Studio、Mixamo）的**具体价格/免费额度/条款细节**——均为 Codex 当日抓取的记录（带日期与来源），我没有逐页再核；购买前应按官网结账页复核（报告自己也这么写）。
- 报告提到的会议日程时间（7 月 20 日 11:05–11:25 PDT）、Substack/IBMM++/Scheduled Inpainting 页细节，未复验；但 URL 格式与 Disney 站点规律一致，且报告明确标注抓取日。

## 3. 对报告质量的判断

- 结构按 A–F，每句尽量带链接；失败/403/429 都写明了，没有把没查到的写成查到——**诚实度合格**。
- 判断口径克制：「观察，不等 Disney」；「22 秒不到两天含学习分镜，不能据此推短剧产能」；对「4 GB 显存能否跑」明确说未知，未吹。
- 不足：正文行很长（少数行 600+ 字）；「Gen AI 能力百分比」一律没给，正确。
- 结论我同意：**Disney GMR 现阶段不可用（未开源），我们不需要等它**；与我们当前「静帧 → 图生视频」管线相比，动作生成属锦上添花，不是瓶颈。若哪天真要试，最接近的现成替代是 Animatica Choreographer（Blender 原生插件、云推理、免费每月 10 次）与 NVIDIA Kimodo（开源代码 Apache-2.0，但显存门槛高）。

## 4. 后续（待用户示下，不擅自动手）

1. 就此归档（推荐）；
2. 让我在 Blender 里做 E2 的「零绑定基线」小样（两个胶囊体走位，0 credits，半小时内）；
3. 装 Animatica 免费档试一次（需用户同意装插件、联网、用免费额度，并只用预置人形/通用动作，不上传剧本与角色资产）。
