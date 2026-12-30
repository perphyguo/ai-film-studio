# REVIEW｜余额核验（问 Gemini / OpenArt）＋ EP01 下一步规划口径 v1

- 日期：2026-12-30 10:29–10:36
- 触发：用户「这个余额你可以问gemini 看看他知不知道　1 我打算全部重新生成 我还打算 先做白模预演视频　2 模型就用openart和gemini的banana 不行吗　3 还是没特别明白　4 这个是不是在白模预演视频就能看到　5 ok」
- 费用：**0 生图、0 credits**；仅 1 次纯文本问答（271 token）＋只读 account 查询

## 1 余额：问了 Gemini，它不知道；OpenArt 余额可查

| 通道 | 核验方式 | 结果 |
|---|---|---|
| Gemini / Google key | 用同一把 `GEMINI_API_KEY` 调 `gemini-flash-latest` 文本接口，直接问「知不知道当前 API key／项目的余额、剩余配额」 | 原文：`No, I do not have access to billing, credit balance, or quota information for the API key or Google Cloud project used for this request.`（271 token）→ **模型本身看不到账单**，余额要看 Google AI Studio／Cloud 账单页 |
| OpenArt CLI | `openart account --json`（只读） | Plan **Pro**，credits **22538**，email perphyg@gmail.com；`cli` 与 `~/.openart/cli-credentials.json` 均在盘 |

## 2 用户口径（本轮确定）

1. **模型只用 OpenArt ＋ Gemini Banana，不上本地模型**（与「本机不跑本地模型」一致）。两条通道本就在用，不必再引第三个模型或租 GPU 装 ControlNet：
   - Gemini Banana：`gemini-nano-banana-3` → `nb3_api_gen.py`／新桥节点 `OurModelBridge`（走 Google key）
   - OpenArt：本项目配置为 `minimax-h3-image`（走 OpenArt 积分；旧桥 `ComfyUI_OpenArt_Bridge` 默认 `manifest_only`，改 `real_generate` 才真扣费）
   - 两者都接受参考图（Banana 的 `ref_image` 已实测通）；差别在计费账户与画面风格，不在"能否接 ComfyUI"
2. **打算「全部重新生成」D1 首帧，并「先做白模预演视频」**：
   - 白模动态预演**已经存在**（2026-12-30 00:00 出，含 12-29 调后的新机位）：`PREVIZ-EP01_全片白模动态预演_552s.mp4`（552 秒＝9 分 12 秒）、5 个分场 mp4、87 个单镜 clip、全 87 镜首尾联系表 4 张、`EP01_摄影运镜调度总表.md/.csv`
   - 是否需要按新口径再出一版白模预演，待用户看过现有片后确认
   - 「全部重新生成」的精确范围待定：D2 v2 对齐后共 91 片段，其中 23 精确匹配现有首帧、65 无精确首帧、3 旧首帧悬空；全部重出＝91 张（或按 v1 87 段），每张一次 API 计费，需确认批次与上限
3. **第 3 项「S02／S03 11 条非白模告警」已改用大白话讲清**：这两场没搭 3D 灰盒，系统只能拿纸面坐标估算，报了 11 条"可能挤/偏"的提醒；这两场以 2D 母版为准，不挡流程；要清零须先补这两场 3D 灰盒机位（0 元本地活），不急可不动
4. **第 4 项「C18-P3 站位次序」在白模预演里确实看得到**：全片 552s 的 **396.5–399.5 秒**（6 分 36.5 秒处），或单镜 `clips/S04-C18-P3.mp4`；调度表实值：崔莺莺 x −5.6→−9.6、红娘 x −6.8→−10.6，机位在 x −1.07 朝 −X 看 ⇒ **莺莺在前、红娘在后**；而 D3 Image 1 用 `WM-S04-07`（红娘在前、莺莺在后），即旧账冲突所在。已抽帧留痕 `previz_check_20261230/C18-P3_t0.1.png`、`C18-P3_白模预演帧.png`、`C18-P3_t2.6.png`
5. **第 5 项**：三配角音色锁 v3 已于 2026-12-25 §55 落裁（bright02-v3 九档），用户回「ok」确认，不再挂起

## 3 仍未动手

- 未生成任何 D1 首帧、未改任何静帧／`.blend`／母版／两锁／`approved/`
- 未重跑白模预演、未改 C18-P3 站位或 D3 参考位
