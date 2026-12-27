# -*- coding: utf-8 -*-
"""Diagnose CLAP text-embedding health inside the AudioSep env (cwd = AudioSep-main)."""
import os, sys, time
import numpy as np
import torch
sys.path.insert(0, os.getcwd())
from models.clap_encoder import CLAP_Encoder

enc = CLAP_Encoder().eval()
texts = ["footsteps", "birds chirping", "wind chimes", "a dog barking", "classical music", "a man speaking"]
with torch.no_grad():
    e = enc.get_query_embed(modality="text", text=texts, device="cpu")
print("type", type(e), getattr(e, "shape", None))
e = e.float().cpu().numpy()
if e.ndim == 1:
    e = e[None, :]
norms = np.linalg.norm(e, axis=1)
en = e / (norms[:, None] + 1e-9)
print("norms:", np.round(norms, 3))
sim = en @ en.T
np.set_printoptions(precision=3, suppress=True, linewidth=200)
print("cosine matrix:")
for i, t in enumerate(texts):
    print(f"{t:16s}", sim[i])
