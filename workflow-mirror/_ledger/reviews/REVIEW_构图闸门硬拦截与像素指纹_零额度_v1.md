# REVIEW · 构图闸门硬拦截（②）＋白模静帧像素指纹（③）（零额度）

- 日期：2026-12-30 09:10–09:45
- 触发：用户「2 加 3 立」＋「本机的 comfyui 就是控制工作流的，等到要真的出资产你看能直接指向咱们自己的模型吗」
- 性质：只改脚本与文档；**未重渲任何静帧**、未动 `approved/`／资产／母版／两锁／`.blend`／D3 正文；0 积分。另：ComfyUI 指向自家模型只做只读代码核对（§4），未调用任何生成 API。

## 1 ② 告警即报错退出（硬拦截）

- 改 `composition_gate_autorun.py`：`run_after_render(tag, out_dir, allow_fail=False)`；白模 `STATUS=REVIEW_REQUIRED` → 写完 summary／JSON 打 `COMPOSITION_GATE_HARD_FAIL` 并 `raise SystemExit(3)`；summary 增 `allow_fail:`／`hard_fail:` 两行；临时放行＝命令行 `-- --allow-gate-fail` 或 env `COMPOSITION_GATE_ALLOW_FAIL=1`；闸门自身异常仍 `SKIP` 不拦（fail-open）。
- 三脚本收尾 `except SystemExit: raise`（T6／T4／动态预演）；`--allow-gate-fail` 可放行。
- 实测（`_ledger/reviews/gate_hard_pixelfp_20261230/out/`，Blender 5.2）：
  - 伪造 1 条 S05 告警：`EXIT_fail=3`；`allow_fail=True`：`EXIT_allow=0`；env 放行：`EXIT_env=0`；summary 行 `hard_fail: yes -> exit 3`／`no` 正确。
  - T6 脚本 PASS 路径（`-- NOSUCH_STILL_XYZ`，不重渲图）：`EXIT=0`、`COMPOSITION_GATE_END PASS`、`whitebox_flags 0`／非白模 11 只计；临时 `_render_log_partial.txt` 已删。

## 2 ③ 白模静帧像素指纹

- 规则：像素指纹 ＝ `sha256("宽x高:" + RGB 原始像素字节)` 前 12 位；只看画面，不看 PNG 内嵌 `Date`／`Time`／`RenderTime`。
- 工具／登记：`_ledger/_tools/c3_wm/pixel_fp.py`（`--check` 校验，不一致退出 3）；`_ledger/白模静帧像素指纹_v1.md`＋`_ledger/像素指纹_EP01_v1.json`（T6 22＋T4 8＝30 张；首跑 `--check` → `checked 30 stills; mismatch 0 -> PASS`）。
- 文档改引用：D3 一批 60＋二批 60＋三批 51＋D3 第三批对齐登记 1＝**172 处**由文件 sha 换成像素指纹；三份 D3 表头「sha 前12」→「像素指纹前12」、开头图例说明改口径、各加 09:3x 续记；历史续记行旧 sha 留痕不改；判档 §12／登记表旧文件 sha 仅作历史记录（§15 注明）。
- 判档新增 §14（含 ②③ 全部细节）；T6 登记更新 §2.2 两脚本 sha／大小、新增 §15（含像素指纹对照与反悔路径）；B0 §8.2、B4 追硬拦截指针；`manifest.yaml`／`ASSET_INDEX.yaml` 更新 `SR-T6-v2`／`SR-T4-WM-EP01` 脚本 sha 与 note。

## 3 风险与边界

- 硬拦截只对「白模场景 S01／S04／S05 有告警」生效；S02／S03 非白模 11 条只计数，不触发退出码 3。
- 硬拦截依赖 `sys.exit` 语义：Blender 5.2 实测退出码 3 可传回 shell；若以后换渲染器须复测。
- 像素指纹只对「当前盘上静帧」算；若有人手改图（PS 等）再存，像素指纹即变，`--check` 会报 MISMATCH（退出 3），这是预期防呆。
- 文件 sha 仍会随重渲变（PNG 内嵌时间戳），只用于文件完整性记录，不再用于文档引用。

## 4 本机 ComfyUI 指向咱们自己的模型（只读核对，0 调用）

- 咱们自己的模型入口已存在：`西厢记_红果漫剧\02_制作脚本\nb3_api_gen.py` 的 `generate_nb3_image(...)`（`generativelanguage.googleapis.com`，`gemini-nano-banana-3`，key 自 `GEMINI_API_KEY`／`.env.gemini`）。D3 二批 §10.1 已写「≥4 图走 API」。
- 接法：写一个本地 ComfyUI 自定义桥节点，输入提示词＋参考图（白模静帧／深度／头像）＋aspect／size，内部调 `generate_nb3_image`，输出 `IMAGE`；本地 4 GB 显存不跑模型，只当控制台。费用走该 key 的 Google 计费（按张）。
- 不建议：ComfyUI 自带 Gemini 节点走 `api_key_comfy_org`（Comfy 账号额度，不是咱们的账）；本机 SD1.5 出不了生产图。
- 未做：未调用任何生成 API、未写节点、未动脚本；落地前须确认 key 余额并获用户批准（至少 1 张试点图费用）。

## 5 反悔路径

- 脚本旧版：`_ledger/reviews/gate_hard_pixelfp_20261230/backup_text/`（15 文件）。
- 删 `pixel_fp.py`＋`_ledger/像素指纹_EP01_v1.json`＋`_ledger/白模静帧像素指纹_v1.md`，并从 backup 回填 D3 三份／对齐登记／判档／T6 登记／B0／B4／manifest／ASSET_INDEX／台账 即可回旧口径。
