# -*- coding: utf-8 -*-
"""D1 关键帧（EP05 / EP08 样本）提示词规格与编译
- 全局头／尾逐字取自 _ledger/style_lock_bright02.json（唯一有效锁），一字不改
- 单镜正文只写：焦段／景别／房间／光源／人物／站位／时刻（B0-LOCK）
- L3-Q7：锁内 global_style_head 含 Vertical 9:16，与 A0 v3 / B0 v6 横屏 16:9 冲突，未改锁；
  在单镜层加一行「Frame format override」显式覆盖，逐镜登记，待用户裁定。
"""
import json, hashlib
from pathlib import Path

ROOT = Path(r"D:/漫剧/03_西厢记/21集_工作流")
C3 = ROOT / "00_全剧/drafts/C3_场景与道具"
C2 = ROOT / "00_全剧/approved/C2_定妆"
ORIG = Path(r"D:/漫剧/03_西厢记/西厢记_红果漫剧/_bootcamp/mod4_1_orig_xixiang_5panel")
LOCK = ROOT / "_ledger/style_lock_bright02.json"

R4 = C3 / "renders_T4_v1"
R5 = C3 / "renders_T5_v1"

YY = ORIG / "orig_cui_yingying_5panel_2k.jpg"
HN = ORIG / "orig_hong_niang_5panel_2k.jpg"
ZS = C2 / "C2_定妆-张生_v1.jpg"
LFR = C2 / "C2_定妆-老夫人_v1.jpg"
FB = C2 / "C2_定妆-法本_v1.jpg"

OVERRIDE = ("Frame format for this shot (shot-level note): horizontal 16:9 widescreen, landscape composition; "
            "the vertical-format wording in the shared style header does not apply to this frame.")

# ---------------------------------------------------------------- 单镜规格
SPEC = {
    "05-01": dict(
        ep="EP05", scene="S01",
        refs=[("结构静帧", R4 / "T4_结构_CAM_05S01_闺房_门内视.png"),
              ("崔莺莺定妆", YY), ("红娘定妆", HN)],
        body=(
            "Shot scale and lens: medium-long shot at seated eye level, 50mm prime, fixed camera, no camera movement.\n"
            "Set: a modest official family's daughter's inner chamber in a Tang-era temple guest quarter. "
            "Image 1 is a geometry blockout only — rebuild it as a real lived-in room: its flat grey planes are lime-plastered walls "
            "with a plain timber skirting; the recessed opening in the far wall is a paper-lattice window with a slim wooden sill and soft "
            "daylight behind it; the low brown mass in front of the window is a plain cedar couch-bed with a thin mattress and folded bedding; "
            "a small round wooden drum stool sits in the foreground. Keep the camera position, wall proportions, window position and furniture "
            "layout exactly as in image 1.\n"
            "Light: one single soft daylight source from that window falling across the bed and floor; cool-leaning white key light on a clear "
            "spring day; no candles, no oil lamps, no artificial fill, no second key light.\n"
            "People: at the window stands a young noblewoman (image 2 — same face, same high chignon with jade-and-pearl hairpins, ivory "
            "embroidered jacket over a pale celadon skirt), one hand resting on the window sill, half turned away from the room, eyes on the "
            "lattice; near the bed a young maidservant (image 3 — same face, twin buns with coral blossoms, coral-red embroidered short jacket, "
            "pale peach skirt) bends forward and smooths the folded quilt with both hands.\n"
            "Moment: quiet mid-morning; nothing moves but the maid's hands. No folding fan, no letter, no writing brush; the only objects are "
            "the bedding, the bed and the stool."
        ),
    ),
    "05-02": dict(
        ep="EP05", scene="S02",
        refs=[("结构静帧", R4 / "T4_结构_CAM_05S02_闺房门前_向东.png"),
              ("崔老夫人定妆", LFR), ("红娘定妆", HN), ("法本定妆", FB)],
        body=(
            "Shot scale and lens: medium-wide shot, 35mm prime, camera standing on the covered walk looking east along its length, "
            "eye level, fixed camera, no camera movement.\n"
            "Set: the veranda walk outside the guest-quarter chambers of a Buddhist temple. Image 1 is a geometry blockout only — rebuild it as "
            "a real place: the flat grey planes are lime-washed plaster walls, the round reddish columns are plain timber posts carrying a dark "
            "tiled eave, the grey floor is worn square brick paving, and the open side on the left looks out onto a sunlit courtyard. Keep the "
            "camera position, the run of the posts, the width of the walk and the doorway position exactly as in image 1.\n"
            "Light: open daylight from the courtyard on the left raking along the walk under the eave; cool-leaning even daylight, no candles or "
            "lamps, no artificial fill.\n"
            "People: at the chamber door on the left an elderly abbot in an ochre kasaya over a grey robe (image 4) has just knocked, one hand "
            "still raised, his robe hem and collar still disordered from hurrying; in the doorway a young maidservant (image 3) has turned half "
            "back toward the room; a little behind them a stately older woman in a deep-purple embroidered robe with a pearl-and-gold headdress "
            "(image 2) has come up and steadies herself with one hand on the door frame.\n"
            "Moment: the instant before anyone speaks, all three caught mid-turn toward each other. No folding fan, no weapon, no props in hand."
        ),
    ),
    "05-03": dict(
        ep="EP05", scene="S03",
        refs=[("结构静帧", R5 / "T5_结构_CAM_05S03_南门入视.png"),
              ("崔老夫人定妆", LFR), ("法本定妆", FB)],
        body=(
            "Shot scale and lens: wide shot, 24mm prime, camera set just inside the south doorway at standing eye level looking north along the "
            "central aisle, fixed camera, no camera movement.\n"
            "Set: the lecture hall of a Buddhist temple. Image 1 is a geometry blockout only — rebuild it as a real hall: the flat grey planes "
            "are lime-washed walls, the raised platform at the far end is a low stone dais reached by two shallow steps with a plain long table "
            "on it, the brown boards on the floor are square rush kneeling mats laid in rows down both sides of the aisle, the four tall square "
            "shafts are plain timber interior columns, and high on the side walls the openings are clerestory windows. Keep the camera position, "
            "the dais, the steps, the rows of mats and the columns exactly as in image 1.\n"
            "Light: daylight entering from the high side windows only, falling in soft slanted shafts across the hall; cool-leaning white light, "
            "no candles, no incense braziers glowing, no artificial fill.\n"
            "People: on the dais at the far end the matriarch (image 2) sits upright in her deep-purple embroidered robe; beside her stands the "
            "old abbot (image 3) in ochre kasaya. Below the steps, at the left side of the aisle, a young noblewoman in an ivory jacket and pale "
            "celadon skirt stands with a maidservant half a step behind her. Monks in ochre and grey robes kneel on the mats along both sides. "
            "At the near end of the aisle, closest to the camera and seen from behind at three-quarter, a young scholar in a pale celadon robe "
            "with a black sash stands at the tail of the monks' row facing the dais.\n"
            "Moment: stillness, everyone holding still while the woman by the steps takes one pace forward. No folding fan, no weapons drawn."
        ),
    ),
    "05-04": dict(
        ep="EP05", scene="S03",
        refs=[("结构静帧", R5 / "T5_结构_CAM_05S03_主位反打.png"),
              ("崔老夫人定妆", LFR), ("法本定妆", FB), ("张生定妆", ZS)],
        body=(
            "Shot scale and lens: medium-wide shot, 28mm prime, camera placed at the edge of the dais looking south down the hall toward the "
            "open south doorway, eye level, fixed camera, no camera movement.\n"
            "Set: the same lecture hall seen from the dais end. Image 1 is a geometry blockout only — rebuild it as a real hall: lime-washed "
            "walls, rows of square rush kneeling mats on both sides of the central aisle, plain timber columns, and the wide south doorway "
            "standing open onto bright courtyard light. Keep the camera position, the doorway, the rows of mats and the columns exactly as in "
            "image 1.\n"
            "Light: daylight pouring in from the open south doorway behind the assembly, plus soft daylight from high side windows; cool-leaning "
            "white light, no candles, no artificial fill.\n"
            "People: in the left foreground, three-quarter back to camera and partly out of frame, the matriarch (image 2) sits upright on the "
            "dais, one hand flat on her knee; a step behind her on the right the old abbot in ochre kasaya (image 3) has turned toward the hall "
            "and lifts one sleeve as he calls out across it; beyond the empty mats, in the middle of the aisle near the bright doorway, the "
            "young scholar in pale celadon robe and black sash (image 4) stands alone facing the dais; monks in ochre and grey kneel on the "
            "mats at both sides, small in the middle distance.\n"
            "Moment: the call has just gone out and the hall has fallen quiet. No folding fan, no weapons."
        ),
    ),
    "05-05": dict(
        ep="EP05", scene="S03",
        refs=[("结构静帧", R5 / "T5_结构_CAM_05S03_班末轴线.png"),
              ("张生定妆", ZS)],
        body=(
            "Shot scale and lens: medium shot, 50mm prime, camera low at the tail of the monks' row looking north up the aisle toward the dais, "
            "fixed camera, no camera movement.\n"
            "Set: the same lecture hall. Image 1 is a geometry blockout only — rebuild it as a real hall: lime-washed walls, square rush "
            "kneeling mats, timber columns, the low stone dais with its two shallow steps and plain table far away at the end of the aisle. "
            "Keep the camera position, the aisle, the mats and the dais exactly as in image 1.\n"
            "Light: soft slanted daylight from the high side windows on the right, falling on the scholar's shoulder and the floor; cool-leaning "
            "white light with clean soft shadows, no candles, no artificial fill.\n"
            "People: in the near left foreground the out-of-focus shoulder and sleeve of a kneeling monk edge into frame. In the centre, a young "
            "scholar (image 2 — same face, same pale celadon robe with black sash and jade-crowned topknot) stands with his sleeves gathered "
            "closed, chin level, looking toward the dais; monks in ochre and grey kneel on the mats to his right; far behind him the dais and "
            "the two senior figures on it are small and slightly soft.\n"
            "Moment: he has just spoken and closed his sleeves again, and every head is turning toward him. No folding fan, nothing in his hands."
        ),
    ),
    "08-01": dict(
        ep="EP08", scene="S01",
        refs=[("结构静帧", R4 / "T4_结构_CAM_08S01_正厅_南门入视.png"),
              ("崔老夫人定妆", LFR), ("张生定妆", ZS), ("红娘定妆", HN)],
        body=(
            "Shot scale and lens: medium-wide shot, 35mm prime, camera inside the south doorway at standing eye level looking north up the hall, "
            "fixed camera, no camera movement.\n"
            "Set: the main hall of an official family's residence inside a temple guest quarter. Image 1 is a geometry blockout only — rebuild "
            "it as a real hall: lime-plastered walls, a raised stone dais at the far end with a low long table on it, two low dining tables set "
            "one on each side with rush mats and laid dishes and wine cups, paper-lattice windows on both side walls, and a doorway in the north "
            "wall leading into an inner room. Keep the camera position, the dais, the two table positions, the windows and the inner doorway "
            "exactly as in image 1.\n"
            "Light: daylight from the side paper windows and from the doorway behind the camera, even and clean; cool-leaning white daylight, "
            "no candles, no lanterns, no artificial fill.\n"
            "People: on the dais at the far end the matriarch sits upright in her deep-purple embroidered robe (image 2); beside the left-hand "
            "table a young maidservant (image 4 — twin buns with coral blossoms, coral-red embroidered jacket) stands holding a wine ewer; at "
            "the threshold in the foreground, just inside the door and paused for a breath before bowing, the young scholar in pale celadon "
            "robe and black sash (image 3) faces the dais.\n"
            "Moment: the banquet is laid and no one has yet spoken. No folding fan, no letter, nothing in the scholar's hands."
        ),
    ),
    "08-02": dict(
        ep="EP08", scene="S02",
        refs=[("结构静帧", R4 / "T4_结构_CAM_08S01_正厅_主位反打.png"),
              ("崔莺莺定妆", YY), ("崔老夫人定妆", LFR), ("张生定妆", ZS)],
        body=(
            "Shot scale and lens: medium-wide shot, 35mm prime, camera at the edge of the dais looking south across the hall toward the open "
            "south doorway, eye level, fixed camera, no camera movement.\n"
            "Set: the same main hall seen from the dais end. Image 1 is a geometry blockout only — rebuild it as a real hall: lime-plastered "
            "walls, two low dining tables set left and right with rush mats and laid dishes, and the wide south doorway standing open on bright "
            "courtyard light with a timber-framed screen corridor beyond. Keep the camera position, the tables, the doorway and the screen "
            "exactly as in image 1.\n"
            "Light: bright daylight from the open south doorway behind the entering figures, with soft bounce from the plaster walls; "
            "cool-leaning clean daylight, no candles, no lanterns, no artificial fill.\n"
            "People: at the left foreground, three-quarter back to camera and close to the lens, the matriarch (image 3) sits in profile in her "
            "deep-purple embroidered robe; at the right-hand table the young scholar (image 4) has half-risen and turned toward the door; in the "
            "centre, framed in the open doorway, a young noblewoman (image 2 — ivory embroidered jacket, pale celadon skirt, high chignon with "
            "jade-and-pearl hairpins) is just stepping in, one hand on her maid's arm, her steps slow, the hem of her skirt still in the doorway.\n"
            "Moment: she has come in and the hall has gone still to watch her. No folding fan, no letter."
        ),
    ),
    "08-03": dict(
        ep="EP08", scene="S02",
        refs=[("结构静帧", R4 / "T4_结构_CAM_08S02_正厅_东南斜视.png"),
              ("崔老夫人定妆", LFR), ("崔莺莺定妆", YY), ("张生定妆", ZS)],
        body=(
            "Shot scale and lens: medium-wide shot, 40mm prime, camera in the south-east corner of the hall looking north-west across the laid "
            "tables, fixed camera, no camera movement.\n"
            "Set: the same main hall from the corner: lime-plastered walls, a paper-lattice window in the west wall, two low dining tables with "
            "rush mats and laid dishes, the low stone dais with its table at the far end. Image 1 is a geometry blockout only — rebuild it as a "
            "real hall and keep the camera position, the window, the tables and the dais exactly as in image 1.\n"
            "Light: soft daylight from the west paper window and from high openings, falling flat and even across the tables; cool-leaning "
            "daylight, subdued but still luminous, no candles, no lanterns, no artificial fill.\n"
            "People: on the dais at the back the matriarch (image 2) has just set her tea cup down at the centre of the table and her hand is "
            "still on it, her face composed; standing before the tables in the middle of the hall the young noblewoman (image 3) holds herself "
            "straight with both hands at her sides and does not bow; at the side table the young scholar (image 4) has turned half away with one "
            "hand stopped on his knee.\n"
            "Moment: the sentence has just been spoken and the whole hall has gone silent. No folding fan."
        ),
    ),
    "08-04": dict(
        ep="EP08", scene="S03",
        refs=[("结构静帧", R4 / "T4_结构_CAM_08S02_正厅_东南斜视.png"),
              ("崔莺莺定妆", YY), ("张生定妆", ZS), ("崔老夫人定妆", LFR)],
        body=(
            "Shot scale and lens: medium shot, 85mm prime, camera lower and tighter from the south-east corner of the hall looking north-west "
            "across one laid table, fixed camera, no camera movement.\n"
            "Set: the same main hall at table level: a low cedar dining table with lacquer dishes and a wine ewer, rush mats, lime-plastered "
            "wall with a paper-lattice window behind, the edge of the stone dais soft in the background. Image 1 is a geometry blockout only — "
            "rebuild it as a real hall and keep the corner camera position, the window wall and the table placement exactly as in image 1.\n"
            "Light: soft daylight from the west paper window raking across the table, clean and cool-leaning, no candles, no lanterns, no "
            "artificial fill.\n"
            "People: in the centre the young noblewoman (image 2 — same face, ivory embroidered jacket, pale celadon skirt) has come up to the "
            "scholar's table and holds a warm wine cup out with both hands, her neck bent and her eyes lowered; the young scholar (image 3) has "
            "not taken it — his hand stays flat on the table beside a small spill of wine on the wood; behind them at the dais, small and "
            "softly out of focus, the matriarch (image 4) watches with her hands still.\n"
            "Moment: the cup hangs in the air between them, neither taken nor withdrawn. No folding fan."
        ),
    ),
    "08-05": dict(
        ep="EP08", scene="S04",
        refs=[("结构静帧", R4 / "T4_结构_CAM_08S04_廊下_东向西.png"),
              ("红娘定妆", HN), ("张生定妆", ZS)],
        body=(
            "Shot scale and lens: medium-wide shot, 35mm prime, camera on the covered walk of the study courtyard looking west along it, eye "
            "level, fixed camera, no camera movement.\n"
            "Set: a covered veranda beside the guest study. Image 1 is a geometry blockout only — rebuild it as a real place: round reddish "
            "timber posts along the open left side carrying a dark tiled eave, lime-plastered wall with a wooden study door on the right, worn "
            "grey brick paving, and beyond the posts a sunlit courtyard with low white walls. Keep the camera position, the run of posts, the "
            "door and the wooden table at the left exactly as in image 1.\n"
            "Light: low late-afternoon daylight slanting in from the courtyard on the left, long soft post shadows crossing the brick floor; "
            "cool-leaning afternoon light, no candles, no lanterns, no artificial fill.\n"
            "People: on the walk a young maidservant (image 2 — twin buns with coral blossoms, coral-red embroidered jacket, pale peach skirt) "
            "holds the young scholar's forearm with one hand and leads him toward the study door on the right; the scholar (image 3 — pale "
            "celadon robe, black sash, jade-crowned topknot) walks with heavy steps, head a little low; on the low wooden table against the "
            "posts at the left lies a wrapped qin in a plain cloth cover, still tied.\n"
            "Moment: they have taken only a few steps; the shadow of a post has just reached the scholar's feet. No folding fan, no letter."
        ),
    ),
}

ORDER = ["05-01", "05-02", "05-03", "05-04", "05-05", "08-01", "08-02", "08-03", "08-04", "08-05"]


def lock():
    d = json.loads(LOCK.read_text(encoding="utf-8"))
    return d["global_style_head"], d["global_style_tail"], d


def compile_prompt(shot):
    head, tail, _ = lock()
    sp = SPEC[shot]
    return head + "\n\n" + OVERRIDE + "\n\n" + sp["body"] + "\n\n" + tail


def sha(p: Path):
    return hashlib.sha256(p.read_bytes()).hexdigest()


if __name__ == "__main__":
    out = ROOT / "_ledger/_tools/d1_prompts"
    out.mkdir(parents=True, exist_ok=True)
    for s in ORDER:
        p = compile_prompt(s)
        (out / f"{s}.txt").write_text(p, encoding="utf-8")
        sp = SPEC[s]
        refs = " | ".join(f"{n}:{Path(v).name}" for n, v in sp["refs"])
        print(s, len(p), "chars", sp["ep"], sp["scene"], "refs=", len(sp["refs"]))
        print("   ", refs)
    bad = [w for w in ["8k", "masterpiece", "ultra-detailed", "hyperrealistic", "lustrous", "gilded",
                       "unretouched pores", "cinematic perfection", "glossy", "studio lighting"]
           if any(w in SPEC[s]["body"].lower() for s in ORDER)]
    print("banned_ai_gloss_words in bodies:", bad or "0 命中")
