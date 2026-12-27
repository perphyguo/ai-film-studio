# -*- coding: utf-8 -*-
"""C4 杜确试音候选生成 v3（2026-12-22 16:33，MiniMax speech-2.8-hd 通道）。

通道排查记录：v1 火山豆包 Seed-TTS 2.0 账号资源 403（全部音色 45000030）
→ v2 Edge TTS WebSocket 握手 403 → 旧树 IndexTTS 2.5 服务 503 →
本版 MiniMax TTS（MINIMAX_API_KEY 环境变量，探测 6 条可用男声系统音色）成功。
按 A2_人物卡_v2.md §2.5 四要素：沉稳英武的青年男声，中音偏沉、语速稳，
句尾收得短、不拖腔，喊阵时短促有力。三条候选均不与已锁五条（张生/莺莺/
红娘/老夫人/郑恒 Orus）撞音色。输出 48kHz / 16-bit / 立体声 WAV，
统一「日常对话 + 0.6s 静音 + 阵前喊令」两段。密钥绝不打印。
"""
import hashlib
import json
import os
import subprocess
import time
import urllib.request
from pathlib import Path

FFMPEG = r"C:\Users\acer\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-7.0.2-full_build\bin\ffmpeg.exe"
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
OUT_DIR = Path(r"D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C4_声音资产\试音候选_杜确")
OUT_DIR.mkdir(parents=True, exist_ok=True)
URL = "https://api.minimaxi.com/v1/t2a_v2"
API_KEY = os.environ.get("MINIMAX_API_KEY", "").strip()
if not API_KEY:
    raise RuntimeError("MINIMAX_API_KEY not set")

LINE_CALM = "下官离了蒲关，到普救寺。第一来庆贺兄弟，第二来与你成就亲事。"
LINE_BATTLE = "孙飞虎听者！杜确在此，速速退兵，饶你一命！"

# (标签, voice_id, 说明, 日常 speed/pitch/emotion, 喊阵 speed/pitch/emotion)
CANDIDATES = [
    ("A_霸道英武", "male-qn-badao", "霸道男声（英武号令、句尾猛收，首推）",
     0.94, -2, "calm", 1.06, -2, "angry"),
    ("B_精英沉稳", "male-qn-jingying", "精英男声（中音偏沉、语速稳、句尾利落）",
     0.94, -3, "calm", 1.04, -3, "angry"),
    ("C_绅士内敛", "Chinese (Mandarin)_Gentleman", "绅士男声（沉稳内敛对照，与张生清朗温润区分）",
     0.96, -2, "calm", 1.06, -2, "angry"),
]


def synth(vid, text, speed, pitch, emotion, dst):
    payload = {
        "model": "speech-2.8-hd",
        "text": text,
        "stream": False,
        "voice_setting": {"voice_id": vid, "speed": speed, "vol": 1.0, "pitch": pitch, "emotion": emotion},
        "audio_setting": {"sample_rate": 32000, "bitrate": 128000, "format": "mp3", "channel": 1},
    }
    req = urllib.request.Request(
        URL, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}, method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            j = json.loads(r.read().decode("utf-8"))
        if j.get("base_resp", {}).get("status_code", -1) != 0:
            raise RuntimeError(str(j.get("base_resp")))
        audio = j["data"]["audio"]
        dst.write_bytes(bytes.fromhex(audio))
        return emotion
    except Exception as e:
        if emotion != "calm":
            print("  emotion fallback to calm:", str(e)[:120], flush=True)
            return synth(vid, text, speed, pitch, "calm", dst)
        raise


def run_ffmpeg(args):
    r = subprocess.run([FFMPEG, "-y", "-loglevel", "error"] + args, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg failed: " + r.stderr[-400:])
    if r.stderr.strip():
        print("FFMPEG_STDERR:", r.stderr.strip()[-300:], flush=True)


def spec(p):
    r = subprocess.run(
        [FFPROBE, "-v", "error",
         "-show_entries", "format=duration:stream=codec_name,sample_rate,channels,bits_per_sample",
         "-of", "default=noprint_wrappers=1", str(p)],
        capture_output=True, text=True, check=True,
    )
    return r.stdout.strip().replace("\n", " | ")


results = []
for (label, vid, desc, sc, pc, ec, sb, pb, eb) in CANDIDATES:
    t0 = time.time()
    p_calm_mp3 = OUT_DIR / f"_tmp_{label}_calm.mp3"
    p_battle_mp3 = OUT_DIR / f"_tmp_{label}_battle.mp3"
    p_calm_wav = OUT_DIR / f"_tmp_{label}_calm.wav"
    p_battle_wav = OUT_DIR / f"_tmp_{label}_battle.wav"
    p_out = OUT_DIR / f"C4_杜确试音_{label}.wav"
    ec_used = synth(vid, LINE_CALM, sc, pc, ec, p_calm_mp3)
    eb_used = synth(vid, LINE_BATTLE, sb, pb, eb, p_battle_mp3)
    for src, dst in [(p_calm_mp3, p_calm_wav), (p_battle_mp3, p_battle_wav)]:
        run_ffmpeg(["-i", str(src), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(dst)])
    run_ffmpeg([
        "-i", str(p_calm_wav), "-i", str(p_battle_wav),
        "-filter_complex", "[0:a]apad=pad_dur=0.6[a0];[a0][1:a]concat=n=2:v=0:a=1[out]",
        "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(p_out),
    ])
    for tmp in [p_calm_mp3, p_battle_mp3, p_calm_wav, p_battle_wav]:
        tmp.unlink(missing_ok=True)
    b = p_out.read_bytes()
    results.append({
        "label": label, "voice_id": vid, "desc": desc,
        "calm": {"speed": sc, "pitch": pc, "emotion": ec_used},
        "battle": {"speed": sb, "pitch": pb, "emotion": eb_used},
        "path": str(p_out), "size_bytes": len(b),
        "sha256": hashlib.sha256(b).hexdigest(), "spec": spec(p_out),
        "elapsed_sec": round(time.time() - t0, 1),
    })
    print("OK", label, len(b), results[-1]["sha256"][:16], results[-1]["spec"],
          f"{results[-1]['elapsed_sec']}s", flush=True)

report = {
    "task": "C4 杜确试音候选 3 条（用户 2026-12-22 16:29 批准按建议做）",
    "voice_spec": "沉稳英武的青年男声，中音偏沉、语速稳，句尾收得短、不拖腔，喊阵时短促有力（A2 人物卡 v2 §2.5 逐字）",
    "line_calm": LINE_CALM, "line_battle": LINE_BATTLE,
    "engine": "MiniMax speech-2.8-hd 系统音色（MINIMAX_API_KEY 环境变量）；火山 403 / Edge 403 / IndexTTS 503 三通道排查见 C3_开工说明_v1.md §25",
    "postprocess": "ffmpeg 统一 48kHz / 16-bit / 立体声 WAV；日常段 + 0.6s 静音 + 阵前喊令段拼接",
    "candidates": results,
}
(OUT_DIR / "_试音参数与哈希.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
)
print("=== ALL 3 DONE ===", flush=True)
