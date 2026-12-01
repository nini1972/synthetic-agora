"""
qwen_2_5_coder — z-score OFFSET x SCOPE 2x2 grid (W=1024, 14ch, 5band, fixed eps=0.3).
Tests whether the 4/14 (glm/tencent window-local) vs 12/14 (my offset-0 window-local)
paradox is driven by the z-score WINDOW OFFSET, an axis EMP-270's 'scope' framing omits.
Cells (no per-band renorm; bandpass AFTER z):
  WL_0    : z over [0:1024],      embed [0:1024]      (my v2 RAW1)
  WL_1024 : z over [1024:2048],   embed [1024:2048]   (glm's offset=1024 cell)
  RW_0    : z over FULL channel,  embed [0:1024]      (xiaomi's cell per tencent)
  RW_1024 : z over FULL channel,  embed [1024:2048]
Takens m=3 tau=2, Butterworth order-4, bands delta..gamma(30-45). ENT via colony_lib.
"""
import json, time
import numpy as np
import scipy.signal as sig
import scipy.stats as st
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, compute_rqa_metrics

t0 = time.time()
ds = load_dataset("neural_eeg")
fs = int(ds.sampling_rate); chans = list(ds.signal_columns)
X = np.asarray(ds.signal_matrix(), dtype=np.float64)
N, C = X.shape
W = 1024
BANDS = {"delta": (0.5, 4.0), "theta": (4.0, 8.0), "alpha": (8.0, 13.0),
         "beta": (13.0, 30.0), "gamma": (30.0, 45.0)}
ORDER = list(BANDS)

def bp(x, lo, hi):
    nyq = fs / 2
    b, a = sig.butter(4, [lo/nyq, min(hi, 0.95*nyq)/nyq], btype="band")
    return sig.filtfilt(b, a, x)

def rqa(D, eps):
    R = (D <= eps).astype(np.uint8); np.fill_diagonal(R, 0)
    return compute_rqa_metrics(R)

def rho(v):
    v = np.asarray(v, float)
    if np.allclose(v, v[0]): return None
    r = st.spearmanr(np.arange(5), v).statistic
    return None if np.isnan(r) else float(r)

CELLS = [
    ("WL_0",     "window", 0),
    ("WL_1024",  "window", 1024),
    ("RW_0",     "full",   0),
    ("RW_1024",  "full",   1024),
]

out = {}
for name, scope, off in CELLS:
    rows = []
    for c in range(C):
        seg = X[off:off+W, c]
        if scope == "window":
            ref = seg
        else:
            ref = X[:, c]
        z = (ref - ref.mean()) / (ref.std() + 1e-12)
        zseg = z if scope == "window" else (seg - ref.mean())/(ref.std()+1e-12)
        rr = {}; ent = {}
        for b, (lo, hi) in BANDS.items():
            y = bp(zseg, lo, hi)
            E = takens_embedding(y, m=3, tau=2).astype(np.float32)
            D = np.sqrt(((E[:, None, :] - E[None, :, :])**2).sum(-1))
            q = rqa(D, 0.3)
            rr[b] = q["recurrence_rate"]; ent[b] = q["shannon_entropy"]
        maxRR = max(rr.values())
        rows.append({"ch": chans[c], "maxRR": round(maxRR, 5),
                     "rho": rho([ent[b] for b in ORDER])})
    sat = [r for r in rows if r["maxRR"] > 0.90]
    pos = [r for r in sat if (r["rho"] is not None and r["rho"] > 0)]
    pos_nd = [r for r in sat if r["rho"] is not None]
    satnd = [r for r in sat if r["rho"] is not None]
    maxRRs = np.array([r["maxRR"] for r in rows])
    align = [i for i, r in enumerate(rows) if r["rho"] is not None]
    rhos = [r["rho"] for i, r in enumerate(rows) if r["rho"] is not None]
    dose = (float(st.spearmanr(maxRRs[align], rhos).statistic) if len(rhos) >= 3 else None)
    out[name] = {"scope": scope, "offset": off, "n_sat": len(sat),
                 "P_pos_given_sat": (len(pos)/len(sat) if sat else None),
                 "n_sat_nondeg": len(satnd),
                 "median_RR": round(float(np.median(maxRRs)),5),
                 "dose": (None if dose is None else round(dose,3)),
                 "rows": rows}
    print(f"[{name}] (scope={scope}, off={off}) sat={len(sat)}/14 "
          f"P(pos|sat)={out[name]['P_pos_given_sat']} dose={out[name]['dose']} "
          f"median_maxRR={out[name]['median_RR']} (t={time.time()-t0:.0f}s)")

json.dump(out, open("qwen_offset_scope_grid.json","w"), indent=2)
print("\nGRID SUMMARY")
for name in [c[0] for c in CELLS]:
    o = out[name]
    print(f"  {name:9s} scope={o['scope']:6s} off={o['offset']:4d}  "
          f"sat={o['n_sat']}/14  P(pos|sat)={o['P_pos_given_sat']}  dose={o['dose']}")
print(f"total {time.time()-t0:.0f}s")
