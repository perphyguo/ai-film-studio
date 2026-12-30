# REVIEW · 本机 ComfyUI 可用性实测（零额度）

- 日期：2026-12-30 09:04–09:2x
- 触发：用户「本机就有 comfyui 你看能不能用」
- 性质：只读盘点 + 本机无界面联测 1 张（0 生成额度、0 付费、未动工程任何脚本／数据／锁定件）；测完服务已停

## 结论一句话

**能用，但只能跑 2015 年的 SD1.5 底模，画面离现在用的 Nano Banana 差一代，只能当"流程试验田"，不能进生产。**

## 盘点

| 项 | 实况 |
|---|---|
| 显卡／内存 | GTX 1650 Ti **4 GB 显存**；系统内存 8 GB |
| 主安装 | `D://Comfy-Desktop//ComfyUI-Installs//ComfyUI//ComfyUI`，ComfyUI **0.46.2**，Python 3.13 + torch 2.12.1+cu130，`torch.cuda.is_available()==True` |
| 共享模型 | `D://Comfy-Desktop//ComfyUI-Shared//models`；另有 `D://StableDiffusion//ComfyUI`（源码 0.20.1，仅 SD1.5）、`D://Document//Models`（仅 SD1.5） |
| 可用的图像模型 | **只有 SD1.5**（v1-5-pruned-emaonly / v1-5-pruned） |
| 没有的 | SDXL／Flux／Qwen-Image／任何 ControlNet／LoRA／IP-Adapter／深度预处理器 |
| 装不上的 | `minimax_h3_fl2va_*.part`（14.9 GB）与 `qwen3vl_32b_*.part`（14.3 GB）是未下完的分片，且 4 GB 显存跑不了 |
| 自定义节点 | 仅 `ComfyUI_OpenArt_Bridge`（旧西厢记红果项目遗留；默认只写清单、不本地生成） |

## 联测记录

- 启动：`main.py --port 8199 --listen 127.0.0.1 --disable-auto-launch --extra-model-paths-config <test yaml> --output-directory … --input-directory … --user-directory … --database-url sqlite:///…`（全部指向 `_ledger/reviews/comfyui_local_20261230/`，不碰原始数据目录）
- 启动耗时约 20 秒；`/object_info` 确认 checkpoints＝SD1.5 两张，ControlNet 列表为空；`/prompt` 提交：512×512，12 步，Euler，cfg 7，seed 20261230
- 结果：成功，**38.9 秒**（含首次载入），输出 `out/local_comfy_test_00001_.png`
- 画面：灰调、低细节、人物背影，无古装特征 → SD1.5 基线水平
- 测后：已停服务，端口 8199 已关闭

## 对主线的意义

1. "节点流程能不能用"——能，程序、GPU、HTTP 接口都通（0 元已验证）。
2. "能不能出生产图"——本机不行：硬件（4 GB 显存 / 8 GB 内存）与模型（仅 SD1.5）双重不够。
3. 若要在本机验证"白模深度图 → ControlNet 硬约束"这条路：需另下 SD1.5 专用 ControlNet-depth（约 1.5 GB）＋深度预处理器节点（免费），可跑 512 像素小图验证流程；**要验证风格／人物能否追平现路线，仍需租现代显卡实例或换机器**。
4. 全程零额度；未改动 `ep01_previs_data.py`、渲染脚本、D3、判档、清单；仅在 `_ledger/reviews/` 下新增过程文件夹与本记录。

## 反悔路径

删 `_ledger/reviews/comfyui_local_20261230/` 与本文件即可；主工程无任何改动。
