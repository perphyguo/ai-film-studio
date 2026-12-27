# -*- coding: utf-8 -*-
"""D1 首尾帧分级口径 v1 · 差分实测与对照页生成（零图像生成，只读既有样本）"""
import base64
import os
import subprocess
import tempfile

ROOT = "D:/漫剧/03_西厢记/21集_工作流"
OUT = os.path.join(ROOT, "_ledger", "A3_L3_D1_首尾帧分流_对照页_v1.html")
P = "EP05/shots/S01/drafts/D1_05-01"
Q = "EP05/shots/S03/drafts/D1_05-05"
R = "EP08/shots/S02/drafts/D1_08-02"

GROUPS = [
    {
        "tag": "A", "label": "05-01 v1 → v2", "kind": "不同批次独立重出",
        "a": P + "_首帧.png", "b": P + "_首帧_v2.png",
        "note": "尾状态是「院外急促脚步与敲门」＝声音，画面本不该动。独立重出两帧差异 0.2246、亮度差 0.1982，远超可用窗口 → 判 F2，不给尾帧。",
    },
    {
        "tag": "B", "label": "08-02 v2 → v3", "kind": "同源参考图迭代（近似局部重绘）",
        "a": R + "_首帧_v2.png", "b": R + "_首帧_v3.png",
        "note": "底图与参考图同源时差异压到 0.0390、亮度差 0.0046。这是 F1 尾帧「由首帧局部重绘」应达到的量级（近似上界，非严格实证）。",
    },
    {
        "tag": "C", "label": "05-05 v2 → v3", "kind": "同源参考图迭代（近似局部重绘）",
        "a": Q + "_首帧_v2.png", "b": Q + "_首帧_v3.png",
        "note": "差异 0.1053、亮度差 0.0035：亮度稳住了但构图仍有可见变化，落在建议阈值（≤0.10）边缘，说明 D5 需逐镜查而非只看亮度。",
    },
]


def mg(args):
    return subprocess.run(["magick"] + args, capture_output=True, text=True).stdout.strip()


def diff(a, b):
    d = mg([a, b, "-resize", "480x274!", "-compose", "difference",
            "-composite", "-colorspace", "Gray", "-format", "%[fx:mean]", "info:"])
    r = subprocess.run(["magick", "compare", "-metric", "RMSE", a, b, "null:"],
                       capture_output=True, text=True)
    rmse = r.stderr.strip().split("(")[-1].rstrip(")")
    la = mg([a, "-resize", "480x274!", "-colorspace", "Gray", "-format", "%[fx:mean]", "info:"])
    lb = mg([b, "-resize", "480x274!", "-colorspace", "Gray", "-format", "%[fx:mean]", "info:"])
    return float(d), rmse, abs(float(la) - float(lb))


def thumb(path, tmpdir):
    out = os.path.join(tmpdir, os.path.basename(path).replace(".png", ".jpg"))
    mg([path, "-resize", "480x274!", "-quality", "78", out])
    with open(out, "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()


with tempfile.TemporaryDirectory() as tmp:
    cards = []
    for g in GROUPS:
        a = os.path.join(ROOT, g["a"])
        b = os.path.join(ROOT, g["b"])
        d, rmse, ld = diff(a, b)
        ia, ib = thumb(a, tmp), thumb(b, tmp)
        cards.append(f"""
    <section class="card">
      <div class="chead"><span class="tag">{g['tag']}</span><h2>{g['label']}</h2><span class="kind">{g['kind']}</span></div>
      <div class="pair"><figure><img src="{ia}" alt="{g['label']} 前"><figcaption>前者</figcaption></figure>
      <figure><img src="{ib}" alt="{g['label']} 后"><figcaption>后者</figcaption></figure></div>
      <div class="metrics"><div><b>{d:.4f}</b><span>差异均值</span></div><div><b>{rmse}</b><span>RMSE</span></div><div><b>{ld:.4f}</b><span>平均亮度差</span></div></div>
      <p class="note">{g['note']}</p>
    </section>""")

    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>D1 首尾帧分流 · 差分对照页 v1</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;padding:32px 28px 60px;background:#f7f7f5;color:#22201d;font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif;line-height:1.7}}
.wrap{{max-width:1080px;margin:0 auto}}h1{{font-size:22px;font-weight:600;margin:0 0 6px}}
.sub{{color:#6e6a64;font-size:13px;margin:0 0 22px}}
.banner{{background:#fff;border:1px solid #e4e1db;border-radius:10px;padding:16px 20px;margin-bottom:22px;font-size:14px}}
.banner b{{color:#8a4b2a}}table{{border-collapse:collapse;width:100%;font-size:13px;background:#fff}}
th,td{{border:1px solid #e4e1db;padding:8px 10px;text-align:left;vertical-align:top}}th{{background:#f0eee9;font-weight:600}}
.card{{background:#fff;border:1px solid #e4e1db;border-radius:10px;padding:18px 20px;margin-bottom:20px}}
.chead{{display:flex;align-items:center;gap:12px;margin-bottom:14px}}.chead h2{{font-size:16px;font-weight:600;margin:0}}
.tag{{background:#8a4b2a;color:#fff;border-radius:5px;padding:2px 9px;font-size:13px}}.kind{{color:#77716a;font-size:12px;margin-left:auto}}
.pair{{display:flex;gap:14px}}.pair figure{{margin:0;flex:1;min-width:0}}.pair img{{width:100%;display:block;border-radius:6px;border:1px solid #e4e1db}}
figcaption{{font-size:12px;color:#77716a;text-align:center;padding-top:5px}}
.metrics{{display:flex;gap:10px;margin:14px 0 8px}}.metrics div{{flex:1;background:#f4f2ee;border-radius:7px;padding:9px 12px;display:flex;flex-direction:column}}
.metrics b{{font-size:16px;font-family:Consolas,monospace}}.metrics span{{font-size:11px;color:#77716a}}
.note{{font-size:13px;color:#4b4741;margin:8px 0 0}}
.f1{{color:#8a4b2a;font-weight:600}}.f2{{color:#3c6a55;font-weight:600}}
footer{{font-size:12px;color:#77716a;border-top:1px solid #e4e1db;padding-top:16px;margin-top:26px}}
</style></head><body><div class="wrap">
<h1>D1 首尾帧分流 · 差分对照页 v1</h1>
<p class="sub">用户裁定 2026-12-24 14:27「先裁这个口径 看看实际效果」｜零图像生成，仅对既有 L3 样本首帧做机器差分｜依据 <code>00_全剧/drafts/B0_D1首尾帧分级口径_v1.md</code></p>
<div class="banner"><b>口径</b>：首帧是契约（F0 全片段必给），尾帧是工具 —— <span class="f1">F1 必给</span>（精确落点／跨片段接力／对话微表情，由首帧同底图局部重绘），<span class="f2">F2 不给</span>（氛围空镜／大动作／转场／人物入画／抽卡试错）。<br>
<b>实测结论</b>：独立重出的两帧差异 0.20–0.26、亮度差最高 0.198，远超「主体偏差 ≤10% 画宽、同光位」的可用窗口；同源迭代可压到 0.039–0.105、亮度差 ≤0.005。</div>
{''.join(cards)}
<h2 style="font-size:17px;font-weight:600;margin:28px 0 10px">十镜分流试跑（EP05／EP08 样本，不生成新画面）</h2>
<table><tr><th>档</th><th>镜号</th><th>理由</th></tr>
<tr><td class="f1">F1</td><td>05-03、05-04、05-05、08-03、08-04</td><td>固定机位群戏对话／微表情、单人小幅挺身、核心反转、把盏精确落点；尾帧须局部重绘且运动幅度 ≤15%</td></tr>
<tr><td class="f2">F2</td><td>05-01、05-02、08-01、08-02、08-05</td><td>尾状态是声音不动画面、跨场位移与多人进出、人物入画、入场位移、S04 跨场＋道具状态变化</td></tr></table>
<footer>方法：ImageMagick 7，两图统一缩至 480×274 → <code>-compose difference -composite -colorspace Gray</code> 取均值；RMSE 用 <code>compare -metric RMSE</code>；亮度差为两图灰度均值之差。v2→v3 为「换头像位／换光影白模重出」（仍属 mode=edit 重生成），只作同源迭代的近似上界，非严格局部重绘实证。<br>
本页不生成任何图像，不消耗额度，不改 WORKFLOW／manifest／任何 approved／任何首帧；EP01 D1 首帧仍按用户指示挂起。真正首尾帧视频效果须待 D4 选供应商并批准视频额度后于 D6 观察。</footer>
</div></body></html>"""
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print("written:", OUT, os.path.getsize(OUT), "bytes")
