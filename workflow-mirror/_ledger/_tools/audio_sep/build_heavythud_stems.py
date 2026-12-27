# -*- coding: utf-8 -*-
"""Assemble stems folder + metrics + spectrogram sheets for the v2 heavy-thud 10 s footsteps clip.
Usage: python build_heavythud_stems.py <v2_base_dir>
"""
import json, os, shutil, sys, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal

BASE = sys.argv[1]
SRC = os.path.join(BASE, "_audiosep_out")
OUTDIR = os.path.join(BASE, "分轨_AudioSep")
FIG = os.path.join(BASE, "图表")
os.makedirs(OUTDIR, exist_ok=True); os.makedirs(FIG, exist_ok=True)
BANDS = [(20, 60), (60, 100), (100, 150), (150, 200), (200, 500), (500, 1500), (1500, 4000), (4000, 9000), (9000, 16000)]
EVENTS = [3.252, 4.333, 8.045]
HALF = 0.06
FILES = [("footsteps", "01_脚步_footsteps.wav"), ("wood_steps", "02_木地板脚步_wood_steps.wav"),
         ("thud", "03_重步闷响_thud.wav"), ("knock", "04_敲木_knock.wav"),
         ("speech", "05_人声_speech.wav"), ("birds", "06_鸟鸣_birds.wav"),
         ("chimes", "07_风铃_chimes.wav"), ("wind", "08_微风_wind.wav")]


def rd(p):
    w = wave.open(p, "rb"); ch = w.getnchannels(); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0
    return (x.reshape(-1, ch).mean(1) if ch > 1 else x), sr


def db(v): return round(float(20 * np.log10(max(float(v), 1e-9))), 1)


def bands(x, sr):
    f, p = signal.welch(x, sr, nperseg=min(4096, len(x))); tot = p.sum() + 1e-20
    return {f"{a}-{b}": {"db_rel_total": round(float(10 * np.log10(p[(f >= a) & (f < b)].sum() / tot + 1e-12)), 1),
                          "pct": round(float(p[(f >= a) & (f < b)].sum() / tot) * 100, 1)} for a, b in BANDS}


def ev_mask(n, sr, evs=EVENTS, half=HALF):
    m = np.zeros(n, bool)
    for tc in evs:
        m[max(0, int((tc - half) * sr)):min(n, int((tc + half) * sr))] = True
    return m


def ev_share(v, sr, half=HALF, evs=EVENTS):
    m = ev_mask(len(v), sr, evs, half)
    return round(float((v[m] ** 2).sum() / ((v ** 2).sum() + 1e-20)) * 100, 1)


def low_share_in_events(v, sr, half=HALF, evs=EVENTS):
    """share of the 20-200 Hz band energy (of whole clip) that falls inside the event windows"""
    y = signal.sosfiltfilt(signal.butter(4, [20, 200], btype="band", fs=sr, output="sos"), v)
    m = ev_mask(len(v), sr, evs, half)
    return round(float((y[m] ** 2).sum() / ((y ** 2).sum() + 1e-20)) * 100, 1)


mix, sr = rd(os.path.join(BASE, "audio_v1.wav"))
stems = {}
for sid, fn in FILES:
    x, sr2 = rd(os.path.join(SRC, sid + ".wav")); assert sr2 == sr, (sid, sr2, sr)
    stems[sid] = x
    shutil.copyfile(os.path.join(SRC, sid + ".wav"), os.path.join(OUTDIR, fn))

rep = {"clip": os.path.basename(BASE), "sr": sr, "method": "AudioSep zero-shot text-queried separation (32 kHz mono, CPU)",
       "event_times_s": EVENTS, "event_window_half_s": HALF,
       "mix": {"dur_s": round(len(mix) / sr, 3), "rms_dbfs": db(mix.std()), "peak_dbfs": db(np.abs(mix).max()),
               "energy_share_in_3_event_windows_pct": ev_share(mix, sr),
               "low_20_200_energy_share_in_event_windows_pct": low_share_in_events(mix, sr),
               "bands": bands(mix, sr)}, "stems": {}}
for sid, fn in FILES:
    v = stems[sid]; n = min(len(mix), len(v)); m = mix[:n]; vv = v[:n]
    corr = float(np.corrcoef(m, vv)[0, 1]); gain = float(np.dot(m, vv) / np.dot(m, m)); res = m - gain * vv
    rep["stems"][sid] = {"file": fn, "rms_dbfs": db(v.std()), "peak_dbfs": db(np.abs(v).max()),
                         "ratio_to_mix_db": round(db(v.std()) - db(mix.std()), 1), "corr_with_mix": round(corr, 3),
                         "proj_gain": round(gain, 3), "residual_after_gain_subtract_dbfs": db(res.std()),
                         "energy_share_in_3_event_windows_pct": ev_share(vv, sr),
                         "energy_share_per_event_pct": [ev_share(vv, sr, HALF, [tc]) for tc in EVENTS],
                         "low_20_200_energy_share_in_event_windows_pct": low_share_in_events(vv, sr),
                         "low_20_200_band_pct_of_stem": bands(v, sr)["20-60"]["pct"] + bands(v, sr)["60-100"]["pct"] + bands(v, sr)["100-150"]["pct"] + bands(v, sr)["150-200"]["pct"],
                         "bands": bands(v, sr)}
pw = {}
ids = [f[0] for f in FILES]
for i, a in enumerate(ids):
    for b in ids[i + 1:]:
        n = min(len(stems[a]), len(stems[b]))
        pw[f"{a}~{b}"] = round(float(np.corrcoef(stems[a][:n], stems[b][:n])[0, 1]), 3)
rep["pairwise_corr"] = pw
json.dump(rep, open(os.path.join(BASE, "分轨指标_v1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 3x3 contact sheet: mix + 8 stems, 0-12 kHz, fixed dB scale relative to mix peak
panels = [("native mix (audio_v1.wav)", mix)] + [(sid, stems[sid]) for sid, fn in FILES]
vmax = -30; vmin = -130
fig, axes = plt.subplots(3, 3, figsize=(15.5, 8.6))
for ax, (title, y) in zip(axes.flat, panels):
    fq, t, S = signal.spectrogram(y, sr, nperseg=1024, noverlap=768, nfft=2048)
    S = 10 * np.log10(S + 1e-12); mk = fq <= 12000
    ax.pcolormesh(t, fq[mk] / 1000, S[mk], shading="auto", cmap="magma", vmin=vmin, vmax=vmax)
    for tc in EVENTS: ax.axvline(tc, color="cyan", lw=0.5, alpha=0.6)
    ax.set_title(f"{title} | rms {20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9):.1f} dBFS", fontsize=8.5, loc="left")
    ax.set_ylabel("kHz"); ax.set_yticks([0, 4, 8, 12]); ax.set_xlim(0, len(mix) / sr)
    if title.startswith("native"): ax.set_xlabel("seconds")
fig.suptitle("v2 heavy-thud 10 s clip - AudioSep stems (0-12 kHz, fixed color scale -130..-30 dB; cyan = 3 event times)", fontsize=10.5)
fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(os.path.join(FIG, "重低频脚步_分轨频谱对照_v2.png"), dpi=110); plt.close(fig)

# whole-clip band envelope figure (20-60, 60-100, 100-200, 200-2000 Hz), 10 ms hop
mono = mix
fig, axes = plt.subplots(3, 1, figsize=(13, 8.2), gridspec_kw={"height_ratios": [2.6, 1.4, 1.4]})
fq, t, S = signal.spectrogram(mono, sr, nperseg=2048, noverlap=1792, nfft=4096)
SdB = 10 * np.log10(S + 1e-14); mk = fq <= 1000
im = axes[0].pcolormesh(t, fq[mk], SdB[mk], shading="auto", cmap="inferno", vmin=-135, vmax=-55)
for tc in EVENTS:
    axes[0].axvline(tc, color="cyan", lw=0.8, ls="--"); axes[0].text(tc + 0.06, 900, f"{tc:.2f}s", color="cyan", fontsize=8)
axes[0].set_ylabel("Hz (0-1000 Hz zoom)"); axes[0].set_xlim(0, len(mono) / sr)
axes[0].set_title("Native mix 10.14 s: 0-1000 Hz spectrogram (nfft=4096) - floor rms -57.4 dBFS", fontsize=10, loc="left")
plt.colorbar(im, ax=axes[0], pad=0.01, label="dB")
h = int(0.01 * sr); n = len(mono) // h; tt = np.arange(n) * 0.01
ax = axes[1]
for (lo, hi, lab, col) in [(20, 60, "20-60 Hz", "#7f7f7f"), (60, 100, "60-100 Hz", "#9467bd"), (100, 200, "100-200 Hz (thud core)", "#d62728"), (200, 2000, "200-2000 Hz (body/tap)", "#1f77b4")]:
    y = signal.sosfiltfilt(signal.butter(4, [lo, hi], btype="band", fs=sr, output="sos"), mono)
    e = 20 * np.log10(np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-12)
    ax.plot(tt, e, color=col, lw=0.8, label=lab)
for tc in EVENTS: ax.axvline(tc, color="cyan", lw=0.6, ls="--")
ax.set_ylim(-95, -25); ax.set_xlim(0, len(mono) / sr); ax.grid(alpha=0.25); ax.legend(fontsize=7.5, ncol=4, loc="upper right")
ax.set_title("10 ms band envelopes: 100-200 Hz thud core now rises ~+22..+32 dB over floor at each event (60-100 Hz only +5..+11 dB)", fontsize=9, loc="left")
ax.set_ylabel("dBFS")
ax2 = axes[2]
for k, (tc, col) in enumerate(zip(EVENTS, ["#1f77b4", "#ff7f0e", "#2ca02c"])):
    a = int((tc - 0.15) * sr); b = int((tc + 0.55) * sr)
    y1 = signal.sosfiltfilt(signal.butter(4, [100, 200], btype="band", fs=sr, output="sos"), mono)[a:b]
    y2 = signal.sosfiltfilt(signal.butter(4, [60, 100], btype="band", fs=sr, output="sos"), mono)[a:b]
    hh = int(0.002 * sr); nn = len(y1) // hh
    e1 = 20 * np.log10(np.sqrt((y1[:nn * hh].reshape(nn, hh) ** 2).mean(1)) + 1e-12)
    e2 = 20 * np.log10(np.sqrt((y2[:nn * hh].reshape(nn, hh) ** 2).mean(1)) + 1e-12)
    tX = np.arange(nn) * 0.002 - 0.15
    ax2.plot(tX, e1, color=col, lw=1.0, label=f"e{k+1} 100-200 Hz")
    ax2.plot(tX, e2, color=col, lw=0.8, ls=":", alpha=0.9, label=f"e{k+1} 60-100 Hz")
ax2.set_ylim(-75, -20); ax2.set_xlim(-0.15, 0.45); ax2.grid(alpha=0.25); ax2.legend(fontsize=6.5, ncol=3, loc="upper right")
ax2.set_xlabel("seconds relative to event peak"); ax2.set_ylabel("dBFS (2 ms)")
ax2.set_title("Event zooms: 100-200 Hz bursts are short (about 10-30 ms) but 15-25 dB above the 60-100 Hz component", fontsize=9, loc="left")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "重低频脚步_全片低中频包络_v2.png"), dpi=115); plt.close(fig)

for sid, r in rep["stems"].items():
    print(f"{sid:10s} rms {r['rms_dbfs']:6.1f} vs_mix {r['ratio_to_mix_db']:+5.1f} corr {r['corr_with_mix']:+.3f} gain {r['proj_gain']:+.3f} ev3_share {r['energy_share_in_3_event_windows_pct']:5.1f}% per_ev {r['energy_share_per_event_pct']} low200_ev_share {r['low_20_200_energy_share_in_event_windows_pct']}% low200_in_stem {r['low_20_200_band_pct_of_stem']}%")
print("mix event share", rep["mix"]["energy_share_in_3_event_windows_pct"], "low200 ev share", rep["mix"]["low_20_200_energy_share_in_event_windows_pct"])
print("pairwise >0.95:", {k: v for k, v in pw.items() if abs(v) > 0.95})
