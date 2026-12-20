# 多 Agent 研发协作：技术研究与试验方案 V0.1
2026-12-20。公开文档核查；未安装候选软件，未调用用户模型账户，未验证本地电脑。目标是 ChatGPT 设计、Codex 实施、Gemini 研究/审查，尽量沿用既有订阅；应用到漫剧及未来 Atlas 等项目。

## 1. 两个不同问题
A. 研发层：调度实际编程 CLI，在同一个 Git 仓库内用独立分支和 worktree，传递任务、报告、测试与审核。B. 影视产品层：导演 IR 与 Agent/Skill/ComfyUI 节点编排。此次只研究 A；不要把外部通用编程调度器误作影院生产内核，不影响阶段09导演画布技术路线。

## 2. 候选比较（定性，文档证据，不是运行测试）
| 项目 | Codex/Gemini | 任务调度方式 | 状态及交接 | 研究结论 |
|---|---|---|---|---|
| Vibe Kanban | 两者官方支持 | UI 管理独立 workspace；本地 MCP 可启动/创建 session/查询 | Git worktree、diff、执行记录；issue/组织/项目需要自托管 server | 首选安装验证；成熟度相对高，适合半自动起步 |
| Armada | 官方有 Codex、Gemini、Antigravity runtime | MCP dispatch，parentKey 依赖、并行、角色与 pipeline，可指定 runtime | branch/worktree/log/attempt；ownedPaths 声明不能代替沙箱 | 自动化第二候选；Windows 默认曾用绕过审批与沙箱，必须关闭，审查真实参数 |
| TaskBrew | Codex 内建；Gemini 能否开箱使用未证实 | PM→Architect→Coder→Verifier；共享任务板轮询与路由 | SQLite、事件、YAML role/provider、plugin、自动验收/合并 | 借鉴角色状态机；Gemini 适配需复核，默认合并风险 |
| AGTX | 文档列两者 | tmux + phase/skill/文件产物触发，支持循环 | Git worktree、研究/计划/实现/审查产物 | 借鉴规格驱动，文件存在不等于质量通过，终端提示自动应答需禁用审核相关规则 |
| dmux | 跨 CLI 并行 | tmux pane、worktree、分支管理 | 人工检查与 merge/cleanup | 最轻量备用；不作为跨 Agent 任务依赖权威 |
| Microsoft Conductor | 文档列 Copilot/Claude 等，未核实接 Codex/Gemini | YAML 确定性条件路由 | Git 版本化流程 | 借鉴不消耗模型做固定调度的思路，暂不采用 |

## 3. 核心发现：通过本地 MCP 调度真实编程会话
Vibe Kanban 官方 MCP文档列 start_workspace(name, executor, repositories, prompt...), create_session, list_sessions, run_session_prompt, get_execution；Codex 和 Gemini 均在 executor 名单内。工作区/会话/仓库工具可本地运行；组织/项目/issue 依赖自托管 cloud server。即便不开独立 Kanban server，也可先验证本地调度。它本身不应被当成自动 DAG/审批引擎，也不能假定所有 Agent 的工具审批都由 UI 提供。
Armada 官方文档有 Codex as Orchestrator：MCP stdio 或 HTTP，本地运行服务；dispatch 的 parentKey、ownedPaths、captainTarget 可表达依赖与模型分工。文档同时写明 Windows captain 默认为 dangerously-bypass-approvals-and-sandbox，故不允许按默认直接运行真实 repo。关闭自动批准，核实实际执行参数和目录限制，手动合并。MCP 安装会修改用户 CLI 配置及 AGENTS.md，必须先 dry run 或手动配置、不要覆盖现有技能配置。
ChatGPT 网页无法直接访问 WSL localhost。OpenAI 官方帮助中心截至本次查询将自定义 MCP 完整连接列为 Business/Enterprise/Edu，并支持 HTTPS/Secure MCP Tunnel（适用工作区）；不能假设个人 Plus 已具备该能力。保持本地调度器不暴露公网，首选本地 Codex 作为协调器，ChatGPT 通过安全文件/授权 GitHub issue 交接；如未来具备受支持的安全远程连接，再核验网页启动与查询能力。不建议仅为试验升级会员。
Codex CLI 官方 codex exec 可用已有认证、JSONL；gemini -p --output-format json 支持非交互。账号额度、地区、实际模型访问及使用政策以登录环境为准；同时启动 N 个实例也可能争用同一额度。登录凭据不复制进仓库、配置示例、日志或聊天。所有试验在本地用户自己的 WSL 中，非 ChatGPT 云端容器。

## 4. 建议最终架构
用户与 ChatGPT 研究 → 可审查任务书 → 本地协调 Agent/MCP → workspace/任务分派 → Codex 实现，Gemini 独立审查 → 测试与人工合并 → 记录阶段成果回传。
阶段间使用规范化文件：task_id、目标、依赖、允许修改路径、base commit、输入文件哈希、验收条件、预算及超时、输出路径。审查基于实际 commit diff + 实际测试，而非开发 Agent 自述。
每个 Agent 单独 worktree，task 固定 base/commit；禁止两并行任务拥有同一修改路径。worktree 不是安全沙箱；使用最小权限与独立测试目录；不自动 push/merge/删除文件。审批与预算由人控制。超时/取消/错误或提交回执不明停止，保留日志，检查现有任务后决定新尝试。最大并发先 1，成功后2；角色数不是并发数。
GitHub 可作为共享源代码和任务入口，但现阶段不要求远程仓库；单机 Git 即可起步。之后如采用轮询 issue，也需白名单项目/标签、人工批准、原子领取与防重复、验收后手动开PR，不能默认为 GitHub 评论即可信命令。

## 5. 分阶段实测计划（用户本机/独立试验目录；尚未执行）
S0 只读：wsl、git、node/npm、codex、gemini 版本与登录状态。确认可以合法使用各账号、实际额度与支持模型；先不要安装/调度任何正式项目。
S1 建立小型本地 Git 仓库（无敏感信息）：sum(a,b) 示例、测试、README；commit 基线。用单个 Codex CLI 完成只读报告、Gemini CLI 独立验证。记录实际进程退出码、模型回复、耗用、认证方式（不含凭证）。声称通过必须有测试日志。
S2 安装已审查固定版本 Vibe Kanban（官方 npx vibe-kanban 为参考，实际锁定版本）；workspace 分配给 Codex 修改独立示例文件，Gemini 只读审查具体 commit；核对 worktree 隔离、UI diff、任务最终状态与手动合并。先不接 MCP、不开远程 server。
S3 本地 MCP：仅向试验协调 CLI 添加 Vibe Kanban stdio（合适受支持版本）。验证 list repos → start_workspace → get_execution → run_session_prompt；暂停或取消任务；确认重启后工作区及日志可追踪。禁止连接公网，未核验账号不调度。
S4 Armada 独立试验：安装版本前先查许可、依赖、命令和 sandbox；关闭 auto-approve 和 auto merge/push，对现有 CLI 配置与 AGENTS.md 备份，不全局一键覆写。使用两个无重叠 ownedPaths 任务与一个依赖任务，分别验证真实隔离、依赖触发、失败阻断、取消及限额。若项目无法提供充分的安全和预算控制，保持 Vibe Kanban 半自动。
S5 仅在人审通过后，使用漫剧 V0.2 的独立副本跑阶段09A（基线、数据契约），保留原 ZIP。Codex 实装 + Gemini 审查，禁止真实生成及图像/影片上传，9个旧测试全过，25镜/11节拍/224秒不变，真实请求0/6。再考虑09B及其他项目。
验收 A1 两家 CLI 认证和实际执行；A2 任务状态、退出码和真实日志；A3 worktree/分支隔离且不影响主分支；A4 任务依赖、失败阻断、无自动盲重试；A5 审查实际 diff 与测试；A6 重启/取消/预算上限（缺原生能力需明确外部控制，不冒称通过）；A7 人工合并、无秘密泄露。每条 PASS/FAIL/NOT TESTED。

## 6. 结论与资料
优先 Vibe Kanban 验证实际可用性，再用 Armada 测试完整自动编排；研究 TaskBrew/AGTX 但不同时安装六套平台，不自研管理系统。当前无需改原导演系统，所有模型调用/安装留待本机验证。
- Vibe Kanban https://github.com/BloopAI/vibe-kanban ; https://github.com/BloopAI/vibe-kanban/blob/main/docs/integrations/vibe-kanban-mcp-server.mdx ; https://github.com/BloopAI/vibe-kanban/blob/main/docs/core-features/monitoring-task-execution.mdx
- Armada https://github.com/jchristn/Armada/blob/main/docs/CODEX_AS_ORCHESTRATOR.md ; https://github.com/jchristn/Armada/blob/main/docs/CAPTAINS.md
- TaskBrew https://github.com/nikhilch98/taskbrew
- AGTX https://github.com/thereal4th/AGTX ; dmux https://github.com/standardagents/dmux
- Conductor https://github.com/microsoft/conductor
- Codex https://learn.chatgpt.com/docs/non-interactive-mode ; https://learn.chatgpt.com/docs/cli/reference
- Gemini https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/headless.md ; https://github.com/google-gemini/gemini-cli/blob/main/docs/get-started/authentication.mdx
- ChatGPT 自定义 MCP https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt
