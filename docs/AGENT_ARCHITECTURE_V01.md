# AI Film Studio · Agent 组织与编排设计 V0.1

状态：用户已批准将调用层级及顺序写入 GitHub。此版本是可校验设计，不是已启动的 Agent 集群。

## 两条独立的有向图

1. 管理层级（谁可分派谁）：人类 → L0 studio_manager → L1 部门主管 → L2 专业执行 Agent。L3 是工具，不算 Agent。调用只允许直属下级，禁止跨级、同级、叶子递归及循环。
2. 业务依赖（谁将产物交给谁）：同业务域中的专业 Agent 按类型化引用直接传递产物。一个节点可能需要多个上游；协调器查齐已审查的依赖才启动。数据路由不意味着执行授权，接收方也不能据此调用其他 Agent。

## 组织架构

| 层 | 角色 | 职责 |
|---|---|---|
| 人类 | 用户/制片人 | 创作与预算决策、批准真实生产与合并 |
| L0 | studio_manager（总控） | 接收用户意图、建立任务、调度部门、向用户汇报 |
| L1 | 文学、导演、美术、声音、制片、后期、独立影视质检 | 负责各部门影视产物 |
| L1 | 研究、工程、独立研发审查 | 负责系统研发，不直接执行影视生产 |
| L2 | 17 个专业岗位 | 产出、审查、交接；不分派子 Agent |
| 工具层 | Skills、Python、FFmpeg、ComfyUI、API | 非 Agent；本版本没有执行适配器 |

全部28个岗位是角色配置，不代表28个实例或账号。初始活动 Agent 数 1；通过隔离、限额及恢复验证后才允许提高至 2–3。ChatGPT/Codex/Gemini 是潜在运行器，不能从岗位名推断实际运行平台。

## 影视依赖与顺序（默认模板，不限制未来合法分支）
```mermaid
flowchart TD
  writer --> beats
  beats --> performance
  beats --> blocking
  performance --> blocking
  blocking --> camera
  beats --> storyboard
  performance --> storyboard
  blocking --> storyboard
  camera --> storyboard
  storyboard --> asset
  storyboard --> audio
  storyboard --> preflight
  asset --> preflight
  audio --> preflight
  preflight --> generation
  generation --> qc
  qc --> editor
  editor --> final_review
```
所有边的类型和范围见 routing_rules.json；preflight 只规划或模拟，真实生成始终禁用。

## 研发依赖
researcher → architect → implementer → reviewer；审查人与作者独立。失败反馈上报工程主管 → 总控；创建新版本任务，而不是在原图里添加无界自循环。

## 结果直接交给谁？
执行者把产物保存到约定 Git/Artifact Store 路径，形成版本、类型、SHA-256、范围引用；通过独立审核后，按路由将引用及结论交给下一任务。主管收到状态、摘要、成本和异常，不默认复制整个产物。总控可按需读原文。
下游等待所有必要输入；拒绝或 UNKNOWN 阻断受影响任务并上报直属主管，必要时总控询问用户。任何编排器必须持久化 attempt、失败、依赖更新、审批及预算。批准对象必须定位到确切版本与哈希。

## 权限与执行边界
配置验证器可检查层级、直属分派、路径与类型、依赖及审查独立性；不启动任何外部程序。不提供身份认证、原子任务领取、worktree 隔离、父子预算累计、真实 artifact 字节验证、时间计量、队列恢复或外部调度。初始令牌上限30,000、每任务60分钟、最多2次尝试为待实测的模型上限；未知提交不自动重试。不得以配置文件代替真实安全边界。

## 接入阶段09
09B 画布首先显示工作流节点及状态；未来可叠加角色、主管、交接引用。节点布局不能改变管理关系或授权。09C 持久运行账本与调度必须重新验证上述约束。当前阶段只增加静态规则，原09A 不受影响，不上传《西厢记》。
