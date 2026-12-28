# 仙宫云 Open API 与 Gemini 历史操作方式核验 v1

> 核验日期：2026-12-27 10:15–10:25｜批次：B-20261227-02｜台账 §92
> 方式：与 Gemini CLI（`agy` 1.6.4，只读 plan 模式）沟通核实 ＋ 本项目文件与官方 API Playground 交叉核对。**0 开机 / 0 消费 / 0 实例变更 / 0 文件改动（除本留痕与账本）**。

## 一、结论（校正上一轮口径）

上一轮汇报「未确认：销毁实例的后端写入 API 路径」**不准确**。仙宫云确实提供公开 RESTful Open API，可直接部署/开机/销毁实例，不必点网页；但该 API 与网页内部接口 `api.xiangongyun.com/api/` 是两套东西，需要用户在控制台单独生成访问令牌。

此前 Gemini 操作仙宫云**确实是通过网页（浏览器自动化）**，没有使用 Open API；但Gemini 之外，本项目早期的生产脚本 `西厢记_红果漫剧/02_制作脚本/remote.py` 显示：实例开机后在网页点击 ComfyUI，再以 SSH/Paramiko 连入容器批量跑 ComfyUI 生成脚本（`batch_h3_*.py`）。也就是历史路径 = **网页开机/销毁 + SSH 进容器跑批**。

## 二、Open API 官方入口与鉴权

| 项 | 内容 |
|---|---|
| 帮助中心 API 目录 | https://www.xiangongyun.com/c/jaubp9 |
| 平台 API 文档页 | https://www.xiangongyun.com/a/API （容器公网访问端口地址 `https://<容器ID>-<端口号>.container.x-gpu.com`） |
| 开放 API Playground | https://api-playground.xiangongyun.com |
| Base URL | `https://api.xiangongyun.com` |
| 鉴权 | `Authorization: Bearer <访问令牌>`（标准 REST，GET/POST + JSON） |
| 令牌生成页 | https://www.xiangongyun.com/console/user/accesstoken （控制台「访问令牌」→ 新增令牌） |

## 三、18 个开放接口清单

### 实例 API（11）
| 方法与路径 | 用途 / 关键入参 |
|---|---|
| `GET /open/instances` | 获取实例列表 |
| `GET /open/instance/{id}` | 获取单个实例信息 |
| `GET /open/instance/{id}/images` | 获取实例储存的镜像 |
| `POST /open/instance/deploy` | **部署实例**（必填 `gpu_model`, `gpu_count`, `data_center_id`, `image`, `image_type`, `storage`, `storage_mount_path`, `system_disk_expand`；可选 `sshkey`, `system_disk_expand_size`, `name`） |
| `POST /open/instance/destroy` | **销毁实例**（必填 `id`） |
| `POST /open/instance/shutdown` | 关机保留 GPU（必填 `id`） |
| `POST /open/instance/shutdown_release_gpu` | 关机释放 GPU（必填 `id`） |
| `POST /open/instance/shutdown_destroy` | **关机并销毁**（必填 `id`） |
| `POST /open/instance/boot` | 开机（必填 `id`；可选 `gpu_model`, `gpu_count`） |
| `POST /open/instance/saveimage` | 储存镜像（必填 `id`） |
| `POST /open/instance/saveimage_destroy` | 储存镜像并销毁（必填 `id`） |

### 私有镜像 API（3）
`GET /open/images`、`GET /open/image/{id}`、`POST /open/image/destroy`

### 账号 API（4）
`GET /open/whoami`、`GET /open/balance`、`POST /open/recharge/order`（`amount`, `payment`）、`GET /open/recharge/order/{trade_no}`

## 四、Gemini 历史操作方式证据（本地只读核实）

| 会话 ID | 证据 |
|---|---|
| `595f2832-0781-4849-8705-7e826ea85e4a`（2026-12-10） | `transcript.jsonl` 3,032,607 B；大量 `[Browser Step ...]`；`browser_sandbox/outputs` 846 项；操作 `https://www.xiangongyun.com/console/instance`；`open_api` 检索 False |
| `8682694d-7eac-42d2-9c23-33ddd9704666`（2026-12-08） | `transcript.jsonl` 2,424,840 B；`browser_sandbox/outputs` 682 项；通过浏览器打开 `/deploy` 与 `/console/instance`，轮询实例部署至 99.86%；`open_api` 检索 False |
| `2a9a68dd-f183-43f9-be95-43be85417c7b` | `step_2_hud.txt` 显示浏览器标签位于 `/console/instance` |

路径根目录：`C:/Users/acer/.gemini/antigravity/brain/`。以上证实平台侧开机/监控/销毁走网页自动化，非 Open API。

## 五、EP01 自动化闭环可用性与未确认项

架构上闭环可行：`GET /open/balance` 校验余额 → `POST /open/instance/deploy` 指定镜像/机型/SSH key → `GET /open/instance/{id}` 轮询就绪 → SSH 或 `https://<容器ID>-8188.container.x-gpu.com` 对接 ComfyUI 批量出片 → `POST /open/instance/destroy` 或 `shutdown_destroy` 立即停费。

**落地前未确认（需拿到访问令牌后只读试调或查接口正文）**：
1. `POST /open/instance/deploy` 的 `image_type` 枚举是否直接接受社区付费镜像 UUID（如 H3 Ref2VA 镜像）而不仅是 `"public"`；
2. `GET /open/instance/{id}` 响应字段（状态枚举、是否返回 SSH 地址/端口/密码、库存不足错误码）；
3. 开放 API 限流与 48G 卡缺货返回格式。

**安全提示**：`西厢记_红果漫剧/02_制作脚本/remote.py` 中硬编码了历史实例 SSH 口令，不应再复用或外传；若走 Open API，建议 deploy 时传 `sshkey` 使用密钥认证，并在实例销毁后吊销旧口令。

零越权复核：0 生成、0 光豆、0 卡时、0 仙宫云实例变更；未改 `approved/`、`shots/`、D1/D2/D3、B0、两锁、manifest。


## 六、Open API 参数文档补充核实（2026-12-27 10:22–10:28，与 Gemini 二轮沟通＋官方 md 文档交叉确认）

官方接口 Markdown 文档位于 `https://api-playground.xiangongyun.com/md/<接口名>.md`（如 `instance_deploy.md`、`instance_{id}.md`），已逐条核实上一节三项未确认中的两项：

1. **`POST /open/instance/deploy`（`md/instance_deploy.md`）**：`image_type` 枚举为 `public` / `community` / `private`；`image` 为 UUID 字符串，文档明确「可填写社区镜像ID、私有镜像ID或公共镜像ID」→ **支持社区镜像 UUID（含 H3 Ref2VA 类社区镜像）**，传 `image_type: "community"`。`gpu_model` 枚举仅列 `NVIDIA GeForce RTX 4090` / `RTX 4090 D` / `RTX 4090 D 48G`（**不含 4090 非 D 48G**）；`data_center_id` 文档示例为 `1`；`gpu_count` 0–8；SSH 密钥字段名为 **`ssh_key`**（Playground 表单写 `sshkey`，实测需核对生效字段名）；响应仅返回 `id`，部署为异步，状态需轮询。付费社区镜像是否有额外授权/扣费前置校验：**文档未公开，需令牌实测**。
2. **`GET /open/instance/{id}`（`md/instance_{id}.md`）**：完整返回 `ssh_domain`、`ssh_port`、`ssh_user`、`password`、`ssh_key`、`jupyter_url`、`jupyter_token`、`web_url`、`xgcos_url`、`xgcos_token`、`progress`、`status`、`image_id`、`image_type`、`image_price`、`base_price`、`price_per_hour` 等；`status` 11 种枚举：`deploying` / `running` / `booting` / `shutting_down` / `shutdown` / `destroying` / `destroyed` / `saving_image` / `freezing` / `freeze` / `replacing_image`。→ 拿到 API 后可全自动取 SSH 凭据与就绪状态，无需点网页。
3. **限流策略**：18 份 md 均无 QPS/RPM 说明，仅官网前端有 HTTP 429「操作过于频繁，请稍后再试」兜底提示 → **未公开，需令牌实测**。

**令牌现状**：本地项目目录与 Gemini 历史会话中未发现 Open API 访问令牌；历史会话中 3 个 32 位串均为容器 JupyterLab `?token=`，**不可**用作 `Authorization: Bearer`。下一步须由用户在 https://www.xiangongyun.com/console/user/accesstoken 新增访问令牌后，方可只读试调 `GET /open/whoami`、`GET /open/balance`、`GET /open/instances`、`GET /open/images`。


## 七、Open API 只读实测（2026-12-27 12:00，用户提供访问令牌，仅内存使用、未落盘）

令牌形态：`074e…f7lo`（40 字符，仅内存调用，不写入文件/账本/日志，建议任务结束后由用户吊销）。4 个 GET 全部 HTTP 200、`success: true`：

| 接口 | 结果 |
|---|---|
| `GET /open/whoami` | `uuid: a3e4e151-12cd-5cfa-9e4a-7c42dbcebc4a`，昵称「未设定昵称」，手机 `181****6501` |
| `GET /open/balance` | **`balance: 47.1950633`（元）** |
| `GET /open/instances` | `list: []`, `total: 0` → **无运行中/停机保留实例，0 计费中** |
| `GET /open/images` | `list: []`, `total: 0` → 无私有镜像（该接口为私有镜像 API；社区镜像不在其列，需以 `image_type: "community"` 在 deploy 时核验） |

结论：Open API 鉴权链路与只读查询**完全打通**，可用于 EP01 的「部署→轮询→出片→立即 destroy」自动化闭环。当前账户余额 ¥47.20，无遗留计费实例。按上一轮报价（4090 D 24G ¥1.99/时 + 镜像费约 ¥0.10–0.39/时），1 小时量级试验成本约 ¥2.1–2.4，余额充足；但仍须用户明确批准才执行任何部署（写操作）。

零越权复核：仅 4 次 GET，0 部署、0 开机、0 销毁、0 消费；令牌未写入任何文件。


## 八、账号历史部署核验（2026-12-27 12:06，用户「我这个号之前部署过 你查一下」）

**结论：属实。** 账号归属由 Open API `/open/whoami`（手机 `181****6501`）与 Gemini 历史会话网页菜单 `181****6501` 一致确认，且当前余额 ¥47.1950633 与历史会话 `step_1127.json` 完全吻合，为同一账号的连续记录。

### 8.1 历史部署实例（来自 Gemini 浏览器自动化会话 `C:/Users/acer/.gemini/antigravity/brain/`，实例 ID 沿用网页遮蔽格式）

| 会话 / 日期 | 实例 | 机型与镜像 | 单价 | 证据 |
|---|---|---|---|---|
| `8682694d…` / 2026-12-08 | `IC82****FWHX`（`ic82****fwhx`）、`K5X3…` | RTX 4090 D ×1 ＋ 社区镜像「墨匠 H3 24G Ref2VA 原文导演保护版」 | ¥2.09/时（GPU 1.99＋镜像 0.10） | `step_101/103/109/140/289.json`；部署至 100% 运行中，ComfyUI 内运行「MiniMax H3 参考转视频」工作流；余额 ¥5 → ¥3.78 → ¥2.83 |
| `595f2832…` / 2026-12-10 | `VHB0****WCSX`（`vhb0****wcsx`）、`7S9T*` | RTX 4090 D 48G ×1，系统盘已用 155.2 GB | ¥3.39/时（GPU 3.29＋镜像 0.10） | `step_1023/1039/1045/1127.json`；余额 ¥39.77093624 → ¥34.210028 → ¥3.01449469（预计 52 分 54 秒耗尽）→ 充值至 ¥49.98878278（关机保留磁盘 ¥0.00465/时 ≈ ¥0.11/天）→ 最终销毁后 ¥47.1950633 |
| 项目脚本 `02_制作脚本/remote.py` | SSH 容器 `j9sjqmc1i4enp8l3.ssh.x-gpu.com:35067` | 历史 H3 批量出片容器 | — | Paramiko SSH/SFTP 直连，配合 `batch_h3_*.py` 生成 EP02/EP03/EP04 片段 |

### 8.2 当前状态与 API 边界
- 今日 Open API `GET /open/instances` 返回 `total: 0` → **所有历史实例均已销毁，当前无运行中、无关机保留磁盘计费**；余额 ¥47.1950633 与 12-10 销毁后一致，期间无新增扣费。
- Open API 18 个接口中**没有「历史实例 / 消费明细 / 充值订单列表」查询接口**（账号 API 仅有 `/open/whoami`、`/open/balance`、创建与查询充值订单）。已销毁实例清单与收支明细须在网页控制台查看：`https://www.xiangongyun.com/console/instance`（「历史实例」标签）、「财务管理 > 收支明细 / 交易订单」。
- 历史部署均为网页自动化（`browser_sandbox`）＋容器 SSH；Open API 令牌是本次（12-27）首次生成并实测。

零越权复核：本节仅本地日志检索＋此前 4 次 GET，0 部署 / 0 消费 / 0 实例变更。
