# -*- coding: utf-8 -*-
"""EP01 五镜纸面试点：旧稿 vs X-FES 表情句匿名数据源（生成盲审包与答案键）。"""
from pathlib import Path
import json

P = Path(__file__).resolve().parent

# 每镜：剧情事实依据（来自 A3 v6 / D2 尾帧，甲乙共用）、甲乙映射与四行英文表情句
SHOTS = [
    {
        "id": "S01-C01-P1", "role": "崔老夫人", "line": "F1/A0", "dur": "6.0 s",
        "fact": "A3 L35：老夫人坐定，说话前先把茶盏放回桌面正中，才抬眼。D2 尾帧：茶盏回到案面正中、老夫人抬眼（手、盏位、构图不动）。A2 老夫人：高眉峰＋略垂眼睑＝审视；平视不游移；禁慈祥笑。",
        "A": "OLD", "B": "XFES",
        "OLD": {
            "first": "She holds a celadon tea cup in her right hand, a hand's breadth above the centre of the black-lacquer table, eyes lowered toward it.",
            "moment": "mid-gesture, the cup still in the air above the table.",
            "last": "Same camera, same framing, same light, same woman as the first frame. Change only this: the celadon cup now rests at the exact centre of the black-lacquer table, her right hand still on it, and her chin is lifted with her eyes raised toward the camera side. Everything else — seat, robe, screen, window light, floor, grain, exposure — identical. No text, no subtitles, no watermark.",
            "video": "Static 35mm shot, locked camera, no move, no cut. 6.0 s. She lowers the celadon cup onto the centre of the black-lacquer table, then lifts her chin and raises her eyes to the lens side; the hand stays on the cup. Nothing else moves. No other person. No text, no subtitles."
        },
        "XFES": {
            "first": "She holds a celadon tea cup in her right hand, a hand's breadth above the centre of the black-lacquer table, chin slightly lowered, eyes on the cup with lids naturally low, lips gently closed, shoulders still.",
            "moment": "mid-gesture, the cup still in the air above the table.",
            "last": "Same camera, same framing, same light, same woman as the first frame. Change only this: the celadon cup now rests at the exact centre of the black-lacquer table, her right hand still on it, and her chin lifts a little as her eyes rise to rest steadily on the camera-side off-frame point, lids naturally low, lips closed flat, teeth hidden. Everything else — seat, robe, screen, window light, floor, grain, exposure — identical. No text, no subtitles, no watermark.",
            "video": "Static 35mm shot, locked camera, no move, no cut. 6.0 s. She lowers the celadon cup onto the centre of the black-lacquer table, then lifts her chin a little and raises her eyes to rest steadily on the camera-side off-frame point; the hand stays on the cup, lids naturally low, lips closed flat, teeth hidden. Nothing else moves. No other person. No text, no subtitles."
        },
        "conflict": None
    },
    {
        "id": "S01-C05-P1", "role": "崔老夫人", "line": "F1/A0", "dur": "4.0 s",
        "fact": "A3 L43：老夫人垂下眼，手不离开茶盏，气息一沉，不带哭腔。D2 尾帧：眼睑更低、唇线收（手仍不离茶盏，其余不动）；S01 重构 v2 亦写「眼睑更低、唇线微收」。A2 老夫人：不带哭腔。",
        "A": "XFES", "B": "OLD",
        "OLD": {
            "first": "She sits straight-backed, a celadon cup held in both hands resting on the table edge at the lower right of frame, eyelids lowered, lips loosely closed.",
            "moment": "she is quiet; only her breath is moving.",
            "last": "Same camera, same framing, same light, same woman as the first frame. Change only this: her eyelids sit a little lower and her lips have pressed into a thinner line; her hands still rest on the celadon cup. Everything else identical. No text, no subtitles, no watermark.",
            "video": "Static 35mm close shot, locked camera, no move, no cut. 4.0 s. Her eyelids sink a little lower and her lips tighten; the hands on the celadon cup do not move. Silent, no other motion. No text, no subtitles."
        },
        "XFES": {
            "first": "She sits straight-backed, a celadon cup held in both hands resting on the table edge at the lower right of frame, eyelids in their natural slight droop, lips loosely closed, chin level, hands still.",
            "moment": "she is quiet, her breath settling once, low and quiet, her gaze on the cup.",
            "last": "Same camera, same framing, same light, same woman as the first frame. Change only this: her eyelids sit a little lower over the cup, while her lips stay loosely closed and her hands on the celadon cup, chin and posture stay exactly as in the first frame. Everything else identical. No text, no subtitles, no watermark.",
            "video": "Static 35mm close shot, locked camera, no move, no cut. 4.0 s. Her eyelids sink a little lower toward the cup and hold there as her breath settles once, low and quiet; her lips stay loosely closed and her hands on the celadon cup do not move. Silent, no other motion. No text, no subtitles."
        },
        "conflict": "D2 与 S01 重构 v2 同时要求「眼睑更低＋唇线微收」两处变化，与 F1 单变化冲突；实验组按单变化取眼位，唇线维持原态，登记交 D2 裁定（本试点不改上游）。"
    },
    {
        "id": "S04-C10-P1", "role": "张生", "line": "F1/A0", "dur": "4.0 s",
        "fact": "A3 L143：张生停步，目光落定不飘，说话前先眨一次。D2 尾帧：张生目光落定、眼睑合一次后睁开（其余不动）。A2 张生：目光落定不飘、说话前先眨一次；禁瞪眼失态、二次眨眼。",
        "A": "OLD", "B": "XFES",
        "OLD": {
            "first": "His eyes are open and fixed off-frame right, lips closed.",
            "moment": "he has just stopped; nothing moves.",
            "last": "Same camera, same framing, same light, same man as the first frame. Change only this: his eyelids have just closed and lifted again in one slow blink, the gaze settling a shade harder on the same off-frame point; lips still closed, body and scroll unchanged. Everything else identical. No text, no subtitles, no watermark.",
            "video": "Static medium-long-lens close shot, locked camera, no move, no cut. 4.0 s. He stands still, eyes fixed off-frame right; one slow blink; the gaze settles and holds, lips parting at the very end as if about to speak, no voice. No text, no subtitles."
        },
        "XFES": {
            "first": "His eyes are open and fixed off-frame right, lids at rest, lips naturally closed, jaw relaxed, weight settled from a step, the rolled scroll held steady at his side.",
            "moment": "he has just stopped; nothing moves, his gaze held on the same off-frame point.",
            "last": "Same camera, same framing, same light, same man as the first frame. Change only this: his eyelids have just closed and lifted again in one slow blink, the gaze settling steadily on the same off-frame point, lids at rest and lips closed flat, teeth not visible, body and scroll unchanged. Everything else identical. No text, no subtitles, no watermark.",
            "video": "Static medium-long-lens close shot, locked camera, no move, no cut. 4.0 s. He stands still, eyes fixed off-frame right, lids at rest; he blinks once near the end and opens his eyes again on the same off-frame point, his lips remaining closed throughout, body and scroll still. No speech. No text, no subtitles."
        },
        "conflict": "旧稿 P-B 要求闭唇、P-C 片尾却写 lips parting as if about to speak；实验组删片尾张唇，登记交 D2 裁定。"
    },
    {
        "id": "S04-C18-P2", "role": "崔莺莺", "line": "F1/A0", "dur": "4.5 s",
        "fact": "A3 L159：莺莺转身离去。临去，回顾，望张生一眼，随即收回目光，随红娘转过廊角；脚步声、珮环声渐远。D2 尾帧：莺莺头部转回、目光落到张生一侧（其余不动）。A2 莺莺：19 岁克制、目光放低一线、禁甜笑露齿、不驻留回望。",
        "A": "XFES", "B": "OLD",
        "OLD": {
            "first": "only the edge of her cheek and jaw and one lowered eyelash visible.",
            "moment": "the turn has just finished; she has not yet looked back.",
            "last": "Same camera, same framing, same light, same woman as the first frame. Change only this: her head has turned back over her right shoulder toward screen left, her face now in three-quarter view and her eyes landing on the camera side; the rest of her body still faces the corridor corner, the blossom spray and the gallery unchanged. No text, no subtitles, no watermark.",
            "video": "Static medium-long-lens close shot, locked camera, no move, no cut. 4.5 s. She turns her head back over her shoulder, her eyes find the camera side and rest there for one beat, the pearl tassels swing and settle. Silent. No camera move, no other person, no text, no subtitles."
        },
        "XFES": {
            "first": "only the edge of her cheek and jaw and one lowered eyelash visible, eyes on the corridor corner, lips flat, teeth hidden, shoulders level.",
            "moment": "the turn has just finished; she has not yet looked back.",
            "last": "Same camera, same framing, same light, same woman as the first frame. Change only this: her head has turned slightly back over her right shoulder toward screen left, her face now in three-quarter view and her eyes already on the camera side, lips closed flat, faint corner softening, teeth hidden. The rest of her body still faces the corridor corner, the blossom spray and the gallery unchanged. No text, no subtitles, no watermark.",
            "video": "Static medium-long-lens close shot, locked camera, no move, no cut. 4.5 s. She goes on; her eyes shift toward screen left first, then her head turns slightly back over her shoulder; her gaze rests on the camera side for one beat, lip corners soften a fraction, teeth hidden, the pearl tassels swing and settle, then her eyes lower away. Silent. No camera move, no other person, no text, no subtitles."
        },
        "conflict": "D2 尾帧要求目光落到张生一侧，A3/出切要求随即收回；实验组 P-B 停在回望落点、P-C 内完成收回，明确 P2/P3 交接待 D2 裁定。"
    },
    {
        "id": "S01-C03-P1", "role": "崔老夫人", "line": "A1/F2", "dur": "7.5 s",
        "fact": "A3 L39「先夫在日，曾许下我侄儿、郑尚书的长子郑恒为妻；只因孩儿父丧未满，未得成合」（本人对白）。相位：同机位续，唇闭、气沉；干声 E3a_EP01_S01-C03-P1.wav。A1 规则：上脸归锚、下脸归干声，不写口型细节。",
        "A": "XFES", "B": "OLD",
        "OLD": {
            "first": "She sits straight-backed, both hands resting at the celadon cup on the table edge at the bottom of frame, eyes steady on the camera side, lips closed.",
            "moment": "the instant before she takes up the next words — eyes steady on the camera side, lips closed, a breath held.",
            "last": "（A1 自动 F2，无 P-B 尾帧）",
            "video": "Close shot at three-quarter angle, locked camera, no move, no cut. 7.5 s. The matriarch speaks to the attached dry-voice audio, lip-sync exact to it: a steady even pace, a small pause held before the closing clause, the last words set down hard with no trailing breath; her hands rest still at the cup, head steady. Silent where the line is silent. No other person. No text, no subtitles."
        },
        "XFES": {
            "first": "She sits straight-backed, both hands resting at the celadon cup on the table edge at the bottom of frame, eyes steady on the off-frame point at the camera side with her lids naturally low, lips closed, chin settled, shoulders still.",
            "moment": "the instant before she takes up the next words — eyes steady on the off-frame point at the camera side, lids naturally low, lips closed, a breath held.",
            "last": "（A1 自动 F2，无 P-B 尾帧）",
            "video": "Close shot at three-quarter angle, locked camera, no move, no cut. 7.5 s. Her upper lids stay in their natural slight droop and her gaze stays steady on the off-frame point at the camera side while she speaks to the attached dry-voice audio; her hands remain still at the cup, her chin and head steady, and her lips come to a flat close at the end of the line. Silent where the line is silent. No other person. No text, no subtitles."
        },
        "conflict": "7.5 s 片段与 H3 4–15 s 规格无冲突；SOP §7.1 所登记「3 s 段不在规格内」系指 S04-C11-P1，本镜登记更正。"
    }
]


def make_blind():
    out = [
        "# EP01 五镜表情句匿名盲审包（甲／乙对照）",
        "",
        "> 你是**独立复核人**。本包已去除全部中文母稿、内部编码、档位标记与来源标签，甲乙两版按顺序随机排布。",
        "> **只读本包正文，不读任何其他项目文件、不联网、不推测哪版是新方案**；只按下列四步给出可核查结论。",
        "",
        "## 判读步骤",
        "",
        "1. **第一轮·只看英文反推戏（不看剧情事实依据也行，先写再核对）**：对每镜的「甲」「乙」各用一句话写出你从英文读到的『谁、对什么/谁、做了什么表情动作、起落相位』；再对照该镜的剧情事实依据，判 `一致 / 不一致 / 说不清`。",
        "2. **第二轮·四类硬伤逐版核查**（每类给 `0=无 / 1=有` 并摘原句为证）：",
        "   - `H1` 形容词/夸张副词/网文生理幻觉/跨界氛围光词漏网（如 sad, sweet smile, dramatically, pupils shrinking, gloomy atmosphere 等）；",
        "   - `H2` 缺正向收口（对禁现动作只写否定或完全不收口）、或**首帧已演到峰顶/越档**（首帧出现时间变化词或超出沉静预备态）；",
        "   - `H3` 缺精确视线落点、头眼先后（需先眼后头的场景）或身体承载（手/肩/呼吸/重心）；",
        "   - `H4` 产线冲突：A1 说话镜写了口型/台词节奏细节，或 F1 尾帧含两处未授权变化、与剧情事实矛盾。",
        "3. **附加核查**：两版中是否出现 `AU\\d+`／`A–E` 档位编号；是否出现剧情事实依据里**没有来源**的新动作/新道具；尾帧是否同时改动机位/服装/光影。",
        "4. **输出格式**：每镜一节，含「甲反推／乙反推／一致判定」「甲 H1–H4／乙 H1–H4（举证）」「附加核查」「本镜你判定哪版更可审核、理由（不看来源）」。最后给一张 5 行汇总表。",
        "",
        "---"
    ]
    for s in SHOTS:
        out += ["", f"## {s['id']}｜{s['role']}｜{s['line']}｜{s['dur']}", "",
                f"**剧情事实依据（供第一轮反推后核对）**：{s['fact']}", ""]
        for lab in ("A", "B"):
            v = s[s[lab]]
            out += [f"### 变体 {lab}", "",
                    f"- 首帧表情/姿态句：`{v['first']}`",
                    f"- 首帧相位：`{v['moment']}`",
                    f"- 尾帧变动句：`{v['last']}`",
                    f"- 视频动作句：`{v['video']}`", ""]
        out += ["---"]
    return "\n".join(out) + "\n"


def make_key():
    key = {"shots": [], "budget": {}}
    for s in SHOTS:
        o, x = s["OLD"], s["XFES"]
        # 新增英文字符＝X-FES 四行相对旧稿四行的净增字符；并另算「正向收口新增句」毛增
        delta = sum(len(x[k]) - len(o[k]) for k in ("first", "moment", "last", "video"))
        gross = sum(max(0, len(x[k]) - len(o[k])) for k in ("first", "moment", "last", "video"))
        key["shots"].append({
            "id": s["id"], "A": s["A"], "B": s["B"],
            "delta_chars": delta, "gross_chars": gross,
            "conflict_registered": s["conflict"]
        })
    return key


if __name__ == "__main__":
    (P / "BLIND_PACKET_五镜甲乙.md").write_text(make_blind(), encoding="utf-8")
    k = make_key()
    (P / "KEY_mapping.json").write_text(json.dumps(k, ensure_ascii=False, indent=2), encoding="utf-8")
    print("blind packet chars", len(make_blind()))
    for row in k["shots"]:
        print(row["id"], "A=", row["A"], "B=", row["B"], "delta=", row["delta_chars"], "gross=", row["gross_chars"])
