# -*- coding: utf-8 -*-
"""写 D1 关键帧逐镜登记（EPnn/shots/Sn/drafts/D1_关键帧_XX-XX_v1.md）"""
import hashlib, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import d1_spec as S

ROOT = S.ROOT
BATCH = "B-20261223-D1-01"
CHANNEL = "内置 ImageGen（mode=edit，含参考图；未走 API 回退）"

A3 = {"EP05": ROOT / "EP05/drafts/A3_剧本_兵围许婚_v3.md",
      "EP08": ROOT / "EP08/drafts/A3_剧本_赖婚_v3.md"}
B7 = {"EP05": ROOT / "EP05/drafts/B7_导演分镜表_v1.md",
      "EP08": ROOT / "EP08/drafts/B7_导演分镜表_v1.md"}
ANCHOR = {"EP05": [ROOT / "00_全剧/drafts/C3_场景与道具/C3_场景锚点_崔寓_v1.md",
                   ROOT / "00_全剧/drafts/C3_场景与道具/C3_场景锚点_法堂_v1.md"],
          "EP08": [ROOT / "00_全剧/drafts/C3_场景与道具/C3_场景锚点_崔寓_v1.md"]}

BEAT = {
    "05-01": ("S01｜普救寺·崔寓闺房·日", "把酬韵后的相思落成可拍闺中状态并被截断"),
    "05-02": ("S02｜普救寺·崔寓闺房门前→法堂·日", "让外部危机压过礼法墙"),
    "05-03": ("S03｜普救寺·法堂·日", "让代价被当众算清"),
    "05-04": ("S03｜普救寺·法堂·日", "把死局改成可兑现的承诺"),
    "05-05": ("S03｜普救寺·法堂·日", "把承诺接到具体人身上"),
    "08-01": ("S01｜普救寺·崔寓正厅·日", "把「宴未开」的期待拖到最长"),
    "08-02": ("S02｜普救寺·崔寓正厅·日", "让莺莺带「要做夫人」的预期入场，升到最高点"),
    "08-03": ("S02｜普救寺·崔寓正厅·日", "完成全剧核心反转"),
    "08-04": ("S03｜普救寺·崔寓正厅·日", "让反转代价落到两个人身上"),
    "08-05": ("S04｜普救寺·崔寓正厅→书院廊下·日", "把「求」换成「谋」，给出下集开端点"),
}

OBS = {
    "05-01": "结构（窗位／榻位／圆凳／机位）与结构静帧一致；单一窗日光照进；莺莺、红娘与定妆卡同脸同衣（高髻玉珠簪／珊瑚红短衫双丫髻）。残留：静帧里窗左的「榻帐架」细柱未出现（次要家具）；画面整体较 B5「清冷蓝②」更接近中性高调，冷偏不足。",
    "05-02": "廊柱列、廊宽、门位与静帧一致；三人站位（法本拍门手仍未落、红娘门前回身、老夫人扶门框）与 B3 一致。残留：法本衣襟偏整齐，「衣襟未整」的急促感偏弱；画面无刀兵、无第二主光。",
    "05-03": "法堂中轴、台基两级踏跺、蒲团列、高侧窗、张生班末背身皆与静帧一致；莺莺与红娘立于阶下左侧。残留：张生站位略偏中轴右侧而非贴班末；僧众衣色棕／灰分布均匀，未见明显串脸风险。",
    "05-04": "主位反打机位成立：老夫人前景左三／四背、法本右前抬袖高叫、张生立于南门口逆光、两廊僧众。残留：「抬袖」是把「扬声」动作化，B2／B3 未写此动作（新增动作，B 档风险登记）；门口天光略过曝。",
    "05-05": "张生中景衣袖收拢、目光向台、右侧僧众侧跪、左前虚焦僧肩。残留：**远端台上两人着灰／素色，非老夫人紫色定妆**（远景识别锚偏色）；台前蒲团摆放与静帧略有出入。",
    "08-01": "正厅南门入视：台基主位老夫人紫衣、左席红娘执壶、张生立于门槛内背影、两席已排、东西纸窗皆在。残留：后墙出现灰盒占位留下的两列竖排线痕（占位残留，属结构参考噪声）。",
    "08-02": "主位反打：老夫人前景左侧背、张生右席半起转头、莺莺立于门口光里。残留：**红娘着灰绿衣，非定妆卡珊瑚红**（本镜未投红娘卡，模型自造）；门外透出的院落较空。",
    "08-03": "东南斜角：莺莺立定不拜（双手垂侧）、老夫人手按盏（盏在桌中）、张生侧桌半背。残留：机位比静帧更高更松（未压在「中长焦中近景」档）；地砖反光偏净。",
    "08-04": "85mm 席前对峙：莺莺双手递盏低眉、张生手按桌不接、案面酒渍、老夫人虚焦在后。与 S03「把盏／不接盏」精确对位，为本批最贴 Beat 的一张。",
    "08-05": "廊下红柱列、右墙书房门、左案布裹琴囊（未解）、红娘扶张生、张生垂首。残留：斜阳入射方向偏「侧逆」而 B5 写「廊下天光」；琴囊置于廊下案上而 A3 写「搁在案上」未指明何案（可接受）。",
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dims(p):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                   "-show_entries", "stream=width,height", "-of", "csv=p=0", str(p)]).decode().strip()
    w, h = out.split(",")
    return int(w), int(h)


def main():
    rows = []
    for s in S.ORDER:
        sp = S.SPEC[s]
        ep, sc = sp["ep"], sp["scene"]
        out = ROOT / ep / "shots" / sc / "drafts" / f"D1_{s}_首帧.png"
        pr = S.compile_prompt(s)
        w, h = dims(out)
        lines = []
        A = lines.append
        A(f"# D1 关键帧登记 · EP{ep[2:]}／镜 {s}（写实首帧 v1）\n")
        A("> 状态：`草稿`（L3 样本端到端一次性跑通用）　｜　产出：WorkBuddy　｜　日期：2026-12-23　｜　批次：`%s`" % BATCH)
        A("> 例外依据：用户 2026-12-23 裁定「一口气把全部剧本都做完，直接通过，等正式成片了再回来改」「整体跑一遍，让咱们都形成能力」，见 `_ledger/A3_L3样本端到端_开工说明_v1.md` §3（本例外**只作用于 L3 三集样本**）。")
        A("> **本文件不作 A4 艺术判、不自判「艺术已通过」、不伪造 `approved/`、不改任何已通过上游。**\n")
        A("## 1 本镜定位\n")
        A(f"- 场次／意图：{BEAT[s][0]}｜{BEAT[s][1]}")
        A(f"- 机位来源：`{sp['refs'][0][1].name}`（C3 轻灰盒结构态静帧，`spatial_refs` = SR-T4-v1 / SR-T5-v1）")
        A(f"- 焦段与光源：见 §4 单镜正文（只落单镜层，B0-LOCK）\n")
        A("## 2 上游引用（逐项 sha256）\n")
        A("| 类型 | 文件 | sha256 |")
        A("|---|---|---|")
        A(f"| A3 剧本（草稿） | `{A3[ep].relative_to(ROOT).as_posix()}` | `{sha(A3[ep])}` |")
        A(f"| B7 导演分镜表（草稿） | `{B7[ep].relative_to(ROOT).as_posix()}` | `{sha(B7[ep])}` |")
        for a in ANCHOR[ep]:
            A(f"| C3 空间锚点表 | `{a.relative_to(ROOT).as_posix()}` | `{sha(a)}` |")
        A("")
        A("## 3 参考图（按 ImageGen `images` 顺序；\"image N\" 即下表第 N 行）\n")
        A("| N | 角色 | 文件 | sha256 |")
        A("|---|---|---|---|")
        for i, (role, p) in enumerate(sp["refs"], 1):
            rel = p.relative_to(Path("D:/漫剧/03_西厢记")) if str(p).startswith("D:/漫剧/03_西厢记") else p
            A(f"| {i} | {role} | `{rel.as_posix()}` | `{sha(p)}` |")
        A("")
        A("## 4 提示词（逐字，= 全局头 + 单镜覆盖行 + 单镜正文 + 全局尾）\n")
        A("```text")
        A(pr)
        A("```\n")
        A("## 5 输出\n")
        A(f"- 路径：`{out.relative_to(ROOT).as_posix()}`")
        A(f"- 尺寸：{w}×{h}（横屏 16:9）　｜　{out.stat().st_size} B　｜　sha256 `{sha(out)}`")
        A(f"- 通道：{CHANNEL}　｜　批次：`{BATCH}`")
        if s == "05-03":
            A("- 重试：本镜首次调用 `fetch failed`（未产出、未扣额度），原样重试一次成功；批次记录见 `_ledger/A3_L3_D1_关键帧_运行账本_v1.md` §2。")
        A("")
        A("## 6 L3-Q7（风格锁画幅矛盾）本轮处理\n")
        A("- `_ledger/style_lock_bright02.json` 的 `global_style_head` 逐字含 `Vertical 9:16 …`，与 `aspect_ratio: 16:9`（A0 v3 §3／B0 v6 §1 横屏）自相矛盾。**本轮未改锁、未改全局头**。")
        A("- 做法：全局头逐字保留在前，紧随其后加一行**单镜级** `Frame format for this shot (shot-level note): horizontal 16:9 widescreen …`，并由 ImageGen `aspect_ratio=16:9` 落成 2688×1536。此为「在 D3 单镜层显式覆盖」这一候选方案的**实跑样本**，仍待用户裁定是否回写锁文件。\n")
        A("## 7 产出方自检（非判分；复核方＝独立会话或用户）\n")
        A(f"- 观察：{OBS[s]}")
        A("- 硬项：§11.1 两步法（白模静帧作结构参考 → 图模型出写实帧，未把灰模静帧直接当首帧）；无中文屏显文字；无折扇；未把逻辑人偶（占位圆柱）画进画面。\n")
        (out.parent / f"D1_关键帧_{s}_v1.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        rows.append((s, ep, sc, out, sha(out), w, h, out.stat().st_size))
        print("write", ep, sc, s)
    return rows


if __name__ == "__main__":
    main()
