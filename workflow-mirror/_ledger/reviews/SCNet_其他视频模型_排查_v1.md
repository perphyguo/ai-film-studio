# SCNet 其他视频模型排查 v1（2026-12-26 13:05–13:15，只读，0 生成 / 0 光豆）

## 结论
- **找到了**：SCNet 的视频生成 MaaS API 官方文档共列 **5 个视频模型服务**（同一接口 `POST https://api.scnet.cn/api/llm/v1/videos/generations`，`Authorization: Bearer <API Key>` + `X-MultiModal-Async: true`）：**Seedance2.5、Seedance2.0、HappyHorse-1.0-T2V、Wan2.7-T2V、MiniMax-H3**。
- 但这 5 个都**不在**目前能用的两条通道里：
  1. 光影智创连接器 `connector-lumacraft` 的 `check_connection` 返回 `limits.model = "MiniMax-H3（LumaCraft 自部署）"`，768P，5–15 s，只暴露 5 个工具（check_connection/get_status/get_quote/get_video/create_video），无模型选择参数；
  2. SCNet 客户端聊天用的 `providers.list` 里只有文本模型（GLM/DeepSeek/Qwen/Kimi/MiniMax-M 等），没有注册任何视频模型；
  3. 环境变量里没有 SCNet 的 API Key（只有无关的 MINIMAX_API_KEY 等）。
- 要走这 5 个模型，需要：SCNet 控制台 → 模型服务 → API Key 创建密钥（并确认模型范围/余额；官方文档每页都写 `Authorization: Bearer <API Key>`）。之前查过的 40M / 1 亿 "Tokens 免费领" 是 AI 应用（LLM）活动，视频 API 按各自规则计费（Seedance、按输出 Token 元/百万 Token；Wan2.7-T2V 按输出秒；MiniMax-H3 按输出秒 + 参考图按张）。

## 一、SCNet MaaS 视频模型 5 个（官网接口文档核对）

| model 名 | 能力/输入 | 时长 | 分辨率 | 音频相关参数 | 计费 |
|---|---|---|---|---|---|
| `Seedance2.5` | 文生、首帧/首尾帧、多模态参考（图≤30、参考视频≤10、参考音频≤10，合计≤50；**参考音频可仅配文本**，总≤30 s）；可做视频编辑/延长（参考视频 + prompt，duration=-1） | 4–30 整数秒或 -1 | 480p / 720p / 1080p（无 4K） | `generate_audio` true/false（有声/无声）；`watermark`、`seed`、ratio 7 种含 adaptive | 按输出 Token 计费（元/百万 Token）；只有参考视频才切"有参考视频"档 |
| `Seedance2.0` | 文生、图、参考视频、参考音频 | 4–15 秒 | 480p / 720p / 1080p（无 4K） | `generate_audio`；`camera_fixed`；`seed` | 按输出 Token 计费 |
| `HappyHorse-1.0-T2V` | **仅文生视频**（只有 prompt） | 3–15 秒 | 720p / 1080p | 无音频参数；ratio 9 种；`seed` | 文档未写，见模型广场 |
| `Wan2.7-T2V` | **仅文生视频**（只有 prompt，≤5000 字符） | 2–15 秒（默认 5） | 720p / 1080p（默认 1080P） | 无音频参数；`prompt_extend` 默认 true | 按成功输出秒数计费 |
| `MiniMax-H3` | 文生、首尾帧、多模态参考（图、视频、音频；**参考音频必须与图/视频同传，不能单独**）；768P / 2K；4–15 秒 | 4–15 整数秒 | 768P / 2K | 无 generate_audio 开关；原生立体声；`watermark`、ratio 含 adaptive | 按输出秒数（参考视频按输出档位；参考图从第 1 张起按张计费） |

文档链接：
- 索引：https://www.scnet.cn/help/docs/mainsite/maas/api/video.html
- Seedance2.5：https://www.scnet.cn/help/docs/mainsite/maas/api/video/seedance2-5.html
- Seedance2.0：https://www.scnet.cn/help/docs/mainsite/maas/api/video/seedance.html
- HappyHorse：https://www.scnet.cn/help/docs/mainsite/maas/api/video/happyhorse.html
- 万相：https://www.scnet.cn/help/docs/mainsite/maas/api/video/wan.html
- MiniMax-H3：https://www.scnet.cn/help/docs/mainsite/maas/api/video/minimax-h3.html

对"脚步声 / 环境声"目标的意义：**带音频生成开关的只有 Seedance2.5 / Seedance2.0 / MiniMax-H3**；HappyHorse、Wan2.7-T2V 均为纯文生视频、无音频参数，对当前测试无意义。Seedance2.5 是唯一支持"仅参考音频 + 文本"、30 s 上限、最长 30 s 输出、参考素材 50 项的；开 `generate_audio: true` 后可对比其原生脚步声/环境声。

## 二、光影智创 LumaCraft 网站本身（浏览器里那个）
- 站点：`https://lumacraft.scnet.cn:40006/`（`/health` OK，build `223d2a32…`），静态 SPA，前端 bundle `index-DQFIOKbs.js`（597,231 B，已存 `research_minimax_audio/lumacraft_site/`）。
- 前端代码里模型是**动态配置**：`model_type === "video_generation"` 的 config 全量拉取后按 `model_service` 匹配；代码里写死了 `minimax-h3` 与 `minimax-h3-max`（→ `minimax-h3-max-official`）两种 id，并有一条"非 MiniMax-H3（通用视频服务）必须上传首帧"的校验分支——即页面确实被设计成可挂多个视频服务。
- 模型列表来自 `/api/v1/generation/configs` 与 `/api/v1/billing/video-services`（baseURL `/api`），直接请求均 `401 AUTH_REQUIRED`（需登录），所以**没有登录态读不到那 2 个接口返回的具体模型清单**。
- 连接器 `connector-lumacraft` 的 `check_connection` 自身只报 `MiniMax-H3（LumaCraft 自部署）`。若浏览器页面里出现了别的模型名（比如某通用视频服务），需你告诉名字或在该页面看网络响应，我再对号。

## 三、SCNet 客户端连接器市场里的其他"视频类"连接器（`connectors.list` / `connectors.market`，264 条缓存）
当前已装：只有 `lumacraft`（光影智创）；`spark-reel`（星火短剧）内置但未装。视频相关条目：
- `spark-reel` 星火短剧-AI视频短剧生成（内置、MCP、auth none、未安装，从剧本→分镜→视频→成片的工作台，可能调平台侧视频模型）
- `kling-ai-plugin` 可灵 AI（生图/生视频）
- `ai-hive` AI-HIVE（自称接 100+ 模型：Seedance 2.5、H3 (MiniMax)、HappyHorse、GPT-…）
- `atlas-cloud` Atlas Cloud（300+ 模型图像/视频/配音/音乐，费用记自己 Atlas 账号）
- `flova` Flova AI、`novai-studio` NovAI Studio、`picset-video-generation` Picset AI、`bizmuse-ai-music-video` BizMuse、`58pic-qiantu-ai` 千图 AI、`dramabuddy` 阅文漫剧助手、`meitu-kaipai` 美图·开拍、`creatok`、`ruyi-creative-oauth` 如意创作
- 其余为图片/3D/文档类（`zaojing-create` 仅 Qwen Image 3.0 文生图、`tripo-3d` 等），不含视频。

这些第三方连接器都需要安装并各自授权/付费，未安装未授权，目前不可直接调用。

## 四、建议下一步（待用户定）
1. 如果你要试 Seedance2.5（最有希望补脚步/环境声原生音频）：在 SCNet 控制台 → 模型服务 → API Key 创建/查看密钥，把 Key 放进环境变量或用安全方式提供，并确认账号有视频模型权限与余额；我先用 5 s、720p、16:9、`generate_audio: true` 在同一段 S04-C06-P1 / 单源脚步提示词上跑一版，再用现有 AudioSep + 频谱脚本做同口径对比。费用：Seedance2.5 按输出 Token 计费（给出 Key 后我可先查模型广场单价估算，再提交，仍遵守"先报价/先确认再生成"）。
2. 若浏览器里的"别的视频模型"是光影智创页面内的其它选项，请把那个模型名/截图给我，我按名字查文档与可达性。
3. 另外注意环境变量里已有一个 `MINIMAX_API_KEY`（非本次任务所用），如它是 MiniMax 官方平台的 Key，也可走 MiniMax 官方 H3 API（2K、参考音频须配图/视频）做对照；是否使用等你明确。

（本次纯只读：无任何生成、无光豆消耗、未改 approved/ 与正片。）
