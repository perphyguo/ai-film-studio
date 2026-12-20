# AI Film Studio · 漫剧工业化生产系统

面向 AI 漫剧的导演设计、可追溯生产工作流及多 Agent 协作工程。

当前阶段：09A 通用节点图底层原型；用户已决定暂不迁入《西厢记》V0.2，示例为独立虚构测试图。

## 工程目录
- director/：通用导演系统设计与入口
- workflow/：节点图后端及独立样例
- schemas/：数据契约
- productions/：实际项目预留
- research/：技术选型与研究资料
- tasks/：任务书、交接规范及任务 schema
- tests/：验证与回归测试
- docs/：工程进度与证据
- skills/：共享导演技能快照
- .codex/agents/、.gemini/：协作入口说明（实际 CLI 集成待验证）

先读 AGENTS.md、docs/PROJECT_STATUS.md、tasks/PHASE09_GENERAL.md。
运行初版校验测试：`python3 -m unittest discover -s tests -v`。
禁止提交凭证、模型权重和大型媒体；真实生成未启用。

Agent 编排另见 `orchestration/`（静态层级、岗位、路由、权限、预算约束与交接校验）及 `docs/AGENT_ARCHITECTURE_V01.md`。真实 Agent 调度尚未启用。
