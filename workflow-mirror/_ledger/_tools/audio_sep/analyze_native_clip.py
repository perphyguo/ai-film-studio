# -*- coding: utf-8 -*-
"""Analyze a LumaCraft test clip's native audio: loudness, bands, low-band transients, envelope, spectrogram."""
import json, os, sys, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal
from scipy.io import wavfile

wavp, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
sr, x = wavfile.read(wavp)
x = x.astype(np.float64)
if x.ndim > 1:
    nch = x.shape[1]; x = x / (32768.0 if x.dtype != float else 1.0)
else:
    nch = 1
mono = x.mean(1) if x.ndim > 1 else x
if np.abs(mono).max() > 1.5:
    mono = mono / 32768.0
def db(v): return float(20 * np.log10(max(float(v), 1e-9)))

# overall
rms = float(np.sqrt((mono ** 2).mean())); peak = float(np.abs(mono).max())
# 0.25 s window RMS
w = int(0.25 * sr); nw = len(mono) // w
wr = [round(db(np.sqrt((mono[i * w:(i + 1) * w] ** 2).mean())), 1) for i in range(nw)]
# silence runs (20 ms framing, below -50 dBFS)
h = int(0.02 * sr); nf = len(mono) // h
fe = np.sqrt((mono[:nf * h].reshape(nf, h) ** 2).mean(1) + 1e-12)
fdb = 20 * np.log10(fe)
sil = fdb < -50
runs = []; i = 0
while i < nf:
    if sil[i]:
        j = i
        while j < nf and sil[j]: j += 1
        runs.append((round(i * 0.02, 2), round(j * 0.02, 2), round(j * 0.02 - i * 0.02, 2)))
        i = j
    else: i += 1
long_sil = [r for r in runs if r[2] >= 0.2]

# bands
f, p = signal.welch(mono, sr, nperseg=min(8192, len(mono)))
tot = p.sum() + 1e-20
BANDS = [(20, 150), (150, 500), (500, 1500), (1500, 4000), (4000, 9000), (9000, 16000)]
bands = {f"{a}-{b}": {"db_rel_total": round(float(10 * np.log10(p[(f >= a) & (f < b)].sum() / tot + 1e-12)), 1),
                      "pct": round(float(p[(f >= a) & (f < b)].sum() / tot) * 100, 1)} for a, b in BANDS}
# dominant peaks
idx = np.argsort(p)[-8:][::-1]
peaks_hz = [(round(float(f[k]), 1), round(float(p[k] / tot * 100), 2)) for k in idx]

def transients(lo, hi, thr_db=6.0, min_gap_ms=120, env_ms=5):
    if hi is None:
        sos = signal.butter(4, lo, btype="high", fs=sr, output="sos")
    else:
        sos = signal.butter(4, [lo, hi], btype="band", fs=sr, output="sos")
    y = signal.sosfiltfilt(sos, mono)
    hop = int(sr * env_ms / 1000); n = len(y) // hop
    edb = 20 * np.log10(np.sqrt((y[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12) + 1e-9)
    med = signal.medfilt(edb, 41)  # ~205 ms local floor
    idxs = signal.find_peaks(edb - med, height=thr_db, distance=max(1, int(min_gap_ms / env_ms)))[0]
    out = []
    for i in idxs:
        a = max(0, int((i - 8) * hop)); b = min(len(y), int((i + 8) * hop))
        out.append({"t_s": round(float(i * hop / sr), 3), "rel_db": round(float(edb[i] - med[i]), 1), "peak_dbfs": round(db(np.abs(y[a:b]).max()), 1)})
    return out

tr_low = transients(20, 200, thr_db=6.0)
tr_full = transients(20, None, thr_db=8.0)
tr_hi = transients(1500, 6000, thr_db=8.0)

rep = {"wav": os.path.basename(wavp), "sr": sr, "ch": nch, "dur_s": round(len(mono) / sr, 3),
       "rms_dbfs": round(db(rms), 1), "peak_dbfs": round(db(peak), 1),
       "rms_0.25s_windows": wr, "silence_runs_ge_0.2s_at_-50dB": long_sil,
       "bands": bands, "welch_top_peaks_hz_pct": peaks_hz,
       "transients_low_20_200_Hz": tr_low, "transients_fullband": tr_full, "transients_1.5_6k": tr_hi}
json.dump(rep, open(os.path.join(outdir, "analysis_v1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# figure: spectrogram + waveform + 20-200 Hz filtered envelope
fig, ax = plt.subplots(3, 1, figsize=(11, 7.6), gridspec_kw={"height_ratios": [3, 1.2, 1.2]})
ff, tt, S = signal.spectrogram(mono, sr, nperseg=1024, noverlap=768, nfft=2048)
S = 10 * np.log10(S + 1e-12); m = ff <= 12000
im = ax[0].pcolormesh(tt, ff[m] / 1000, S[m], shading="auto", cmap="magma", vmin=S.max() - 80, vmax=S.max())
ax[0].set_ylabel("kHz"); ax[0].set_title(f"native audio {os.path.basename(wavp)}  rms {db(rms):.1f} dBFS"); fig.colorbar(im, ax=ax[0], label="dB")
ax[1].plot(np.arange(len(mono)) / sr, mono, lw=0.4, color="#333"); ax[1].set_ylabel("amp"); ax[1].set_xlim(0, len(mono) / sr)
sos = signal.butter(4, [20, 200], btype="band", fs=sr, output="sos"); yl = signal.sosfiltfilt(sos, mono)
ax[2].plot(np.arange(len(yl)) / sr, yl, lw=0.5, color="#b03030")
for t in tr_low: ax[2].axvline(t["t_s"], color="#2a6", lw=0.8, alpha=0.7)
ax[2].set_ylabel("20-200Hz"); ax[2].set_xlabel("s"); ax[2].set_xlim(0, len(mono) / sr)
fig.tight_layout(); fig.savefig(os.path.join(outdir, "spectrum_wave_low_v1.png"), dpi=110); plt.close(fig)

print(json.dumps({k: rep[k] for k in ["sr", "ch", "dur_s", "rms_dbfs", "peak_dbfs", "rms_0.25s_windows", "silence_runs_ge_0.2s_at_-50dB", "bands", "welch_top_peaks_hz_pct"]}, ensure_ascii=False))
print("low transients:", len(tr_low), tr_low[:20])
print("fullband transients:", len(tr_full), [(t["t_s"], t["rel_db"], t["peak_dbfs"]) for t in tr_full[:20]])
print("hi transients:", len(tr_hi), [(t["t_s"], t["rel_db"], t["peak_dbfs"]) for t in tr_hi[:12]])
