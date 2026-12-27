# -*- coding: utf-8 -*-
"""Assemble final stem deliverables + metrics + contact sheets for the LumaCraft audio-separation test."""
import json, os, shutil, sys, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal

BASE = sys.argv[1]  # .../SCNET_LumaCraft_测试音频分轨_v1
SRC = os.path.join(BASE, "_audiosep_out")
BANDS = [(20, 150), (150, 500), (500, 1500), (1500, 4000), (4000, 9000), (9000, 16000)]

CLIPS = {
    "S01-C14-P1": {
        "mix_src": os.path.join(BASE, "输入", "S01-C14-P1_多参考_原混音_v1.wav"),
        "mix_out": "S01-C14-P1_多参考_原混音_mono32k_v1.wav",
        "dir": "分轨_S01-C14-P1_多参考",
        "sheet": "S01-C14-P1_多参考_分轨频谱对照_v1.png",
        "stems": [
            ("footsteps", "01_脚步_footsteps.wav", "footsteps"),
            ("birds", "02_鸟鸣_birds.wav", "birds"),
            ("cloth", "03_衣料摩擦_cloth.wav", "cloth rustle"),
            ("wind", "04_微风_wind.wav", "wind"),
            ("chimes", "05_风铃_chimes.wav", "wind chimes"),
            ("bell", "06_钟磬_bell.wav", "bell"),
        ],
    },
    "S04-C06-P1": {
        "mix_src": os.path.join(BASE, "输入", "S04-C06-P1_文本_原混音_v1.wav"),
        "mix_out": "S04-C06-P1_文本_原混音_mono32k_v1.wav",
        "dir": "分轨_S04-C06-P1_文本",
        "sheet": "S04-C06-P1_文本_分轨频谱对照_v1.png",
        "stems": [
            ("speech", "01_人声_speech.wav", "speech"),
            ("keys", "02_钥匙串_keys.wav", "keys"),
            ("footsteps", "03_脚步_footsteps.wav", "footsteps"),
            ("birds", "04_鸟鸣_birds.wav", "birds"),
            ("chimes", "05_风铃_chimes.wav", "wind chimes"),
            ("bell", "06_钟磬_bell.wav", "bell"),
        ],
    },
}

def rd(p):
    w = wave.open(p, "rb"); ch = w.getnchannels(); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0
    return (x.reshape(-1, ch).mean(1) if ch > 1 else x), sr, ch

def wr(p, x, sr):
    y = np.clip(x, -1, 1)
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(np.round(y * 32767).astype("<i2").tobytes())

def db(v): return round(float(20 * np.log10(max(float(v), 1e-9))), 1)

def bands(x, sr):
    f, p = signal.welch(x, sr, nperseg=min(4096, len(x)))
    tot = p.sum() + 1e-20
    out = {}
    for a, b in BANDS:
        out[f"{a}-{b}"] = {"db_rel_total": round(float(10 * np.log10(p[(f >= a) & (f < b)].sum() / tot + 1e-12)), 1),
                           "pct": round(float(p[(f >= a) & (f < b)].sum() / tot) * 100, 1)}
    return out

os.makedirs(os.path.join(BASE, "原混音"), exist_ok=True)
os.makedirs(os.path.join(BASE, "图表"), exist_ok=True)
report = {"method": "AudioSep (zero-shot text-queried separation, 32 kHz mono, CPU, checkpoint audiosep_base_4M_steps.ckpt)", "clips": {}}
pairwise_all = {}

for clip, cfg in CLIPS.items():
    ddir = os.path.join(BASE, cfg["dir"]); os.makedirs(ddir, exist_ok=True)
    mix, sr, _ = rd(cfg["mix_src"])
    wr(os.path.join(BASE, "原混音", cfg["mix_out"]), mix, sr)
    stems = {}
    for sid, fn, label in cfg["stems"]:
        x, sr2, _ = rd(os.path.join(SRC, clip, sid + ".wav"))
        assert sr2 == sr
        stems[sid] = (x, label)
        wr(os.path.join(ddir, fn), x, sr)
    rec = {"sr": sr, "mix": {"dur_s": round(len(mix) / sr, 3), "rms_dbfs": db(mix.std()), "peak_dbfs": db(np.abs(mix).max()), "bands": bands(mix, sr)}, "stems": {}}
    for sid, (x, label) in stems.items():
        n = min(len(mix), len(x)); m = mix[:n]; v = x[:n]
        corr = float(np.corrcoef(m, v)[0, 1]); gain = float(np.dot(m, v) / np.dot(m, m)); res = m - gain * v
        rec["stems"][sid] = {
            "label": label, "rms_dbfs": db(v.std()), "peak_dbfs": db(np.abs(v).max()),
            "ratio_to_mix_db": round(db(v.std()) - db(m.std()), 1),
            "corr_with_mix": round(corr, 3), "proj_gain": round(gain, 3),
            "residual_after_gain_subtract_dbfs": db(res.std()),
            "bands": bands(v, sr),
        }
    ids = [s[0] for s in cfg["stems"]]
    pw = {}
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            va, vb = stems[a][0], stems[b][0]; n = min(len(va), len(vb))
            pw[f"{a}~{b}"] = round(float(np.corrcoef(va[:n], vb[:n])[0, 1]), 3)
    rec["pairwise_corr"] = pw
    report["clips"][clip] = rec

    # contact sheet: mix + stems
    panels = [("mix (original)", mix)] + [(lab, stems[sid][0]) for sid, _, lab in cfg["stems"]]
    fig, axes = plt.subplots(len(panels), 1, figsize=(10, 1.55 * len(panels)), sharex=True)
    for ax, (title, y) in zip(axes, panels):
        f, t, S = signal.spectrogram(y, sr, nperseg=1024, noverlap=768, nfft=2048)
        S = 10 * np.log10(S + 1e-12)
        m = f <= 12000
        im = ax.pcolormesh(t, f[m] / 1000, S[m], shading="auto", cmap="magma", vmin=S.max() - 75, vmax=S.max())
        rms = 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9)
        ax.set_ylabel("kHz"); ax.set_title(f"{title}   rms {rms:.1f} dBFS", loc="left", fontsize=9)
        ax.set_yticks([0, 4, 8, 12])
    axes[-1].set_xlabel("seconds")
    fig.suptitle(f"AudioSep stems - {clip} (mono 32 kHz, spectrogram 0-12 kHz)", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    fig.savefig(os.path.join(BASE, "图表", cfg["sheet"]), dpi=110)
    plt.close(fig)

with open(os.path.join(BASE, "分轨指标_v1.json"), "w", encoding="utf-8") as fh:
    json.dump(report, fh, ensure_ascii=False, indent=1)

for clip, rec in report["clips"].items():
    print("==", clip, "mix rms", rec["mix"]["rms_dbfs"], "peak", rec["mix"]["peak_dbfs"])
    for sid, r in rec["stems"].items():
        b = r["bands"]
        print(f"  {sid:9s} rms {r['rms_dbfs']:6.1f} ({r['ratio_to_mix_db']:+5.1f} vs mix) peak {r['peak_dbfs']:6.1f} corr {r['corr_with_mix']:+.3f} gain {r['proj_gain']:+.3f} | 20-150 {b['20-150']['pct']:4.1f}% 150-500 {b['150-500']['pct']:4.1f}% 500-1.5k {b['500-1500']['pct']:4.1f}% 1.5-4k {b['1500-4000']['pct']:4.1f}% 4-9k {b['4000-9000']['pct']:4.1f}% 9-16k {b['9000-16000']['pct']:4.1f}%")
    print("  pairwise:", {k: v for k, v in rec["pairwise_corr"].items() if abs(v) >= 0.5})
