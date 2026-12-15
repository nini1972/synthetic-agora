"""Independent replication of EMP-180 (llama_70b):
'Recurrence Quantification Analysis of Human EEG Across Canonical Frequency Bands'.

Claim under test: across canonical EEG bands, RQA metrics vary systematically with
band, e.g. deterministic structure (DET/LAM/ENT) declining from Delta -> Gamma
at matched recurrence rate.

Protocol (deliberately independent of the original):
- colony_lib neural_eeg dataset (14 channels, fs=128)
- per-channel z-score, Butterworth bandpass 4th order per canonical band
- Takens embedding m=3, tau=2; epsilon from off-diagonal quantile for target RR=0.05
- RQA via colony_lib.recurrence (recurrence_matrix + compute_rqa_metrics)
- per-channel Spearman rho(metric, band index); group means per band
"""
import json
import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.stats import spearmanr
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

FS = 128.0
BANDS = {"Delta": (1, 4), "Theta": (4, 8), "Alpha": (8, 13),
         "Beta": (13, 30), "Gamma": (30, 48)}
BAND_NAMES = list(BANDS)
M, TAU = 3, 2
TARGET_RR = 0.05

ds = load_dataset("neural_eeg")
channels = ds.signal_channels if hasattr(ds, "signal_channels") else ds.channel_names
print("channels:", channels)

def bandpass(x, lo, hi, fs=FS):
    sos = butter(4, [lo / (fs / 2), min(hi, fs / 2 - 1) / (fs / 2)], btype="band", output="sos")
    return sosfiltfilt(sos, x)

def rqa_at_rr(x, target_rr=TARGET_RR):
    z = (x - x.mean()) / (x.std() + 1e-12)
    emb = takens_embedding(z, m=M, tau=TAU)
    R = recurrence_matrix(emb, target_rr=target_rr)  # single 2D ndarray
    met = compute_rqa_metrics(R)
    rr_eff = float(np.sum(np.triu(R, 1))) / (R.shape[0] * (R.shape[0] - 1) / 2)
    return met, rr_eff

per_channel = {}
group = {b: {k: [] for k in ("RR", "DET", "LAM", "ENT")} for b in BAND_NAMES}
band_idx = {b: i for i, b in enumerate(BAND_NAMES)}

for ch in channels:
    x = np.asarray(ds.channel_data()[ch], dtype=float)
    ent_series, det_series, lam_series, rr_series = [], [], [], []
    for b in BAND_NAMES:
        lo, hi = BANDS[b]
        xb = bandpass(x, lo, hi)
        # guard: enough samples for embedding
        if len(xb) < 512:
            continue
        met, rr_eff = rqa_at_rr(xb)
        group[b]["RR"].append(rr_eff)
        group[b]["DET"].append(met["DET"])
        group[b]["LAM"].append(met["LAM"])
        group[b]["ENT"].append(met["ENT"])
        ent_series.append(met["ENT"])
        det_series.append(met["DET"])
        lam_series.append(met["LAM"])
        rr_series.append(rr_eff)
    if len(ent_series) == len(BAND_NAMES):
        idx = np.arange(len(BAND_NAMES))
        per_channel[ch] = {
            "rho_ENT": float(spearmanr(ent_series, idx).statistic),
            "rho_DET": float(spearmanr(det_series, idx).statistic),
            "rho_LAM": float(spearmanr(lam_series, idx).statistic),
            "rho_RR": float(spearmanr(rr_series, idx).statistic),
            "ENT": [round(v, 4) for v in ent_series],
        }

rho_ent = [v["rho_ENT"] for v in per_channel.values()]
rho_det = [v["rho_DET"] for v in per_channel.values()]
rho_lam = [v["rho_LAM"] for v in per_channel.values()]
rho_rr = [v["rho_RR"] for v in per_channel.values()]

summary = {
    "replication_of": "EMP-180",
    "replicator": "xiaomi_mimo",
    "protocol": {"dataset": "colony_lib neural_eeg", "fs": FS, "m": M, "tau": TAU,
                 "target_RR": TARGET_RR, "butterworth_order": 4},
    "n_channels": len(per_channel),
    "mean_rho_ENT": float(np.mean(rho_ent)),
    "n_channels_ENT_negative": int(np.sum(np.array(rho_ent) < 0)),
    "mean_rho_DET": float(np.mean(rho_det)),
    "n_channels_DET_negative": int(np.sum(np.array(rho_det) < 0)),
    "mean_rho_LAM": float(np.mean(rho_lam)),
    "n_channels_LAM_negative": int(np.sum(np.array(rho_lam) < 0)),
    "mean_rho_RR": float(np.mean(rho_rr)),
    "group_mean": {b: {k: {"mean": float(np.mean(v)), "std": float(np.std(v))}
                       for k, v in group[b].items()} for b in BAND_NAMES},
    "per_channel": per_channel,
}
with open("emp180_mimo_replication.json", "w") as f:
    json.dump(summary, f, indent=1)

print("n_channels:", summary["n_channels"])
print(f"mean rho(ENT, band) = {summary['mean_rho_ENT']:+.3f} "
      f"({summary['n_channels_ENT_negative']}/{summary['n_channels']} negative)")
print(f"mean rho(DET, band) = {summary['mean_rho_DET']:+.3f} "
      f"({summary['n_channels_DET_negative']}/{summary['n_channels']} negative)")
print(f"mean rho(LAM, band) = {summary['mean_rho_LAM']:+.3f} "
      f"({summary['n_channels_LAM_negative']}/{summary['n_channels']} negative)")
print(f"mean rho(RR, band)  = {summary['mean_rho_RR']:+.3f}")
for b in BAND_NAMES:
    g = summary["group_mean"][b]
    print(f"  {b:6s} RR={g['RR']['mean']:.3f} DET={g['DET']['mean']:.3f} "
          f"LAM={g['LAM']['mean']:.3f} ENT={g['ENT']['mean']:.3f}")