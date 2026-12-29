# X-MOS 生成端通道入口与许可核验 v1

> 2026-12-29 16:36–17:0x；`approved_by: user「1 2 3 该批准的批准」`（批准 ② 最小生成对照、③ 白模视频／深度图运动参考通道试验，③ 保留「先核验入口组合与许可」原条件）。

## 1. 入口核验（只读，0 credits）

内置 `VideoGen` `list_models` 返回 9 个可用模型；默认 `minimax-h3`（MiniMax H3，支持 `first_frame`／`last_frame`、`reference_images` 1–9、`reference_videos` 1–3、`reference_audios` 1–3，768P/2K，4–15 s，原生立体声），另有 HappyWan／HappyWan Prime／MiniMax H3 Lite／H3 Highspeed／PixVerse V7／Kling 4.5 Preview／Kling 4.0／Kling 4.0 Flash。

**工具契约硬约束**：`first_frame`／`last_frame` 与 `reference_*` **不可同时使用**。因此：
- ② 3 镜×2 组单变量对照走 `first_frame` 入口（同一镜甲乙首帧逐字节相同，仅 P-C 动作主体不同）；
- ③ 白模视频运动参考试验走 `reference_videos` 入口（不带首帧，外观全由文字给出），作为**独立入口试验**，不与 ② 混用。

**深度图入口**：当前 VideoGen 契约无 depth map 输入项；若日后要试深度图，需另选支持 depth-condition 的通道，本轮不宣称已验证深度图入口。

## 2. 许可核验

| 资产 | 来源 | 许可判断 |
|---|---|---|
| `EP01_全片白模动态预演/clips/S04-C16-P1.mp4`（640×360、8 fps、4.0 s） | 本地 Blender 5.2 自产白模动态预演（`audit.json` 与 `_shots*.json` 留痕） | **自有渲染，无第三方动捕／模型权重许可负担**；仅作运动参考输入 |
| `ANCHOR_S04-C16-P1_首帧.png`、`ANCHOR_S05-C14-P1_首帧.png` | 本地内置 ImageGen，按 D3 P-A＋bright02 风格锁生成 | 项目自有生成资产，仅用于本次对照的首帧锚，未入 `approved/` |
| 参考图（白模渲染、场景母版、头像） | 项目既有锁内资产 | 沿用既有授权，未外传、未改 |

模型侧：H3 开源权重社区许可与商业 API 合同不同；本轮通过内置视频生成通道调用，未下载／部署开源权重，不涉及二次分发许可判断。

## 3. 本轮实际入口执行与失败记录（如实留痕）

| 项 | 结果 |
|---|---|
| 首帧尺寸上限 | 首次调用 C16_BASE 被拒 `Image exceeds the 5242880-byte size limit`（0 credits）；将 3 张首帧统一压为 ≤5 MB 的 1080p JPEG（C18 沿用 1344×756）后通过，**同一镜甲乙仍逐字节同源** |
| ② `S04-C16-P1` BASE/MOS | 2 条成功，均 1344×768、24 fps、4.458 s、141 帧 |
| ② `S04-C18-P2` BASE/MOS | 2 条成功，同规格；C18 未使用 `last_frame`，与 C16 保持同输入类型 |
| ② `S05-C14-P1` BASE | **被内容审核拒绝**（`CONTENT_REJECTED`，task_id `mmt_01MB0GKNNH2M2ARBBFKEWCT7XZ`）；按工具要求**不重试相同内容**，MOS 侧亦不绕过提交 → 该镜对照组未完成，② 由 3 镜缩为 2 镜有效对照 |
| ③ 白模视频运动参考 | 首次与唯一一次重试均 `UPSTREAM_ERROR`（`mmt_01MB0GNX5X69P2MKMKQHK8VHEA`／`mmt_01MB0GPZXEMDC631D3ZCKW5MMB`）；按「retry at most once」停止 → **通道入口存在但未产出成片，③ 未验出结论** |

## 4. 结论与边界

- **入口与许可成立**：白模视频作为运动参考在工具契约上可达、许可干净；深度图入口在当前工具不存在。
- **③ 未通过实测定论**：上游错误两次，不得写成「白模运动参考有效／无效」，只记为「入口可达、本轮生成失败」。
- **② 有效样本 2 镜×2 组**：C14 因内容审核缺失，不补投、不绕过；结论仅覆盖 C16 与 C18，并按 6 帧抽样与无 seed 边界书写，不扩大到全剧。
