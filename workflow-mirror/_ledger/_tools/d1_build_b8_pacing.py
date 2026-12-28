# -*- coding: utf-8 -*-
"""Build EP01/drafts/B8_节奏表_v1.md from D2 v2 (read-only upstream).

Zero generation, zero credits. All timing and splice points are derived
verbatim from D2_两级分镜转换表_v2.md §2 and §3.
"""
from pathlib import Path
import re

ROOT = Path(r"D:/漫剧/03_西厢记/21集_工作流")
D2 = ROOT / "EP01/drafts/D2_两级分镜转换表_v2.md"
OUT = ROOT / "EP01/drafts/B8_节奏表_v1.md"

text = D2.read_text(encoding="utf-8")

# --- parse §2.1-2.5 cut tables: 镜次 -> (景别建议, 内容要点) ---
cuts = {}
sec = None
for line in text.splitlines():
    m = re.match(r"^### 2\.([1-5]) ", line)
    if m:
        sec = "S0" + m.group(1)
        continue
    if line.startswith("## 3 "):
        sec = None
    if sec and line.startswith("| S0"):
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) >= 6 and re.match(r"^S0\d-C\d+[a-z]?$", cols[0]):
            cuts[cols[0]] = (cols[3], cols[2])

# --- parse §3.1-3.5 piece tables ---
pieces = []
sec = None
for line in text.splitlines():
    m = re.match(r"^### 3\.([1-5]) ", line)
    if m:
        sec = "S0" + m.group(1)
        continue
    if line.startswith("## 4 "):
        sec = None
    if sec and line.startswith("| S0"):
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cols) >= 6 and re.match(r"^S0\d-C\d+[a-z]?-P\d", cols[0]):
            pid, secs, f档, _, a档, splice = cols[:6]
            cut = pid.rsplit("-P", 1)[0]
            size, content = cuts.get(cut, ("", ""))
            pieces.append(dict(
                id=pid, scene=sec, cut=cut, secs=float(secs), f=f档,
                a=a档.replace("*", ""), splice=splice, size=size, content=content,
            ))

assert len(pieces) == 91, f"expected 91 pieces, got {len(pieces)}"

# --- rhythm assignment: (功能/落点) per piece ---
R = {
    # S01 · 01-01 立起礼法墙（112.5s）
    "S01-C01-P1": "建·定场立身份",
    "S01-C02-P1a": "推·底牌第一句",
    "S01-C02-P1b": "推·画外补身份",
    "S01-C03-P1": "爆·已许郑恒",
    "S01-C03b-P1": "推·红娘欢郎补入",
    "S01-C04-P1a": "推·偏殿灵柩",
    "S01-C04-P1b": "推·寺塔外景",
    "S01-C04-P2a": "推·暂寄灵柩",
    "S01-C04-P2b": "推·家书朱砂印",
    "S01-C05-P1": "留白·气息一沉",
    "S01-C06-P1": "推·门第落差",
    "S01-C07-P1": "留白·茶盏与手 OS",
    "S01-C07-P2": "留白·院角落花",
    "S01-C08-P1": "留白·指尖停两秒",
    "S01-C09-P1": "推·唤红娘转场",
    "S01-C10-P1": "推·红娘应声上",
    "S01-C11-P1": "推·吩咐赴佛殿",
    "S01-C12-P1": "推·谨依严命",
    "S01-C13-P1": "推·夫人下、小姐请",
    "S01-C14-P1": "推·莺莺执花枝上",
    "S01-C15-P1": "推·让门迈步",
    "S01-C16-P1": "推·【么篇】前半",
    "S01-C16-P2": "推·【么篇】后半",
    "S01-C17-P1": "留白·脚步渐远收场",
    # S02 · 01-02 远方／求仕（108.5s）
    "S02-C01-P1": "建·白衣入画",
    "S02-C02-P1": "建·自叙身世①",
    "S02-C02-P2": "建·自叙身世②",
    "S02-C03-P1": "建·故人与求进①",
    "S02-C03-P2": "建·求进②",
    "S02-C04-P1": "推·【点绛唇】①",
    "S02-C04-P2": "推·【混江龙】②",
    "S02-C04-P3": "推·【混江龙】③",
    "S02-C05-P1": "留白·桥头驻足",
    "S02-C06-P1": "推·【油葫芦】①",
    "S02-C06-P2": "推·【天下乐】②",
    "S02-C06-P3": "推·【天下乐】③",
    "S02-C07-P1": "留白·勒马三秒过桥",
    # S03 · 01-03 落脚动因（46.5s）
    "S03-C01-P1": "建·下马迎上",
    "S03-C02-P1": "建·店小二引店",
    "S03-C03-P1": "推·问闲散心处",
    "S03-C04-P1": "推·寺在何处",
    "S03-C04-P2": "爆·指路普救寺",
    "S03-C05-P1": "推·吩咐琴童",
    "S03-C06-P1": "推·琴童应答",
    "S03-C07-P1": "留白·整领口向寺",
    # S04 · 01-04 惊艳（146.0s）
    "S04-C01-P1": "建·山门入寺",
    "S04-C02-P1": "建·法聪问话",
    "S04-C03-P1": "建·张生问长老",
    "S04-C04-P1": "建·引路一遭",
    "S04-C05-P1": "建·取钥匙开殿",
    "S04-C06-P1": "推·钥匙声起步",
    "S04-C07-P1": "推·【村里迓鼓】①",
    "S04-C07-P2": "推·【村里迓鼓】②",
    "S04-C08-P1": "推·莺莺另侧入画",
    "S04-C09-P1": "推·去佛殿耍来",
    "S04-C10-P1": "爆·目光落定先眨眼",
    "S04-C11-P1": "爆·五百年前业冤",
    "S04-C12-P1": "爆·凝望 OS ①",
    "S04-C12-P2": "爆·凝望 OS ②",
    "S04-C12-P3": "爆·凝望 OS ③",
    "S04-C13-P1": "推·满阶苔衬落花红",
    "S04-C14-P1": "爆·「我死也」",
    "S04-C15-P1": "爆·莺莺 OS ①",
    "S04-C15-P2": "推·莺莺 OS ②",
    "S04-C16-P1": "推·红娘前侧一身",
    "S04-C17-P1": "推·那壁有人咱家去",
    "S04-C18-P1": "推·转身起步",
    "S04-C18-P2": "爆·临去秋波那一转",
    "S04-C18-P3": "留白·脚步珮环渐远",
    "S04-C19-P1": "留白·前 1.0″ 真静默",
    # S05 · 01-05 决意借厢（144.5s）
    "S05-C01-P1": "推·观音现来",
    "S05-C02-P1": "推·崔相国小姐",
    "S05-C03-P1": "推·价值百镒之金",
    "S05-C04-P1": "推·法聪反问",
    "S05-C05-P1": "推·「你觑」俯身",
    "S05-C06-P1": "推·指尖点苔痕",
    "S05-C07-P1": "推·廊下独白 ①",
    "S05-C07-P2": "推·廊下独白 ②",
    "S05-C07-P3": "推·廊下独白 ③",
    "S05-C08-P1": "留白·梨花落空阶",
    "S05-C09-P1": "推·小姐去远了",
    "S05-C10-P1": "留白·书卷攥出折痕",
    "S05-C11-P1": "推·【寄生草】①",
    "S05-C11-P2": "推·【寄生草】②",
    "S05-C12-P1": "留白·风过垂杨贴袖",
    "S05-C13-P1": "爆·不往京师应举",
    "S05-C14-P1": "推·头肩转向法聪",
    "S05-C15-P1": "爆·求借半间明日自来",
    "S05-C16-P1": "留白·【赚煞】①空镜",
    "S05-C16-P2": "留白·【赚煞】②收束",
    "S05-C17-P1": "留白·廊角空定格收",
}
assert set(R) == {p["id"] for p in pieces}, "rhythm mapping mismatch"

def fmt_t(sec):
    m = int(sec // 60)
    s = sec - m * 60
    return f"{m:02d}:{s:04.1f}"

# cumulative timecode
t = 0.0
for p in pieces:
    p["start"] = t
    p["end"] = t + p["secs"]
    t = p["end"]
assert abs(t - 558.0) < 1e-6, f"total {t}"

def sound(p):
    pid = p["id"]
    tags = []
    if pid == "S04-C19-P1":
        tags.append("**前 1.0″ 真静默→底噪地板（B6 唯一静默）**；MUS 缺席")
    elif pid.startswith("S02-"):
        tags.append("MUS 环回 108.5″ 全程（C_游学）；RT/AMB 户外床")
    elif pid in ("S05-C15-P1", "S05-C16-P1", "S05-C16-P2", "S05-C17-P1"):
        tags.append("MUS《深院》35.5″（C15-P1 起、C17-P1 止）")
    elif p["scene"] in ("S01", "S03", "S04"):
        tags.append("MUS 故意缺席；RT 床不断")
    if p["a"] == "A1":
        tags.append("对白·干声前置（E3a）")
    elif "【OS】" in p["content"] or "【VO" in p["content"] or "VO】" in p["content"]:
        tags.append("画外 OS／VO（RT/AMB，无口型）")
    else:
        tags.append("动作／空镜（RT＋FOL/SFX）")
    return "；".join(tags)

SCENE_META = {
    "S01": ("01-01", "立起礼法墙与身份墙", "老夫人自叙「已许郑恒」＝**本集信息爆点**；4 处留白镜次（C05／C07／C08／C17）后转入母女赴佛殿", "MUS 故意缺席；RT 一条不断"),
    "S02": ("01-02", "远方／求仕与即将入寺并置", "广角＋缓横移＋大段 OS 铺陈，节奏最舒缓；C05 空镜与 C07 勒马三秒作两次呼吸", "MUS 环回 108.5″；黄河 AMB＋木板脚步"),
    "S03": ("01-03", "给出去寺的实际动因", "对白密集跳切（5.5→8.5→14.0→4.5→3.0），C04-P2「只那里可以君子游玩」＝**动因落点**", "MUS 故意缺席；街市远声＋停步脚步"),
    "S04": ("01-04", "两线相遇、惊艳成立", "C10–C15 连续 6 镜次推至情绪峰；C18-P2 临去回顾＝**全片戏核**；C19-P1 前 1.0″ 真静默收束", "MUS 故意缺席；C19-P1 唯一静默（角门「呀」属 B6 S04 拟音、未落到 D2 具体片段）"),
    "S05": ("01-05", "惊艳兑现成可延续行动", "短切问答→C07 36.5″ OS 长段→C13 弃应举→C15 求借＝**行动落点**→C16–C17 空镜收全集", "MUS《深院》35.5″ 起于 C15-P1；RT 床不断"),
}

lines = []
lines.append("# B8 节奏表 · EP01 佛殿惊艳 v1（91 片段单镜节奏汇总）")
lines.append("")
lines.append("> 状态：`草稿·纸面汇总（零生成／零额度／不改上游）`　｜　起草：WorkBuddy　｜　日期：2026-12-28")
lines.append("> 上游只读：`EP01/drafts/D2_两级分镜转换表_v2.md`（§2 镜次、§3 91 片段估时／拼接点／F·A 档）｜`B4_摄影_v1.md`｜`B5_灯光色彩_v1.md`｜`B6_声音设计_v1.md`｜`B7_导演分镜表_v2.md`｜`E3a_EP01对白干声前置需求单_v2.md`")
lines.append("> 方法参照网上通用表格式分镜（时间栏＋转场栏＋景别／运镜交替）与 AI 短剧模板起止时间＋节奏说明列；**节奏功能四档＝建（定场／立规则）／推（信息递增）／爆（价值改变或情绪峰）／留白（停顿／空镜／静默）**。")
lines.append("> 边界：不改 D2 估时与拼接点、不改任何 `approved/`、不写提示词、不裁 D4 供应商与积分、不生成任何实物；D1 首帧与《游殿》落点仍挂起。")
lines.append("")
lines.append("## 0 口径与总览")
lines.append("")
lines.append("- **三级口径沿用 D2 §0**：5 一级导演逻辑镜（B7）／68 二级镜次（C）／91 三级生成片段（P）；生成片段数≠镜头数。")
lines.append("- **节奏由 5 个字段共同表达**：累计起止时间＋单镜秒数＋节奏功能／落点＋声音节奏（MUS／静默／对白或 OS）＋拼接点（入｜出，动作相位／呼吸／视线／声桥）。")
lines.append("- **估时总量**：**9′18.0″（558.0 s）**＝对白 188.4″＋OS 206.2″＋动作停顿 157.3″（L3-Q57 结案口径）。所有起止时间为按 D2 秒数顺序累加的**估算**，非成片计时。")
lines.append("- **单镜上限**：主力视频 12″；F1＝12 片段、F2＝79 片段；A1＝32（正面口型，E3a 干声前置）、A0＝59。")
lines.append("")
lines.append("## 1 全片节奏曲线（场级）")
lines.append("")
lines.append("| 场 / 一级镜 | 累计起止 | 时长 | 镜次 / 片段 | 戏剧目的 | 节奏重心与关键落点 | 声音节奏 |")
lines.append("|---|---|---:|---:|---|---|---|")
for s in ("S01", "S02", "S03", "S04", "S05"):
    sp = [p for p in pieces if p["scene"] == s]
    code, purpose, focus, sound_s = SCENE_META[s]
    lines.append(f"| {s} / {code} | {fmt_t(sp[0]['start'])}–{fmt_t(sp[-1]['end'])} | {sp[-1]['end']-sp[0]['start']:.1f}″ | {len(set(p['cut'] for p in sp))} / {len(sp)} | {purpose} | {focus} | {sound_s} |")
lines.append(f"| **EP01 合计** | **00:00.0–09:18.0** | **558.0″** | **68 / 91** | 五 beat：门第已定→在路上→落脚→惊艳→决意靠近 | 高潮＝S04-C18-P2 临去秋波；集末钩＝S05-C15 求借、明日自来 | S02 环回 108.5″＋S05 深院 35.5″；其余 MUS 故意缺席 |")
lines.append("")
lines.append("## 2 逐片段节奏表（91 片段）")
lines.append("")
lines.append("> 景别列为 D2 §2 草拟建议（执行以 B4 场级焦段／机位／运镜与 D3 逐段 FRAMING LOCK 为准）；拼接点逐字引自 D2 §3。")
for s in ("S01", "S02", "S03", "S04", "S05"):
    code, purpose, _, _ = SCENE_META[s]
    sp = [p for p in pieces if p["scene"] == s]
    lines.append(f"### 2.{s[-1]} {s}｜一级 {code} {purpose}（{fmt_t(sp[0]['start'])}–{fmt_t(sp[-1]['end'])}，{len(sp)} 片段）")
    lines.append("")
    lines.append("| 片段号 | 起止 | 秒 | 景别建议 | 节奏功能／落点 | 声音节奏 | 拼接点（入｜出） | F / A |")
    lines.append("|---|---|---:|---|---|---|---|---|")
    for p in sp:
        a_bold = f"**{p['a']}**" if p["a"] == "A1" else p["a"]
        lines.append(
            f"| {p['id']} | {fmt_t(p['start'])}–{fmt_t(p['end'])} | {p['secs']:.1f} | {p['size']} | {R[p['id']]} | {sound(p)} | {p['splice']} | {p['f']} / {a_bold} |"
        )
    lines.append("")

# --- section 3: pacing audit ---
dist = {}
for p in pieces:
    k = R[p["id"]].split("·")[0]
    dist[k] = dist.get(k, 0) + 1
    dist[k + "_s"] = dist.get(k + "_s", 0) + p["secs"]

lines.append("## 3 节奏校验与关键节点")
lines.append("")
lines.append("### 3.1 四档分布（按片段数 / 估算秒数）")
lines.append("")
lines.append("| 功能 | 片段数 | 估算秒数 | 占比 |")
lines.append("|---|---:|---:|---:|")
for k in ("建", "推", "爆", "留白"):
    lines.append(f"| {k} | {dist[k]} | {dist[k+'_s']:.1f}″ | {dist[k+'_s']/558.0*100:.1f}% |")
lines.append("")
by_id = {p["id"]: p for p in pieces}
anchors = [
    ("信息爆点（底牌）", ["S01-C03-P1"], "「已许郑恒」视觉重点 X 落地，观众先拿到底牌"),
    ("动因落点", ["S03-C04-P2"], "「只那里可以君子游玩」把行动线收窄到普救寺"),
    ("情绪峰连续推", ["S04-C10-P1", "S04-C15-P2"], "目光落定→「业冤」→29.5″ 凝视 OS→「我死也」（1.5″ 最短镜）"),
    ("**全片戏核**", ["**S04-C18-P2**"], "**临去回顾（F1，视线相位；4.5″）**，第一眼只落在回眸"),
    ("唯一静默", ["S04-C19-P1"], "**前 1.0″ 真静默**（落在回眸后的反应）→ 底噪地板 ≤2.0″"),
    ("行动落点", ["S05-C13-P1", "S05-C15-P1"], "「不往京师应举」→求借半间僧房「明日自来」，MUS《深院》起"),
    ("集末收束", ["S05-C16-P1", "S05-C17-P1"], "【赚煞】空镜＋廊角空、钥匙入袖、定格收全集"),
]
lines.append("### 3.2 节奏锚点（按观众感受排序；时间由逐片段累计得出）")
lines.append("")
lines.append("| 锚点 | 片段 | 时间 | 节奏作用 |")
lines.append("|---|---|---|---|")
for label, ids, desc in anchors:
    first = by_id[ids[0].strip("*")]
    last = by_id[ids[-1].strip("*")]
    id_str = " → ".join(ids)
    lines.append(f"| {label} | {id_str} | {fmt_t(first['start'])}–{fmt_t(last['end'])} | {desc} |")
lines.append("")
lines.append("### 3.3 节奏规则审查（对照网上通用五项）")
lines.append("")
lines.append("| 审查项 | 结论 | 依据 |")
lines.append("|---|---|---|")
lines.append("| ① 开头抓人（前 3 镜出钩子） | ✅ | S01-C01–C02 共 14.0″ 后，C03-P1（00:14.0–00:21.5）亮出「已许郑恒」底牌；缩到 25% 先看老夫人而非满堂陈设（B7 §4） |")
lines.append("| ② 推进清晰（建→推→爆→留白交替） | ✅ | 五场各有一个明确价值转折；S04-C10–C15 连续 6 镜次推至情绪峰，C18-P2 临去回顾为戏核，紧接 C19-P1 留白 |")
lines.append("| ③ 对话与动作不打架 | ✅ | A1＝32 条正面口型走 E3a 干声＋element2video（自动 F2）；A0＝59 条为侧背／画外 OS／空镜 |")
lines.append(f"| ④ 情绪起伏明显 | ✅ | 建 {dist['建_s']:.1f}″／推 {dist['推_s']:.1f}″／爆 {dist['爆_s']:.1f}″／留白 {dist['留白_s']:.1f}″；唯一静默与两处 MUS 落点错开，不铺满 |")
lines.append("| ⑤ 结尾有停留点 | ✅ | C17-P1 6.0″ 廊角空＋钥匙入袖定格；【赚煞】20.0″ 空镜托底，硬切下集开端点 EP02「借厢」 |")
lines.append("")
lines.append("### 3.4 登记但不改上游的两项观察")
lines.append("")
lines.append("1. **12″ 上限边界**：D2 §0 写「主力视频单片段 ≤12″」，而 `S05-C07-P3` 估时 **12.5″**（另 `S05-C07-P1`／`P2` 各 12.0″ 压线）。本表如实沿用 D2 估时、不改写；是否再拆或升 L6 长镜头段，留 D4 裁。")
lines.append("2. **OS 占比驱动总时长**：928 字 OS＝206.2″（36.9%）＋对白 188.4″（33.8%）＋动作停顿 157.3″（28.2%）；压缩杠杆只在 OS（L3-Q57 菜单），本轮不压。")
lines.append("")
lines.append("## 4 边界与挂起")
lines.append("")
lines.append("- **只读派生**：91 片段号／秒数／拼接点／F·A 档与 D2 v2 逐字一致；节奏功能／落点与声音节奏标签为本表新增的**汇总口径**，不回写 B1–B7／D2／D3／E3a，不构成新审批。")
lines.append("- **仍挂起**：D1 首帧、D4 供应商与积分匹配、长镜头段 L1–L7 是否升级、《游殿》压缩与落点、MUS 电平实混。")
lines.append("- **零越权**：0 生图／0 音频／0 积分；未改 `approved/`、风格锁 `bright02-v2`、音色锁、`Plate-D` / `Plate-Coffin` 与既有 manifest；本表 `approved_by: null`。")
lines.append("")

OUT.write_text("\n".join(lines), encoding="utf-8")
print("written:", OUT)
print("pieces:", len(pieces), "total:", fmt_t(t))
print("dist:", {k: (dist[k], round(dist[k+"_s"],1)) for k in ("建","推","爆","留白")})
