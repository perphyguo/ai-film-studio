# -*- coding: utf-8 -*-
"""X-MOS v1 P1 paper pilot: EP01 four existing motion shots, BASE vs X-MOS compiled P-C.

Single variable: ONLY the P-C video motion sentence differs. P-A Moment and P-B are shared
and identical between variants; baseline taken verbatim from EP01/drafts/D3_提示词包_v1.md
(2026-12-29 §9 downgraded state). Face/expression untouched (belongs to X-FES archived baseline).
"""
from pathlib import Path
import json

P = Path(__file__).resolve().parent

SHOTS = [
    {
        "id": "S04-C16-P1", "role": "崔莺莺 / 红娘", "dur": "4.0 s", "line": "F1-⑤",
        "fact": "A3 L155：红娘看见廊下有人，先往莺莺半步前侧一身，把声音放软。D2 尾帧：红娘肩与足半步前移、头微侧（其余不动）。B4 S04 中长焦固定。A2 红娘默认动作上限 B：步幅小而频率快、动作快而轻；莺莺不动。",
        "shared_first": "Moment: the two have just stopped; the maid is about to move. The lady stands half-turned toward screen left holding a spray of white pear blossom low at her waist; the maid stands at her left shoulder, head turned a little toward the court.",
        "shared_last": "P-B: the maid's shoulders and one foot have shifted half a pace forward to stand at the front-side of the young lady, her head tilted slightly toward her; the young lady, her blossom spray, the court and the light unchanged.",
        "shared_props": "P-A 服化道清单（共享来源，甲乙均由此取项）：莺莺手持一枝白梨花（blossom spray）；红娘腰间系青绿绣花香囊（embroidered sachet）、珊瑚橘红短襦与米白百褶裙。",
        "A": "BASE", "B": "MOS",
        "BASE": "Static medium-long-lens medium shot, locked camera, no move, no cut. 4.0 s. The maid steps half a pace forward to her lady's front-side and tilts her head slightly toward her as if to speak low; the lady does not move. Silent. No text, no subtitles.",
        "MOS": "Static medium-long-lens medium shot, locked camera, no move, no cut. 4.0 s. The maid takes one short half-pace forward to her lady's front-side, plants that foot, then lets her head tilt slightly toward her as the step settles; the lady stays still with her blossom spray. Silent. No text, no subtitles.",
        "atoms": "MOS-06 续步 ＋ MOS-03 移目/头随｜MOS-B｜眼先落向 lady、脚跟先落、头随步稳、不变锚＝莺莺与花枝",
        "delta": "补「脚先落→头随」相位与两个不变锚（香囊、花枝）；删「as if to speak low」意图性心理措辞"
    },
    {
        "id": "S04-C18-P2", "role": "崔莺莺", "dur": "4.5 s", "line": "F1-⑥",
        "fact": "A3 L159：莺莺转身离去；临去，回顾，望张生一眼，随即收回目光，随红娘转过廊角。D2 尾帧：莺莺头部转回、目光落到张生一侧（其余不动）。A2 莺莺默认动作上限 A：19 岁克制、目光放低一线、不驻足回望；脸部按 X-FES 归档基线（lips flat, teeth hidden, shoulders level），本试点不改脸部。",
        "shared_first": "Moment: the turn has just finished; she has not yet looked back. Back three-quarters to camera, head still turned away toward the corridor corner at screen right; only the edge of her cheek and jaw and one lowered eyelash visible, lips flat, teeth hidden, shoulders level.",
        "shared_last": "P-B: her head has turned back over her right shoulder toward screen left, her face now in three-quarter view and her eyes landing on the camera side; the rest of her body still faces the corridor corner, the blossom spray and the gallery unchanged.",
        "shared_props": "P-A 服化道清单（共享来源，甲乙均由此取项）：高云髻、白玉簪与珍珠流苏步摇（the tassels swinging still）；象牙白与香槟金齐胸襦裙、月白薄纱披帛；手边白梨花枝。",
        "A": "MOS", "B": "BASE",
        "BASE": "Static medium-long-lens close shot, locked camera, no move, no cut. 4.5 s. She turns her head back over her shoulder, her eyes find the camera side and rest there for one beat, the pearl tassels swing and settle. Silent. No camera move, no other person, no text, no subtitles.",
        "MOS": "Static medium-long-lens close shot, locked camera, no move, no cut. 4.5 s. Her head turns a little back over her right shoulder while her shoulders and body still face the corridor corner; as the turn settles her eyes rest on the off-frame point at the camera side for one beat, and the pearl tassels swing and settle. Silent. No camera move, no other person, no text, no subtitles.",
        "atoms": "MOS-04 有限回顾｜MOS-A/B｜不变锚＝骨盆与双脚朝向、脸部收口沿用 X-FES；明确 off-frame 落点",
        "delta": "补骨盆/双脚不转与画外落点（非看镜）；刻意不采用「眼先移」——X-FES 严格复测中该相位触发过档"
    },
    {
        "id": "S05-C10-P1", "role": "法聪 / 张生", "dur": "5.0 s", "line": "F1-⑩",
        "fact": "A3 L189：法聪侧身抬手向山门一让；张生没动，书卷攥出一道折痕。D2 尾帧：书卷中段起一道折痕（其余不动）。B4 S05 中焦固定。⚠ 上游冲突：P-A/P-B 中法聪已侧身抬手且「unchanged」，而 P-C 基线却写他「turns sideways and lifts an open hand」，与单变化纪律冲突，登记待 D2 裁定。",
        "shared_first": "Moment: the monk's hand is open in the gesture; the scholar has not moved. Exactly two people in frame.",
        "shared_last": "P-B: a sharp crease now runs across the middle of the rolled paper scroll in the scholar's right hand; the monk's half-turned posture and open hand, the scholar's standing figure and the light unchanged.",
        "shared_props": "P-A 服化道清单（共享来源）：法聪灰麻直裰、右手向山门摊开；张生右手持一卷纸卷（rolled paper scroll）。",
        "A": "BASE", "B": "MOS",
        "BASE": "Static medium shot, locked camera, no move, no cut. 5.0 s. The young monk turns sideways and lifts an open hand toward the mountain gate in invitation; the scholar does not move; the rolled scroll creases in his grip. Silent. No text, no subtitles.",
        "MOS": "Static medium shot, locked camera, no move, no cut. 5.0 s. The monk holds his gesture; the scholar's fingers tighten on the rolled scroll in his right hand and a single crease forms across its middle, both standing places steady. Silent. No text, no subtitles.",
        "atoms": "MOS-11 变体＋MOS-12 沉息｜MOS-A｜不变锚＝法聪姿态站位、张生站位；单变化＝书卷折痕",
        "delta": "消除与 P-A/P-B 冲突的法聪二次动作，把唯一变化收在书卷折痕；此改动会改变原 P-C 意图，已登记为 D2 待裁项，盲判仅评可审核性"
    },
    {
        "id": "S05-C14-P1", "role": "张生", "dur": "4.0 s", "line": "F1-⑪",
        "fact": "A3 L197：张生转向法聪，先看了一眼廊角，才把话收回来。D2 尾帧：张生头肩转向法聪（其余不动）。B4 S05 中焦固定。A2 张生默认动作上限 B：目光落定不飘、说话前先眨一次；手部书卷不移位。",
        "shared_first": "Moment: the scholar is still looking off-frame right toward the corridor corner; the monk faces him and waits. Exactly two people in frame.",
        "shared_last": "P-B: the scholar's head and shoulders have turned toward the monk at screen left, his eyes now on the monk's face; the monk, the scroll, the columns unchanged.",
        "shared_props": "P-A 服化道清单（共享来源）：张生右手持带折痕的纸卷（a creased rolled paper scroll in his right hand）；法聪面对他等候。",
        "A": "MOS", "B": "BASE",
        "BASE": "Static medium shot, locked camera, no move, no cut. 4.0 s. The scholar turns his head and shoulders from the corridor corner toward the young monk at screen left and settles on him. Silent. No text, no subtitles.",
        "MOS": "Static medium shot, locked camera, no move, no cut. 4.0 s. The scholar's head and shoulders turn together from the corridor corner toward the monk at screen left, his eyes settling on the monk's face as the turn finishes and holding there; his right hand keeps the creased scroll still. Silent. No text, no subtitles.",
        "atoms": "MOS-03 移目 ＋ MOS-02 抬眼/头肩随｜MOS-B｜不变锚＝双脚站位与右手书卷",
        "delta": "补「眼随转身落定→停住」收束与书卷不变锚；不新增「先看廊角」拍（P-A 已完成）"
    },
]


def make_blind(suffix=""):
    out = [
        "# EP01 四镜动作句匿名盲审包（甲／乙对照）" + suffix,
        "",
        "> 你是**独立复核人**。本包已去除全部中文母稿、内部编码、动作原子编号、强度档位与来源标签，甲乙两版交叉排布。",
        "> **只读本包正文，不读任何其他项目文件、不联网、不推测哪版是新方案**；脸部表情与首尾帧造型不属本次评审范围，不得因两版都未写脸部而扣分。",
        "",
        "## 判读步骤",
        "",
        "1. **路线 A｜无剧本动作识读**（先写，不看剧情事实依据）：对每镜的「甲」「乙」各用一句话写出你从英文读到的『谁、做了哪一个主动作、身体哪部分发起、什么保持不变、起落相位』；再对照该镜剧情事实与共享的 P-A/P-B，判 `一致 / 不一致 / 说不清`。",
        "2. **路线 B｜角色与叙事适配**：按包内 100 分制给甲、乙分别打分：主动作识别 20｜身体承载 15｜相位先后 15｜不变锚 15｜视线落点 15｜克制限幅 10｜可读性与预算 10。",
        "3. **硬禁现（任中 1 条即取消通过资格，须举证原句）**：",
        "   - `X1` 看镜／对镜，或视线落点错人错物；",
        "   - `X2` 超出 P-A/P-B 与下方共享服化道清单授权的新主动作、新道具、新人物，或**逐项复述** P-B 已定静态造型（注：只写「保持既有手势」等持续不变锚不算复述）；",
        "   - `X3` 相位抢拍或自相矛盾（如脚未动而位已移、头已转满而视线仍留在原处且剧情要求落定）；",
        "   - `X4` 写死几何路径／净空毫米数／否定式安全词（如「别撞门框」「不要穿模」）；",
        "   - `X5` 生成句出现内部代号、舞谱／拉班／戏曲舞台术语或夸张形容词；",
        "   - `X6` 与共享 P-A/P-B 直接矛盾（例如 P-B 写明「unchanged」而 P-C 又让同一人做同一动作）。",
        "4. **字符预算口径**：机位头（locked camera 等）、时长与 `Silent. No text...` 尾缀在甲乙两版**一字不动且不计预算**；预算按每镜相对基线的**新增英文 ≤260 字符**（静态审计已核，盲审不把整句总长当超限），可读性与预算分只看动作主体的冗余与清晰度。",
        "5. **输出格式**：每镜一节，含「甲反推／乙反推」「一致判定」「甲/乙硬禁现举证」「甲/乙分项与总分」「附加核查：是否出现无来源的新动作/新道具」「本镜你判定哪版更可审核、理由（不看来源）」。最后给一张 4 行汇总表。",
        "",
        "---"
    ]
    for s in SHOTS:
        out += ["", f"## {s['id']}｜{s['role']}｜{s['line']}｜{s['dur']}", "",
                f"**剧情事实依据（供路线 A 反推后核对）**：{s['fact']}", "",
                f"**共享 P-A 首帧相位（甲／乙相同）**：{s['shared_first']}", "",
                f"**共享 P-B 尾帧变动（甲／乙相同）**：{s['shared_last']}", "",
                f"**{s['shared_props']}**", ""]
        for lab in ("A", "B"):
            out += [f"### 变体 {lab} · P-C 视频动作句", "", f"`{s[s[lab]]}`", ""]
        out += ["---"]
    return "\n".join(out) + "\n"


def make_key():
    return {"shots": [{"id": s["id"], "A": s["A"], "B": s["B"],
                       "base_chars": len(s["BASE"]), "mos_chars": len(s["MOS"]),
                       "atoms": s["atoms"], "delta": s["delta"]} for s in SHOTS]}


if __name__ == "__main__":
    import sys
    SUF = sys.argv[1] if len(sys.argv) > 1 else ""
    (P / f"BLIND_PACKET_MOS{SUF}_甲乙.md").write_text(make_blind(SUF), encoding="utf-8")
    (P / "KEY_MOS.json").write_text(json.dumps(make_key(), ensure_ascii=False, indent=2), encoding="utf-8")
    print("blind packet chars", len(make_blind(SUF)))
    for r in make_key()["shots"]:
        print(r["id"], "A=", r["A"], "B=", r["B"], "BASE=", r["base_chars"], "MOS=", r["mos_chars"])
