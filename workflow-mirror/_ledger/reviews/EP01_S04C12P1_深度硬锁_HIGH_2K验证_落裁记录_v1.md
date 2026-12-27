# EP01 S04-C12-P1 白模深度图硬锁＋thinkingConfig HIGH · 2K 验证 · 落裁记录 v1

日期：2026-12-25 14:2x｜触发：用户 14:16 回复「2」＝再测 `thinkingConfig`＋白模深度图硬锁（新额度）｜成本：0 生图积分，API 付费凭据 1 张；深度图本地 Blender 渲染 0 额度

## 1. 本地深度图（零额度）

- 脚本：`_ledger/_tools/c3_wm/C3_T6_depth_S04-11.py`，读取 `C3_T6_普救寺山门至廊下_EP01灰盒_v2.blend`（只读，未保存），重建 `WM-S04-11` 两个色码人偶与同机位相机（`(-3.4,-2.0,2.95) → (-5.6,-2.15,2.97)`，60 mm）；给全部 mesh 换 `ShaderNodeCameraData.View Z Depth → Map Range(0.5–25 m → 1–0)` 发光材质、关灯、`Standard` 视图变换，EEVEE 渲 1344×756。
- 产物：`00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/DEPTH-S04-11_莺莺近景_近白远黑.png`（近白远黑的空间/构图深度图；莺莺居中头肩、红娘居右后稍小、画左大廊柱与画右白墙位置明确、远景树冠近黑）。**未登记 `ASSET_INDEX.yaml`**（验证用草稿，待采用再议）。

## 2. API 执行与关键实测

- 指令：`_ledger/生图会话_开场指令_v36_D1_EP01_S04C12-P1_深度硬锁_HIGH.md`；执行 `_tools/d1_softmist_v36.py`（独立脚本，公共 `nb3_api_gen.py` 未改）。
- Prompt 全文 **6308 字符**（`7023a8921974cd16`）：P-A 1741＋肯定句 CAMERA/IDENTITY LOCK 2153（含 Image 5 深度绑定句）＋v33 柔雾段 773＋head 1392＋tail 243＋空行。
- **5 图同序＋`inlineData.displayName`**：`WM-S04-11`／母版 ref1920／`头像_崔莺莺`／`头像_红娘`／`DEPTH-S04-11_…近白远黑.png`；IMAGE prompt `5600` tok＝5×1120 旁证全入参。
- **`thinkingConfig.thinkingLevel="HIGH"` 实测生效**：REST 正确路径为 `generationConfig.thinkingConfig.thinkingLevel`（v35 的 `generationConfig.thinkingLevel` 曾返 400）；`thoughtsTokenCount 7213`（v35 默认 3558，约 2×），无 400 错误。
- 产物：`00_全剧/drafts/D1_EP01/D1_EP01_S04-C12-P1_首帧_深度硬锁_HIGH_2K_01.jpg`（**2720×1530**，1,011,703 B，sha256 `3f5a53bd7f226f90095e0f5cc4e5034d11d65b51d3c0f2876bd70f3fe60ac592`）；`approved_by: null`。
- 用量：prompt `6982` tok（TEXT `1382` + IMAGE `5600`）／candidates `1680` tok（IMAGE）／thoughts `7213`／total `15875`／耗时 `58.05 s`。

## 3. 四版客观对照

| 版本 | 关键变量 | 景别/构图 | 红娘 | 柔雾/焦外 |
|---|---|---|---|---|
| v33 `0f6a1c60` | 1K、否定句锁 | 头肩近景、顶露廊顶横梁 | 肩后半遮，脸偏软（脸区 162.25） | 弱 |
| v34 `f6d36c09` | 2K、否定句锁 | 半身中景、木格窗入画（失守） | 并肩完整入画，脸清晰（406.25） | 弱 |
| v35 `0c8d5360` | 2K、肯定句锁＋displayName | 头肩近景、无木格窗、顶露瓦檐 | 右肩后，双脸同清（脸区 459.10；纯脸框 137.72） | 弱 |
| **v36 `3f5a53bd`** | 2K、肯定句锁＋**深度图 Image 5**＋**HIGH** | **头肩近景、无木格窗、柱/墙位置与深度图吻合**；红娘较深度图仍略靠左/略大，非像素级复刻 | 形象锁通过、居右肩后；**纯脸框 100.46（较 v35 137.72 更软）**，莺莺纯脸框 1095.08（较 v35 1033.09 更锐）→ 主次焦更分明 | **背景树丛更虚、整体更柔和，四版中最接近柔雾参考，但无 Black Pro-Mist 光晕、顶部瓦檐仍在** |

- 四联板：`00_全剧/drafts/D1_EP01/柔雾修正_四版对照_v33v34v35v36.jpg`。
- 全图锐度（缩至 1344×756 Laplacian 方差）：v33 `319.63` / v34 `385.72` / v35 `441.74` / v36 `282.49`——v36 靠 HIGH＋深度图换来更柔的层次，而非更高锐度。

## 4. 裁断与下一步

- **两项技术验证均成功**：`thinkingConfig.thinkingLevel="HIGH"` 是 REST 正确写法；本地 Blender 深度图可作第 5 张空间硬锁参考且确实约束住了景别与柱/墙布局。
- **效果取舍**：v35＝双脸最锐、构图已合；v36＝主次焦更分明、氛围最柔，但红娘脸比 v35 软、仍未达成真正 Black Pro-Mist 光晕与青绿奶油焦外。深度图＋HIGH 显著提升结构稳定性，**仍未达到像素级复刻**。
- 本图 `approved_by: null`；D3／两锁／approved／资产索引／公共脚本均未动。
- **待用户判**：① 采用 v35 或 v36 作 S04-C12-P1 正式首帧（补 D3 落图行）② 是否把「深度图 Image 5＋HIGH」写进 D3 §10 作为近景/双人镜标准口径（零额度文本）③ 回 D1 铺 S01 余 17 张 ④ 游殿裁 A 时长文本回写。
