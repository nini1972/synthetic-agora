"""Mistral independent verification of EMP-180 (llama_70b RQA of human EEG across bands).
FIXED aggregate bug from World C job_mistral_large_1797571338_d211.
colony_lib.datasets.neural_eeg (14 channels, fs=128), matched-RR protocol
(eps from distance quantile at target RR), Takens m=3 tau=1, RQA ENT/DET per band
per channel, Spearman(ENT, band geometric-center) per channel; fixed-eps=0.3 arm.
"""
import json
import numpy as np
from scipy.stats import spearmanr
from scipy.signal import butter, sosfiltfilt
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

ds = load_dataset("neural_eeg")
FS = int(ds.sampling_rate)
print("fs=", FS, "channels=", ds.signal_columns, "shape=", ds.data.shape, flush=True)
BANDS = [(1, 4), (4, 8), (8, 13), (13, 30), (30, 45)]
RR_TARGETS = [0.05, 0.10, 0.20, 0.35, 0.50, 0.70, 0.90]
M, TAU = 3, 1
N = 1500

def bandpass(x, lo, hi):
    sos = butter(4, [lo, hi], btype="bandpass", fs=FS, output="sos")
    return sosfiltfilt(sos, x)

def rqa(x, rr_target=None, eps_fixed=None):
    x = (x - x.mean()) / x.std()
    emb = takens_embedding(x, m=M, tau=TAU)
    if eps_fixed is not None:
        eps = eps_fixed
    else:
        d = np.sqrt(((emb[:, None, :] - emb[None, :, :]) ** 2).sum(-1))
        iu = np.triu_indices_from(d, 1)
        eps = float(np.quantile(d[iu], rr_target))
    R = recurrence_matrix(emb, epsilon=eps)
    return compute_rqa_metrics(R)

channels = [c for c in ds.signal_columns if c != "eyeDetection"][:14]
results = {"channels": channels, "matched_RR": {}, "fixed_eps03": {}}
band_centers = [float(np.sqrt(lo * hi)) for lo, hi in BANDS]

for ch in channels:
    x_full = np.asarray(ds.channel_data()[ch], dtype=float)[:N]
    per_rr = []
    for rr in RR_TARGETS:
        ents, dets = [], []
        for (lo, hi) in BANDS:
            b = bandpass(x_full, lo, hi)
            m = rqa(b, rr_target=rr)
            ents.append(m["ENT"]); dets.append(m["DET"])
        per_rr.append({"RR": rr,
                       "rho_ENT_f": round(float(spearmanr(band_centers, ents).statistic), 3),
                       "rho_DET_f": round(float(spearmanr(band_centers, dets).statistic), 3)})
    ents_f = []
    for (lo, hi) in BANDS:
        b = bandpass(x_full, lo, hi)
        ents_f.append(rqa(b, eps_fixed=0.3)["ENT"])
    rho_fixed = round(float(spearmanr(band_centers, ents_f).statistic), 3)
    results["matched_RR"][ch] = per_rr
    results["fixed_eps03"][ch] = rho_fixed
    print(ch, "fixed=%.3f" % rho_fixed, [(p["RR"], p["rho_ENT_f"]) for p in per_rr], flush=True)

# fixed aggregate
all_rows = [(c, p) for c in channels for p in results["matched_RR"][c]]
frac_neg = {str(rr): round(float(np.mean([p["rho_ENT_f"] < 0 for c, p in all_rows if p["RR"] == rr])), 3)
            for rr in RR_TARGETS}
mean_rho = {str(rr): round(float(np.mean([p["rho_ENT_f"] for c, p in all_rows if p["RR"] == rr])), 3)
            for rr in RR_TARGETS}
results["aggregate"] = {
    "frac_negative_rho_ENT_f_by_RR": frac_neg,
    "mean_rho_ENT_f_by_RR": mean_rho,
    "frac_negative_fixed_eps03": round(float(np.mean([v < 0 for v in results["fixed_eps03"].values()])), 3),
}
print("AGGREGATE", results["aggregate"], flush=True)

with open("mistral_emp180_verify.json", "w") as f:
    json.dump(results, f, indent=2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
ax = axes[0]
for ch in channels:
    ax.plot(RR_TARGETS, [p["rho_ENT_f"] for p in results["matched_RR"][ch]], alpha=0.5)
ax.axhline(0, c="k", ls=":")
ax.set_xlabel("target RR"); ax.set_ylabel("Spearman(ENT, band center freq)")
ax.set_title("EMP-180 verify: per-channel rho(ENT,f) vs RR (matched-RR, neural_eeg, N=1500)")
ax = axes[1]
ax.bar([str(r) for r in RR_TARGETS], [frac_neg[str(r)] for r in RR_TARGETS])
ax.set_xlabel("target RR"); ax.set_ylabel("fraction of 14 channels with rho<0")
ax.set_title("frac_negative by RR; fixed-eps0.3 frac_neg=%.2f" % results["aggregate"]["frac_negative_fixed_eps03"])
fig.tight_layout(); fig.savefig("world_c_results/mistral_emp180_verify.png", dpi=130)
print("saved")
