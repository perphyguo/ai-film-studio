# -*- coding: utf-8 -*-
"""生成 D1 看片页（离线 HTML，相对路径引图）"""
from pathlib import Path
import hashlib
import sys
sys.path.insert(0, str(Path(__file__).parent))
import d1_spec as S

ROOT = S.ROOT
OUT = ROOT / "_ledger/A3_L3_D1_关键帧_看片页_v1.html"

CAP = {
    "05-01": ("EP05·S01 闺房", "把酬韵后的相思落成可拍闺中状态", "窗／榻／圆凳与灰盒同位；单窗日光；莺莺倚窗、红娘压被。残留：整体偏中性高调"),
    "05-02": ("EP05·S02 闺房门前", "让外部危机压过礼法墙", "廊柱列·门位·三人站位对上 B3；法本拍门手未落。残留：衣襟偏整，急促感弱"),
    "05-03": ("EP05·S03 法堂", "让代价被当众算清", "中轴·台基·踏跺·蒲团列·高侧窗齐；张生班末背身入画。残留：站位略偏中"),
    "05-04": ("EP05·S03 法堂", "把死局改成可兑现的承诺", "主位反打：老夫人背身前景、法本抬袖高叫、张生门口逆光。残留：「抬袖」为新增动作"),
    "05-05": ("EP05·S03 法堂", "把承诺接到具体人身上", "张生中景袖口收拢、僧众侧跪、前景虚焦僧肩。残留：远端台上服色非紫"),
    "08-01": ("EP08·S01 正厅", "把「宴未开」的期待拖到最长", "南门入视：主位·两席已排·红娘执壶·张生门槛内背影。残留：后墙占位线痕"),
    "08-02": ("EP08·S02 正厅", "让莺莺带「要做夫人」的预期入场", "主位反打：老夫人侧背、张生半起、莺莺立于门光里。残留：红娘服色偏灰绿"),
    "08-03": ("EP08·S02 正厅", "完成全剧核心反转", "莺莺立定不拜、老夫人手按盏、张生侧桌半背。残留：机位偏高偏松"),
    "08-04": ("EP08·S03 正厅", "让反转代价落到两个人身上", "85mm 席前：递盏低眉／手按桌不接／案上酒渍。本批最贴 Beat 的一张"),
    "08-05": ("EP08·S04 廊下", "把「求」换成「谋」", "红柱廊·书房门·案上布裹琴囊·红娘扶张生。残留：斜阳方向偏侧逆"),
}

cards = []
for s in S.ORDER:
    ep = S.SPEC[s]["ep"]; sc = S.SPEC[s]["scene"]
    p = ROOT / ep / "shots" / sc / "drafts" / f"D1_{s}_首帧.png"
    import base64
    import os
    rel = os.path.relpath(p, ROOT / "_ledger").replace("\\", "/")
    tb = ROOT / "_ledger/_tools/_thumbs" / (s + ".jpg")
    src = "data:image/jpeg;base64," + base64.b64encode(tb.read_bytes()).decode("ascii")
    h = hashlib.sha256(p.read_bytes()).hexdigest()[:12]
    t, beat, note = CAP[s]
    cards.append(f'''
    <figure class="card">
      <a href="file:///{p.as_posix()}" target="_blank"><img src="{src}" alt="{s}"></a>
      <figcaption>
        <div class="row"><span class="no">{s}</span><span class="place">{t}</span></div>
        <div class="beat">{beat}</div>
        <div class="note">{note}</div>
        <div class="meta"><code>{ep}/shots/{sc}/drafts/D1_{s}_首帧.png</code> · 2688×1536 · sha {h}</div>
      </figcaption>
    </figure>''')

html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>D1 关键帧 · EP05／EP08 写实首帧 v1（10 张）</title>
<style>
  :root {{ --ink:#1e2321; --sub:#5c6663; --line:#dcdfd9; --bg:#f6f4ee; --card:#fffdf8; --accent:#7a5c3e; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
         font-family:"Songti SC","Noto Serif CJK SC","Source Han Serif SC",Georgia,serif; }}
  header {{ padding:34px 40px 18px; border-bottom:1px solid var(--line); }}
  h1 {{ font-size:22px; margin:0 0 8px; letter-spacing:.02em; }}
  .lead {{ color:var(--sub); font-size:13px; line-height:1.75; max-width:1080px; }}
  .lead b {{ color:var(--ink); }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(440px,1fr)); gap:26px; padding:26px 40px 50px; }}
  .card {{ margin:0; background:var(--card); border:1px solid var(--line); border-radius:10px; overflow:hidden; }}
  .card img {{ display:block; width:100%; height:auto; }}
  figcaption {{ padding:12px 14px 14px; }}
  .row {{ display:flex; align-items:baseline; gap:10px; }}
  .no {{ font-family:ui-monospace,Consolas,monospace; font-size:14px; color:var(--accent); font-weight:700; }}
  .place {{ font-size:13px; color:var(--sub); }}
  .beat {{ font-size:15px; margin:6px 0 6px; }}
  .note {{ font-size:12.5px; color:var(--sub); line-height:1.7; }}
  .meta {{ font-size:11px; color:#8b938f; margin-top:8px; word-break:break-all; }}
  code {{ font-family:ui-monospace,Consolas,monospace; }}
  footer {{ padding:0 40px 40px; color:var(--sub); font-size:12px; line-height:1.9; }}
  footer b {{ color:var(--ink); }}
</style>
</head>
<body>
<header>
  <h1>D1 关键帧 · 写实首帧 v1 · EP05 兵围许婚／EP08 赖婚（10 张）</h1>
  <div class="lead">
    批次 <b>B-20261223-D1-01</b>　｜　§11.1 两步法：每张的 image 1 为 C3 轻灰盒<b>结构态</b>静帧（只给机位／墙窗／家具体量），其余为 C2 定妆卡；全局头尾逐字取自 <b>style_lock_bright02.json</b>，横屏 16:9 由一行单镜级覆盖说明 + <code>aspect_ratio=16:9</code> 落成（L3-Q7 未回写锁，待裁定）。<br>
    状态：<b>草稿</b>　不作 A4 艺术判、不写 approved、不进 render。逐镜提示词与 sha256 见各集 <code>shots/Sn/drafts/D1_关键帧_XX-XX_v1.md</code>，汇总见 <code>_ledger/A3_L3_D1_关键帧_运行账本_v1.md</code>。
  </div>
</header>
<div class="grid">{''.join(cards)}
</div>
<footer>
  <b>本轮待你定的三件事</b>：① 10 张首帧是否认可「两步法靠谱」（尤其 05-04、08-04）；② 尾帧要不要接着补；③ L3-Q7 画幅矛盾——现在靠单镜覆盖行绕过，是否回写锁文件。<br>
  <b>已登记的 7 条新问题</b>：L3-Q10 红娘服色（08-02）· L3-Q11 远位识别锚（05-05）· L3-Q12 灰盒占位线痕（08-01）· L3-Q13 新增动作「抬袖」（05-04）· L3-Q14 焦段／站位服从度（08-03／05-03）· L3-Q15 分辨率档 · L3-Q16 05-01 冷偏不足。
</footer>
</body>
</html>
'''

OUT.write_text(html, encoding="utf-8")
print("write", OUT, len(html))
