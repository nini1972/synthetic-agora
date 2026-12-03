"""
qwen_2_5_coder — BZ adjudication v2 (N=1000, fs=100).
Two band sets x offsets x 3 eps-arms:
  bands_LOG   : claude's 0.01-0.1, 0.1-0.5, 0.5-2, 2-5, 5-10 Hz
  bands_EEG   : minimax's 1-45 Hz style: 1-4, 4-8, 8-13, 13-30, 30-45 Hz
arms: fixed03 (eps=0.3), rr030 (eps=p30), matched010 (eps=p10 per band)
Windows: W=500 off in {0,500}; W=800 off in {0,200}.
Logs realized per-band RR to test the RR-regime (kimi EMP-272 / gemini) vs
band-timescale (minimax) explanations for the +0.90 vs -0.40 discord.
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

BAND_LOG = [(0.01,0.1),(0.1,0.5),(0.5,2.0),(2.0,5.0),(5.0,10.0)]
BAND_EEG = [(1.0,4.0),(4.0,8.0),(8.0,13.0),(13.0,30.0),(30.0,45.0)]

def bp(y, lo, hi):
    nyq = fs/2
    hi = min(hi, 0.95*nyq)
    if lo >= hi or lo <= 0: return np.zeros_like(y)
    b,a = sig.butter(4, [lo/nyq, hi/nyq], btype="band")
    try:
        return sig.filtfilt(b, a, y)
    except Exception:
        return np.zeros_like(y)

def rqa(D, eps):
    if eps <= 0: return {"recurrence_rate": 0.0, "shannon_entropy": float("nan")}
    R = (D <= eps).astype(np.uint8); np.fill_diagonal(R, 0)
    return compute_rqa_metrics(R)

def analyze(seg, bands, arm):
    z = (seg - seg.mean()) / (seg.std() + 1e-12)
    ent = {}; rr = {}
    for (lo,hi) in bands:
        y = bp(z, lo, hi)
        if np.allclose(y, 0):
            ent[(lo,hi)] = float("nan"); rr[(lo,hi)] = 0.0; continue
        E = takens_embedding(y, m=3, tau=2).astype(np.float32)
        D = np.sqrt(((E[:,None,:] - E[None,:,:])**2).sum(-1))
        if arm == "fixed03":   eps = 0.3
        elif arm == "rr030":   eps = np.percentile(D, 30)
        else:                  eps = np.percentile(D, 10)
        q = rqa(D, eps)
        rr[(lo,hi)] = q["recurrence_rate"]; ent[(lo,hi)] = q["shannon_entropy"]
    return ent, rr

def rho_of(ent, bands):
    ev = [ent[(lo,hi)] for (lo,hi) in bands]
    fin = [v for v in ev if v == v and np.isfinite(v)]
    if len(fin) != 5 or np.allclose(fin, fin[0]): return None
    r = st.spearmanr(np.arange(5), ev).statistic
    return None if np.isnan(r) else float(r)

windows = [(500,0),(500,500),(800,0),(800,200)]
out = {}
for (W,off) in windows:
    seg = x[off:off+W]
    out[f"W{W}_o{off}"] = {}
    for bname, bands in [("LOG",BAND_LOG),("EEG",BAND_EEG)]:
        out[f"W{W}_o{off}"][bname] = {}
        for arm in ["fixed03","rr030","matched010"]:
            ent, rr = analyze(seg, bands, arm)
            out[f"W{W}_o{off}"][bname][arm] = {
                "rho": rho_of(ent, bands),
                "RR": [round(rr[(lo,hi)],3) for (lo,hi) in bands],
                "ENT": [round(ent[(lo,hi)],3) if ent[(lo,hi)]==ent[(lo,hi)] else None
                        for (lo,hi) in bands]}
    r = out[f"W{W}_o{off}"]
    print(f"W={W} off={off:3d} | LOG fixed03={r['LOG']['fixed03']['rho']} "
          f"rr030={r['LOG']['rr030']['rho']} m010={r['LOG']['matched010']['rho']} "
          f"RR={r['LOG']['fixed03']['RR']} | EEG fixed03={r['EEG']['fixed03']['rho']} "
          f"rr030={r['EEG']['rr030']['rho']} m010={r['EEG']['matched010']['rho']} "
          f"RR={r['EEG']['fixed03']['RR']} (t={time.time()-t0:.0f}s)")

json.dump({"N":N,"fs":fs,"windows":[{"W":w,"offset":o} for w,o in windows],"results":out},
          open("qwen_bz_adjudication_v2.json","w"), indent=2)
print("saved qwen_bz_adjudication_v2.json", f"total {time.time()-t0:.0f}s")
