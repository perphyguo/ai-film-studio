# SCNet 50 卡时免费应用：云端控制能力 & MiniMax-H3 满血版部署可行性核验 v1

- 时间：2026-12-26 18:55–19:05（GMT+8）
- 触发：用户「听出来脚步声了 下面请你让scnet自己看看能否控制云端…我有一个50卡时免费应用 请你让scnet用这个服务器部署minimax 满血版 然后再生成一段同样的视频 生成好后 立刻关闭这个服务器。我知道这个光影智创的minimax好像不是满血版的 是吗」
- 批次：B-20261226-08｜台账 §89｜**0 生成 / 0 光豆 / 0 卡时 / 0 服务器启动**
- 原始回执：`_ledger/reviews/raw_research_20261226_scnet_dcu/`（12 份 SCNet CLI 实时回执）
- **重要口径校正（见第六节，用户选择选项 2 后追加核验）**：v1 第 4 条「未见海光 DCU BW/DTK 26.04 的 H3 官方适配」有误——海光已做 Day0 适配，且 SCNet 平台已有 `developer.sourcefind.cn/codes/modelzoo/minimax-h3` 的 DTK 26.04 + SGLang 定制镜像与配方。真正硬阻断是 **20091 队列未激活（平台侧）**，不是软件栈不兼容。

## 一、结论先行

1. **SCNet 确实能"看见并控制"云端**：SCNet CLI 经 live Electron main RPC（pid 9968）暴露 558 项能力，含完整的 HPC 控制面（`hpc.clusters.list` / `hpc.apps.*` / `hpc.jobs.*` / `hpc.desktops.*` / `hpc.terminal.*` / `hpc.files.*` / `hpc.transfers.*`）。本次只读核验全部成功，实时读到了用户截图中的订单、集群、资源、登录节点与存储配额。
2. **但当前无法借该资源部署 MiniMax-H3**：华中一区【D003】在 SCNet 侧**队列为空**（4 个独立接口一致返回空），BASE 基础模板在该集群**未申请**（`isApplied: false`），且合约 `clusterDefaults` 不含 20091；因此无法提交作业、无法起桌面、也谈不上"部署后关闭"。当前运行作业 0、运行云桌面 0、VNC 会话 0，**没有任何服务器处于开启状态，无需关闭，也未消耗任何卡时**。
3. **"光影智创不是满血版"这一猜测不成立**：超算互联网 AI 社区官方发布稿与多家独立报道均明确写"基于 MiniMax-H3 满血版搭建 / 支持 MiniMax-H3 满血版"，768P 是 H3-Base 原生默认短边 768px 的档位，不是缩水版。真正未开源的是 **H3-Context-IR** 与 **H3-Regenerate-2K**（2K 再生成）两个模块；自己部署开源权重只能得到 **H3-Base 768P**，反而比光影智创"更不满血"（除非再调 MiniMax 官方 API）。
4. 此外，50 卡时资源是**海光 DCU（异构加速卡 BW，DTK 26.04）**，非 NVIDIA CUDA；未见 MiniMax-H3 对该 DCU 的官方适配（已公开的国产芯片适配为昇腾 910A、摩尔线程），工程可行性与 50 卡时预算均不支持稳妥完成"下载权重 → 移植推理栈 → 出 10 s 视频"。

## 二、订单与资源实测（SCNet CLI 实时回执）

| 项目 | 实测值 | 来源 |
|---|---|---|
| 订单号 | `2136777058514534400`（TRIAL / ACTIVE / PAID，2026-12-26 18:52:04，¥0.00，有效期至 2027-12-26） | `orders.get` |
| 商品 | `AI计算-异构加速卡BW-1`；`goodsResourceType: dcu`；`unit: 卡*时`；`purchaseAmount: 50`；`trialCount: 50`；`trialDay: 30`；`isResourcePackage: true`；`scheduler: K8S` | `orders.get` |
| 集群 | `20091` 华中一区【D003】（原A区），账号用户 `acni2kggll`，`underMaintenance: false`，`dcvDisabled: true`，`vncAvailable: true` | `hpc.clusters.list` |
| 硬件规格 | 2×64C（128 核）、512 GB 内存、单节点 8×异构加速卡 BW（单卡 64 GB HBM）、DTK 26.04、400 Gb 网络、单作业最长 72 h、`maxNum: 8` | `resources.list` |
| 登录节点 | `zz-login01..04:22`，`eshell` / `ssh` 均 available | `hpc.terminal.targets` |
| 存储配额 | `/work1/share/acni2kggll` 400 GB、`/public/share/acni2kggll` 50 GB、`/public/home/acni2kggll` 50 GB（均已用 0 GB） | `hpc.files.storage` |
| 运行态 | 作业 0（`hpc.jobs.list scope=all`）、云桌面 0（`hpc.desktops.list scope=running`）、VNC existingSessions `[]` | 三份回执 |

## 三、部署阻断证据（四路交叉一致）

- `hpc.jobs.catalog(clusterId=20091)` → `apps: ["LINUXDESKTOP","BASE"]`, **`queues: []`**
- `hpc.apps.queues(clusterId=20091)` / `(appId=1000000)` → `items: []`
- `hpc.terminal.queues(clusterId=20091)` → `queues: []`
- `hpc.apps.resources-queues(clusterIds=["20091"], resourceName="AI计算-异构加速卡BW-1")` → `items: []`, `quotas: {}`
- `hpc.apps.apply.check(applicationId=1000000, clusterId=20091)` → `isApplied: false`
- `hpc.apps.contract(appId=1000000, clusterId=20091)` → `clusterDefaults` 仅含 `"0"` 与 `"11250"`，**无 `"20091"`**

→ 即 SCNet 具备 HPC 控制通道，但该免费试用包在客户端侧**尚无可提交队列**，不能安全地发起部署作业；未尝试猜测队列名强行提交，以免误扣 50 卡时。

## 四、为什么自部署也拿不到"更满血"的 MiniMax-H3

官方开源公告（minimax.cn / minimax.io / HF `MiniMaxAI/MiniMax-H3`，2026-08-03）核实：

- 完整 H3 系统 = **H3-Context-IR**（多模态指令理解与改写，**不开源，仅 API**）＋ **H3-Base**（FL2VA / Ref2VA 两个 768P 检查点，**BF16、33B Omni Transformer + Qwen3-VL-32B 文本编码器**，开源）＋ **H3-Regenerate-2K**（2K 上下文再生成，**未开源，仅 API**）。
- 本地部署 H3-Base 只输出 768P / 24 fps / 32 kHz 立体声；2K 必须把本地输出回传 MiniMax 官方 API。
- 社区量化（Comfy-Org INT8 + NVFP4/AWQ）可在消费级 CUDA 显卡 + CPU offload 跑，官方国产芯片适配新闻为**昇腾 910A**（成都智算中心 2026-08-12）与摩尔线程；**未检索到海光 DCU BW / DTK 26.04 的官方 H3 适配**。
- 全精度仓库约 498 GB，400 GB 共享配额不足以容纳全量权重；计算节点能否直连 HF/ModelScope 下载数十至数百 GB 权重未经证实；50 卡时（1 卡 50 h / 8 卡 6.25 h 墙钟）在移植推理栈后未必剩余足够预算出片。

**光影智创口径核对**（SCiNet 官方公众号发布稿、pconline、chinaz、百度百科一致）：
> 「基于 MiniMax-H3 满血版模型搭建」「支持 MiniMax-H3 满血版」「可依据参考图生成最长 15 秒 768P 视频」「H3 提示词优化已启用」「每日 3 个免费视频」

因此：光影智创是**满血版 H3-Base + 官方提示词优化**，输出档位锁 768P；我们此前五轮 LumaCraft 实测得到的「100–200 Hz 闷响可补、60–100 Hz 沉底与长余振缺失」结论，来自该 768P 通道。没有公开证据表明 2K 再生成或 Context-IR 能补上 60–100 Hz 沉底，正片仍应走后期独立铺脚步/低频层。

## 五、零越权与后续待选（均需用户明确批准）

- 本次仅执行只读查询 + 归档回执 + 写本核验文档与台账；**未提交任何作业、未生成视频、未启动/关闭服务器、未消耗光豆或卡时**；未改 `approved/`、`shots/`、D1/D2/D3、B0、两锁、manifest。
- 待用户选择（不擅自执行）：
  1. **沿用光影智创（满血版、768P、免费额度）**以同一 v2 三段式提示词再跑一版做方差对比；
  2. **坚持 DCU 自部署**：先在 SCNet 网页控制台激活 20091 队列 / 给 BASE 应用申请权限，再做 H3-Base FL2VA INT8 的 DTK 移植评估（预期仅 768P、耗时与卡时风险高）；
  3. **改用 SCNet MaaS 平台视频模型**（Seedance 2.5 / Seedance 2.0 / Wan2.7）做跨模型对照（非 MiniMax，按 token/秒计费）。


## 六、选项 2 执行记录与口径校正（2026-12-26 19:07–19:16，用户回复「2」）

### 6.1 已执行的队列/权限激活动作
1. `hpc.apps.apply.submit`（applicationId `1000000` BASE、clusterId `20091`、industry `AI`）→ `status: submitted`, **`applyId: 1123691301661835264`**；随后 `hpc.apps.apply.check` → `isApplied: true`。
2. `hpc.apps.subscribe`（appId `1000000`, type `subscribe`, clusterIds `["20091"]`）→ `subscribed: true`。
3. 复查 `hpc.jobs.catalog` / `hpc.apps.queues` / `hpc.terminal.queues` → **20091 仍 `queues: []`**。
4. 试探提交极短探针作业（`queue: "hx1hdnormal01"`, `dcu: 1`, `wallTime: 00:05:00`, `sleep 10`）→ 平台拒绝：**「指定的 SCNet 队列在所选集群中不可用，本次作业尚未提交」**，0 卡时消耗。

### 6.2 登录节点环境实测（zz-login01，不耗卡时，终端已关闭）
- `sinfo`（默认可见分区）**为空**；`sinfo -a` 可见全集群分区（`hx1hdnormal01`、`hx1hdexclu07` 等），但本账号无可用 association。
- `module avail`：`compiler/dtk/26.04`、`26.10`、`25.04.x`、`app/rccl/dtk-25.04/26.01.1`、`apps/apptainer/1.3.4`、`anaconda3/2023.09`、`gcc/13.3.0` 均在。
- `curl -I https://modelscope.cn` 返回 200 → 登录节点可直连 ModelScope，权重下载链路可行。
- 对照集群：`11250` 华东一区【昆山】有两个启用队列（`Agent2` CPU、`kshdtest01` 16GB DCU×4，114 空闲卡/372 排队），且具备 64GB DCU 资源（`hgk100_ainormal` 8 卡 + 1024 GB 内存）；`20094` 无资源。

### 6.3 口径校正：DCU 侧已有 H3 适配（推翻 v1 第 4 条）
检索到两类直接证据：
- 海光信息「MiniMax H3 正式开源，海光 DCU 同步完成 Day0 适配」：全链路（多模态编码、上下文融合、音视频联合解码）已在海光 DCU 跑通，配合开箱即用部署方案。
- SCNet ModelZoo `developer.sourcefind.cn/codes/modelzoo/minimax-h3`：环境 `DTK 26.04 + Python 3.10.12 + SGLang 0.0.0.dev0 + sglang-kernel 0.4.4 + Transformers 5.6.0`，**仅支持定制镜像 `harbor.sourcefind.cn:5443/dcu/admin/base/custom:sglang-ubuntu22.04-dtk26.04-py3.10-20260731-MiniMax-H3`**；模型 `MiniMax-H3 135B BF16`、**支持 BW1100、最低 1 卡**（FP8 仅 BW1100/BW1101 支持）；SGLang `serve --model-type diffusion` 提供 t2va/fl2va/ref2va 三个已验证任务，并声明「DCU 与 GPU 精度一致」。
- 官方 local-deploy 文档另有 SGLang（8×B200 基线；4×H200 5s T2VA 平均 75.10 s）、vLLM-Omni 社区配方（每分区约 135 GiB、双卡卸载需 ≥200 GiB 主机内存）与 ComfyUI INT8/NVFP4 路径（单卡 ~18 GB 显存 + CPU 卸载，属近似量化）。

**修正后的可行性结论**：软件栈**不是**不可行，平台侧已经给出 DCU 定制镜像与 SGLang 配方；当前唯一硬阻断是 **20091 试用包的 Slurm/K8S 队列未由平台侧激活**（客户端已提交 BASE 申请与订阅，仍无法提交任何作业）。此外需注意：本机 64 GB/卡 + 512 GB 主机内存，走 BF16 常驻或分卡并行可能不足，大概率需参考官方 consumer/offload 路径（INT8 近似量化 + 逐层卸载）+ ~108–135 GiB 单分区权重下载，10 s 生成在 50 卡时内完成存在时间风险；且本地开源权重仍为 768P H3-Base，不含 Context-IR 与 2K 再生成。

### 6.4 待平台侧动作（用户可操作）
在 SCNet 网页控制台/在线客服确认：50 卡时免费试用包（`20091`，`128C-512G-8*BW-K8S-1`）对应的**可提交计算队列何时生效**，或确认该试用包是否需要先绑定具体资源组/提交工单开通。队列激活后，可按上述定制镜像 + ModelZoo 配方部署 H3-Base FL2VA 并复跑 v2 同一提示词，完成后立即 `hpc.jobs.cancel` / `hpc.desktops.delete` 关闭。

零越权复核：选项 2 全程 0 生成、0 光豆、0 卡时；仅提交 BASE 使用申请与订阅（reversible/destructive 元数据层）、开/关一次登录终端；未改 `approved/`、`shots/`、D1/D2/D3、B0、两锁、manifest。


## 七、对应 SCNet 网页清单（2026-12-26 19:20 整理核验）

### A. 50 卡时试用 / 20091 队列开通与控制台
| 用途 | 网址 |
|---|---|
| 算力市场（试用专区 > 华中一区 > `AI计算-异构加速卡BW-1`「立即获取」） | https://www.scnet.cn/ui/mall |
| 控制台（登录后在「费用 > 订单管理」查订单 `2136777058514534400`；另含命令行 E-Shell、文件管理 E-File） | https://www.scnet.cn/ui/console/index.html |
| 平台基础使用（官方「申请华中一区试用资源」+ E-Shell `sinfo`/`sbatch`/`scancel` + E-File 指引） | https://www.scnet.cn/help/docs/mainsite/bw-core-node/platform-basic-usage/index.html |
| 订单管理帮助（控制台 > 费用 > 订单管理 > 点订单号看详情） | https://www.scnet.cn/help/docs/mainsite/console/bill/order/index.html |
| 帮助手册总入口（含「快速获取计算资源」「提交作业」） | https://www.scnet.cn/help/docs/mainsite |
| 快速体验 / 免费试用资源说明 | https://www1.scnet.cn/help/docs/mainsite/activity/invite/quick-test |

### B. 光影智创与 MiniMax-H3 / DCU 部署配方
| 用途 | 网址 |
|---|---|
| 光影智创 LumaCraft 官方使用指南（明确写「支持 MiniMax-H3 满血版」、每日 300 光豆、最长 15 s 768P） | https://gitlab.scnet.cn:9002/space/openaimodels/LumaCraft |
| 光影智创产品入口（AI 社区 > 智能体广场「MiniMaxH3视频生成--光影智创」） | https://www.scnet.cn/ui/aihub/agent |
| SCNet AI 社区 MiniMax-H3 模型页（H3-Base FL2VA/Ref2VA、SGLang 部署、提示词指南） | https://www.scnet.cn/ui/aihub/models/MiniMax/MiniMax-H3 |
| ModelZoo MiniMax-H3 DCU 配方（DTK 26.04 + 定制 SGLang 镜像、支持 BW1100） | https://developer.sourcefind.cn/codes/modelzoo/minimax-h3 |

### C. 开放平台 API
| 用途 | 网址 |
|---|---|
| OpenAPI 2.0 文档首页 | https://www.scnet.cn/ac/openapi/doc/2.0/index.html |
| OpenAPI 快速入门（认证、授权区域、查询可访问队列、提交/删除作业） | https://www.scnet.cn/ac/openapi/doc/2.0/api/tutorials.html |

注：控制台内订单详情与在线客服/工单为登录后动态路由，需从 https://www.scnet.cn/ui/console/index.html 进入「费用 > 订单管理」及页面右下「客服咨询」；未臆造具体 hash 路由。
