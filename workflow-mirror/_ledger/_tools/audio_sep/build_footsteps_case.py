# -*- coding: utf-8 -*-
"""Assemble stems folder + metrics + contact sheet for the single-source footsteps test clip."""
import json, os, shutil, sys, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal

BASE = sys.argv[1]  # .../平台测试_SCNET_LumaCraft_单源脚步_5s_v1
SRC = os.path.join(BASE, "_audiosep_out")
OUTDIR = os.path.join(BASE, "分轨_AudioSep")
FIG = os.path.join(BASE, "图表")
os.makedirs(OUTDIR, exist_ok=True); os.makedirs(FIG, exist_ok=True)
BANDS = [(20, 150), (150, 500), (500, 1500), (1500, 4000), (4000, 9000), (9000, 16000)]
FILES = [("footsteps", "01_脚步_footsteps.wav"), ("wood_steps", "02_木地板脚步_wood_steps.wav"),
         ("speech", "03_人声_speech.wav"), ("cloth", "04_衣料_cloth.wav"), ("birds", "05_鸟鸣_birds.wav"),
         ("chimes", "06_风铃_chimes.wav"), ("bell", "07_钟磬_bell.wav"), ("wind", "08_微风_wind.wav")]

def rd(p):
    w = wave.open(p, "rb"); ch = w.getnchannels(); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0
    return (x.reshape(-1, ch).mean(1) if ch > 1 else x), sr

def db(v): return round(float(20 * np.log10(max(float(v), 1e-9))), 1)

def bands(x, sr):
    f, p = signal.welch(x, sr, nperseg=min(4096, len(x))); tot = p.sum() + 1e-20
    return {f"{a}-{b}": {"db_rel_total": round(float(10 * np.log10(p[(f >= a) & (f < b)].sum() / tot + 1e-12)), 1),
                          "pct": round(float(p[(f >= a) & (f < b)].sum() / tot) * 100, 1)} for a, b in BANDS}

mix, sr = rd(os.path.join(BASE, "audio_v1.wav"))
stems = {}
for sid, fn in FILES:
    x, sr2 = rd(os.path.join(SRC, sid + ".wav")); assert sr2 == sr
    stems[sid] = x
    shutil.copyfile(os.path.join(SRC, sid + ".wav"), os.path.join(OUTDIR, fn))

rep = {"clip": os.path.basename(BASE), "sr": sr, "method": "AudioSep zero-shot text-queried separation (32 kHz mono, CPU)",
       "mix": {"dur_s": round(len(mix) / sr, 3), "rms_dbfs": db(mix.std()), "peak_dbfs": db(np.abs(mix).max()), "bands": bands(mix, sr)}, "stems": {}}
for sid, fn in FILES:
    v = stems[sid]; n = min(len(mix), len(v)); m = mix[:n]; vv = v[:n]
    corr = float(np.corrcoef(m, vv)[0, 1]); gain = float(np.dot(m, vv) / np.dot(m, m)); res = m - gain * vv
    clicks_share = None
    mask = np.zeros(n, bool)
    for tc in (2.03, 3.735):
        i0 = max(0, int((tc - 0.03) * sr)); i1 = min(n, int((tc + 0.03) * sr)); mask[i0:i1] = True
    clicks_share = round(float((vv[mask] ** 2).sum() / ((vv ** 2).sum() + 1e-20)) * 100, 1)
    rep["stems"][sid] = {"file": fn, "rms_dbfs": db(v.std()), "peak_dbfs": db(np.abs(v).max()),
                         "ratio_to_mix_db": round(db(v.std()) - db(mix.std()), 1), "corr_with_mix": round(corr, 3),
                         "proj_gain": round(gain, 3), "residual_after_gain_subtract_dbfs": db(res.std()),
                         "energy_share_in_2_click_windows_pct": clicks_share, "bands": bands(v, sr)}
pw = {}
ids = [f[0] for f in FILES]
for i, a in enumerate(ids):
    for b in ids[i + 1:]:
        n = min(len(stems[a]), len(stems[b]))
        pw[f"{a}~{b}"] = round(float(np.corrcoef(stems[a][:n], stems[b][:n])[0, 1]), 3)
rep["pairwise_corr"] = pw
json.dump(rep, open(os.path.join(BASE, "分轨指标_v1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 3x3 contact sheet: mix + 8 stems
panels = [("native mix (audio_v1.wav)", mix)] + [(sid, stems[sid]) for sid, fn in FILES]
fig, axes = plt.subplots(3, 3, figsize=(15, 8.6))
for ax, (title, y) in zip(axes.flat, panels):
    f, t, S = signal.spectrogram(y, sr, nperseg=1024, noverlap=768, nfft=2048)
    S = 10 * np.log10(S + 1e-12); mk = f <= 12000
    ax.pcolormesh(t, f[mk] / 1000, S[mk], shading="auto", cmap="magma", vmin=S.max() - 75, vmax=S.max())
    ax.set_title(f"{title} | rms {20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9):.1f} dBFS", fontsize=8.5, loc="left")
    ax.set_ylabel("kHz"); ax.set_yticks([0, 4, 8, 12])
    if title.startswith("native"): ax.set_xlabel("seconds")
fig.suptitle("Single-source footsteps clip - AudioSep stems (mono 32 kHz, 0-12 kHz)", fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(os.path.join(FIG, "单源脚步_分轨频谱对照_v1.png"), dpi=110); plt.close(fig)

for sid, r in rep["stems"].items():
    print(f"{sid:10s} rms {r['rms_dbfs']:6.1f} vs_mix {r['ratio_to_mix_db']:+5.1f} corr {r['corr_with_mix']:+.3f} gain {r['proj_gain']:+.3f} clicks_share {r['energy_share_in_2_click_windows_pct']:5.1f}% | " + " ".join(f"{k}:{v['pct']}%" for k, v in r['bands'].items()))
print("high pairwise (>0.9):", {k: v for k, v in pw.items() if abs(v) > 0.9})
