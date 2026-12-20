# 阶段09 工作流
09A 初版：`backend/graph.py` 是离线 DAG 校验与类型注册的试验实现；`examples` 为独立虚构样例。定义与布局完全分开。没有外部模型、生成任务或资产上传。节点名称不代表实际导演功能已执行。

从仓库根运行：
```sh
python3 -m unittest discover -s tests -v
```

后续按 tasks/PHASE09_GENERAL.md 完成 React Flow 前端、FastAPI/SQLite 模拟执行器、审批及持久化。当前代码不包含 HTTP API；生产 run_policy 恒阻断，模拟也未实现。不存在生产级安全验收。
