# -*- coding: utf-8 -*-
"""Deep per-event analysis of the 10 s heavy-thud (v2) LumaCraft clip, with the 5 s v1 clip as comparison.
Outputs: analysis_detail_v1.json, 图表/重低频脚步_三事件放大剖析_v2.png, 图表/重低频脚步_低频频谱v1_vs_v2_v2.png
Usage: python analyze_heavythud_detail.py <v2_base_dir> <v1_base_dir>
"""
import json, os, sys, wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import signal

V2 = sys.argv[1]
V1 = sys.argv[2]
FIG = os.path.join(V2, "图表"); os.makedirs(FIG, exist_ok=True)
EV2 = [3.250, 4.355, 8.045]
EV1 = [1.285, 2.460, 3.645]
BANDS = [(20, 60), (60, 100), (100, 150), (150, 200), (200, 500), (500, 1500), (1500, 4000), (4000, 9000), (9000, 16000)]
T3 = [31.5, 40, 50, 63, 80, 100, 125, 160, 200, 250, 315, 400, 500, 630, 800, 1000, 1250, 1600, 2000, 2500, 3150, 4000, 5000, 6300, 8000]


def rd(p):
    w = wave.open(p, "rb"); ch = w.getnchannels(); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0
    return (x.reshape(-1, ch) if ch > 1 else x[:, None]), sr


def db(v):
    return round(float(20 * np.log10(max(float(v), 1e-12))), 1)


def fband(mono, sr, lo, hi):
    if lo is None and hi is None:
        return mono
    if hi is None:
        sos = signal.butter(4, lo, btype="high", fs=sr, output="sos")
    elif lo is None:
        sos = signal.butter(4, hi, btype="low", fs=sr, output="sos")
    else:
        sos = signal.butter(4, [lo, hi], btype="band", fs=sr, output="sos")
    return signal.sosfiltfilt(sos, mono)


def metrics(xst, sr, t0, excl=0.12):
    """xst stereo float; t0 nominal event time. Returns dict."""
    mono = xst.mean(1)
    # refine peak within +-0.05 s
    i0 = int((t0 - 0.05) * sr); i1 = int((t0 + 0.05) * sr)
    a = np.abs(fband(mono, sr, 20, None))
    tp = (i0 + int(np.argmax(a[i0:i1]))) / sr
    i = int(round(tp * sr))
    # floor mask: outside +-excl of ALL events (passed via closure global)
    return tp


def analyze(path, EVENTS, excl, sr_expected=32000):
    xst, sr = rd(path); assert sr == sr_expected
    mono = xst.mean(1); L = xst[:, 0]; R = xst[:, 1]
    fl = np.ones(len(mono), bool)
    for tc in EVENTS:
        fl[max(0, int((tc - excl) * sr)):int((tc + excl) * sr)] = False
    floor = mono[fl]
    f_psd, P_floor = signal.welch(floor, sr, nperseg=4096, noverlap=3072)
    out = {"file": os.path.basename(path), "sr": sr, "dur_s": round(len(mono) / sr, 3),
           "rms_dbfs": db(mono.std()), "peak_dbfs": db(np.abs(mono).max()), "excl_s": excl,
           "floor": {"rms_dbfs": db(floor.std()), "peak_dbfs": db(np.abs(floor).max()),
                     "bands_pct": {f"{a}-{b}": round(float(100 * P_floor[(f_psd >= a) & (f_psd < b)].sum() / P_floor.sum()), 1) for a, b in BANDS},
                     "top_peaks_hz": [[round(float(f_psd[k]), 1), round(float(P_floor[k] / P_floor.sum() * 100), 2)] for k in np.argsort(P_floor)[-8:][::-1]]},
           "bands_pct": {f"{a}-{b}": round(float(100 * signal.welch(mono, sr, nperseg=8192)[1][(signal.welch(mono, sr, nperseg=8192)[0] >= a) & (signal.welch(mono, sr, nperseg=8192)[0] < b)].sum() / signal.welch(mono, sr, nperseg=8192)[1].sum()), 1) for a, b in BANDS},
           "events": []}
    # band envelopes at 1 ms hop
    hop = int(0.001 * sr)
    def env(y, t, pre=0.05, post=0.60):
        a = int((t - pre) * sr); b = int((t + post) * sr)
        seg = y[max(0, a):b]
        n = len(seg) // hop
        e = np.sqrt((seg[:n * hop].reshape(n, hop) ** 2).mean(1))
        return 20 * np.log10(e + 1e-12), max(0, a)
    low = fband(mono, sr, 20, 200); mid = fband(mono, sr, 200, 2000); hi = fband(mono, sr, 2000, 9000)
    for tc in EVENTS:
        # precise peak in +-60 ms
        a = int((tc - 0.06) * sr); b = int((tc + 0.06) * sr)
        tp = (a + int(np.argmax(np.abs(mono[a:b])))) / sr
        i = int(round(tp * sr))
        ev = {"t_nominal": tc, "t_peak": round(tp, 4)}
        seg = mono[i - int(0.03 * sr):i + int(0.10 * sr)]
        ev["abs_peak_dbfs"] = db(np.abs(seg).max())
        ef, a0 = env(mono, tp)
        pk = int(np.argmax(ef)); ev["env1ms_peak_dbfs"] = round(float(ef[pk]), 1)
        ev["t_env_peak"] = round((a0 + pk * hop) / sr, 4)
        ev["snr_vs_floor_db"] = round(float(ef[pk] - db(floor.std())), 1)
        def firstbelow(drop):
            w = np.where(ef[pk:] < ef[pk] - drop)[0]
            return int(w[0]) if len(w) else None
        ev["decay_-6dB_ms"] = firstbelow(6); ev["decay_-10dB_ms"] = firstbelow(10)
        # decay -20
        w = np.where(ef[pk:] < ef[pk] - 20)[0]; ev["decay_-20dB_ms"] = int(w[0]) if len(w) else None
        # above floor+6 / floor+10 contiguous duration from pk
        for tag, thr in (("above_floor+6dB_ms", db(floor.std()) + 6), ("above_floor+10dB_ms", db(floor.std()) + 10)):
            k = pk
            while k < len(ef) and ef[k] >= thr: k += 1
            ev[tag] = int((k - pk))
        # low band 20-200
        el, al = env(low, tp)
        ev["low_abs_peak_dbfs"] = db(np.abs(low[i - int(0.03 * sr):i + int(0.10 * sr)]).max())
        ev["low_env1ms_peak_dbfs"] = round(float(el.max()), 1)
        pk_l = int(np.argmax(el))
        # low baseline: median of low band env in pre-window 60..10 ms before peak
        base = float(np.median(el[max(0, pk_l - 60):max(1, pk_l - 10)]))
        ev["low_pre_baseline_dbfs"] = round(base, 1)
        ev["low_boost_over_pre_db"] = round(float(el[pk_l] - base), 1)
        w = np.where(el[pk_l:] < el[pk_l] - 10)[0]; ev["low_decay_-10dB_ms"] = int(w[0]) if len(w) else None
        w = np.where(el[pk_l:] < base + 3)[0]; ev["low_above_pre+3dB_ms"] = int(w[0]) if len(w) else None
        k = pk_l
        while k < len(el) and el[k] >= base + 6: k += 1
        ev["low_above_pre+6dB_ms"] = int(k - pk_l)
        # low peak time
        ev["low_peak_time"] = round((al + pk_l * hop) / sr, 4)
        # mid / high bands
        em, _ = env(mid, tp); eh, _ = env(hi, tp)
        ev["mid_abs_peak_dbfs"] = db(np.abs(mid[i - int(0.03 * sr):i + int(0.10 * sr)]).max())
        ev["hi_abs_peak_dbfs"] = db(np.abs(hi[i - int(0.03 * sr):i + int(0.10 * sr)]).max())
        ev["low_minus_mid_peak_db"] = round(ev["low_abs_peak_dbfs"] - ev["mid_abs_peak_dbfs"], 1)
        ev["low_minus_hi_peak_db"] = round(ev["low_abs_peak_dbfs"] - ev["hi_abs_peak_dbfs"], 1)
        # event-only PSD: segment [-0.04,+0.16], subtract floor PSD
        s0 = max(0, i - int(0.04 * sr)); s1 = min(len(mono), i + int(0.16 * sr))
        f2, S = signal.welch(mono[s0:s1], sr, nperseg=4096, noverlap=3072)
        ef2 = np.maximum(S - P_floor, 0.0)
        tot = ef2.sum() + 1e-30
        ev["event_only_bands_pct"] = {f"{a}-{b}": round(float(100 * ef2[(f2 >= a) & (f2 < b)].sum() / tot), 1) for a, b in BANDS}
        ev["event_only_centroid_hz"] = round(float((f2 * ef2).sum() / tot), 1)
        ev["event_only_peak_hz"] = round(float(f2[np.argmax(ef2)]), 1)
        # low-region peak (20-300 Hz) of event-only spectrum
        mk = (f2 >= 20) & (f2 <= 300); ev["event_only_low_peak_hz"] = round(float(f2[mk][np.argmax(ef2[mk])]), 1)
        # third-octave event-minus-floor dB (using band power sums around nominal center)
        t3 = {}
        for c in T3:
            lo, hi_ = c / (2 ** (1 / 6)), c * (2 ** (1 / 6))
            m_ = (f2 >= lo) & (f2 < hi_)
            pe = S[m_].sum(); pf = P_floor[m_].sum()
            t3[str(c)] = round(float(10 * np.log10((pe + 1e-30) / (pf + 1e-30))), 1)
        ev["third_octave_event_minus_floor_db"] = t3
        # stereo correlation in +-60 ms
        w0, w1 = i - int(0.06 * sr), i + int(0.06 * sr)
        ev["lr_corr_event"] = round(float(np.corrcoef(L[w0:w1], R[w0:w1])[0, 1]), 3)
        ev["lr_balance_db"] = round(db(L[w0:w1].std()) - db(R[w0:w1].std()), 1)
        out["events"].append(ev)
    return out


v2 = analyze(os.path.join(V2, "audio_v1.wav"), EV2, 0.12)
v1 = analyze(os.path.join(V1, "audio_v1.wav"), EV1, 0.09)
res = {"v2_heavythud_10s": v2, "v1_threefield_5s": v1, "bands_note": "bands = 20-60,60-100,100-150,150-200,200-500,500-1500,1500-4000,4000-9000,9000-16000 Hz"}
json.dump(res, open(os.path.join(V2, "analysis_detail_v1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------- figure: per-event zoom (3 columns x rows: waveform/full env, low-band env 20-200, spectrogram 0-1.2 kHz) ----------
xst, sr = rd(os.path.join(V2, "audio_v1.wav")); mono = xst.mean(1)
x1st, sr1 = rd(os.path.join(V1, "audio_v1.wav")); mono1 = x1st.mean(1)
fig, axes = plt.subplots(3, 3, figsize=(15, 9.2), gridspec_kw={"height_ratios": [1.3, 1.1, 1.6]})
for c, (ev, tc) in enumerate(zip(v2["events"], EV2)):
    i = int(ev["t_peak"] * sr); a = i - int(0.15 * sr); b = i + int(0.55 * sr)
    t = (np.arange(a, b) - i) / sr
    seg = mono[a:b]; segL = fband(mono, sr, 20, 200)[a:b]; segF = fband(mono1, sr, 20, 200)
    # 5 ms envelope full & low
    h = int(0.005 * sr); n = len(seg) // h
    e_full = 20 * np.log10(np.sqrt((seg[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-12)
    e_low = 20 * np.log10(np.sqrt((segL[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-12)
    tt = (a + np.arange(n) * h - i) / sr
    ax = axes[0, c]
    ax.plot(tt, e_full, color="#1f4e79", lw=1.0, label="full band env (5 ms)")
    ax.plot(tt, e_low, color="#c0392b", lw=1.3, label="20-200 Hz env (5 ms)")
    ax.axvline(0, color="k", lw=0.6, ls="--")
    ax.set_ylim(max(-95, min(e_full.min(), e_low.min()) - 3), max(e_full.max(), e_low.max()) + 6)
    ax.set_xlim(-0.15, 0.55); ax.grid(alpha=0.3)
    ax.set_title(f"Event {c+1}: t_peak {ev['t_peak']:.3f} s | full {ev['abs_peak_dbfs']} dBFS | 20-200 Hz {ev['low_abs_peak_dbfs']} dBFS\nlow boost over pre {ev['low_boost_over_pre_db']:+.1f} dB, low -10 dB decay {ev['low_decay_-10dB_ms']} ms, full -10 dB {ev['decay_-10dB_ms']} ms", fontsize=9, loc="left")
    ax.set_ylabel("dBFS"); ax.legend(fontsize=7.5, loc="upper right")
    # low-band zoom 60-350 Hz spectrogram
    fq, tx, S = signal.spectrogram(mono[a:b], sr, nperseg=2048, noverlap=1792, nfft=4096)
    SdB = 10 * np.log10(S + 1e-14)
    ax2 = axes[1, c]
    mk = (fq >= 20) & (fq <= 400)
    vmin, vmax = np.percentile(SdB[mk], 5), SdB[mk].max()
    im = ax2.pcolormesh(tx - 0.15, fq[mk], SdB[mk], shading="auto", cmap="inferno", vmin=vmax - 45, vmax=vmax)
    ax2.axvline(0, color="cyan", lw=0.7, ls="--"); ax2.set_ylabel("Hz (20-400 Hz zoom)"); ax2.set_ylim(20, 400)
    ax2.set_title(f"event-only PSD: <60 {ev['event_only_bands_pct']['20-60']}% | 60-100 {ev['event_only_bands_pct']['60-100']}% | 100-150 {ev['event_only_bands_pct']['100-150']}% | 150-200 {ev['event_only_bands_pct']['150-200']}%\ncentroid {ev['event_only_centroid_hz']} Hz | low peak {ev['event_only_low_peak_hz']} Hz", fontsize=8, loc="left")
    plt.colorbar(im, ax=ax2, pad=0.01)
    # full-band spectrogram 0-12k
    fq, tx, S = signal.spectrogram(mono[a:b], sr, nperseg=512, noverlap=448, nfft=2048)
    SdB = 10 * np.log10(S + 1e-14); mk = fq <= 12000
    ax3 = axes[2, c]
    im = ax3.pcolormesh(tx - 0.15, fq[mk] / 1000, SdB[mk], shading="auto", cmap="magma", vmin=SdB[mk].max() - 70, vmax=SdB[mk].max())
    ax3.axvline(0, color="cyan", lw=0.7, ls="--"); ax3.set_ylabel("kHz"); ax3.set_xlabel("seconds relative to event peak")
    plt.colorbar(im, ax=ax3, pad=0.01)
fig.suptitle("v2 heavy-thud 10 s clip - three audio events zoomed (full-band env, 20-200 Hz thud env, 20-400 Hz and 0-12 kHz spectrograms)", fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(os.path.join(FIG, "重低频脚步_三事件放大剖析_v2.png"), dpi=115); plt.close(fig)

# ---------- figure: v1 vs v2 low-frequency spectra & 1/3-octave ----------
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
cols = ["#1f77b4", "#ff7f0e", "#2ca02c"]
for k, (ev2, ev1) in enumerate(zip(v2["events"], v1["events"])):
    # third octave: plot 31.5..1000
    cs = [c for c in T3 if c <= 1000]
    axes[0].plot(range(len(cs)), [ev2["third_octave_event_minus_floor_db"][str(c)] for c in cs], "-o", color=cols[k], ms=4, label=f"v2 event {k+1} (t={ev2['t_peak']:.3f}s)")
    axes[0].plot(range(len(cs)), [ev1["third_octave_event_minus_floor_db"][str(c)] for c in cs], "--s", color=cols[k], ms=3, alpha=0.55, label=f"v1 event {k+1}")
axes[0].set_xticks(range(len(cs))); axes[0].set_xticklabels([str(c) for c in cs], rotation=60, fontsize=7.5)
axes[0].axvspan(cs.index(40) - 0.5, cs.index(200) + 0.5, color="gold", alpha=0.18)
axes[0].set_ylabel("event - floor (dB), 1/3 octave"); axes[0].set_title("Third-octave boost: v2 solid vs v1 dashed (gold = 40-200 Hz)", fontsize=9, loc="left"); axes[0].grid(alpha=0.3); axes[0].legend(fontsize=6.5, ncol=2)
# event-only band shares 20-60/60-100/100-150/150-200/200-500/500-1500
bs = ["20-60", "60-100", "100-150", "150-200", "200-500", "500-1500"]
x = np.arange(len(bs)); w = 0.13
for k in range(3):
    axes[1].bar(x + (k - 1.5) * 2 * w - w / 2, [v2["events"][k]["event_only_bands_pct"][b] for b in bs], w, color=cols[k], label=f"v2 e{k+1}")
    axes[1].bar(x + (k - 1.5) * 2 * w + w / 2, [v1["events"][k]["event_only_bands_pct"][b] for b in bs], w, color=cols[k], alpha=0.4, hatch="//", label=f"v1 e{k+1}")
axes[1].set_xticks(x); axes[1].set_xticklabels(bs, fontsize=8); axes[1].set_ylabel("% of event-only PSD"); axes[1].set_title("Event-only spectral shares (solid v2 / hatched v1)", fontsize=9, loc="left"); axes[1].legend(fontsize=6.5, ncol=3); axes[1].grid(alpha=0.3, axis="y")
# low-band (20-200Hz) 1/3 octave absolute level for v2 events
for k, ev2 in enumerate(v2["events"]):
    axes[2].plot(range(len(cs)), [ev2["third_octave_event_minus_floor_db"][str(c)] for c in cs], "-o", color=cols[k], ms=4, label=f"v2 event {k+1}")
axes[2].set_xticks(range(len(cs))); axes[2].set_xticklabels([str(c) for c in cs], rotation=60, fontsize=7.5); axes[2].set_ylabel("event - floor (dB)"); axes[2].set_title("v2 three events: 1/3-octave boost (consistency)", fontsize=9, loc="left"); axes[2].grid(alpha=0.3); axes[2].legend(fontsize=7)
axes[2].axvspan(cs.index(40) - 0.5, cs.index(200) + 0.5, color="gold", alpha=0.18)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "重低频脚步_低频频谱v1_vs_v2_对比_v2.png"), dpi=125); plt.close(fig)

# print summary
for tag, r in (("V2", v2), ("V1", v1)):
    print(f"=== {tag} rms {r['rms_dbfs']} peak {r['peak_dbfs']} floor {r['floor']['rms_dbfs']} bands {r['bands_pct']}")
    print("   floor bands", r["floor"]["bands_pct"], "peaks", r["floor"]["top_peaks_hz"][:5])
    for e in r["events"]:
        print(f" e {e['t_peak']:.3f} abs {e['abs_peak_dbfs']} snr {e['snr_vs_floor_db']} dec-10 {e['decay_-10dB_ms']} dec-20 {e['decay_-20dB_ms']} above+6 {e['above_floor+6dB_ms']} above+10 {e['above_floor+10dB_ms']} | low abs {e['low_abs_peak_dbfs']} boost {e['low_boost_over_pre_db']} low-10dec {e['low_decay_-10dB_ms']} low+6dur {e['low_above_pre+6dB_ms']} | mid {e['mid_abs_peak_dbfs']} hi {e['hi_abs_peak_dbfs']} | cent {e['event_only_centroid_hz']} lowpk {e['event_only_low_peak_hz']} | bands {e['event_only_bands_pct']} | lr {e['lr_corr_event']}/{e['lr_balance_db']}")
