# Agent 编排 V0.1 — 离线设计与规则校验

与 `workflow/` 分离：workflow 定义影视数据的处理 DAG，orchestration 定义组织、授权、交接、审批与异常处理。

- L0 总控：面向用户，批准任务和重大变更、汇总与升级异常。
- L1 部门主管：分派直属 L2，核对产物和依赖，必要时请求总控。
- L2 专业 Agent：在批准任务内产出、审查；不能继续创建 Agent。
- L3 工具层：Skills/Python/ComfyUI/FFmpeg/API，非 Agent。当前全部未绑定运行器。
- 影视与研发分别维护角色和交接路径；ChatGPT/Codex/Gemini 是候选运行器，不等于部门或岗位。独立审查必须与作者分离。
- 目前串行一个活动任务；递归、跨级、同级调度禁止。通过实际调度试验后才提高到 2–3 并发。根到叶深度为2（合计三级 Agent）。
- 直接交接是共享产物引用与版本、哈希和审查决议，不是调用权限，也不自动启动接收者。只有全部必要输入通过验收、协调器分派后才能执行。
- 人审拒绝时不沿 DAG 反向自动循环；交总控开新任务/版本；unknown 先人工核对。只汇报状态和引用，不必回传长正文。
- 机器校验只覆盖元数据和静态规则；不验证实际文件存在、哈希内容、用户身份、预算消耗或运行器隔离。不得用本模块作为真实授权系统。

## 文件
`hierarchy.json` + `agent_registry.json` 管理角色/层级；`routing_rules.json` 表示有向产物路由；`permissions.json` 授权；`execution_policy.json` 表示限制；`handoff.schema.json` 定义引用协议。`validate.py` 校验静态结构、直接调用和交接。JSON 选择是为 Python 标准库可读、无需 YAML 依赖。

测试（仓库根）：`python3 -m unittest discover -s tests -v`。
