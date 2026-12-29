# -*- coding: utf-8 -*-
"""Build sealed single-variable prompts for approved X-MOS generation-end tests ② and ③.

② 3 shots x 2 groups (BASE vs MOS): same first_frame per shot, same model/res/duration,
   identical shared preamble, ONLY the P-C action body differs.
③ 1 channel test: local Blender white-model clip as reference_videos (motion reference),
   full appearance in prompt, no first_frame (tool forbids combining frames + references).
"""
from pathlib import Path
import json, re, hashlib

ROOT = Path("D:/漫剧/03_西厢记/21集_工作流")
P = ROOT / "_ledger/reviews/raw_research_20261229_motion_system/pilot/gen_mos_control"
P.mkdir(parents=True, exist_ok=True)
D3 = (ROOT / "EP01/drafts/D3_提示词包_v1.md").read_text(encoding="utf-8")
LOCK = json.loads((ROOT / "_ledger/style_lock_bright02.json").read_text(encoding="utf-8"))
HEAD, TAIL = LOCK["global_style_head"], LOCK["global_style_tail"]

def d3_block(title):
    i = D3.find(title)
    assert i >= 0, title
    j = D3.find("### ", i + 5)
    return D3[i:j if j > 0 else len(D3)]

def fence(block, key):
    m = re.search(rf"- \*\*{key}\*\*[^\n]*\n```text\n(.*?)\n```", block, re.S)
    assert m, (key, block[:120])
    return m.group(1).strip()

def body_from_pc(pc):
    # strip shared camera head, duration, and shared tail; keep ONLY the action sentence
    s = re.sub(r"^Static .*?\d\.\d s\. ", "", pc.strip())
    s = re.sub(r"\s*Silent\..*$", "", s).strip()
    return s

SHOTS = [
    {"id": "S04-C16-P1", "title": "### F1-⑤ S04-C16-P1",
     "first": P / "ANCHOR_S04-C16-P1_首帧.png",
     "anchor_needed": True,
     "refs": [ROOT/"00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/WM-S04-07_红娘中近景.png",
              Path("D:/漫剧/03_西厢记/资产/02_场景/普救寺母版_山门至佛殿回廊_EP01_v1_ref1920.jpg"),
              ROOT/"00_全剧/drafts/C3_场景与道具/face_refs/头像_崔莺莺.jpg",
              ROOT/"00_全剧/drafts/C3_场景与道具/face_refs/头像_红娘.jpg"],
     "shared_preamble": ("Static medium-long-lens medium shot, locked camera, no move, no cut, "
                         "4.0 s. Same two women, places, wardrobe, props and morning light as the first frame: "
                         "the young noblewoman in ivory-white and champagne-gold chest-high ruqun with a sheer "
                         "shawl holding a spray of white pear blossom low at her waist; her maidservant in "
                         "coral-orange-red brocade short jacket, cream pleated skirt and embroidered sachet at "
                         "her waist. Exactly two people in frame. "),
     "shared_tail": "Silent. No text, no subtitles, no watermark.",
     "wm": ROOT/"00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_全片白模动态预演/clips/S04-C16-P1.mp4"},
    {"id": "S04-C18-P2", "title": "### F1-⑥ S04-C18-P2",
     "first": ROOT / "00_全剧/drafts/D1_EP01/D1_EP01_S04-C18-P2_首帧_01.jpg",
     "anchor_needed": False,
     "refs": [],
     "shared_preamble": ("Static medium-long-lens close shot, locked camera, no move, no cut, "
                         "4.0 s. Same woman, place, wardrobe and morning light as the first frame: "
                         "high cloud chignon with white jade hairpin and pearl-tassel buyao, ivory-white and "
                         "champagne-gold chest-high ruqun with a sheer shawl. Exactly one person in frame. "
                         "No folding fan, no letter. "),
     "shared_tail": "Silent. No camera move, no other person, no text, no subtitles, no watermark.",
     "wm": ROOT/"00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_全片白模动态预演/clips/S04-C18-P2.mp4"},
    {"id": "S05-C14-P1", "title": "### F1-⑪ S05-C14-P1",
     "first": P / "ANCHOR_S05-C14-P1_首帧.png",
     "anchor_needed": True,
     "refs": [ROOT/"00_全剧/drafts/C3_场景与道具/renders_T6_EP01_山门至廊下/WM-S05-01_廊下双人中景.png",
              Path("D:/漫剧/03_西厢记/资产/02_场景/普救寺母版_佛殿廊下_EP01_v1_ref1920.jpg"),
              ROOT/"00_全剧/drafts/C3_场景与道具/face_refs/头像_张生.jpg"],
     "shared_preamble": ("Static medium shot, locked camera, no move, no cut, 4.0 s. Same two men, "
                         "places, wardrobe, props and morning light as the first frame: the young scholar "
                         "in white jade crown and sky-blue and moon-white robe holding a creased rolled "
                         "paper scroll in his right hand; the young novice monk in plain ash-grey hemp "
                         "zhi-duo robe facing him. Exactly two people in frame. "),
     "shared_tail": "Silent. No text, no subtitles, no watermark.",
     "wm": ROOT/"00_全剧/drafts/C3_场景与道具/previz_EP01/EP01_全片白模动态预演/clips/S05-C14-P1.mp4"},
]

# import exact P-C bodies from P1 paper pilot to guarantee textual identity
import sys
sys.path.insert(0, str(P.parent))
from DATA_MOS_纸面 import SHOTS as PAPER
PB = {s["id"]: {"BASE": body_from_pc(s["BASE"]), "MOS": body_from_pc(s["MOS"])} for s in PAPER}

manifest = {"test_②": {"shots": [], "only_variable": "P-C action body"},
            "test_③": {}, "anchors": {}}

for sh in SHOTS:
    blk = d3_block(sh["title"])
    pa, pb, pc = fence(blk, "P-A 首帧"), fence(blk, "P-B 尾帧"), fence(blk, "P-C 视频")
    assert body_from_pc(pc) == PB[sh["id"]]["BASE"], (sh["id"], body_from_pc(pc), PB[sh["id"]]["BASE"])
    sh["pa"], sh["pb"] = pa, pb
    for r in sh["refs"]:
        assert r.exists(), r
    if sh["anchor_needed"]:
        assert not sh["first"].exists(), "anchor already exists, avoid overwrite: " + str(sh["first"])
        # ImageGen anchor: exact D3 P-A + bright02 head/tail
        ap = HEAD + "\n\n" + pa + "\n\n" + TAIL
        f = P / f"ANCHOR_{sh['id']}.txt"
        f.write_text(ap, encoding="utf-8")
        manifest["anchors"][sh["id"]] = {"prompt_file": str(f),
                                          "prompt_chars": len(ap),
                                          "sha256": hashlib.sha256(ap.encode()).hexdigest(),
                                          "refs": [str(r) for r in sh["refs"]],
                                          "target": str(sh["first"])}
    # check first frame exists (C18 existing; C16/C14 will be produced as anchors)
    entry = {"id": sh["id"], "first_frame": str(sh["first"]),
             "pa": pa, "pb": pb,
             "camera_dur": "4.0 s",
             "shared_preamble": sh["shared_preamble"], "shared_tail": sh["shared_tail"],
             "groups": {}}
    for g in ("BASE", "MOS"):
        body = PB[sh["id"]][g]
        prompt = sh["shared_preamble"] + body + " " + sh["shared_tail"]
        pf = P / f"VIDEO_{sh['id']}_{g}.txt"
        pf.write_text(prompt, encoding="utf-8")
        entry["groups"][g] = {"body": body, "prompt_file": str(pf),
                              "prompt_chars": len(prompt),
                              "sha256": hashlib.sha256(prompt.encode()).hexdigest()}
    manifest["test_②"]["shots"].append(entry)

# ③ white-model motion reference channel test (C16)
sh0 = SHOTS[0]
p3 = HEAD + "\n\n" + sh0["pa"] + "\n\n" + PB["S04-C16-P1"]["MOS"] + "\n\n" + TAIL
f3 = P / "VIDEO_③_WMRef_C16_MOS.txt"
f3.write_text(p3, encoding="utf-8")
manifest["test_③"] = {
    "id": "S04-C16-P1",
    "reference_videos": [str(sh0["wm"])],
    "wm_provenance": "Local Blender 5.2 render, _全片白模动态预演/clips/S04-C16-P1.mp4 (640x360, 8 fps, 4.0 s); self-produced, no third-party license",
    "prompt_file": str(f3), "prompt_chars": len(p3),
    "sha256": hashlib.sha256(p3.encode()).hexdigest(),
    "entry_rule": "reference_videos cannot combine with first_frame/last_frame per VideoGen tool contract; tests motion transfer and white-model appearance leakage",
    "model": "minimax-h3", "duration": 4, "resolution": "768P"
}
manifest["test_②"]["model"] = "minimax-h3"
manifest["test_②"]["duration"] = 4
manifest["test_②"]["resolution"] = "768P"
manifest["test_②"]["boundary"] = "VideoGen does not expose seed; same model/res/duration/first_frame/preamble, only P-C body differs; not seed-level attribution"
(P / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

print("anchors:", list(manifest["anchors"]))
for e in manifest["test_②"]["shots"]:
    b, m = e["groups"]["BASE"], e["groups"]["MOS"]
    print(e["id"], "BASE", b["prompt_chars"], b["sha256"][:10], "| MOS", m["prompt_chars"], m["sha256"][:10])
    print("  DELTA BASE:", b["body"])
    print("  DELTA MOS :", m["body"])
print("test③ prompt", len(p3), "chars, wm", sh0["wm"].exists())
