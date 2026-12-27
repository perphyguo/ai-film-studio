# AI Film Studio · 漫剧工业化生产系统

面向 AI 漫剧的导演设计、可追溯生产工作流及多 Agent 协作工程。

首个验证项目：《西厢记》楔子。当前状态：仓库初始化，历史导演系统与生产材料尚待迁移和验收，不代表生产闭环已跑通。

## 工程目录

- `director/`：导演系统逻辑与接口
- `workflow/`：生产工作流及节点画布
- `schemas/`：跨模块数据契约
- `productions/xixiangji/`：《西厢记》项目数据
- `research/`：技术研究与选型
- `tasks/`：任务书与交接
- `tests/`：验证与回归测试
- `docs/`：工程文档与决策记录
- `skills/`：共享技能定义
- `.codex/agents/`、`.gemini/`：各工具的协作配置（待验证与补充）

首先阅读 `AGENTS.md`，再按任务书开展开发。保留来源与审计记录；禁止提交密钥、模型权重或大型媒体文件。

## 《西厢记》21 集工作流文本镜像与已固化方法

- `workflow-mirror/`：本地 21 集工作流全量文本镜像（937 个文件，按原目录 1:1 保留，含各阶段文稿、账本、开场指令、盲判、调研与工具脚本；`MANIFEST.sha256` 逐文件校验；总览见 `workflow-mirror/README.md` 与 `docs/WORKFLOW_MIRROR_INDEX.md`）。不含媒体、依赖包与凭据。
- `docs/scene-consistency/`：EP01 S01 场景一致性 SOP（单权威锚 + Gate 0 + 星型锚 + ≤3 图 + 纯裁切参考 + 双硬锁 + 通道纪律与账本）。
- `research/audio/minimax-h3-native-audio/`：MiniMax-H3 原生音频官方口径、提示词写法与公开案例。
