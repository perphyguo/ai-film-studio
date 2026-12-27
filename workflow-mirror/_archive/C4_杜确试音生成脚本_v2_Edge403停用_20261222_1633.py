# -*- coding: utf-8 -*-
"""C4 杜确试音候选生成 v2（2026-12-22 16:32，Edge TTS 通道）。

v1 火山豆包 Seed-TTS 2.0 因账号资源授权过期（全部音色 HTTP 403
code=45000030 requested resource not granted）停用，v1 已迁 _archive/。
本版用本机 edge-tts（无需密钥）出 3 条中文男声候选，与旧树全部火山声线
及郑恒 Orus 天然不撞。按 A2_人物卡_v2.md §2.5 四要素：沉稳英武的青年男声，
中音偏沉、语速稳，句尾收得短、不拖腔，喊阵时短促有力。
输出 48kHz / 16-bit / 立体声 WAV，统一「日常对话 + 0.6s 静音 + 阵前喊令」两段。
"""
import asyncio
import hashlib
import json
import subprocess
import time
from pathlib import Path

import edge_tts

FFMPEG = r"C:\Users\acer\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-7.0.2-full_build\bin\ffmpeg.exe"
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")
OUT_DIR = Path(r"D:\漫剧\03_西厢记\21集_工作流\00_全剧\drafts\C4_声音资产\试音候选_杜确")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# 固定测试台词：日常（稳／句尾短收）＋ 阵前喊令（短促有力）
LINE_CALM = "下官离了蒲关，到普救寺。第一来庆贺兄弟，第二来与你成就亲事。"
LINE_BATTLE = "孙飞虎听者！杜确在此，速速退兵，饶你一命！"

# (标签, Edge 音色, 说明, 日常 rate/pitch/volume, 喊阵 rate/pitch/volume)
CANDIDATES = [
    ("A_云健沉稳", "zh-CN-YunjianNeural", "云健（Sports/Novel·Passion）：沉稳英武、中音偏沉、短促有力，首推",
     "-6%", "-8Hz", "+0%", "+8%", "-6Hz", "+14%"),
    ("B_云扬端稳", "zh-CN-YunyangNeural", "云扬（News·Professional/Reliable）：语速稳、句尾干净利落",
     "-6%", "-10Hz", "+0%", "+6%", "-8Hz", "+12%"),
    ("C_云希青年降调", "zh-CN-YunxiNeural", "云希（Novel·Lively/Sunshine）降调压沉：青年感对照，与张生区分",
     "-8%", "-16Hz", "+0%", "+4%", "-12Hz", "+12%"),
]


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


async def synth(text, voice, rate, pitch, volume, dst):
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume)
    await comm.save(str(dst))


async def main():
    results = []
    for (label, voice, desc, r_calm, p_calm, v_calm, r_battle, p_battle, v_battle) in CANDIDATES:
        t0 = time.time()
        p_calm_mp3 = OUT_DIR / f"_tmp_{label}_calm.mp3"
        p_battle_mp3 = OUT_DIR / f"_tmp_{label}_battle.mp3"
        p_calm_wav = OUT_DIR / f"_tmp_{label}_calm.wav"
        p_battle_wav = OUT_DIR / f"_tmp_{label}_battle.wav"
        p_out = OUT_DIR / f"C4_杜确试音_{label}.wav"
        await synth(LINE_CALM, voice, r_calm, p_calm, v_calm, p_calm_mp3)
        await synth(LINE_BATTLE, voice, r_battle, p_battle, v_battle, p_battle_mp3)
        for src, dst in [(p_calm_mp3, p_calm_wav), (p_battle_mp3, p_battle_wav)]:
            if not src.exists() or src.stat().st_size < 8000:
                raise RuntimeError(f"TTS produced no audio: {src.name}")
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
            "label": label, "voice": voice, "desc": desc,
            "calm": {"rate": r_calm, "pitch": p_calm, "volume": v_calm},
            "battle": {"rate": r_battle, "pitch": p_battle, "volume": v_battle},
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
        "engine": "Edge TTS（本机 edge-tts，无需密钥）；v1 火山 Seed-TTS 2.0 账号资源 403 停用，脚本迁 _archive/",
        "postprocess": "ffmpeg 统一 48kHz / 16-bit / 立体声 WAV；日常段 + 0.6s 静音 + 阵前喊令段拼接",
        "candidates": results,
    }
    (OUT_DIR / "_试音参数与哈希.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print("=== ALL 3 DONE ===", flush=True)


asyncio.run(main())
