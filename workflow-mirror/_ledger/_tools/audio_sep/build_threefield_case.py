# -*- coding: utf-8 -*-
"""Assemble stems folder + metrics + spectrogram sheet for the three-field (official-format) footsteps test clip."""
import json, os, shutil, sys, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import io as sio
from scipy import signal

BASE = sys.argv[1]  # .../平台测试_SCNET_LumaCraft_三段式脚步_5s_v1
SRC = os.path.join(BASE, "_audiosep_out")
OUTDIR = os.path.join(BASE, "分轨_AudioSep")
FIG = os.path.join(BASE, "图表")
os.makedirs(OUTDIR, exist_ok=True); os.makedirs(FIG, exist_ok=True)
BANDS = [(20, 150), (150, 500), (500, 1500), (1500, 4000), (4000, 9000), (9000, 16000)]
EVENTS = [1.285, 2.46, 3.645]
FILES = [("footsteps", "01_脚步_footsteps.wav"), ("wood_steps", "02_木地板脚步_wood_steps.wav"),
         ("thud", "03 重步闷响_thud.wav".replace(" ", "_")), ("knock", "04_敲木_knock.wav"),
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

def ev_share(v, sr, half=0.03, evs=EVENTS):
    m = np.zeros(len(v), bool)
    for tc in evs:
        m[max(0, int((tc - half) * sr)):min(len(v), int((tc + half) * sr))] = True
    return round(float((v[m] ** 2).sum() / ((v ** 2).sum() + 1e-20)) * 100, 1)

mix, sr = rd(os.path.join(BASE, "audio_v1.wav"))
stems = {}
for sid, fn in FILES:
    x, sr2 = rd(os.path.join(SRC, sid + ".wav")); assert sr2 == sr
    stems[sid] = x
    shutil.copyfile(os.path.join(SRC, sid + ".wav"), os.path.join(OUTDIR, fn))

rep = {"clip": os.path.basename(BASE), "sr": sr, "method": "AudioSep zero-shot text-queried separation (32 kHz mono, CPU)",
       "event_times_s": EVENTS,
       "mix": {"dur_s": round(len(mix) / sr, 3), "rms_dbfs": db(mix.std()), "peak_dbfs": db(np.abs(mix).max()),
               "energy_share_in_3_event_windows_pct": ev_share(mix, sr), "bands": bands(mix, sr)}, "stems": {}}
for sid, fn in FILES:
    v = stems[sid]; n = min(len(mix), len(v)); m = mix[:n]; vv = v[:n]
    corr = float(np.corrcoef(m, vv)[0, 1]); gain = float(np.dot(m, vv) / np.dot(m, m)); res = m - gain * vv
    rep["stems"][sid] = {"file": fn, "rms_dbfs": db(v.std()), "peak_dbfs": db(np.abs(v).max()),
                         "ratio_to_mix_db": round(db(v.std()) - db(mix.std()), 1), "corr_with_mix": round(corr, 3),
                         "proj_gain": round(gain, 3), "residual_after_gain_subtract_dbfs": db(res.std()),
                         "energy_share_in_3_event_windows_pct": ev_share(vv, sr),
                         "energy_share_per_event_pct": [ev_share(vv, sr, 0.03, [tc]) for tc in EVENTS],
                         "bands": bands(v, sr)}
pw = {}
ids = [f[0] for f in FILES]
for i, a in enumerate(ids):
    for b in ids[i + 1:]:
        n = min(len(stems[a]), len(stems[b]))
        pw[f"{a}~{b}"] = round(float(np.corrcoef(stems[a][:n], stems[b][:n])[0, 1]), 3)
rep["pairwise_corr"] = pw

# native per-event summary (peak, SNR vs floor, bands of event-only spectrum, decay)
mono = mix
fl = np.ones(len(mono), bool)
for tc in EVENTS: fl[max(0, int((tc - 0.09) * sr)):int((tc + 0.09) * sr)] = False
floor = mono[fl]; f, P = signal.welch(floor, sr, nperseg=2048, noverlap=1536)
evrep = []
for tc in EVENTS:
    i = int(round(tc * sr)); seg = mono[i - int(0.03 * sr):i + int(0.10 * sr)]
    h = int(0.001 * sr); m_ = len(seg) // h; env = np.sqrt((seg[:m_ * h].reshape(m_, h) ** 2).mean(1)); e = 20 * np.log10(env + 1e-12)
    pk = int(np.argmax(e)); ipk = int(np.argmax(np.abs(seg)))
    below = np.where(e[pk:] < e[pk] - 10)[0]
    s = mono[max(0, i - int(0.02 * sr)):i + int(0.08 * sr)]
    f2, S = signal.welch(s, sr, nperseg=2048, noverlap=1536); ef = (S - P).clip(min=0); tot = ef[f2 >= 20].sum()
    pc = lambda lo, hi: round(float(100 * ef[(f2 >= lo) & (f2 < hi)].sum() / tot), 1)
    evrep.append({"t_s": tc, "abs_peak_dbfs": db(np.abs(seg).max()), "peak_time_s": round(tc - 0.03 + ipk / sr, 3),
                  "env1ms_peak_dbfs": round(float(e[pk]), 1), "snr_vs_floor_db": round(float(e[pk] - db(floor.std())), 1),
                  "decay_peak_to_minus10dB_ms": int(below[0]) if len(below) else None,
                  "event_only_bands_pct": {"20-150": round(pc(20, 80) + pc(80, 150), 1), "150-250": pc(250, 500) and pc(150, 250),
                                           "250-500": pc(250, 500), "500-1000": pc(500, 1000), "1000-2000": pc(1000, 2000),
                                           "2000-4000": pc(2000, 4000), "4000-8000": pc(4000, 8000)},
                  "event_only_centroid_hz": round(float((f2 * ef).sum() / (ef.sum() + 1e-20)))})
rep["floor"] = {"rms_dbfs": db(floor.std()), "band_pct": {f"{a}-{b}": round(float(100 * P[(f >= a) & (f < b)].sum() / P.sum()), 1) for a, b in BANDS}}
rep["events_native"] = evrep
json.dump(rep, open(os.path.join(BASE, "分轨指标_v1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 3x3 contact sheet: mix + 8 stems
panels = [("native mix (audio_v1.wav)", mix)] + [(sid, stems[sid]) for sid, fn in FILES]
fig, axes = plt.subplots(3, 3, figsize=(15, 8.6))
for ax, (title, y) in zip(axes.flat, panels):
    fq, t, S = signal.spectrogram(y, sr, nperseg=1024, noverlap=768, nfft=2048)
    S = 10 * np.log10(S + 1e-12); mk = fq <= 12000
    ax.pcolormesh(t, fq[mk] / 1000, S[mk], shading="auto", cmap="magma", vmin=-140, vmax=-55)
    for tc in EVENTS: ax.axvline(tc, color="cyan", lw=0.5, alpha=0.6)
    ax.set_title(f"{title} | rms {20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9):.1f} dBFS", fontsize=8.5, loc="left")
    ax.set_ylabel("kHz"); ax.set_yticks([0, 4, 8, 12])
    if title.startswith("native"): ax.set_xlabel("seconds")
fig.suptitle("Three-field official-format footsteps clip - AudioSep stems (0-12 kHz, fixed color scale -140..-55 dB; cyan = 3 event times)", fontsize=10.5)
fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(os.path.join(FIG, "三段式脚步_分轨频谱对照_v1.png"), dpi=110); plt.close(fig)

# event-zoom spectrogram: mix 0-5.2s with three events marked + wideband/band envelopes
fig, axes = plt.subplots(3, 1, figsize=(12, 7.6), gridspec_kw={"height_ratios": [3, 1.2, 1.2]})
fq, t, S = signal.spectrogram(mix, sr, nperseg=512, noverlap=448, nfft=4096)
SdB = 10 * np.log10(S + 1e-14); mk = fq <= 12000
im = axes[0].pcolormesh(t, fq[mk] / 1000, SdB[mk], shading="auto", cmap="magma", vmin=-125, vmax=-50)
for tc in EVENTS:
    axes[0].axvline(tc, color="cyan", lw=0.8, ls="--"); axes[0].text(tc + 0.03, 11.2, f"{tc:.3f}s", color="cyan", fontsize=8)
axes[0].set_ylabel("kHz (dedicated low-freq view nfft=4096)"); axes[0].set_title("Native audio: three sharp transients on a faint room-tone floor (rms -58.6 dBFS)", fontsize=10, loc="left")
plt.colorbar(im, ax=axes[0], pad=0.01, label="dB")
h = int(0.005 * sr); n = len(mix) // h
for ax, (lo, hi, lab, col) in zip(axes[1:], [(20, 200, "20-200 Hz band (footstep thud region)", "tab:red"), (200, 2000, "200-2000 Hz band (tap body region)", "tab:blue")]):
    sos = signal.butter(4, [lo, hi], btype="band", fs=sr, output="sos"); y = signal.sosfiltfilt(sos, mix)
    e = 20 * np.log10(np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-12)
    ax.plot(np.arange(n) * 0.005, e, color=col, lw=0.8); ax.axhline(db(floor.std()) if (lo, hi) == (200, 2000) else np.nan, color="gray", lw=0.0)
    for tc in EVENTS: ax.axvline(tc, color="cyan", lw=0.8, ls="--")
    ax.set_ylabel("dBFS"); ax.set_xlim(0, len(mix) / sr); ax.set_title(lab, fontsize=9, loc="left"); ax.grid(alpha=0.25)
axes[2].set_xlabel("seconds"); fig.tight_layout(); fig.savefig(os.path.join(FIG, "三段式脚步_三事件时频剖析_v1.png"), dpi=115); plt.close(fig)

for sid, r in rep["stems"].items():
    print(f"{sid:10s} rms {r['rms_dbfs']:6.1f} vs_mix {r['ratio_to_mix_db']:+5.1f} corr {r['corr_with_mix']:+.3f} gain {r['proj_gain']:+.3f} ev3_share {r['energy_share_in_3_event_windows_pct']:5.1f}% per_ev {r['energy_share_per_event_pct']}")
print("mix event share", rep["mix"]["energy_share_in_3_event_windows_pct"], "| floor", rep["floor"]["rms_dbfs"], rep["floor"]["band_pct"])
for e in rep["events_native"]: print(e["t_s"], e["abs_peak_dbfs"], e["snr_vs_floor_db"], e["decay_peak_to_minus10dB_ms"], e["event_only_bands_pct"], e["event_only_centroid_hz"])
print("pairwise >0.95:", {k: v for k, v in pw.items() if abs(v) > 0.95})
