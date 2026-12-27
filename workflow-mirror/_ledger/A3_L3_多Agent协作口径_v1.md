# 多 Agent 协作口径 · 现状盘点与项目树内锚定（v1）

> 状态：`草稿·现状盘点`（只记录，不新增关卡、不改任何已通过规范）　｜　2026-12-24 14:46
> 触发：用户问「你没有 gemini 通道吗 我之前不是让你与 codex gemini 一起工作过吗 是上下文压缩给压没了是吗 你查一下本地的 path／查出来之后 你看看怎么把多 agent 的具体协作方式记录下来 工作流中有这部分内容吗」。
> 定位：**入口索引 + 通道实测 + 挂接建议**，不是第二份 Agent 树；权威规范仍以 `plans/AGENT_TREE_V1.0.md` 与 `plans/REVIEW_PROTOCOL.md` 为准。

---

## 1 结论：不是资料丢了，是规范在项目树外

**上下文压缩确实压掉了会话内记忆**（上一轮答「本会话没有 Gemini 通道」是错的，特此更正）。但三方协作的规范、模板、账本都在盘上完好，只是**主规范放在 `C:\Users\acer\WorkBuddy AI\Claw\plans\` 而不是 `21集_工作流\` 里**——项目树内只有它的执行痕迹，没有它的索引。所以每次会话压缩后，主会话读不到这层分工，就表现为"通道消失"。

| 权威文件 | 位置 | 内容 |
|---|---|---|
| `AGENT_TREE_V1.0.md` | `plans/`（项目树外） | 7 角色／2 真进程、铁律、§3 30 关写判归属表、§4 并行节奏、§5 进程拆分、§6 生图内置/API 路由与会话隔离、§8 Codex 位置、§9 多判不多写、§10 上下文七条 |
| `REVIEW_PROTOCOL.md` | `plans/`（项目树外） | 独立盲判：给什么/不给什么、只做三件事、逐行输出格式、冲突用户裁、理由写回 checklist |
| `WORKFLOW_V1.0.md` | `plans/`（项目树外） | 30 关定义；**只有散点引用，无「多 Agent 协作」章节** |
| `CREATIVE_PIPELINE_V0.2.md` §6 / `CHATGPT_REVIEW_RESPONSE.md` §2.4 | `plans/` | Codex 安全调度与研究项 T03 |
| `HANDOFF.md` | `Claw/` 根 | 总控记忆载体（§4「通信只走文件」） |

---

## 2 本地 PATH / 通道实测（2026-12-24 14:46，仅核实，未调用任何生成）

| 项 | 实测结果 |
|---|---|
| `agy.exe`（Antigravity / Gemini CLI） | `C:\Users\acer\AppData\Local\agy\bin\agy.exe`，**v1.6.3**，目录在 PATH，`agy --version` 正常 |
| `codex.exe` | 存在于 `C:\Users\acer\AppData\Local\OpenAI\Codex\bin\c1c73029cb354520\codex.exe`；但 **PATH 里挂的是旧 hash 目录 `79f2a96ec42073e9`，该目录已空** → `which codex` 失败，命令行不可直接调用 |
| `GEMINI_API_KEY` | 环境变量**已设置**（仅核长度，值不打印、不落盘） |
| API 生图脚本 | `nb3_api_gen.py` 与 `.env.gemini` 实际在**旧树** `D:\漫剧\03_西厢记\西厢记_红果漫剧\02_制作脚本\`，不在 `D:\漫剧\02_制作脚本\`；`AGENT_TREE` §6.1 写的是相对路径，易误导 |
| `_ledger/api_regen_v3.py` | 在项目树内，调用旧树脚本 |
| `openart.exe` | `C:\Users\acer\AppData\Local\Programs\openart\bin\openart.exe`（另一条 CLI 通道，本轮未测） |
| 凭据纪律 | `_ledger/API_回退包_v1.md`（内置失败后才可读）、`_ledger/生图路由账本.md` 均在 |

**结论**：Gemini 通道一直存在（`agy` CLI + `GEMINI_API_KEY` + 内置 `image-generator` 子代理），只是本会话没有把它作为已装载工具暴露；Codex 通道因 PATH 指向失效 hash 目录而暂不可用，需显式绝对路径或修 PATH。

---

## 3 三方协作的具体方式（从规范＋执行文件反推，可直接复用）

### 3.1 铁律与角色
- **产出方 ≠ 复核方**（`AGENT_TREE` §2）。交叉分工：WorkBuddy 写 A/B 类，Gemini 生 C/D 类图，图由 WorkBuddy＋用户判；稿由 Gemini 干净上下文盲判；用户为冲突裁决方，理由写回 checklist。
- 7 个 L1 角色是"帽子"，**只有 2 个真进程**（A/B 阶段）；C 组起 3 个（生图会话与复核会话必须互不可见），D 组跑量 3–4 个。
- **Codex 是工头不是导演**（§8）：只做 L2 工程脚本、可查项自动校验、批处理、工程产物复核；不写 A/B 创作稿、不做中文审美、不参与 A/B 盲判。
- **多判不多写**（§9）：我写 → Gemini 判「需判断」类 → Codex 判「可查」类 → 不一致由用户裁。三方同时写只在两种时刻做：一次性校准判据（分歧点写回规则）、某关连续两次 FAIL 换一方出第二意见。
- 30 关逐关「谁写/谁判」见 `AGENT_TREE` §3；`WORKFLOW` 只定义 30 关「是什么」。

### 3.2 会话隔离与通信
- **通信只走文件**：上游 `status=通过` 的产物才可被下游读，不读对方思考过程；每关新上下文，交完就退；产物顶部 10 行 contract header；每关读入预算 ≤3 个文件；拆数量不拆职能（按集分批，不拆 B2–B6）。
- 复核会话**只喂**产物原文＋该关 checklist＋（判据需要的）素材原文；**不喂**推理过程、自评、旧草稿、历史对话、其它关卡产物。
- 盲判只做三件事：逐条 `PASS/FAIL/无法判定`、每条逐字引用产物原文、FAIL 写"缺什么"。禁止补写、改写、"接近算过"、凭印象打分。输出逐行格式，末尾 `共 N 条：PASS x / FAIL y / 无法判定 z`。
- 冲突：判据一致→记入状态表；不一致→用户裁并写一句理由→理由写回 checklist（checklist 升级的唯一途径）；复核报告存档 `plans/pilot_01/reviews/<关卡>_review_gemini.md`。

### 3.3 实际调用与落地文件
- 开场调用模板：`agy -p "$PROMPT" --output-format text --dangerously-skip-permissions`（`_ledger/生图会话_开场指令_v4_模板.md`；"总控填表"不喂会话）。⚠️ 见 §5 安全待裁。
- 项目树内执行痕迹：`_ledger/生图会话_开场指令*.md` **v1–v25**（含 v4 路由自判模板）、`_ledger/A3_EPnn_vN_独立盲判开场指令.md`（每集每版一份，如 EP01 v6 明写「Gemini 与 Codex 各用一份全新会话分别执行，结果互相对照，冲突由用户裁定」）、`_ledger/B0_盲审_开场指令.md`、`_ledger/reviews/`、`_ledger/生图路由账本.md`、`_ledger/生图会话_交接包_v1.md`、`_ledger/API_回退包_v1.md`。
- 生图路由四层门控（§6.2）：L1 开场不发凭据/脚本名/模型名 → L2 内置不可用时贴回原始报错全文、由 Gemini **常设授权自判**切 API（用户 12-21 18:28 裁定「有内置就用内置，没有就用 API」）→ L3 运行账本 `channel/model/batch/count/cost/reason` 硬阻断（`channel: api` 而 `reason` 空则不得进 `approved/`）→ L4 `agy usage`／Google 账单／内置张数三边对账。已实跑通过一次（12-21 18:59，B-20261221-04-API）。
- **三方独立总结实例**（可复用的"校准判据"范式）：`D:\漫剧\教学\编剧徐老师\_汇总\三方独立总结任务说明.md` 下，WorkBuddy／Codex(gpt-6.1-sol)／Gemini 对 46 篇文案**各自独立通读、互不参照**，出三份独立总结 + `三方对照与融入方案_v1.md`，以 Top 10 交集 9 条收敛核心，成果并入 `plans/A3A4_编剧技法附录_v2_徐老师工艺增补.md`；艺术判权仍归用户，Gemini／Codex 盲判只列核对结果与行号举证，不打分、不替用户作艺术结论。

### 3.4 首次实跑记录（2026-12-24 15:00，G 组两批）

用户要求「让 gemini 去调查一下 Openart…然后你们可以讨论一下怎么用这个月的积分」，构成本索引落地后的第一次三方口径实跑：

- **通道修复**：`agy mcp list` 虽显示 `openart` enabled，但 `~/.gemini/config/mcp_config.json` 只有 `url`，**agy CLI 不跑 IDE 的 OAuth PKCE**，故 `initialize` 返 `Unauthorized`；IDE 侧 `mcp_oauth_tokens.json` 的 openart token 已过期，改用 OpenArt CLI 自刷新凭据 `~/.openart/cli-credentials.json` 作 Bearer header（`agy mcp add --header … --type http`），44 个 MCP 工具加载成功。复用工具：`_ledger/_tools/agy_openart_mcp_refresh.py`（凭据不进项目树、不打印）。
- **权限口径（回应 §5 待裁项 ④）**：headless 模式 MCP 工具需 allow-rule，本轮一律用 `--settings '{"permissions":{"allow":["mcp(openart/*)","mcp(openart)"]}}'` 最小作用域放行，**未用** `--dangerously-skip-permissions`；v4 模板的 bypass 参数仍待统一裁定，但已证明只读调研不需要它。
- **通信只走文件**：两批指令／回报／反问／回应各成一份 `_ledger/_tools/G_OpenArt*.md`，总控重定向落盘；Gemini 会话本身不写项目文件；干净会话 → `agy -c -p` 延续讨论。
- **产出方 ≠ 复核方、多判不多写**：Gemini 用 MCP 出独立调研回报，总控用**另一条通道 OpenArt CLI**（`model list`／`model form`／`model cost`）独立复核可查项（58 模型、21/21 schema 硬互斥、5 档单价），再把异议与反问发回 Gemini 出第二轮回应；创作／艺术裁决仍归用户。
- **运行账本**：时间、命令、指令与回报 sha256、退出码、成本（0 积分／0 生成）全部记入 `A3_批量开工裁定与统一写稿口径_v1.md` §38。

---

## 4 工作流中有这部分内容吗

**有，但不在 `WORKFLOW_V1.0.md` 正文里，是"配套规范 + 散点引用 + 执行痕迹"三层。**

`WORKFLOW_V1.0.md` 全文只有 5 处相关：§4 注「旧资产是 Gemini 的产出」、§4 硬条件表、§6 **验收权移交阶梯**第三层「独立复核 Agent（不同模型、干净上下文、只拿产物和判据）」并写明「我写稿，Gemini 拿同一份 checklist 独立判，你只看两边不一致的地方」、§8 已确认决定 4「Gemini 的位置：先做独立复核」、§9 指向 `plans/REVIEW_PROTOCOL.md`、§10「`approved/` 唯一可被…复核 Agent 引用的位置」。**没有**多 Agent 分工、进程数、会话隔离、调用通道、Codex 边界、成本归属的章节；30 关的「写/判」归属表在 `AGENT_TREE` §3。

因此当前结构是：`WORKFLOW`（做什么／30 关／硬阻断）＋ `AGENT_TREE`（谁做谁判谁裁）＋ `REVIEW_PROTOCOL`（盲判怎么判）＋ `HANDOFF`（记忆）＋ `_ledger` 执行账本。四份里三份在项目树外，这是压缩后丢失的直接原因。

---

## 5 记录方式建议（待用户裁定，本轮不擅改已通过规范）

1. **最小做法（本文件即是）**：在项目树 `_ledger/` 放一份"入口索引 + 通道实测 + 用法摘要"，把外部规范路径、可执行 CLI、模板与账本锚定进来。零成本、不动 30 关。
2. **挂进流程**：在 `WORKFLOW_V1.0.md` 增 §12「多 Agent 协作接口」，只写"引用 `AGENT_TREE` §2/§3/§4 与 `REVIEW_PROTOCOL`"的接口约定＋铁律，不复制内容；或在每关 gate 增 `written_by` / `reviewed_by` / `arbitrated_by` 三字段（对应 §3 归属表），让 manifest 可机械查「产出方 ≠ 复核方」。
3. **归档级**：把 `AGENT_TREE_V1.0.md`、`REVIEW_PROTOCOL.md` 复制/移入 `00_全剧/approved/` 并纳入 `manifest.yaml`，从此随项目走。移动会改变既有引用路径，须先裁。

**待修／待裁项**：① Codex PATH 指向失效 hash 目录，是否修 PATH 或统一用绝对路径；② `AGENT_TREE` §6.1 的 `02_制作脚本/` 相对路径与实际旧树路径不符；③ `三方独立总结任务说明.md` 在 `_汇总/` 而非教学目录根；④ v4 模板的 `--dangerously-skip-permissions` 与 `CREATIVE_PIPELINE_V0.2` §6 禁止默认 `--dangerously-bypass-approvals-and-sandbox`、研究项 T03（workspace-write 沙箱／每次人工确认／只读 profile）如何统一，且每次 CLI 调用应写运行账本（时间、命令、输入/输出哈希、退出码、成本）。

---

## 6 本轮边界

仅查 PATH／读规范／新建本记录文件、台账登记一条。**未调用 `agy` 或 `codex` 生成任何内容，未花任何积分或额度，未改 `WORKFLOW_V1.0.md`、`AGENT_TREE_V1.0.md`、`REVIEW_PROTOCOL.md`、`manifest.yaml`、`资产/资产索引.yaml`、任何 `approved/`、任何 B/C/D 组草稿、任何音频或图像；EP01 D1 首帧仍挂起。**
