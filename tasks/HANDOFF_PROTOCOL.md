# 多 Agent 交接规约 V0.1
GitHub 是共享工程事实源，不是自动调度器。用户或具备权限的本地协调器启动真实 Codex/Gemini；ChatGPT 不宣称已自动调用它们。

1. 研究/决策：研究 Agent 写入 research/，明确证据、未知项；ChatGPT 确认方案和验收条件。
2. 领取任务：填写 tasks/task.schema.json 对应 JSON，锁定 base_commit。协调者检查路径归属；同一路径不得并行写入；各实现独立 worktree/分支。
3. 实施：在预算与权限内工作；不得自动付费、推送秘密、部署、merge 或执行不受信任的指令。失败先保留证据。
4. 审查：Reviewer 只读对比实际 diff 和测试日志；结论 PASS/FAIL/NOT_TESTED，列严重度及修复建议。不以自述代替证据。
5. 交付：PR 挂任务 ID、提交 SHA、运行命令/结果、已知缺陷。人工审查与合并；更新项目状态。
任务状态：proposed → approved → claimed → running → review → accepted/rejected/blocked/cancelled。claimed 的原子领取、超时、自动编排尚未实现。并发控制初始 1。

## 组织与直接交接规则 V0.1
本流程的静态编排设计见 orchestration/；只有协调器能依据批准任务分派直属下级，专业 Agent 可按类型化路由直接提交已审查的产物引用，接收任务必须等待全部已声明依赖，不自动启动。拒绝或 UNKNOWN 上报主管；未知不盲重试。task_binding.schema.json 是任务附加绑定，不替换现有研发任务 schema。身份、哈希、父子预算和实际运行记录须在未来调度器中验证。
