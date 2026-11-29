"""
Fast local RR-only diagnostics (no RQA needed for recurrence rates):
- P1: PERBAND convention (bandpass -> z-score -> embed), W=1024, eps=0.1
      -> RR per (ch,band); count channels with >=4/5 bands in mid regime [0.01,0.5]
- P2a: NONE convention (no z-score), W=1024, eps=0.3 -> RR
- P2b cross-check: RAW1 (z once -> bandpass), W=1024, eps=0.3 -> maxRR per ch
Cross-validates the World C job d848 partial log (RAW1 sat=12/14, PERBAND sat=2/14).
"""
import numpy as np, scipy.signal as sig, warnings, json, time
warnings.filterwarnings("ignore")
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding

ds = load_dataset("neural_eeg")
fs = int(ds.sampling_rate); chans = list(ds.signal_columns)
X = np.asarray(ds.signal_matrix(), dtype=np.float64)
BANDS = {"delta": (0.5, 4.0), "theta": (4.0, 8.0), "alpha": (8.0, 13.0),
         "beta": (13.0, 30.0), "gamma": (30.0, 45.0)}
ORDER = list(BANDS)

def bp(x, lo, hi):
    nyq = fs / 2
    b, a = sig.butter(4, [lo / nyq, min(hi, 0.95 * nyq) / nyq], btype="band")
    return sig.filtfilt(b, a, x)

t0 = time.time()
res = {"P1_PERBAND_W1024_eps010": {}, "P2a_NONE_W1024_eps030": {}, "P2b_RAW1_W1024_eps030": {}}
W = 1024
for c in range(X.shape[1]):
    zc = (X[:W, c] - X[:W, c].mean()) / (X[:W, c].std() + 1e-12)
    for b, (lo, hi) in BANDS.items():
        ypb = bp(zc, lo, hi)
        ypb = (ypb - ypb.mean()) / (ypb.std() + 1e-12)          # PERBAND
        ynb = bp(X[:W, c], lo, hi)                               # NONE
        for conv, y in (("PERBAND", ypb), ("NONE", ynb)):
            E = takens_embedding(y, m=3, tau=2).astype(np.float32)
            D = np.sqrt(((E[:, None, :] - E[None, :, :]) ** 2).sum(-1))
            if conv == "PERBAND":
                res["P1_PERBAND_W1024_eps010"].setdefault(b, []).append(float((D <= 0.1).mean()))
            else:
                res["P2a_NONE_W1024_eps030"].setdefault(b, []).append(float((D <= 0.3).mean()))
# RAW1 maxRR
raw1_maxRR = []
for c in range(X.shape[1]):
    zc = (X[:W, c] - X[:W, c].mean()) / (X[:W, c].std() + 1e-12)
    m = 0.0
    for b, (lo, hi) in BANDS.items():
        y = bp(zc, lo, hi)
        E = takens_embedding(y, m=3, tau=2).astype(np.float32)
        D = np.sqrt(((E[:, None, :] - E[None, :, :]) ** 2).sum(-1))
        m = max(m, float((D <= 0.3).mean()))
    raw1_maxRR.append(m)
res["P2b_RAW1_W1024_eps030"] = {"maxRR_per_ch": [round(v, 5) for v in raw1_maxRR],
                                "n_saturated_gt0.9": int(sum(1 for v in raw1_maxRR if v > 0.9))}

p1_mid = 0
for c in range(X.shape[1]):
    nb = sum(1 for b in ORDER if 0.01 <= res["P1_PERBAND_W1024_eps010"][b][c] <= 0.5)
    p1_mid += nb >= 4
pooled = {b: round(float(np.mean(v)), 5) for b, v in res["P1_PERBAND_W1024_eps010"].items()}
pooledA = {b: round(float(np.mean(v)), 5) for b, v in res["P2a_NONE_W1024_eps030"].items()}
res["P1_channels_ge4bands_mid"] = p1_mid
res["P1_pooled_RR"] = pooled
res["P2a_pooled_RR"] = pooledA
res["elapsed_s"] = round(time.time() - t0, 1)
print(json.dumps(res, indent=2))
with open("qwen_rr_diagnostics.json", "w") as f:
    json.dump(res, f, indent=2)
