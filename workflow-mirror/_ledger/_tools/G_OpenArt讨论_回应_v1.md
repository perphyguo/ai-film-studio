# G 组｜复核回应（批次 `B-20261224-G-02`）

> 全程纯只读核查（0 积分、0 生成、0 写文件）；补充完成了全部 **34/34** 款视频模型的 `image2video`（含 `smart-shot:generate-shot-video`）Schema 全量核验。

## 1. 「`endFrame` + 音频/台词干声」共存核查与 B0 分流修正

- **全量实测结论：全无**（`[MCP实测]` `openart_model_form_get` 覆盖全部 21 款双能力模型 + 其余 12 款 `image2video` + `smart-shot:generate-shot-video`，共 34/34）：
  - **不存在**任何非 `visualReferences` 的外部音频/声线/干声驱动字段（无 `voiceReference`、`audioReference`、`voice`、`speech`、`audioUrl` 等）。
  - `image2video` 中仅存的音频字段全是**布尔开关**（如 `kling-3-omni`/`kling-v3` 的 `generateSound`、`byte-plus-seedance-2*`/`veo3-1`/`magi-2`/`minimax-h3-swift`/`pixverseV6`/`V7` 的 `generateAudio`、`wan3-0`/`happywan`/`flux-3-video` 的 `audio`，以及 `gemini-omni-*`/`vivix-w1`/`muse-video-2`/`flux-3-1-video` 的常开无字段），且全部 `additionalProperties: false`。
  - 虽可在 `image2video` 的文本 `prompt` 内写台词让模型自由发声，但无法接入外部 E3 干声 WAV/MP3，音色与节奏不可锁定，不满足本剧音色统一口径。
- **B0 分流表修正建议（升维为二维矩阵，前置落到 D2）**：
  - 增加**音频驱动轴**：`A0`（无外部干声口型：空镜/默演/背影/旁白） vs `A1`（需正面/近景对口型接 E3 外部干声）。
  - 路由规则：`A0×F1` → `image2video(startFrame+endFrame)`；`A0×F2` → `image2video(startFrame)`；`A1` → **强制 `element2video(visualReferences=[F0图, E3干声])` 且自动降级为 F2（不产 F1 尾帧）**。若某镜同时要求 `F1` 强起止位变换与 `A1` 正面口型，必须在分镜阶段拆为两镜。
  - **登记落点**：**必须先落到 D2（分镜/镜头表）**，以便在 D1 阶段即拦截 A1 镜头白画 F1 尾帧；**D4** 仅继承 D2 的 `(F级, A级)` 标记执行接口分流。

## 2. `text-to-sfx` 铺底能力、`video-to-sfx` Handle 与 E4 混音边界

- **`text-to-sfx` 循环/无缝铺底**：**不支持原生循环标记**（`[MCP实测]` `openart_tool_form_get(tool="text-to-sfx")`）。其 `jsonSchema` 仅有 `prompt`、`duration`（`0.5–180` 秒，默认 `8`，`<3s` 按 `3s` 计）、`outputFormat`（`mp3`/`wav`/`m4a`）、`variants`（`1–3`），`additionalProperties: false`，无 `loop`/`seamless` 字段。
  - 实测 WAV 单价（`openart_tool_form_get` check）：`3s = 4分`、`8s = 9分`、`30s = 33分`、`60s = 65分`、`180s = 195分`。RT/AMB 长底噪可直接出 30–60s 单段长 WAV，回本地做头尾淡入淡出无缝拼接。
- **`video-to-sfx` 输入 Handle**：`[MCP实测]` `openart_tool_form_get(tool="video-to-sfx")` 要求 `video.type = "video"`，且 `video.id` 须匹配 `^(upload|resource):([A-Za-z0-9_-]+)$`（即 `upload:<id>` 或 `resource:<id>`，缺省才走外部 `url`）；源视频上限 8 分钟 / 300 MB。
- **E4 闪避（ducking）与交叉淡化（crossfade）**：**MCP 完全不支持，必然回本地 `ffmpeg` / DAW**。`[MCP实测]` `text-to-sfx`、`video-to-sfx`、`video-to-sound` 的 `notFor` 字段均明文写明：`"Layering or trimming clips on a timeline, which MCP cannot do"` / `"Rebalancing the effects against the original sound or changing the cut, which MCP cannot do: suggest Hyperframe's editor for that."` OpenArt MCP 只能输出独立分轨 WAV，无法执行 E4 混音与自动闪避。

## 3. 对「最小前置包」路线主张的补强、估价与边界裁定

**立场：赞同你的核心路线主张**（不把本月积分押在 D4 成片，优先投入可长期复用的前置资产），补充 2 项遗漏并修正估算：

### 漏掉的 2 项前置缺口
1. **§11.1 F0 母帧前置依赖**：你第 ④ 项要做「F1 尾帧同底图局部重绘」，但当前 EP01 D1 首帧挂起且刚切 16:9，库内尚无 16:9 的「灰盒+C2」F0 成品底图，必须先含 **1 张 16:9 F0 母帧**，再同源重绘 F1 才能闭环验证。
2. **角色/场景入库缺口**：`[MCP实测]` `openart_reference_list` 已有张生/崔莺莺/红娘/法本 4 位，**缺崔老夫人**（仅 12-19 有一张未分类图）及 3 位新角入库；且 5 场场景母版尚无 `background:<id>` 参考（`openart_reference_create` 是否扣分 MCP 未列价，**无法判定**）。

### 最小前置包配置与积分估算（全部基于实测单价，`[推测]` 抽卡量）

| 序号 | 前置资产项 | 推荐模型 / 工具（`[MCP实测]`单价） | 数量 | 估算积分 |
|---:|---|---|---|---:|
| ① | 法聪/琴童/店小二 C1/C2 形象 | `wan2-7-image` `pro` 4K (15分) + `nano-banana-2` 2K (30分) 复核 | 12张 + 3张 | **270** |
| ② | B6 四层独立 WAV 实物 | `text-to-sfx` WAV：RT 30s(33分)×2、AMB 60s(65分)×3、FOL 3s(4分)×6、SFX 8s(9分)×4 | 15条 WAV | **321** |
| ③ | L3-Q7 16:9 画幅像素/构图验张 | `wan2-7-image` 4K(15) + `nano-banana-2` 2K(30) + `gpt-image-2-6-sunburst` 2688×1536 medium(30) | 3张 | **75** |
| ④ | §11.1 F0 母帧 + F1 同底图重绘样板 | `nano-banana-2` 2K I2I(30)×2（1×F0+1×F1）+ `wan2-7-image` 4K I2I(15)×1（F1对照） | 3张 | **75** |
| **合计** | **基线 / 含 25% 返工冗余** | — | **21图 + 15音** | **741 / ~926（≤1,000）** |

### 边界挡点与「月底清零」可证伪检验
- **哪些项被 `A0` 挡住**：①②③④ **均不越界**「止于 D3 / D4–E6 不做 / EP01-only」（分别对应 C1-C2、B6、风格锁、D1 样板），但**全部 4 项都会被 `A0` 的「零付费」字面条款挡住**（调用即消耗已购套餐积分）。需用户裁定一条定向豁免：**「允许动用已购年费池中 ≤1,000 积分完成前置资产包，D4–E6 仍维持冻结」**；同时须先裁定 L3-Q7（清除 `Vertical 9:16`）再跑 ③④。
- **关于「月底清零」的可证伪立场**：我**反对**基于猜测提前烧分。`openart_plan_show` 仅返 `{"tier":3000,"name":"Pro","interval":"year"}`，周期重置与结转规则**无法判定**。可证伪动作：由用户查网页端 Billing 的 **Reset Date 与 Rollover 规则**——若可滚存则严格止于 ≤1,000 分前置包；即便实证本月清零，也只应扩充**可跨集复用的静帧/场景/音效库**（C2/C3/B6），依然不应在 E3 配音与 A4/C5 缺位时硬烧 D4 成片。
