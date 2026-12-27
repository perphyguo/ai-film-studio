# SCNet 光影智创 LumaCraft · EP01 S04-C06-P1 原生音频测试片 v1 落裁记录

- 日期：2026-12-25 22:40–23:35
- 性质：**平台能力测试草稿**（`approved_by: null`），不是 EP01 正片，不改动 `approved/`、两锁、D2/D3/B0 正文
- 通道：SCNet 客户端内置 CLI → SCNet 客户端 Agent 运行时 → 内置连接器 `lumacraft`（光影智创 LumaCraft，**MiniMax-H3 自部署，768P**）
- 计费：光影智创 **光豆 60**（6 秒 16:9 纯文字报价；测试前余额 300 光豆／0 光币）；未走 MaaS API、未动用 40M Tokens／200 卡时

## 1. 入口与能力核实

- SCNet 客户端：`D:\scnet-client\计算服务.exe`，版本 **4.4.1**，runtime `ready`（provider `scnet` / model `SCNet-Max`）
- 内置 CLI：`C:\Users\acer\AppData\Roaming\scnet-client\cli\scnet.cmd`（从 `%APPDATA%` 实测存在；`status` 正常；共 558 个能力）
- 连接器状态：`lumacraft` = installed / enabled / connected / ready
- 工具集：`check_connection`、`get_status`、`get_quote`、`create_video`、`get_video`
- 账号侧限制（`check_connection` 原文）：`connectorEnabled: true`；模型 `MiniMax-H3（LumaCraft 自部署）`；分辨率 `768P`；时长 **5–15 s**（步长 1 s）；画幅 keyframes 支持 `auto / 16:9 / 4:3 / 1:1 / 3:4 / 9:16 / 21:9`；`keyframes` 参考图上限 2 张，`multi_reference` 上限 9 张；成片带水印 `watermark: true`

## 2. 本轮走过的调用链与留痕

1. 直连 MCP 端点 `https://lumacraft.scnet.cn:40006/mcp` 可完成 `initialize`／`tools/list`，但业务工具返回 `AUTH_REQUIRED`（需 SCNet 客户端会话 Cookie 注入），故不能脱离客户端直调。
2. CLI 的 `agent.session.mcpAppCallTool` 实测返回 `Session MCP App is unavailable`，不可用作通用工具调用入口。
3. 正确路径：新建 SCNet 客户端会话（`01a2adb1-f7eb-71f5-bbb4-e2e1ceb4f4a9`），`chat.prompt` 带上 `mcpServerIds: ["connector-lumacraft"]`，由客户端内置 Agent 调 `lumacraft` 工具，再用 `sessions.open` 读取结果。
4. 只读检查：`check_connection` + `get_status` 成功（留痕 `SCNET_LumaCraft_只读检查_check_connection与get_status_v1.json`）。
5. 首次提交：`get_quote`（6 s / 16:9 / 0 参考图 / 光豆）→ 60 光豆、`canPay: true`、`quoteRef` 600 s 有效。随后按报价调用 `create_video`，但当时用户侧 SCNet 权限未开，工具调用卡住约 27 分钟不返回；期间 `get_status` 仍为 `activeJob: null`、余额 300 光豆，确认未扣费、未建任务。用 `chat.abort` 中止该轮，复查仍无任务、无扣费。
6. 重新报价（同样 60 光豆）后**带齐 `referenceImages: []`** 重新提交，约 30 秒内返回：
   `{"requestRef": "7405b3f5-b714-4ca0-b22b-03415d3d4b00", "status": "reviewing"}`
   （`requestId: wb_ep01_s04c06_20261225_v2a`）
7. 轮询：23:33:42 `in_progress / progress 87` → 23:34:23 `completed / progress 100`，取得带签名带水印 `videoUrl`（同源 `lumacraft.scnet.cn:40006/api/videos/watermarked/…`），当次下载成功（约 15 分钟时效内）。

## 3. 测试对象与提示词

- 选定分镜：**EP01 · S04-C06-P1**（6.0 s，中景跟拍，法聪取钥匙前引、张生随后沿甬道持续走位；同时具备台词、双人脚步、寺院环境三类声音）
- 提交参数：`aspectRatio: 16:9`、`durationSeconds: 6`、`referenceMode: text`、`referenceImages: []`
- 提示词全文见 `_ledger/reviews/SCNET_LumaCraft_create_video_提交参数_v2_6s.json`：
  > 黄昏普救寺，青石甬道，中景侧跟拍轻微推进：年轻僧人法聪（青灰僧衣、光头）在前引路，年轻白衣书生张生随后，二人并肩沿甬道向佛殿缓步走去，镜头随二人平稳移动；晨光斜切、檀香薄雾。法聪边走边抬头对张生说话，口型与中文台词同步：「小僧取钥匙，开了佛殿、钟楼、塔院、罗汉堂……」。同期原生音效：清晰的布鞋踩青石板脚步声（两人、一前一后）、僧衣与长衫衣料摩擦声、远处寺院钟磬与檐角风铃、清晨鸟鸣、空阔庭院轻微回声，空间感真实；仅环境音与对白，不要配乐、不要旁白、不要字幕。16:9，6秒。

## 4. 产物与实测

目录：`EP01/drafts/平台测试_SCNET_LumaCraft_S04-C06-P1_音频验证_v1/`

| 文件 | 说明 | SHA-256 前 8 位 |
|---|---|---|
| `LUMACRAFT_EP01_S04-C06-P1_原生音频测试_6s_v1.mp4` | 成片（带水印），2,568,495 B | `825eeb02…` |
| `audio_v1.wav` | 提取音轨 32 kHz 双声道 PCM | `48079c22…` |
| `contact_6s_v1.jpg` | 1 fps 六格首轮联系表 | `aae10ed8…` |
| `frame_3.2s_v1.jpg` | 3.2 s 单帧 | — |
| `spectrum_v1.png` / `wave_v1.png` | 频谱图 / 波形图 | — |
| `ffprobe_v1.json` / `SHA256_v1.txt` | 探测与哈希 | `9be027f7…` |

**ffprobe 实测**

- 容器：MP4，总时长 **6.592 s**，总码率 3.117 Mbps
- 视频：H.264 High / yuv420p / **1344×768** / 24 fps / 158 帧 / 视频码率 2.928 Mbps
- 音频：**AAC-LC / 32 kHz / 双声道立体声** / 184 kbps / 207 帧 —— **确认存在原生同步音轨**

**画面（联系表目视）**

- 前 0–2 s：张生（白衣书生）在左后、法聪（光头、青灰僧衣、红色袈裟斜披）在右前，二人自左向右并在甬道上前行，背景有香炉、灰瓦院落与薄烟；
- 3–5 s：镜头随二人前移并略向右带，进入黄墙佛殿门前，殿门匾额与青石台阶入画；
- 全段为连续跟拍、无切镜，人物口型有开合；左上角可见带水印小字；未出字幕、未出旁白字样。
- 人物并非项目资产库锁定头像（纯文生视频未带参考图），**只作平台能力测试，不进入正片身份验收**。

**音频（工具复算）**

- 响度：`mean_volume -36.1 dB`、`max_volume -13.3 dB`（无削波，Peak -13.3 dB）
- 语音识别（ASR）结果：**「小僧取钥匙开了佛殿，钟楼，塔院，罗汉堂。」**（0.68–4.94 s）—— 台词可被识别，中文男声清晰度可用
- `silencedetect -38 dB / 0.25 s`：短语间有 4 段低于阈值间隙；间隙实测底噪 `mean -60～-65 dB`（非数字静音）；频谱图显示全时段存在连续低频/中频背景底噪带
- **不能确认**：我无法实际"听"，步行石板脚步、衣料摩擦、檐角风铃、钟磬、鸟鸣是否逐项清晰、以及脚步与口型是否同步，需要你点开成片实测；从频谱与间隙底噪只能判断「有连续环境声，不是纯静音」。

## 5. 边界与回退

- 全部产物在 `EP01/drafts/平台测试_SCNET_LumaCraft_S04-C06-P1_音频验证_v1/`，`approved_by: null`；`approved/`、`shots/`、现有 D1/D2/D3、B0、两锁、manifest 均未改。
- 生成的 SCNet 会话只存在客户端侧（主测试会话 + 1 个只读查询临时会话），**未改** SCNet 账号其他历史会话；按用户提醒，后续不再切换 SCNet 对话。
- 回退：删掉本地测试目录即可；SCNet 侧不重提、不取消（任务已 completed，无进行中任务）。

## 6. 待用户判

1. 先听成片音轨：若「台词＋脚步＋环境音」达到预期，再决定是否用它作为视频通道小样；
2. 若要保人物身份，下一步应走带参考图路径（`single_image` 首帧 / `multi_reference` 多参考图），用我们已锁定的头像/首帧做 A/B；纯文字版不保证像不像；
3. 是否把它记入 `生图路由账本` 的正式通道候选（还是仅作平台测试），由你裁定。
