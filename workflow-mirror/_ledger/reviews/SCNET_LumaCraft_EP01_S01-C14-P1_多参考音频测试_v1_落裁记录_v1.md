# SCNET_LumaCraft 多参考（multi_reference）音频测试 v1 落裁记录

- **日期**：2026-12-26 07:18–07:35 GMT+8
- **起因（用户 07:18 反馈）**：「的确听见的脚步声 别的声音太小了 下次请把别的声音放大一些 请进行下一步 用多参考」
- **通道**：SCNet 客户端 CLI `%APPDATA%\scnet-client\cli\scnet.cmd` → 主会话 `01a2adb1-f7eb-71f5-bbb4-e2e1ceb4f4a9`（按用户要求不切会话）→ 连接器 `connector-lumacraft` → **MiniMax-H3（LumaCraft 自部署，768P）**；带水印。
- **限额复核**：`check_connection` → `maxReferenceImages: 9`、`modeReferenceLimits: {keyframes: 2, multi_reference: 9}`、`multi_reference: ["16:9","4:3","1:1","3:4","9:16","21:9"]`、`minDurationSeconds: 5`、`maxDurationSeconds: 15`、`durationStepSeconds: 1`；测试前余额光豆 300（每日 0 点补满，本轮为 12-26 新一天）／光币 0。

## 1. 参考图（multi_reference：2 张锁定头像）
| 顺序 | 文件 | 字节 | uploadId | 备注 |
|---|---|---|---|---|
| 图 1 | `00_全剧/drafts/C3_场景与道具/face_refs/头像_崔莺莺.jpg` | 90,400 | `44bce6b3-ac0a-435c-95ef-5b5c7113222d` | 客户端内置 `scnet_file_upload_to_cloud` 上传；`operations.approve-and-execute` 批准执行；`scnet_cloud_upload_get` 换 24 h 签名 downloadUrl（未写入任何账本，已过期失效） |
| 图 2 | `00_全剧/drafts/C3_场景与道具/face_refs/头像_红娘.jpg` | 126,294 | `619578eb-5247-4825-b047-2c8431a7ab10` | 同上 |

- 路径说明：CLI `files.scnet-cloud-upload-prepare` 只会生成待确认操作，须 `operations.approve-and-execute` 才真正启动上传；回执 `files.scnet-cloud-upload-status` 停在 `uploaded`，下载链接要由 SCNet 会话内置工具 `scnet_cloud_upload_get` 换取（`status: completed` 时给 `downloadUrl`）。这是本轮新摸清的操作链，已封装成 `_ledger/_tools/c3_wm/scnet_agent.py`、`scnet_poll_luma.py`。

## 2. 镜头选择
- **EP01 S01-C14-P1**（D3 第二批 §「S01-C14-P1｜中景（门内）｜5.0″｜A0｜F2」，28mm 平视固定）：莺莺素手执花枝上、红娘随半步；两人**自门外朝厅内（朝镜头）**再迈一步后站定、无对白。
- 选它的理由：① 两位角色都有锁定头像（对比 S04-C06-P1 只有张生有头像、法聪没有）；② 两人正脸入画，身份一致性可直接目检，补上先前「S04-C13 红娘只在后景虚焦」的短板；③ 有迈步→停步的衣料/步态运动，可同时验「脚步声＋环境声」。

## 3. 报价与提交
- `get_quote`：`generation_mode: multi_reference`、`reference_image_count: 2`、`duration_seconds: 5`、`aspect_ratio: 16:9`、`payment_asset: light_beans` → **`amount: 50` 光豆**（`canPay: true`；`options.lightCoinAmount: 5`；`referenceFreeCount: 5`、`referenceUnitPrice: {beans: 5, coins: 1}`；`quoteExpiresInSeconds: 600`）。
- 提交：`create_video`，`requestId: wb_ep01_s01c14_mref_20261226`、`aspectRatio: 16:9`、`durationSeconds: 5`、`referenceMode: multi_reference`、`referenceImages: [莺莺 downloadUrl, 红娘 downloadUrl]`（顺序＝图 1、图 2）。
- 任务：`requestRef: f300b3d0-4663-459b-b8c0-de17980362a1`；07:24:39 提交（UTC 2026-12-25T23:24:39）→ `reviewing` → 07:25:04 in_progress 0% → 26% → 75% → 99% → **07:26:53 completed 100%**（全程约 2 分 14 秒）。
- 余额：300 → **250 光豆**（`get_status` 复核扣 50）；`activeJob: null`；`lastCompletedJob` 即本任务 `generationMode: multi_reference`。

## 4. 提示词要点（中文，整段见 SCNet 主会话 07:24 轮次）
- 画面：唐代崔府正厅内景，从厅内朝内门方向看、28mm 平视、固定机位不推不摇不切；象牙白灰泥墙＋赭红墙裙＋深色木门框，门外晨光、厅内暖灰影。
- 人物：**参考图一＝崔莺莺**（鹅蛋脸、细长单眼皮眼尾微垂、左眼下小浅褐痣；高云髻白玉簪珠串步摇；象牙白配香槟金齐胸襦裙、薄纱披帛；右手低执白梨花枝），**参考图二＝红娘**（圆脸酒窝、右耳垂小深痣；双丫髻系红绸带；珊瑚橘红织锦短袄配米白百褶裙、腰间绣花香囊）。莺莺领先半步迈进一步站定，红娘随后跟进半步停住。
- **声音（回应上轮反馈）**：要求同期原生音效层次分明——① 两人布履踩青砖的轻脚步（一前一后两三声）；② 襦裙与薄纱衣料的摩擦窸窣；③ 步摇珠串、香囊轻碰；④ 门外鸟鸣、檐角铜风铃、远处钟磬、穿堂风；并明确写「**把鸟鸣、风铃、钟磬、衣料摩擦等环境声整体放大到与脚步声同等清晰可闻的响度，不要压成几乎听不见的微弱底噪**」；无对白、无人声旁白、不要配乐。

## 5. 产物（`EP01/drafts/平台测试_SCNET_LumaCraft_S01-C14-P1_多参考_v1/`，全部 `approved_by: null`）
- `LUMACRAFT_EP01_S01-C14-P1_多参考_原生音频测试_5s_v1.mp4`：1,073,421 B，`e21670c7…`
- `audio_v1.wav`（`59397bd0…`）、`contact_5s_v1.jpg`（`d94528ca…`）、`frame_0.3s/1.6s/3.2s/4.9s_v1.jpg`、`face_yingying_4.9s_v1.png`（`46ced129…`）、`face_hongniang_4.9s_v1.png`（`c502b951…`）、`spectrum_v1.png`（`18d175c4…`）、`ffprobe_v1.json`、`luma_status_final.json`、`SHA256_v1.txt`
- 直链下载后已删除临时 `luma_video_url.txt`（短时签名地址不入留痕）。

## 6. 验收（工具复算＋我的目检；**人耳听感仍以用户为准**）
- **视频**：H.264 High / **1344×768** / 24 fps / **124 帧** / 容器 **5.184 s**；**AAC-LC 32 kHz 双声道 174,581 bps** 音轨存在。
- **画面目检**：0.3 s 莺莺在门内中偏左（执梨花枝、云髻浅绿簪＋珠串步摇、象牙白香槟金襦裙）、红娘在右侧门边（圆脸、双丫髻红绸带、珊瑚橘红短袄、米白百褶裙、香囊）；随后莺莺向前迈一步入厅，红娘跟进半步站定；4.9 s 两人站定，头部与眼神有细微转动、衣料轻晃；机位稳定无切。前景右侧门外可见庭院屋檐、草地、檐角风铃。
- **身份**：两位的服化道、发式、脸型与锁定头像高度对应；未见上轮「红娘被换脸/糊脸」问题（目检判断，非人脸算法打分）。
- **音轨**：ASR 结果为空 → 无台词/无人声，符合「无对白」要求；整片 mean **−31.8 dB** / max −13.8 dB（上轮 −36.1 / −13.3，整体抬升约 4.3 dB）；无 >0.2 s 的 <−38 dB 静音段；0.5 s 窗 RMS：−39.9 → −37.9 → −37.9 → −31.0 → −29.9 → −27.8 → −29.6 → −31.2 → −34.3 → −36.0（随迈步—站定起伏）。
- **频段占比（与上轮文生片对照）**：

| 频段 | 本轮 dBFS（占比） | 上轮 dBFS（占比） |
|---|---|---|
| 20–150 Hz | −70.1（0.0%） | −43.5（18.3%） |
| 150–500 Hz | −35.3（47.6%） | −39.5（46.3%） |
| 500–1500 Hz | −40.4（14.7%） | −41.3（30.5%） |
| 1500–4000 Hz | **−37.3（30.0%）** | −50.1（4.0%） |
| 4000–9000 Hz | **−43.2（7.7%）** | −56.6（0.9%） |
| 9000–15500 Hz | −76.8（0.0%） | −67.1（0.1%） |

- **判读**：① 「别的声音放大」**生效**——中高频（风铃/鸟鸣/衣料/珠串类）能量与占比大幅上升（1.5–4k 由 4.0%→30.0%，4–9k 0.9%→7.7%），整体响度 +4.3 dB；② 但本轮**低频脚步几乎消失**：<300 Hz 瞬态仅 0.04 s（−42.3 dBFS，拖 0.67 s，像椅/衣料摩擦起音）与 1.93/2.04 s（−44.5/−45.1 dBFS）三段极弱事件，而上轮文生片有 12 次 −28.8～−37.6 dBFS 的清晰低频脚步。可能原因：镜头运动只有半步→站定、布履 + 青砖轻步、同时提示词把环境声权重抬得过高。**是「环境声够了但脚步听不清」还是「脚步仍在、只是被环境声盖住」，需用户实听裁定。**

## 7. 边界与留痕
- 仅平台能力测试草稿，**不进入 EP01 正片**；`00_全剧/approved/`、`shots/`、D1/D2/D3、B0、两锁、manifest 均未改；未动用 MaaS API／40M Tokens／200 卡时；未调用任何其他生成通道。
- 工具留痕：`_ledger/_tools/c3_wm/scnet_agent.py`、`scnet_poll_luma.py`、`scnet_cli.py`；SCNet 主会话内 `get_quote`、两次 `scnet_cloud_upload_get`、`create_video`、`get_video`、`get_status` 均有原始工具返回；`_ledger/reviews/` 下另有会话/上传记录 JSON。
- 台账 §82；路由账本 `B-20261226-01`。

## 8. 待用户判
1. **实听**本轮：环境声是否已够大、是否自然；脚步是否还听得见（还是被环境声盖掉）。
2. 目检**多参考身份**（莺莺、红娘正脸与锁定头像）是否达标。
3. 下一步方向（用户定）：① 若脚步要补回，同一段加提示词「青砖布履轻步两声」再生成（50 光豆/条）② 用 multi_reference 对 S04 关键镜做身份 A/B ③ 若此通道继续走，是否按 §44 正式列为候选并回写口径。
