# -*- coding: utf-8 -*-
"""C4 杜确试音候选生成（2026-12-22 16:30，用户「按照你的建议做」）。

按 A2_人物卡_v2.md §2.5 四要素：沉稳英武的青年男声，中音偏沉、语速稳，
句尾收得短、不拖腔，喊阵时短促有力。三条候选均避开旧树已用 7 个男声
（taocheng/qingcang/ruyayichen/shaonianzixin/liufei/m191/dayi）与郑恒 Orus。
输出 48kHz / 16-bit / 立体声 WAV，统一「日常对话 + 0.6s 静音 + 阵前喊令」两段。
密钥从环境变量 VOLC_TTS_KEY 读取，绝不打印。
"""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, r"d:\漫剧\03_西厢记\西厢记_红果漫剧\audio")
import gen_ep01_doubao_tts_v2 as tts_mod  # noqa: E402

FFMPEG = r"C:\Users\acer\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-7.0.2-full_build\bin\ffmpeg.exe"
OUT_DIR = Path(r"D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C4_声音资产\试音候选_杜确")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# 固定测试台词：日常（稳／句尾短收）＋ 阵前喊令（短促有力）
LINE_CALM = "下官离了蒲关，到普救寺。第一来庆贺兄弟，第二来与你成就亲事。"
LINE_BATTLE = "孙飞虎听者！杜确在此，速速退兵，饶你一命！"
EMO_CALM = "28岁白马将军杜确，沉稳英武的青年男声，中音偏沉、语速稳，句尾收得短、不拖腔，对张生说话从容笃定，不豪吼不拖长音"
EMO_BATTLE = "28岁白马将军杜确阵前喝令，沉稳英武的青年男声，中音偏沉，短促有力、字字斩钉截铁，句尾猛收不拖腔，不嘶吼不油滑"

CANDIDATES = [
    ("A_高冷沉稳", "zh_male_gaolengchenwen_uranus_bigtts", "高冷沉稳 2.0（中音偏沉、句尾短收最贴）", -2, 4, 4, 12),
    ("B_霸气青叔", "zh_male_baqiqingshu_uranus_bigtts", "霸气青叔 2.0（英武威严、号令方向）", -2, 4, 4, 14),
    ("C_儒雅青年", "zh_male_ruyaqingnian_uranus_bigtts", "儒雅青年 2.0（青年感对照，与张生区分）", 0, 4, 2, 12),
]


def run_ffmpeg(args):
    r = subprocess.run([FFMPEG, "-y", "-loglevel", "error"] + args, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg failed: " + r.stderr[-400:])
    if r.stderr.strip():
        print("FFMPEG_STDERR:", r.stderr.strip()[-300:], flush=True)


def spec(p):
    r = subprocess.run(
        [FFMPEG.replace("ffmpeg.exe", "ffprobe.exe"), "-v", "error",
         "-show_entries", "format=duration:stream=codec_name,sample_rate,channels,bits_per_sample",
         "-of", "default=noprint_wrappers=1", str(p)],
        capture_output=True, text=True, check=True,
    )
    return r.stdout.strip().replace("\n", " | ")


results = []
for label, speaker, desc, rate_calm, loud_calm, rate_battle, loud_battle in CANDIDATES:
    t0 = time.time()
    p_calm_mp3 = OUT_DIR / f"_tmp_{label}_calm.mp3"
    p_battle_mp3 = OUT_DIR / f"_tmp_{label}_battle.mp3"
    p_calm_wav = OUT_DIR / f"_tmp_{label}_calm.wav"
    p_battle_wav = OUT_DIR / f"_tmp_{label}_battle.wav"
    p_out = OUT_DIR / f"C4_杜确试音_{label}.wav"
    for src, text, emo, rate, loud, dst in [
        (speaker, LINE_CALM, EMO_CALM, rate_calm, loud_calm, p_calm_mp3),
        (speaker, LINE_BATTLE, EMO_BATTLE, rate_battle, loud_battle, p_battle_mp3),
    ]:
        res = tts_mod.synth_tts(src, text, str(dst), emotion=emo, speech_rate=rate, loudness_rate=loud)
        if not isinstance(res, str) or not res.startswith("OK") or not dst.exists() or dst.stat().st_size < 8000:
            raise RuntimeError(f"TTS failed for {label} {dst.name}: {res}")
    run_ffmpeg(["-i", str(p_calm_mp3), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(p_calm_wav)])
    run_ffmpeg(["-i", str(p_battle_mp3), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(p_battle_wav)])
    run_ffmpeg([
        "-i", str(p_calm_wav), "-i", str(p_battle_wav),
        "-filter_complex", "[0:a]apad=pad_dur=0.6[a0];[a0][1:a]concat=n=2:v=0:a=1[out]",
        "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(p_out),
    ])
    for tmp in [p_calm_mp3, p_battle_mp3, p_calm_wav, p_battle_wav]:
        tmp.unlink(missing_ok=True)
    b = p_out.read_bytes()
    results.append({
        "label": label, "speaker": speaker, "desc": desc,
        "speech_rate": [rate_calm, rate_battle], "loudness_rate": [loud_calm, loud_battle],
        "path": str(p_out), "size_bytes": len(b),
        "sha256": hashlib.sha256(b).hexdigest(), "spec": spec(p_out),
        "elapsed_sec": round(time.time() - t0, 1),
    })
    print("OK", label, len(b), results[-1]["sha256"][:16], results[-1]["spec"], f"{results[-1]['elapsed_sec']}s", flush=True)

report = {
    "task": "C4 杜确试音候选 3 条（用户 2026-12-22 16:29 批准按建议做）",
    "voice_spec": "沉稳英武的青年男声，中音偏沉、语速稳，句尾收得短、不拖腔，喊阵时短促有力（A2 人物卡 v2 §2.5 逐字）",
    "line_calm": LINE_CALM, "line_battle": LINE_BATTLE,
    "emo_calm": EMO_CALM, "emo_battle": EMO_BATTLE,
    "engine": "火山豆包 Seed-TTS 2.0（seed-tts-2.0，VOLC_TTS_KEY 环境变量，仅用于本批试音候选）",
    "postprocess": "ffmpeg 统一 48kHz / 16-bit / 立体声 WAV；日常段 + 0.6s 静音 + 阵前喊令段拼接",
    "candidates": results,
}
(OUT_DIR / "_试音参数与哈希.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
print("=== ALL 3 DONE ===", flush=True)
