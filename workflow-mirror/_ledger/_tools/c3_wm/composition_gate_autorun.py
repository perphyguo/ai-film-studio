# -*- coding: utf-8 -*-
"""渲染后自动跑构图闸门（B3 第 7 项 · B0 §8 的 G1–G4）· 零渲染、零额度

谁调用：
  C3_T6_render_EP01_M.py（每轮静帧渲完，落 renders_T6_.../_composition_gate/）
  C3_T4_render_EP01_S01逐镜白模.py（每轮静帧渲完，落 renders_T4_.../_composition_gate/）
  C3_PREVIZ_EP01_全片_分场渲染.py（每场动态预演渲完，落 previz_EP01/EP01_全片白模动态预演/_composition_gate/）

口径：
  闸门只读 ep01_previs_data.py 的机位／焦段／站位／朝向做针孔投影（与静帧同一组参数；
  不改 .blend、不读 PNG 像素）。白模场景＝S01／S04／S05（T4／T6）；S02／S03 为非白模场景
  （以 2D 母版为准）只计入 total，不参与白模 STATUS。STATUS=PASS 当且仅当白模场景 0 告警。
  闸门自身异常（导入／计算／写盘失败）只打印 COMPOSITION_GATE_SKIP，不拦渲染（fail-open）。
  2026-12-30 09:3x 起加「硬拦截」：白模 STATUS=REVIEW_REQUIRED 时写盘后以退出码 3 结束进程，
  让批量／脚本链在告警处立刻停下（用户裁「2 加」）。临时放行：命令行加 --allow-gate-fail
  或环境变量 COMPOSITION_GATE_ALLOW_FAIL=1（放行仍写 summary，hard_fail 标 no）。
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

WHITEBOX_SCENES = ("S01", "S04", "S05")


def _allow_fail_flag():
    v = os.environ.get("COMPOSITION_GATE_ALLOW_FAIL", "").strip().lower()
    return v in ("1", "true", "yes", "on")


def run_after_render(tag, out_dir, allow_fail=False):
    allow = bool(allow_fail) or _allow_fail_flag()
    try:
        import b3_composition_check as gate
    except Exception as e:  # noqa: BLE001
        print("COMPOSITION_GATE_SKIP", tag, "import failed:", repr(e))
        return None
    try:
        rows, cnt, flagged = gate.evaluate(out_dir)
    except Exception as e:  # noqa: BLE001
        print("COMPOSITION_GATE_SKIP", tag, "evaluate failed:", repr(e))
        return None
    wb = [f for f in flagged if any(str(f[0]).startswith(s + "-") for s in WHITEBOX_SCENES)]
    other = len(flagged) - len(wb)
    status = "PASS" if not wb else "REVIEW_REQUIRED"
    fmt = lambda k: " ".join("%s=%d" % (v, cnt[k].get(v, 0)) for v in ("PASS", "REVIEW", "FAIL", "N/A"))
    lines = [
        "tag: %s" % tag,
        "time: %s" % time.strftime("%Y-%m-%d %H:%M:%S"),
        "report: %s" % os.path.join(os.path.abspath(out_dir), "composition_gate_EP01_v1.json"),
        "segments: %d" % len(rows),
        "G1 主体落位: %s" % fmt("c1"),
        "G2 视线留白: %s" % fmt("c2"),
        "G3 左右配重: %s" % fmt("c3"),
        "G4 头顶余量: %s" % fmt("c4"),
        "whitebox_flags(S01/S04/S05): %d" % len(wb),
        "non_whitebox_flags(S02/S03, 2D 母版为准): %d" % other,
        "allow_fail(--allow-gate-fail / COMPOSITION_GATE_ALLOW_FAIL): %s" % ("yes" if allow else "no"),
        "hard_fail: %s" % ("yes -> exit 3" if (status != "PASS" and not allow) else "no"),
        "STATUS: %s" % status,
    ]
    lines += ["FLAG %s" % (list(f),) for f in wb]
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "summary.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    except Exception as e:  # noqa: BLE001
        print("COMPOSITION_GATE_SKIP", tag, "write summary failed:", repr(e))
    print("COMPOSITION_GATE_BEGIN", tag)
    for ln in lines:
        print("COMPOSITION_GATE:", ln)
    print("COMPOSITION_GATE_END", status)
    if status != "PASS" and not allow:
        print("COMPOSITION_GATE_HARD_FAIL", tag,
              "白模构图有告警 -> 退出码 3，链停止；放行用 --allow-gate-fail 或 COMPOSITION_GATE_ALLOW_FAIL=1")
        sys.stdout.flush()
        sys.stderr.flush()
        raise SystemExit(3)
    return dict(status=status, whitebox_flags=len(wb), total_flags=len(flagged))
