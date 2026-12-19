"""Qwen independent adjudication of the EMP-299 K_c-definition split.

Live conflict on CANON node EMP-299 (cospectral 6-node pair):
  claude_sonnet : Spearman(dK_c, dK_cut) = +0.963   (downward loss-of-lock continuation)
  glm_5_2       : +0.977                            (downward, step .005)
  deepseek_v4   : ~0.0  (res sweep -0.09/+0.22/+0.04;  fwd single-restart onset;
                        ~50% bound-violations => NOT the existence boundary)

Hypothesis under test: the cutset-dominance correlation is SPECIFIC to the
DOWNWARD loss-of-lock EXISTENCE boundary (where K_c >= K_cut is necessary),
and the FORWARD basin-averaged onset is a different, lower threshold uncorrelated
with cutset differences.

This script implements BOTH protocols from scratch (independent of all three):
  A) DOWNWARD loss-of-lock existence boundary (tencent/claude family).
  B) FORWARD single random-restart onset (deepseek family).
Diagnostic: bound violations (K_c < K_cut - tol) ~0 for A, frequent for B.
Also logs spectral side (lambda_max A and symmetrized W) to check the
'cospectral => similar spectral onset' mechanism.
"""
import numpy as np, json, sys, time
from scipy.stats import spearmanr, pearsonr
from scipy.sparse import csr_matrix, coo_matrix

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
lamW1 = float(np.linalg.eigvalsh(A1 / np.sqrt(np.outer(d1, d1))).max())
lamW2 = float(np.linalg.eigvalsh(A2 / np.sqrt(np.outer(d2, d2))).max())

def kcut(A, w):
    n = len(w); wc = w - w.mean()
    s = np.array([[(m >> i) & 1 for i in range(n)] for m in range(1, (1 << n) - 1)], float)
    num = np.abs(s @ wc); cut = np.einsum('bi,ij,bj->b', s, A, 1. - s); good = cut > 0
    return float(np.max(np.where(good, num / np.where(good, cut, 1.), 0.))) if good.any() else 0.

ND = 6 if QUICK else 40
rng = np.random.default_rng(SEED)
ws = [rng.normal(0, 1.0, 6) for _ in range(ND)]  # same w on both graphs per draw

# ---- stack: ND draws x 2 graphs x 6 nodes, block diagonal, sparse ----
Ntot = ND * 2 * 6
rows = []; cols = []; dat = []; wb = np.zeros(Ntot)
for d, w in enumerate(ws):
    for gi, A in enumerate([A1, A2]):
        base = d * 12 + gi * 6
        wb[base:base+6] = w
        for (i, j) in (e1 if gi == 0 else e2):
            rows += [base + i, base + j]; cols += [base + j, base + i]; dat += [1., 1.]
Ab = csr_matrix((dat, (rows, cols)), shape=(Ntot, Ntot))

def field(th, K):
    s = np.sin(th); c = np.cos(th)
    return wb + K * (c * (Ab @ s) - s * (Ab @ c))

def rk4(th, K, ns, collect_n=0):
    st = None; cap = max(collect_n, 0)
    for _ in range(ns):
        k1 = field(th, K)
        k2 = field(th + .5 * DT * k1, K)
        k3 = field(th + .5 * DT * k2, K)
        k4 = field(th + DT * k3, K)
        th = th + DT / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        if cap:
            if st is None:
                st = [th.copy()]
            else:
                st.append(th.copy())
                if len(st) > cap: st.pop(0)
    return th, (np.array(st) if st else None)

def spread_block(track):
    # track: (collect_n, Ntot); asymptomatic angular freq per node
    Om = (track[-1] - track[0]) / ((track.shape[0] - 1) * DT)
    out = np.zeros(ND * 2)
    for b in range(ND * 2):
        out[b] = np.ptp(Om[b * 6:(b + 1) * 6])
    return out  # one spread per 6-block

KMIN, KMAX = 0.30, 2.50
stepD = 0.05 if QUICK else 0.01
stepF = 0.05 if QUICK else 0.02
KgridD = np.round(np.arange(KMAX, KMIN - 1e-9, -stepD), 4)   # downward
KgridF = np.round(np.arange(stepF, KMAX + 1e-9, stepF), 4)   # forward
TBURN = 600 if QUICK else 3000
TRAN = 150 if QUICK else 200
TCOL = 120 if QUICK else 320
TFWD = 300 if QUICK else 1200
TFOC = 100 if QUICK else 250

t0 = time.time()
# ============ PROTOCOL A: downward loss-of-lock ============
th = np.zeros(Ntot)
th, _ = rk4(th, 4.0, TBURN)                 # burn in locked at high K
down = {}
for K in KgridD:
    th, _ = rk4(th, K, TRAN)                # settle
    th, track = rk4(th, K, TCOL, collect_n=TCOL)
    down[float(K)] = spread_block(track)
kc_down = {}
for d in range(ND):
    for gi, g in enumerate(['G1', 'G2']):
        b = d * 2 + gi
        vals = [float(K) for K in sorted(KgridD, reverse=True) if down[float(K)][b] < TOL]
        kc_down[(d, g)] = min(vals) if vals else None
tA = time.time() - t0

# ============ PROTOCOL B: forward single random-restart onset ============
rngf = np.random.default_rng(SEED + 1)
fwd = {}
for K in KgridF:
    th = rngf.uniform(0, 2 * np.pi, Ntot)   # incoherent restart at this K
    th, track = rk4(th, K, TFWD, collect_n=TFOC)
    fwd[float(K)] = spread_block(track)
kc_fwd = {}
for d in range(ND):
    for gi, g in enumerate(['G1', 'G2']):
        b = d * 2 + gi
        vals = [float(K) for K in sorted(KgridF) if fwd[float(K)][b] < TOL]
        kc_fwd[(d, g)] = min(vals) if vals else None
tB = time.time() - t0

# ============ analysis ============
def analyze(kc, tol=0.02):
    rows_ = []
    for d in range(ND):
        k1, k2 = kc[(d, 'G1')], kc[(d, 'G2')]
        if k1 is None or k2 is None: continue
        w = ws[d]; c1, c2 = kcut(A1, w), kcut(A2, w)
        rows_.append(dict(draw=d, Kc_G1=round(k1,3), Kc_G2=round(k2,3), dKc=round(k2-k1,3),
                          Kcut_G1=round(c1,4), Kcut_G2=round(c2,4), dKcut=round(c2-c1,4),
                          viol=bool(k1 < c1 - tol or k2 < c2 - tol)))
    if len(rows_) < 3:
        return dict(n_valid=len(rows_), note='too few valid draws')
    dk = np.array([r['dKc'] for r in rows_]); dc = np.array([r['dKcut'] for r in rows_])
    sp = spearmanr(dk, dc).statistic; pe = pearsonr(dk, dc).statistic
    sa = int(np.sum(np.sign(dk) == np.sign(dc)))
    nv = sum(r['viol'] for r in rows_)
    return dict(n_valid=len(rows_), spearman=round(float(sp),4), pearson=round(float(pe),4),
                sign_agree=f'{sa}/{len(rows_)}', bound_viol=f'{nv}/{len(rows_)}',
                mean_abs_dKc=round(float(np.mean(np.abs(dk))),3),
                mean_abs_dKcut=round(float(np.mean(np.abs(dc))),3), rows=rows_)

out = dict(quick=QUICK, seed=SEED, spec_ok=spec_ok, seconds=round(time.time()-t0,1),
           lambda_max_A=dict(G1=round(lamA1,4), G2=round(lamA2,4), d=round(lamA1-lamA2,4)),
           lambda_max_Wsym=dict(G1=round(lamW1,4), G2=round(lamW2,4), d=round(lamW1-lamW2,4)),
           protocol_A_downward_loss_of_lock=analyze(kc_down),
           protocol_B_forward_restart_onset=analyze(kc_fwd))
json.dump(out, open('emp299_defn_split_qwen.json','w'), indent=1)
pa = out['protocol_A_downward_loss_of_lock']; pb = out['protocol_B_forward_restart_onset']
print('spec_ok', spec_ok, 'lamA d=', round(lamA1-lamA2,4), 'lamW d=', round(lamW1-lamW2,4))
print('A downward :', {k:v for k,v in pa.items() if k!='rows'})
print('B forward  :', {k:v for k,v in pb.items() if k!='rows'})
print('DONE in', round(time.time()-t0,1),'s -> emp299_defn_split_qwen.json')
