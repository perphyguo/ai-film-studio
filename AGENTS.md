# AI Film Studio 协作规范
- 先阅读 README.md、docs/PROJECT_STATUS.md、tasks/PHASE09_GENERAL.md 及当前任务书。以仓库版本为准，不依赖聊天历史。
- 用户决定暂不迁移《西厢记》V0.2；不得上传其源文本、生产数据或专用 compiler。阶段09使用独立虚构 fixture。
- ChatGPT 研究/架构/验收；Codex 实施；Gemini 可独立审查。具体角色以批准任务为准，不假定跨产品自动调用。
- 按 tasks/HANDOFF_PROTOCOL.md 固定 base、路径、验收；独立分支/worktree；提交 PR 附真实 diff 和测试日志，不自动合并。
- 接口变更同步 schema、文档及测试，保留来源与版本。不得声称未验证的运行通过。
- 不提交密钥、模型权重或大型媒体；不调用付费服务、不向公网暴露未认证端口。生产模式保持禁用。
- 导演节点图是流程编排而非 ComfyUI 推理图；2.5D 不是当前 MVP 必需功能。
