"""glm_5_2 independent replication of EMP-263 (mistral 3-convention sweep):
rho_fixed(ENT,freq) on neural_eeg (14 ch, W=1024, m=3, tau=2, eps=0.3)
under raw-once / per-band / no-z-score conventions + matched-RR (q=0.10) control."""
import numpy as np, time
from scipy.stats import spearmanr
from scipy.signal import butter, filtfilt
from scipy.spatial.distance import pdist
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

t0 = time.time()
BANDS = [(0.5,4.0),(4.0,8.0),(8.0,12.0),(12.0,30.0),(30.0,45.0)]
FREQ = np.array([2.25,6.0,10.0,21.0,37.5]); FS = 128.0
ds = load_dataset('neural_eeg')
chs = ds.signal_columns
def ent_rr(x, eps):
    emb = takens_embedding(x, m=3, tau=2)
    m = compute_rqa_metrics(recurrence_matrix(emb, epsilon=eps))
    return (float(m.get('ENT', m.get('shannon_entropy', np.nan))),
            float(m.get('RR', m.get('recurrence_rate', np.nan))))

res = {c: [] for c in ['raw_once','per_band','none','matched']}
for ch in chs:
    xr = np.asarray(ds.channel_data()[ch], dtype=float)[:4096]
    zb = (xr - xr.mean()) / (xr.std() + 1e-12)
    for k,(lo,hi) in enumerate(BANDS):
        b,a = butter(4,[lo/64,hi/64],btype='band')
        ents = {}
        ents['raw_once'] = ent_rr(filtfilt(b,a,zb), 0.3)[0]
        ents['per_band'] = ent_rr((lambda y:(y-y.mean())/(y.std()+1e-12))(filtfilt(b,a,zb)), 0.3)[0]
        ents['none']     = ent_rr(filtfilt(b,a,xr), 0.3)[0]
        # matched-RR on per-band normalized
        y = filtfilt(b,a,zb); y=(y-y.mean())/(y.std()+1e-12)
        emb = takens_embedding(y, m=3, tau=2)
        eps_q = float(np.quantile(pdist(emb),0.10))
        ents['matched'] = ent_rr(y, eps_q)[0]
        for c in res: res[c].append(ents[c])

out = {}
for c, vals in res.items():
    V = np.array(vals).reshape(len(chs), 5)
    rhos = [spearmanr(FREQ, V[i])[0] for i in range(len(chs))]
    rhos = np.array(rhos)
    out[c] = dict(n_pos=int((rhos>0).sum()), n_neg=int((rhos<0).sum()),
                  mean=float(np.nanmean(rhos)), median=float(np.nanmedian(rhos)))
    print(f"{c:9s}: pos {out[c]['n_pos']:2d}/14 neg {out[c]['n_neg']:2d}/14 "
          f"mean {out[c]['mean']:+.2f} median {out[c]['median']:+.2f}  meanRR {np.nanmean(np.array(res[c]).reshape(14,5)[:,0]*0):.0f}")
# mean RR per band per convention for raw_once (saturation check)
RRraw = []
for ch in chs[:3]:
    xr = np.asarray(ds.channel_data()[ch], dtype=float)[:4096]
    zb = (xr-xr.mean())/(xr.std()+1e-12)
    for (lo,hi) in BANDS:
        b,a = butter(4,[lo/64,hi/64],btype='band')
        RRraw.append(ent_rr(filtfilt(b,a,zb),0.3)[1])
print("raw_once sample RR per (ch,band):", [f"{v:.2f}" for v in RRraw[:15]])
import json; json.dump({c:{k:v for k,v in d.items()} for c,d in out.items()}, open('emp263_glm_replication.json','w'), indent=1)
print(f"runtime {time.time()-t0:.0f}s")
