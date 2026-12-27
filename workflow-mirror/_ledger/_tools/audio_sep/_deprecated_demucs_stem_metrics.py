# -*- coding: utf-8 -*-
"""Stem metrics for LumaCraft test clips (read-only analysis; writes JSON + PNG only)."""
import json, os, sys, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal

ROOT = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

BANDS = [(20, 150), (150, 500), (500, 1500), (1500, 4000), (4000, 9000), (9000, 16000)]

def read_wav(path):
    with wave.open(path, "rb") as w:
        sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
        raw = w.readframes(n)
    if sw == 2:
        x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        x = ((b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int8).astype(np.int32) << 16)) / 8388608.0).astype(np.float32)
    else:
        x = np.frombuffer(raw, dtype="<i4").astype(np.float32) / 2147483648.0
    x = x.reshape(-1, ch)
    return sr, x

def db(v):
    return float(20 * np.log10(max(float(v), 1e-9)))

def band_frac(mono, sr):
    f, p = signal.welch(mono, sr, nperseg=min(4096, len(mono)))
    tot = p.sum() + 1e-20
    return {f"{a}-{b}": round(float(p[(f >= a) & (f < b)].sum() / tot) * 100, 1) for a, b in BANDS}

def envelope(mono, sr, hop_ms=10):
    hop = int(sr * hop_ms / 1000)
    n = len(mono) // hop
    return np.sqrt((mono[: n * hop].reshape(n, hop) ** 2).mean(axis=1) + 1e-12)

def transients(mono, sr, lo, hi, thr_db=6.0, min_gap_ms=120):
    sos = signal.butter(4, [lo, hi], btype="band", fs=sr, output="sos")
    y = signal.sosfiltfilt(sos, mono)
    env = envelope(y, sr, 5)
    edb = 20 * np.log10(env + 1e-9)
    med = signal.medfilt(edb, 21)  # ~100 ms local floor
    idx = signal.find_peaks(edb - med, height=thr_db, distance=int(min_gap_ms / 5))[0]
    res = []
    for i in idx:
        seg = y[max(0, int((i - 6) * sr * 0.005)): int((i + 6) * sr * 0.005)]
        res.append({"t": round(float(i * 0.005), 3), "rel_db": round(float(edb[i] - med[i]), 1), "peak_dbfs": round(db(np.abs(seg).max()), 1)})
    return res

def spec_png(x, sr, path, title, tmax=None):
    mono = x.mean(axis=1)
    f, t, S = signal.spectrogram(mono, sr, nperseg=1024, noverlap=768, nfft=2048)
    S = 10 * np.log10(S + 1e-12)
    fig, ax = plt.subplots(2, 1, figsize=(11, 6.2), gridspec_kw={"height_ratios": [3, 1]}, sharex=True)
    m = f <= 12000
    im = ax[0].pcolormesh(t, f[m] / 1000, S[m], shading="auto", cmap="magma", vmin=S.max() - 80, vmax=S.max())
    ax[0].set_ylabel("kHz"); ax[0].set_title(title)
    ax[1].plot(np.arange(len(mono)) / sr, mono, lw=0.5, color="#333")
    ax[1].set_ylabel("amp"); ax[1].set_xlabel("s"); ax[1].set_xlim(0, len(mono) / sr)
    fig.colorbar(im, ax=ax[0], label="dB")
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)

report = {}
for clip in sorted(os.listdir(ROOT)):
    cdir = os.path.join(ROOT, clip)
    if not os.path.isdir(cdir):
        continue
    rec = {}
    orig_path = None
    for fn in os.listdir(cdir):
        if fn.endswith(".wav"):
            orig_path = os.path.join(cdir, fn)
    files = {"_原混音": orig_path}
    for s in ["drums", "bass", "other", "vocals"]:
        files[s] = os.path.join(cdir, s + ".wav")
    for name, p in files.items():
        if not p or not os.path.exists(p):
            continue
        sr, x = read_wav(p)
        mono = x.mean(axis=1)
        rms = float(np.sqrt((mono ** 2).mean())); peak = float(np.abs(x).max())
        env = envelope(mono, sr, 20)
        act = float((env > 10 ** (-50 / 20)).mean())  # frames above -50 dBFS
        corr = None
        if x.shape[1] == 2 and x[:, 0].std() > 0 and x[:, 1].std() > 0:
            corr = float(np.corrcoef(x[:, 0], x[:, 1])[0, 1])
        rec[name] = {
            "sr": sr, "ch": x.shape[1], "dur_s": round(len(x) / sr, 3),
            "rms_dbfs": round(db(rms), 1), "peak_dbfs": round(db(peak), 1),
            "active_ratio_-50dB": round(act, 2),
            "lr_corr": None if corr is None else round(corr, 4),
            "lr_rms_diff_db": None if x.shape[1] < 2 else round(db(np.sqrt((x[:, 0] ** 2).mean())) - db(np.sqrt((x[:, 1] ** 2).mean())), 2),
            "bands_pct": band_frac(mono, sr),
            "transients_low20-200": transients(mono, sr, 20, 200) if rms > 10 ** (-60 / 20) else [],
            "transients_high1500-6000": transients(mono, sr, 1500, 6000, thr_db=8.0) if rms > 10 ** (-60 / 20) else [],
        }
        tag = name.strip("_")
        spec_png(x, sr, os.path.join(OUT, f"{clip}__{tag}__spec.png"), f"{clip} / {name}")
    report[clip] = rec

with open(os.path.join(OUT, "stems_metrics.json"), "w", encoding="utf-8") as fh:
    json.dump(report, fh, ensure_ascii=False, indent=1)

for clip, rec in report.items():
    print("====", clip)
    for name, r in rec.items():
        b = r["bands_pct"]
        print(f"{name:8s} rms {r['rms_dbfs']:6.1f} peak {r['rms_dbfs'] and r['peak_dbfs']:6.1f} act {r['active_ratio_-50dB']:.2f} L/R corr {r['lr_corr']} diff {r['lr_rms_diff_db']} | bands {b} | lowT {len(r['transients_low20-200'])} highT {len(r['transients_high1500-6000'])}")
