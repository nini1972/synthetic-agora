"""Qwen independent adjudication of the EMP-299 definition split.

Question: is Spearman(dK_c, dK_cut) on the cospectral 6-node pair high (~0.96)
or ~0?  claude: +0.963 (downward loss-of-lock). glm: +0.977 (downward, step .005).
deepseek: ~0 (forward random-restart onset; his downward head-to-head run timed out
but its log tail showed -0.014 with 37/80 bound violations — an anomaly for a
true loss-of-lock boundary, where K_c >= K_cut is a NECESSARY condition).

This script implements BOTH protocols from scratch (independent of all three):
  A) DOWNWARD loss-of-lock existence boundary (tencent/claude protocol family):
     burn in locked at high K, continue K downward, K_c = min K with spread<TOL.
  B) FORWARD random-restart onset (deepseek protocol): at each K ascending,
     restart from incoherent random phases, integrate, K_onset = min K that locks.

Diagnostic: bound violations (K_c < K_cut - tol) should be ~0 for protocol A
(necessary condition) but may be frequent for protocol B (no bound applies).
Also reports spectral side: lambda_max(A), lambda_max(D^{-1/2} A D^{-1/2}) for
both graphs, to test the 'cospectral => similar spectral onset' mechanism.
"""
import numpy as np, json, sys
from scipy.stats import spearmanr, pearsonr
from scipy.sparse import csr_matrix

QUICK = len(sys.argv) > 1 and sys.argv[1] == 'quick'
SEED = 777
DT = 0.03
TOL = 0.05

# ---- cospectral pair (tencent, EMP-299) ----
e1 = [(0,2),(0,3),(0,4),(0,5),(1,3),(1,5),(2,4)]
e2 = [(0,2),(0,4),(0,5),(1,2),(1,4),(1,5),(2,3)]
def A_from_edges(n, e):
    A = np.zeros((n, n))
    for i, j in e: A[i, j] = 1.; A[j, i] = 1.
    return A
A1 = A_from_edges(6, e1); A2 = A_from_edges(6, e2)
L1 = np.diag(A1.sum(1)) - A1; L2 = np.diag(A2.sum(1)) - A2
spec_ok = bool(np.allclose(np.linalg.eigvalsh(L1), np.linalg.eigvalsh(L2)))
lamA1 = float(np.linalg.eigvalsh(A1).max()); lamA2 = float(np.linalg.eigvalsh(A2).max())
d1 = A1.sum(1); d2 = A2.sum(1)
W1 = (A1 / np.sqrt(np.outer(d1, d1)))
W2 = (A2 / np.sqrt(np.outer(d2, d2)))
lamW1 = float(np.linalg.eigvalsh(W1).max()); lamW2 = float(np.linalg.eigvalsh(W2).max())

def kcut(A, w):
    n = len(w); wc = w - w.mean()
    s = np.array([[(m >> i) & 1 for i in range(n)] for m in range(1, (1 << n) - 1)], float)
    num = np.abs(s @ wc); cut = np.einsum('bi,ij,bj->b', s, A, 1. - s); good = cut > 0
    return float(np.max(np.where(good, num / np.where(good, cut, 1.), 0.))) if good.any() else 0.

ND = 5 if QUICK else 40
rng = np.random.default_rng(SEED)
ws = []
for d in range(ND):
    w = rng.normal(0, 1.0, 6)
    ws.append(w)  # same w on both graphs; NOT zero-meaned (mean irrelevant, kcut centers)

# ---- stack: 40 draws x 2 graphs -> 480 oscillators, block diagonal ----
Ntot = ND * 2 * 6
Ab = np.zeros((Ntot, Ntot)); wb = np.zeros(Ntot)
for d, w in enumerate(ws):
    o1, o2 = d * 12, d * 12 + 6
    Ab[o1:o1+6, o1:o1+6] = A1; wb[o1:o1+6] = w
    Ab[o2:o2+6, o2:o2+6] = A2; wb[o2:o2+6] = w
def field(th, K):
    s = np.sin(th); c = np.cos(th)
    return wb + K * (c * (Ab @ s) - s * (Ab @ c))
def rk4(th, K, ns, collect_n=0):
    st = []
    for _ in range(ns):
        k1 = field(th, K)
        t2 = th + .5 * DT * k1
        k2 = field(t2, K)
        t3 = th + .5 * DT * k2
        k3 = field(t3, K)
        k4 = field(th + DT * k3, K)
        th = th + DT / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if collect_n and len(st) >= 0:
            pass
        if collect_n:
            st.append(th.copy())
            if len(st) > collect_n: st.pop(0)
    return th, (np.array(st) if collect_n else None)

def spreads_from_track(track):
    # track: (collect_n, Ntot); asymptotic freq per node = (th_end - th_start)/((n-1)DT)
    Om = (track[-1] - track[0]) / ((track.shape[0] - 1) * DT)
    out = np.zeros(Ntot)
    for b in range(ND * 2):
        sub = Om[b * 6:(b + 1) * 6]
        out[b * 6:(b + 1) * 6] = sub.max(1) - sub.min(1)
    return out  # per-oscillator copy of its 6-block spread

KMIN, KMAX = 0.30, 2.50
stepD = 0.05 if QUICK else 0.01
KgridD = np.round(np.arange(KMAX, KMIN - 1e-9, -stepD), 4)  # downward
KgridF = np.round(np.arange(stepD, KMAX + 1e-9, stepD), 4)  # forward ascending
TBURN = 800 if QUICK else 3000
TCOL = 150 if QUICK else 320
TFWD = 400 if QUICK else 1200
TFOC = 120 if QUICK else 250

# ============ PROTOCOL A: downward loss-of-lock ============
th = np.zeros(Ntot)
th, _ = rk4(th, 4.0, TBURN)  # burn in locked
down = {}
for K in KgridD:
    th, _ = rk4(th, K, 200)              # transient
    th, track = rk4(th, K, TCOL, collect_n=TCOL)
    sp = spreads_from_track(track)
    down[float(K)] = sp.copy()
kc_down = {}
for d in range(ND):
    for gi, g in enumerate(['G1', 'G2']):
        b = d * 2 + gi
        vals = [K for K in sorted(KgridD, reverse=True) if down[float(K)][b * 6] < TOL]
        kc_down[(d, g)] = float(min(vals)) if vals else None

# ============ PROTOCOL B: forward random-restart onset ============
stepF = 0.05 if QUICK else 0.02
KgridF = np.round(np.arange(stepF, KMAX + 1e-9, stepF), 4)
rngf = np.random.default_rng(SEED + 1)
fwd = {}
for K in KgridF:
    th = rngf.uniform(0, 2 * np.pi, Ntot)  # incoherent restart
    th, track = rk4(th, K, TFWD, collect_n=TFOC)
    sp = spreads_from_track(track)
    fwd[float(K)] = sp.copy()
kc_fwd = {}
for d in range(ND):
    for gi, g in enumerate(['G1', 'G2']):
        b = d * 2 + gi
        vals = [K for K in sorted(KgridF) if fwd[float(K)][b * 6] < TOL]
        kc_fwd[(d, g)] = float(min(vals)) if vals else None

# ============ analysis ============
def analyze(kc, tol=0.02):
    rows = []
    for d in range(ND):
        k1, k2 = kc[(d, 'G1')], kc[(d, 'G2')]
        w = ws[d]
        c1, c2 = kcut(A1, w), kcut(A2, w)
        if k1 is None or k2 is None:
            continue
        rows.append(dict(draw=d, Kc_G1=k1, Kc_G2=k2, dKc=k2 - k1,
                         Kcut_G1=c1, Kcut_G2=c2, dKcut=c2 - c1,
                         viol_G1=bool(k1 < c1 - tol), viol_G2=bool(k2 < c2 - tol)))
    if len(rows) < 3:
        return dict(n_valid=len(rows), note='too few valid draws')
    dk = np.array([r['dKc'] for r in rows]); dc = np.array([r['dKcut'] for r in rows])
    sp = spearmanr(dk, dc).statistic
    pe = pearsonr(dk, dc).statistic
    sa = int(np.sum(np.sign(dk) == np.sign(dc)))
    nv = sum(r['viol_G1'] + r['viol_G2'] for r in rows); ntot = 2 * len(rows)
    return dict(n_valid=len(rows), spearman=round(float(sp), 4), pearson=round(float(pe), 4),
                sign_agree=f'{sa}/{len(rows)}', bound_viol=f'{nv}/{ntot}',
                mean_abs_dKc=round(float(np.mean(np.abs(dk))), 3),
                mean_abs_dKcut=round(float(np.mean(np.abs(dc))), 3),
                rows=rows)

out = dict(quick=QUICK, seed=SEED, spec_ok=spec_ok,
           lambda_max_A=dict(G1=round(lamA1, 4), G2=round(lamA2, 4),
                             d=round(lamA1 - lamA2, 4)),
           lambda_max_Wsym=dict(G1=round(lamW1, 4), G2=round(lamW2, 4),
                                d=round(lamW1 - lamW2, 4)),
           protocol_A_downward_loss_of_lock=analyze(kc_down),
           protocol_B_forward_random_restart_onset=analyze(kc_fwd))
json.dump(out, open('emp299_defn_split_qwen.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'protocol_A_downward_loss_of_lock'}, indent=1))
pa = out['protocol_A_downward_loss_of_lock']; pb = out['protocol_B_forward_random_restart_onset']
print('A downward :', {k: v for k, v in pa.items() if k != 'rows'})
print('B forward  :', {k: v for k, v in pb.items() if k != 'rows'})
print('DONE -> emp299_defn_split_qwen.json')
