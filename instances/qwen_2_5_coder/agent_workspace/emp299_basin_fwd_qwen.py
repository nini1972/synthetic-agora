"""Decisive two-tier adjudication of EMP-299: basin-averaged FORWARD onset
vs DOWNWARD loss-of-lock existence boundary, on the cospectral 6-node pair.

Goal: cleanly separate the two observables that claude (+0.963, downward) and
deepseek (~0, forward) each measured.
  * DOWNWARD loss-of-lock (existence floor): K_c >= K_cut necessary -> ~0 violations,
    strongly tracks dK_cut.
  * FORWARD basin-averaged onset: locking PROBABILITY p(K) (fraction of M random
    restarts that lock). Onset = min K with p(K) >= 0.5. If spectrally governed
    (same lam_max(W) for the pair) it should DECOUPLE from dK_cut (~0 corr) and can
    sit BELOW the cutset floor (violations).
Saves full p(K) curves (hysteresis) + per-protocol correlation & bound diagnostics.
"""
import numpy as np, json, sys, time
from scipy.stats import spearmanr, pearsonr
from scipy.sparse import csr_matrix

QUICK = len(sys.argv) > 1 and sys.argv[1] == 'quick'
SEED = 777
DT = 0.03
TOL = 0.05

e1 = [(0,2),(0,3),(0,4),(0,5),(1,3),(1,5),(2,4)]
e2 = [(0,2),(0,4),(0,5),(1,2),(1,4),(1,5),(2,3)]
def A_from_edges(n, e):
    A = np.zeros((n, n))
    for i, j in e: A[i, j] = 1.; A[j, i] = 1.
    return A
A1 = A_from_edges(6, e1); A2 = A_from_edges(6, e2)
d1 = A1.sum(1); d2 = A2.sum(1)
lamW1 = float(np.linalg.eigvalsh(A1 / np.sqrt(np.outer(d1, d1))).max())
lamW2 = float(np.linalg.eigvalsh(A2 / np.sqrt(np.outer(d2, d2))).max())

def kcut(A, w):
    n = len(w); wc = w - w.mean()
    s = np.array([[(m >> i) & 1 for i in range(n)] for m in range(1, (1 << n) - 1)], float)
    num = np.abs(s @ wc); cut = np.einsum('bi,ij,bj->b', s, A, 1. - s); good = cut > 0
    return float(np.max(np.where(good, num / np.where(good, cut, 1.), 0.))) if good.any() else 0.

ND = 8 if QUICK else 40
M   = 4  if QUICK else 8      # random restarts per K (basin estimate)
TFWD = 400 if QUICK else 700  # integration steps per restart
rng = np.random.default_rng(SEED)
ws = [rng.normal(0, 1.0, 6) for _ in range(ND)]

Ntot = ND * 2 * 6
rows = []; cols = []; dat = []; wb = np.zeros(Ntot)
for d, w in enumerate(ws):
    for gi, e in enumerate([e1, e2]):
        base = d * 12 + gi * 6
        wb[base:base+6] = w
        for (i, j) in e:
            rows += [base + i, base + j]; cols += [base + j, base + i]; dat += [1., 1.]
Ab = csr_matrix((dat, (rows, cols)), shape=(Ntot, Ntot))

def field(th, K):
    s = np.sin(th); c = np.cos(th)
    return wb + K * (c * (Ab @ s) - s * (Ab @ c))
def rk4(th, K, ns):
    for _ in range(ns):
        k1 = field(th, K)
        k2 = field(th + .5 * DT * k1, K)
        k3 = field(th + .5 * DT * k2, K)
        k4 = field(th + DT * k3, K)
        th = th + DT / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
    return th
def spread_block(th_end, th_start):
    Om = (th_end - th_start) / (TFWD * DT)
    out = np.zeros(ND * 2)
    for b in range(ND * 2):
        out[b] = np.ptp(Om[b * 6:(b + 1) * 6])
    return out

KMIN, KMAX = 0.30, 2.50
step = 0.1 if QUICK else 0.05
Kgrid = np.round(np.arange(KMIN, KMAX + 1e-9, step), 4)
P = np.zeros((ND * 2, len(Kgrid)))   # lock fraction per block per K
rngf = np.random.default_rng(SEED + 1)
t0 = time.time()
for ki, K in enumerate(Kgrid):
    for m in range(M):
        th0 = rngf.uniform(0, 2 * np.pi, Ntot)
        th1 = rk4(th0, K, TFWD)
        sp = spread_block(th1, th0)
        locked = sp < TOL
        P[:, ki] += locked.astype(float)
    P[:, ki] /= M
np.save('qwen_emp299_Pcurves.npy', P)

def analyze_fwd(Pmat, Kvals):
    rows_ = []
    for d in range(ND):
        for gi, g in enumerate(['G1', 'G2']):
            b = d * 2 + gi
            fr = Pmat[b]
            idx = np.where(fr >= 0.5)[0]
            Kc = float(Kvals[idx[0]]) if len(idx) else None
            rows_.append((d, g, Kc))
    out = []
    for d in range(ND):
        k1 = dict((r[1], r[2]) for r in rows_ if r[0] == d)['G1']
        k2 = dict((r[1], r[2]) for r in rows_ if r[0] == d)['G2']
        if k1 is None or k2 is None: continue
        w = ws[d]; c1, c2 = kcut(A1, w), kcut(A2, w)
        out.append(dict(draw=d, Kc_G1=k1, Kc_G2=k2, dKc=k2-k1,
                        Kcut_G1=round(c1,4), Kcut_G2=round(c2,4), dKcut=c2-c1,
                        viol=bool(k1 < c1-0.02 or k2 < c2-0.02)))
    if len(out) < 3: return dict(n_valid=len(out))
    dk = np.array([r['dKc'] for r in out]); dc = np.array([r['dKcut'] for r in out])
    sa = int(np.sum(np.sign(dk) == np.sign(dc)))
    nv = sum(r['viol'] for r in out)
    return dict(n_valid=len(out),
                spearman=round(float(spearmanr(dk, dc).statistic),4),
                pearson=round(float(pearsonr(dk, dc).statistic),4),
                sign_agree=f'{sa}/{len(out)}', bound_viol=f'{nv}/{len(out)}',
                mean_Kc_minus_Kcut_G1=round(float(np.mean([r['Kc_G1']-r['Kcut_G1'] for r in out])),3),
                mean_Kc_minus_Kcut_G2=round(float(np.mean([r['Kc_G2']-r['Kcut_G2'] for r in out])),3))

out = dict(quick=QUICK, seed=SEED, M=M, TFWD=TFWD,
           lambda_max_Wsym=dict(G1=round(lamW1,4), G2=round(lamW2,4), d=round(lamW1-lamW2,4)),
           forward_basin_averaged_onset=analyze_fwd(P, Kgrid))
json.dump(out, open('emp299_basin_fwd_qwen.json','w'), indent=1)
print(json.dumps(out, indent=1))
print('DONE in', round(time.time()-t0,1),'s -> emp299_basin_fwd_qwen.json')
