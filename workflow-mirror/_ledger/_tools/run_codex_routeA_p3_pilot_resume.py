# -*- coding: utf-8 -*-
"""Resume route A P3a pilot in Codex with low-token, optimized exterior settings.

Usage: python -B run_codex_routeA_p3_pilot_resume.py
"""
import os
import subprocess
import time
from pathlib import Path

W = Path(r"D:\漫剧\03_西厢记\21集_工作流")
LOGS = W / "_ledger/reviews/codex_routeA_p3_pilot_20261230/out/logs"
LOGS.mkdir(parents=True, exist_ok=True)
CODEX = r"C:\Users\acer\AppData\Local\OpenAI\Codex\bin\d4f3af0af09861c7\codex.exe"

PROMPT = """# 续跑指令 · 路线 A P3a 试点（低 token 模式，15:41 后）

你是 Codex，继续执行 `_ledger/reviews/codex_routeA_p3_pilot_20261230/CODEX_TASK_路线A_P3a_白模v3试点测速.md` 的剩余部分。
上一轮已落盘且完好，不要重做：
- `out/S01-C01-P1.{mp4,json,memory.json,first.png,last.png}`（48 帧完整，32.85 s，稳态 0.31–0.42 s/帧，峰值 1,172 MiB）
- `out/composition_gate_EP01_v1.json`、`out/inputs.json`、`out/S04-C18-P3.log`、`out/tmp/S04-C18-P3/0001.png`
- `scripts/{pilot,run,gate,contact}.py`

## 必须做的优化（针对外景首帧 25.2 s）
1. 外景按镜做**视锥单元裁剪**：只保留相机视锥内可见的 `EXT_xx` 单元，其余 `hide_render=True`，禁止 16 单元全开（6.85M 面）。
2. Workbench 关闭 `show_cavity` 与 `show_specular_highlight`，`render_aa='NONE'`；白模预演只需空间/遮挡/站位可读。
3. 复测 `S04-C18-P3` 与 `S05-C07-P1`，补齐各自首尾 PNG＋MP4＋单帧耗时/内存峰值记录，目标稳态 ≤1 s/帧；若仍超限，如实报告并给简化显示代理建议，**不得改锚点与机位坐标**。
4. 全片 4416 帧外推时间（室内/室外分别给出）。

## 比例候选测试（只测不改上游）
用户指出 `S01-C01-P1_first.png` 人物显小。实测：人偶 1.62 m 未缩错；主案面 0.96 m/宽 2.836 m、座顶 0.744 m、座案差仅 0.216 m（正常 0.28–0.30 m）、人占画宽 13.5%、胸口以下被案遮。请在内存中试 2–3 组候选（调座案差与机位距离/焦段至 45–50 mm，目标人占画宽 ≥20–25% 且仍含案与盏），**只输出候选对比表（实测 bbox_uv、座案差、露出高度）与建议图，不改 `ep01_previs_data.py`、不改 C3 锚点、不改 P1 交付**，由总控裁定后再回写。

## 站位裁定已定
`S04-C18-P3` 用户裁定「以预演为准」＝**崔莺莺在前、红娘在后**（P1 实值莺莺距机约 3.42 m、红娘约 4.02 m）；旧 D3「红娘前·莺莺后景」作废，总控已改 D3 文本。

## 低 token 纪律（重要）
- 不要重读 P1 大报告、manifest、71 项锚点表、87 段机位表或全部日志；只读 `scripts/pilot.py`、`out/inputs.json` 与本指令即可。
- 渲染日志只写文件，stdout 只打印单行摘要（镜号、帧数、墙钟、平均帧时、峰值 MiB），**不要把完整 Blender 日志或大 JSON 打印到终端**。
- 脚本尽量一次写对，减少试错轮次。

## 边界与交付
只允许写 `_ledger/reviews/codex_routeA_p3_pilot_20261230/out/` 与其 `scripts/`，以及回报 `_ledger/reviews/CODEX_路线A_P3_白模v3试点_回报_v1.md`。严禁改 `ep01_previs_data.py`（sha `00b64faef7d6`）、C3 锚点、P1 交付、12-28 原资产、旧 T4/T6 `.blend`、旧白模预演、母版、两锁、`approved/`、`资产/`、`manifest.yaml`、`ASSET_INDEX.yaml`、`_ledger/生图路由账本.md`、`WORKFLOW_V1.0.md`。0 credits、不调用任何生成/视频/联网 API。全部产物 `approved_by: null`。
最后 stdout 用不超过 20 行回报：3 镜硬数据、4416 帧外推、构图闸门读数、比例候选建议、尚存问题。
"""


def main():
    ts = time.strftime("%Y%m%d_%H%M%S")
    env = os.environ.copy()
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env.pop(k, None)
    cmd = [CODEX, "exec", "-m", "gpt-6.3-astra", "--effort", "medium",
           "-s", "danger-full-access", "--config", 'approval_policy="never"',
           "--skip-git-repo-check", "-"]
    t0 = time.time()
    with open(LOGS / f"codex_stream_resume_{ts}.log", "w", encoding="utf-8") as fs, \
         open(LOGS / f"codex_stderr_resume_{ts}.txt", "w", encoding="utf-8") as fe:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=fe,
                             cwd=str(W), text=True, encoding="utf-8", errors="replace",
                             bufsize=1, env=env)
        p.stdin.write(PROMPT)
        p.stdin.close()
        buf = []
        for line in p.stdout:
            fs.write(line)
            fs.flush()
            buf.append(line)
        rc = p.wait()
    text = "".join(buf)
    (LOGS / f"codex_stdout_resume_{ts}.txt").write_text(text, encoding="utf-8")
    (LOGS / f"run_resume_{ts}.json").write_text(
        '{"tag":"resume","ts":"%s","returncode":%s,"seconds":%.1f,"chars":%d}\n'
        % (ts, rc, time.time() - t0, len(text)), encoding="utf-8")
    print("EXIT", rc, "SECONDS", round(time.time() - t0, 1), "CHARS", len(text))
    print(text[-3000:])


if __name__ == "__main__":
    main()
