**WM2 样板已完成。** Blender 5.2.2 实渲，9 张 PNG 全部通过尺寸、亮度及逐图目视检查，生图额度消耗为 0。

- [主推 pose1 分色版](./00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1/WM2_C03b_P1_pose1_color.png)
- [pose1 素模版](./00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1/WM2_C03b_P1_pose1_pure.png)
- [2.5D 混合底图](./00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1/WM2_C03b_P1_25D_hybrid_pose1.png)
- [全部成图及 Blender 工程](./00_全剧/drafts/C3_场景与道具/renders_WM2_S01-C03b-P1/)
- [验收报告](./_ledger/reviews/EP01_S01_WM2样板_C03bP1_gpt63验收_v1.md) · [脚本目录](./_ledger/_tools/c3_wm/wm2/)

**实测耗时**：8 张三维图合计 26.042 秒，平均每张 3.255 秒。混合底图耗时 5.912 秒。

**关键结论**：pose1 双手与肩领的几何接触均已验证，互动明显强于 pose4。微表情和指尖衣褶仍有提升空间。

混合版为统一晨光方向水平翻转了背景。`.blend` 因写入白名单限制保存在渲染目录内。验收状态为 `approved_by: null`。
