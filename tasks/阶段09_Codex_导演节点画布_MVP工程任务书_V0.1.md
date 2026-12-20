# Codex 工程任务书：导演节点画布 MVP（V0.3-dev）
2026-12-20 | 任务提案 | 基于西厢记 V0.2，需用户交给 Codex 执行。本文件不声称已分派或已实现。

## 基线输入
- 西厢记_导演系统整合升级_MVP_V0.2.zip（Library: libfile_109ade43e3588191987419efad8ce365）。
- 西厢记_V0.2_独立复跑与前置检查.md（Library: libfile_a0fb421ddffc8191984f205ad3455c2e）。
- 同阶段技术选型与架构文档。若本地/仓库已有更新版本，先报告 HEAD、文件哈希和差异；不要覆盖。
- 解包到新的开发目录/独立 Git 分支，先跑 python director.py 和 python -m unittest discover -s tests -v，预期25镜/11节拍/224秒，MVP首3镜6段25秒，9项旧测试通过，真实生产0/6。失败停止并给出日志。
- 本任务只做可视化工作流的本地 MVP；不得执行真实付费生成、上传原文/素材到外部服务、写入供应商密钥、打开公网未认证端口或改动原有源文件及技能。

## 交付目标
用 React + TypeScript + @xyflow/react 实现原创视觉风格的可连接工作流编辑器（不复制现有产品UI），Python 3.10+ / FastAPI + SQLite 为本地后端。先验证可安装版本，锁依赖。可以采用 Vite；不引入分布式任务平台。前端原型能真实拖拽、添加/删除、连接、拒绝非法连线、保存恢复、查看节点状态与错误、查看子图、运行模拟、显示真实生产阻断。不可仅用静态图片或假状态代替。

## 建议目录
legacy_v02/（只读副本），backend/（adapter、schemas、graph_validator、executor、ledger、tests），frontend/（canvas、node registry projection、inspector、state、tests），examples/（xixiangji workflow/布局），docs/（架构、API、限界和测试记录）。实际目录可微调但不要复制商业逻辑；在现有仓库遵守原结构。

## 数据契约（示意，需 JSON Schema/类型定义）
WorkflowDefinition:
- schema_version, workflow_id, revision, nodes[], edges[], outputs[]
- Node: id, kind, type_version, config, optional template_ref (id/version/content_hash)
- edge: id, kind=data|control, source_node, source_port, target_node, target_port
- 端口由服务端注册表定义（port id、schema/type version、direction、required、cardinality、scope）。
CanvasLayout: workflow_id, layout_revision, node_position, viewport, collapsed/group state。保存位置不能改变 workflow semantic hash。
ArtifactRef: id, version, sha256, media_type, schema_type/version, scope=simulation|production, safe relative URI。数据不内嵌大媒体。
Run: run_id, immutable semantic_hash, revision, scope, node_runs[], status, created_at。NodeRun: node_id, attempt, input_hashes, idempotency_key, status, outputs, error_code, provider_job_id?, timestamps, cost, approval refs；未知与失败明确区分。
Approval: id, reviewer, decision, scope, subject type/id/version/hash, dependency hashes, timestamp。模拟 reviewer 独立，不可晋级真实。审批认证正式版未完成，故 production 恒 blocked。任何图形删除/绕过均不能解除后端生成门。

## UI 功能
左侧节点库：输入/资产、Agent/Skill占位、Python、审批、预检、模拟生成、QC、子图、剪辑交接。中央工作区含搜索添加、拖拽、端口相连、缩放、小地图、删除连接、保存/打开。右侧查看结构化输入、参数、输出引用、运行状态、错误与依赖；底部或侧边事件记录。明确 Simulation / Production Blocked，不能用绿灯表示真实完成。初始示例从现有源数据生成，不硬编码假的镜头摘要。
只读子工作流可查看端口和返回上层（MVP）；Agent/Skill 真实调用未接入，显示 unsupported 或 mock，不假装工作。将状态与画布布局分离。视觉参考工业节点概念即可，勿复刻商业界面。

## API 建议（本地 127.0.0.1）
GET /api/node-types 注册类型
GET /api/workflows/{id} 取定义和布局
PUT /api/workflows/{id} 保存（基于 expected_revision，冲突409）
POST /api/workflows/validate 校验（即使绕开前端也生效）
POST /api/runs 创建独立模拟运行（production 明确 403/blocked，不产生提交）
GET /api/runs/{id} 查询、GET /api/runs/{id}/events/ 增量查询（MVP轮询即可）
POST /api/runs/{id}/approvals 仅模拟范围，核对等待状态、subject hash 与相应版本；不得改写正在执行的快照。
GET /api/projects/{id}/summary 读取旧 IR 及真实预检状态
错误返回：稳定 code、message、node_id/edge_id（可选）、details，不含密钥或完整系统路径。端点命名可调整但必须同步文档。

## 实现顺序（按阶段提交，独立验收）
09A 基线复跑、读取旧 IR 的适配层、数据契约与类型注册表。
09B 画布编辑、类型连线、循环检测、保存/重新打开、定义布局分离。
09C 后端执行器最小 DAG（首版串行）、SQLite 持久化节点和 attempt、暂停审批、失败/unknown阻断、只读子图。复用 V0.2 compile/preflight/模拟 Ledger 或薄适配；不进行真实 API 调用。
09D 西厢记首3镜演示、真实阻断、独立模拟闭环、测试与截图/录屏（实际运行）。
阶段10 另案：仙宫云与 ComfyUI 只读探测/认证/模板 API 适配；现阶段只保留 mock interface，不能宣称已接入。

## 验收清单（全部需要可复现证据）
T01 旧9项测试保持通过，原著及源文件哈希不变，25镜/11节拍/224秒不变，6段/25秒保持。
T02 UI 添加、拖动、删除、连线、缩放；刷新后恢复节点、连线、配置、布局。
T03 类型不匹配、未注册端口、缺少必填、重复单输入、循环均拒绝；UI/后端双测。
T04 只移动节点不会改变语义哈希、批准或创建任务；改配置会改变语义版本并使受影响下游缓存/批准失效。
T05 真实生产0/6，显示既有错误；任何删除或绕过 Approval/Preflight、伪造 scope 或直接 HTTP 请求的真实执行均拒绝，无外部 POST。
T06 模拟从等待审核到恢复；重启后正确恢复持久化等待状态（不假定生产审批已认证）。
T07 相同内容且不同临时路径不重复提交模拟任务；明确新版本/新尝试另记历史；UNKNOWN 不自动重试。
T08 模拟失败阻断相关下游而非全图虚假成功；错误节点可定位；旧版本留档。
T09 首三镜6条模拟任务可达 simulation-only 交接；所有模拟媒体与 QC 清楚标识，生成的仅为元数据，不假冒 MP4。
T10 上层可展示一个子工作流及其输入输出，不能把普通分组冒充执行能力。
T11 文件路径限定、不可任意执行代码、密钥不进 JSON、localhost 绑定，外部生成禁用。
T12 可从干净环境安装、启动和复跑；输出真实测试日志、依赖锁文件、启动/停止命令、已知缺陷及屏幕截图。
验收结果逐条标 PASS/FAIL/NOT IMPLEMENTED，并附证据；未完成不要补写虚假日志。前端测试工具按工程环境选择。
 
## 完成后交回
代码 Git commit/分支、变更摘要、README、API 和 schema、示例工作流/布局、测试命令与原始日志、UI 截图、已知缺陷、阶段10前置条件。不要合并主分支或发布线上环境，等待用户审查。建议在 ChatGPT 此对话提交结果，供独立验收。
