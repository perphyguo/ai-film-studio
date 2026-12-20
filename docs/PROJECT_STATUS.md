# 项目状态 2026-12-20

- 《西厢记》V0.2：按用户决定跳过迁移，未上传原文、镜头、生成结果、zip 或其专用 compiler。
- 两个导演 Skills 快照及技术选型、Agent 研发研究、阶段09历史任务书已整理。
- 现行阶段09：tasks/PHASE09_GENERAL.md；以虚构通用 fixture 替代《西厢记》。
- 09A：初版节点注册、定义/布局 schema、DAG 校验、语义哈希、禁止真实执行；11 个 Python 单测已运行通过（见 PHASE09A_TEST_LOG.txt）。尚无实际导演执行器、ArtifactRef/Run/Approval 完整契约。
- 09B/09C/09D：未实现；React Flow 依赖未安装或核实，未进行 UI、SQLite、生产接口验收。
- 多 Agent：交接规范、角色和任务 JSON schema 已建立；本地 Codex/Gemini 真正的 CLI/MCP 调度尚未验证、未启动。
- 下一步：Codex 领取 09B，实施节点 UI 与 API 设计；Gemini 只读审查。先本地验证再提交 PR，不自动合并。

- Agent 编排 V0.1：三层 Agent、28个岗位、21条静态产物路由已配置；22项离线单测通过；尚未实现实际调度、任务持久化、身份认证、父子预算累计与真实产物校验。后续依 tasks/ORCHESTRATION_RUNTIME_V01.md 试验。
