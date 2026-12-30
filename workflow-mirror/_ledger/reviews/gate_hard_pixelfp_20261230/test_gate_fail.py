# -*- coding: utf-8 -*-
# 硬拦截测试（临时脚本）：伪造一条白模告警，验证 composition_gate_autorun 退出码行为
import os, sys, tempfile, types
sys.path.insert(0, r"D:/漫剧/03_西厢记/21集_工作流/_ledger/_tools/c3_wm")
import composition_gate_autorun as A
fake = types.ModuleType("b3_composition_check")
def evaluate(out_dir):
    rows = [dict(id="S05-C10-P1", c1="PASS", c2="PASS", c3="REVIEW", c4="PASS")]
    cnt = {k: {"PASS": 1} for k in ("c1", "c2", "c3", "c4")}
    flagged = [("S05-C10-P1", "c3", "REVIEW", "0.30")]
    return rows, cnt, flagged
fake.evaluate = evaluate
sys.modules["b3_composition_check"] = fake
mode = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "fail"
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "gate_test_" + mode)
r = A.run_after_render("TEST_" + mode, d, allow_fail=(mode == "allow"))
print("RETURNED", r)
