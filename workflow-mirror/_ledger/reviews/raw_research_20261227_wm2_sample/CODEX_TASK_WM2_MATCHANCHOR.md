# 补丁任务：WM2 样板锚点对齐补渲（C03b-P1 matchanchor）

执行者：Codex / gpt-6.3-astra。依据：`_ledger/reviews/EP01_S01_WM2样板_总控目视验收_v1.md` §3。

## 事实纠偏（总控目视核验）
`00_全剧/drafts/D1_EP01/CROP-S01-Corridor_clean_v2.jpg` 是 S01-C03b-P1 的 Image 1 权威（廊柱纵深/方砖/晨光光向）。逐图目视实况：
- 近柱位于画幅 **中偏左（x≈45%）**，不是画幅最左；
- 近柱及远柱的投影向 **右下** 延伸 → 光源自 **左上** 入射；
- 门洞与明朗受光廊面在 **画面右侧**，左侧院墙与廊面处于较暗阴影；
- 地面右侧亮、左侧暗，与「右上晨光」相反。

首版三维样板按 D3 v2 文字 `upper right` 建模（近柱画左、影向左、太阳 az150°/alt35°），导致与 Image 1 权威相反；2.5D 版为迁就文字把背景水平翻转，造成近柱跑到画右、与三维八图轴线相反、人物影与原柱影方向不一致。按 SOP「写实锚 > 文字」，本补丁以**未翻转的原始裁切图**为唯一建筑与光向权威。

## 必须完成
1. 复用 `_ledger/_tools/c3_wm/wm2/` 既有脚本与 `WM2_C03b_P1_sample.blend`，**保持 pose1 的人物姿态、双手接触、服色、木凳/包袱/梨花枝与建筑几何不变**；仅重设太阳方位与相机横向位置，使三维图与未翻转 `CROP-S01-Corridor_clean_v2.jpg` 同光向、同柱位、同门位：
   - 近柱落在画幅 40–48% 处（中偏左），门洞在右侧；
   - 柱影、人物影、凳脚影均向 **右下** 延伸（光自左上入射），格窗/檐影方向与实图一致；
   - 保持 1344×756、28 mm、EEVEE 光追 AO、AgX、真实接触阴影、高调通透曝光。
2. 输出两张三维图到 `00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1/`：
   - `WM2_C03b_P1_pose1_matchanchor_pure.png`（中性暖灰哑光素模）
   - `WM2_C03b_P1_pose1_matchanchor_color.png`（低饱和角色分色）
3. 重做 2.5D 混合底图，**严禁镜像或水平翻转背景**：直接以未翻转的 `CROP-S01-Corridor_clean_v2.jpg` 为底（允许裁切窗口与透视对齐，但不得翻转），把 pose1_matchanchor 的透明人物道具层 + 接影板合成到原图上，确保新投影与背景原柱影同向右下、鞋底/凳脚/裙摆接触影落实。输出 `WM2_C03b_P1_25D_hybrid_matchanchor.png`。
4. 另存可复现工程 `WM2_C03b_P1_matchanchor.blend` 与参数化脚本（存 `_ledger/_tools/c3_wm/wm2/`）。**不覆盖**首版 9 张 PNG 与原 `.blend`，以便两组光向对照。
5. 写 `_ledger/reviews/EP01_S01_WM2样板_锚点对齐补渲_v1.md`：新太阳方位角/高度角、相机位置、近柱像素位置、投影方向核对、pose1 接触点复核、渲染耗时、`approved_by: null`。

## 边界
0 生图额度；只调用 Blender；不改 `approved/`、`shots/`、冻结锚、manifest、账本与既有 D3 文本；完成后简要回报路径与新光向参数。
