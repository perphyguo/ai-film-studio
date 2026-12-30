# REVIEW｜ComfyUI 桥接自家模型节点（OurModelBridge）落地与 1 张实测 v1

- 日期：2026-12-30 09:43–09:46
- 触发：用户「好 就用这个模型桥接节点试」
- 结论：**通**。本机 ComfyUI 节点图里已能直接调自家生图通道（`gemini-nano-banana-3`），1 张实测 21 秒出图、尺寸 756×1344。
- 费用：**1 张 API 出图**（用户批准的那一张）；其余全本地，0 credits。

## 1. 节点位置与形态

| 项 | 值 |
|---|---|
| 安装路径 | `D:/Comfy-Desktop/ComfyUI-Installs/ComfyUI/ComfyUI/custom_nodes/ComfyUI_OurModel_Bridge/__init__.py` |
| 节点类 / 显示名 | `OurModelBridge` / `Our Model Bridge (NB3)` |
| 分类 | `api/our_model_bridge` |
| 源码快照 | `_ledger/reviews/comfyui_bridge_trial_20261230/node_snapshot/ComfyUI_OurModel_Bridge__init__.py`（sha 前12 `d74f0315f8cb`） |
| 依赖 | 调用 `D:/漫剧/03_西厢记/西厢记_红果漫剧/02_制作脚本/nb3_api_gen.py` 的 `generate_nb3_image()`（原文件未改） |
| 密钥 | 不落盘于节点；运行期由 nb3 从 `GEMINI_API_KEY` 或 `.env.gemini` 读取 |
| 导入副作用 | 无（延迟加载 nb3；导入不联网、不读 Key；ComfyUI 启动 0.0 秒导入） |

## 2. 输入输出

- 必填：`prompt`（多行文本）、`aspect_ratio`（9:16 / 16:9 / 1:1 / 3:4 / 4:3）、`image_size`（1K / 2K）、`model`（gemini-nano-banana-3）、`filename_prefix`
- 可选：`ref_image`（IMAGE，支持 batch 多张，逐张存临时 PNG 作为参考图传给 API）
- 输出：`image`（IMAGE 张量，可再接 SaveImage / PreviewImage / 下游节点）、`saved_path`（字符串：落盘路径 + 字节数 + refs 数 + token usage）
- 落盘：节点自己把原始结果写到 `<ComfyUI output>/our_model_bridge/<prefix>_<时间戳>.png`
- 计费语义：`IS_CHANGED` 恒为 NaN，**每次入队 = 一次 API 计费调用**；不缓存结果

## 3. 本次实测（1 张）

| 项 | 值 |
|---|---|
| 启动方式 | 无界面 `main.py --port 8199 --listen 127.0.0.1 --disable-auto-launch --output-directory/--input-directory/--user-directory/--database-url` 全部指向 `comfyui_bridge_trial_20261230/` |
| 测试脚本 | `comfyui_bridge_trial_20261230/run_bridge_trial.py`（先查 `/object_info/OurModelBridge`，再提 `OurModelBridge → SaveImage`） |
| 入参校验 | required 5 项、optional `ref_image`、输出 `['IMAGE','STRING']` 均正确注册 |
| 工作流 | `{"1": OurModelBridge(9:16, 1K, gemini-nano-banana-3), "2": SaveImage}` |
| 提示词 | 普救寺山门晨雾、石阶、无人无字、35mm 写实质感（纯测试用，**不进任何正式资产/未入 approved**） |
| 结果 | `status success`，**21.1 秒**；输出 756×1344 PNG |
| 节点输出 | `saved_path` 指向 `out/our_model_bridge/bridge_trial_20261230_094503_274.png`（1,030,359 字节） |
| SaveImage 副本 | `out/bridge_trial_save_00001_.png`（sha 前12 `e3312a86cfd8`；节点原图 `710902940f41`，像素同尺寸） |
| usage | prompt 109 + image 1120 + thoughts 864 = 2093 tokens，serviceTier=standard |
| 测后 | 服务已停，端口 8199 已关闭 |

画面目测：竖构图、唐代木构山门居中、石阶三层、晨雾逆光，无文字水印，构图完整；按现工作流标准属于「能出图、能进流程试验，但未按 D3 提示词包/角色锁/参考图走，不可当正式镜」。

## 4. 现在这套链路能做什么／不能做什么

- 能：在 ComfyUI 画布上用节点排列组合（提示词拼装、参考图接入、批量、与本地 SD1.5 节点混排、接 SaveImage/预览），生图仍由自家 `gemini-nano-banana-3` 出，账走自家 key。
- 不能：本机无 SDXL/Flux/ControlNet/深度预处理器，**白模硬约束（ControlNet-depth 等）仍无法在本机跑**；参考图目前走 API 侧多图内联，不是本地 ControlNet。
- 与 `api_regen_v3.py` 关系：桥节点复用同一个 `nb3_api_gen.py`，两者并存不冲突；D3 二批 §10.1「≥4 张走 API」口径不变。

## 5. 未做／待裁

- 未自动批量、未接白模参考图实测（`ref_image` 路径已写但本次 0 参考图，未实测）
- 未查 `GEMINI_API_KEY` 余额（只读确认 key 存在，长度 53，未打印明文）
- 测试图仅存过程目录，不登记进 `manifest.yaml`／`ASSET_INDEX.yaml`
