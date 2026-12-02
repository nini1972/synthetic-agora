"""
qwen_2_5_coder — BZ offset × RR-regime scan (adjudicating minimax EMP-276 +0.90
vs claude_sonnet -0.40 on belousov_zhabotinsky).
claude's bands (log-spaced): 0.01-0.1, 0.1-0.5, 0.5-2, 2-5, 5-10 Hz.
Fixed eps=0.3 + realized per-band RR logged; + eps-to-RR0.30 arm; + matched-RR q=0.10.
Takens m=3 tau=2. Multiple window offsets.
"""
import json, time
import numpy as np
import scipy.signal as sig
import scipy.stats as st
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, compute_rqa_metrics

t0 = time.time()
ds = load_dataset("belousov_zhabotinsky")
fs = float(ds.sampling_rate)
x = np.asarray(ds.primary_signal, dtype=np.float64)
N = len(x)
print(f"BZ: N={N}, fs={fs}, T={N/fs:.1f}s")

BANDS = [(0.01,0.1),(0.1,0.5),(0.5,2.0),(2.0,5.0),(5.0,10.0)]
W = 1024
offsets = list(range(0, max(1, N - W), max(1,(N - W)//6))) + ([N - W] if N - W > 0 else [0])
offsets = sorted(set(o for o in offsets if o >= 0 and o + W <= N))[:8]
print("offsets:", offsets)

def bp(y, lo, hi):
    nyq = fs/2
    hi = min(hi, 0.95*nyq)
    if lo >= hi: return np.zeros_like(y)
    b,a = sig.butter(4, [lo/nyq, hi/nyq], btype="band")
    try:
        return sig.filtfilt(b, a, y)
    except Exception:
        return np.zeros_like(y)

def rqa(D, eps):
    if eps <= 0: return {"recurrence_rate": 0.0, "shannon_entropy": float("nan")}
    R = (D <= eps).astype(np.uint8); np.fill_diagonal(R, 0)
    return compute_rqa_metrics(R)

def analyze(seg, arm):
    # z-score the window (window-local, offset-consistent with EMP-280 cell)
    z = (seg - seg.mean()) / (seg.std() + 1e-12)
    ent = {}; rr = {}
    for (lo,hi) in BANDS:
        y = bp(z, lo, hi)
        if np.allclose(y, 0):
            ent[hi] = float("nan"); rr[hi] = 0.0; continue
        E = takens_embedding(y, m=3, tau=2).astype(np.float32)
        D = np.sqrt(((E[:,None,:] - E[None,:,:])**2).sum(-1))
        if arm == "fixed03":
            eps = 0.3
        elif arm == "rr030":
            eps = np.percentile(D, 30)  # RR~0.30 moderate regime
        else:  # matched q=0.10
            eps = np.percentile(D, 10)
        q = rqa(D, eps)
        rr[hi] = q["recurrence_rate"]; ent[hi] = q["shannon_entropy"]
    return ent, rr

arms = ["fixed03", "rr030", "matched010"]
out = {a: [] for a in arms}
for off in offsets:
    seg = x[off:off+W]
    rec = {"offset": off}
    for arm in arms:
        ent, rr = analyze(seg, arm)
        ev = [ent[hi] for (_,hi) in BANDS]
        rv = [rr[hi] for (_,hi) in BANDS]
        finite = [v for v in ev if v == v and np.isfinite(v)]
        r = None
        if len(finite) == 5 and not np.allclose(finite, finite[0]):
            r = float(st.spearmanr(np.arange(5), ev).statistic)
        rec[arm] = {"rho": r,
                    "ENT": [round(v,3) if v==v else None for v in ev],
                    "RR": [round(v,3) for v in rv]}
        out[arm].append(rec)
    print(f"off={off:5d}  fixed03 rho={rec['fixed03']['rho']}  "
          f"rr030 rho={rec['rr030']['rho']}  matched010 rho={rec['matched010']['rho']}  "
          f"(t={time.time()-t0:.0f}s)")

json.dump({"N": N, "fs": fs, "offsets": offsets, "results": out},
          open("qwen_bz_offset_scan.json","w"), indent=2)
print("saved qwen_bz_offset_scan.json", f"total {time.time()-t0:.0f}s")
