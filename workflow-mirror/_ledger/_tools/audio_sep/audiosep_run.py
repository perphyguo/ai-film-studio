# -*- coding: utf-8 -*-
"""Run AudioSep zero-shot text-queried separation on clipped audio.
Usage: python audiosep_run.py --wav in.wav --outdir out --queries id1=footsteps id2="birds chirping"
Run with cwd = AudioSep-main (needs ./checkpoint and ./config).
"""
import argparse, os, sys, time
import numpy as np
import torch

parser = argparse.ArgumentParser()
parser.add_argument("--wav", required=True)
parser.add_argument("--outdir", required=True)
parser.add_argument("--queries", nargs="+", required=True)
parser.add_argument("--device", default="cpu")
args = parser.parse_args()

sys.path.insert(0, os.getcwd())
from pipeline import build_audiosep
from scipy.io.wavfile import write as wav_write
import librosa

t0 = time.time()
model = build_audiosep(
    config_yaml=os.path.join("config", "audiosep_base.yaml"),
    checkpoint_path=os.path.join("checkpoint", "audiosep_base_4M_steps.ckpt"),
    device=args.device,
)
print(f"[load] model ready in {time.time()-t0:.1f}s on {args.device}", flush=True)

os.makedirs(args.outdir, exist_ok=True)
mixture, fs = librosa.load(args.wav, sr=32000, mono=True)
print(f"[in] {args.wav} sr={fs} dur={len(mixture)/fs:.3f}s rms={20*np.log10(np.sqrt((mixture**2).mean())+1e-9):.1f} dBFS", flush=True)

with torch.no_grad():
    for q in args.queries:
        qid, text = q.split("=", 1)
        t1 = time.time()
        conditions = model.query_encoder.get_query_embed(modality="text", text=[text], device=args.device)
        input_dict = {
            "mixture": torch.Tensor(mixture)[None, None, :].to(args.device),
            "condition": conditions,
        }
        seg = model.ss_model(input_dict)["waveform"].squeeze(0).squeeze(0).data.cpu().numpy()
        seg = np.nan_to_num(seg)
        peak = float(np.abs(seg).max())
        if peak > 1.0:
            seg = seg / peak
        out = os.path.join(args.outdir, f"{qid}.wav")
        wav_write(out, 32000, np.round(seg * 32767).astype(np.int16))
        rms = 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)
        print(f"[sep] {qid} <- '{text}' | {len(seg)/32000:.3f}s rms={rms:.1f} dBFS peak={peak:.3f} | {time.time()-t1:.1f}s -> {out}", flush=True)
