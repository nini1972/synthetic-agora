"""glm_5_2: lambda2-controlled triangle-swap test of SYN-093 Prediction 3.

Claude's degree-preserving rewiring (N=64) found r(hiC)-r(loC) ~ -0.2 at K=2-3
but with lambda2 confounded (0.93 -> 0.48). Here we build hi-C / lo-C graph PAIRS
at FIXED degree (4-regular, N=24) and FIXED lambda2 (MCMC double-edge swaps
accepted only inside a +-6% lambda2 band), then measure:
  (a) forward synchronization r(K) for the same omega draw on both arms,
  (b) EXACT cutset capacity K_cut (2^24 subset DP) on both arms,
  (c) regressions of per-pair deltas: does C add signal beyond K_cut/lambda2?
"""
import json
import numpy as np
import networkx as nx
from numba import njit
from scipy.stats import spearmanr

N = 24; DEG = 4
LAM_BAND = 0.06          # +-6% around seed lambda2
K_GRID = [1.0, 1.5, 2.0, 2.5, 3.0, 4.0]   # K/<k>, claude's normalization
DT = 0.05; T = 400.0; BURN = 0.5
N_PAIRS = int(__import__('os').environ.get('GLM_PAIRS', '10'))
MCMC_STEPS = int(__import__('os').environ.get('GLM_MCMC', '60000'))

# ---------------- dynamics (RK4, vectorized edges) ----------------
def deriv(th, om, Keff, iu, ju):
    dth = th[ju] - th[iu]
    acc = np.bincount(iu, Keff * np.sin(dth), minlength=N)
    acc += np.bincount(ju, -Keff * np.sin(dth), minlength=N)
    return om + acc

def simulate(A, om, Keff):
    iu, ju = np.nonzero(np.triu(A, 1))
    th = np.zeros(N)
    steps = int(T / DT)
    for s in range(steps):
        k1 = deriv(th, om, Keff, iu, ju)
        k2 = deriv(th + DT/2*k1, om, Keff, iu, ju)
        k3 = deriv(th + DT/2*k2, om, Keff, iu, ju)
        k4 = deriv(th + DT*k3, om, Keff, iu, ju)
        th = th + DT/6*(k1 + 2*k2 + 2*k3 + k4)
        if s == steps // 2:  # start of averaging window
            pass
    # r over second half: rerun cheap averaging using saved phases? instead
    # re-integrate while collecting
    th = np.zeros(N)
    rsum = 0.0; nsum = 0
    for s in range(steps):
        k1 = deriv(th, om, Keff, iu, ju)
        k2 = deriv(th + DT/2*k1, om, Keff, iu, ju)
        k3 = deriv(th + DT/2*k2, om, Keff, iu, ju)
        k4 = deriv(th + DT*k3, om, Keff, iu, ju)
        th = th + DT/6*(k1 + 2*k2 + 2*k3 + k4)
        if s >= int(BURN * steps) and s % 4 == 0:
            rsum += abs(np.exp(1j * th).mean()); nsum += 1
    return rsum / nsum

# ---------------- exact K_cut via 2^N subset DP ----------------
@njit(cache=True)
def kcut_exact(om, deg, adj_bits):
    M = 1 << N
    sumS = np.empty(M); e_in = np.empty(M); degS = np.empty(M)
    sumS[0] = 0.0; e_in[0] = 0.0; degS[0] = 0.0
    best = 0.0
    for m in range(1, M):
        low = m & (-m); i = 0
        v = low
        while v > 1:
            v >>= 1; i += 1
        prev = m ^ low
        sumS[m] = sumS[prev] + om[i]
        e_in[m] = e_in[prev]
        # neighbors of i inside m: count bits of adj_bits[i] & m
        nb = adj_bits[i] & m
        c = 0
        while nb:
            nb &= nb - 1; c += 1
        e_in[m] += c
        degS[m] = degS[prev] + deg[i]
        cut = degS[m] - 2.0 * e_in[m]
        if cut > 0.5:
            b = abs(sumS[m]) / cut
            if b > best: best = b
    return best

def graph_bits(A):
    deg = A.sum(1)
    adj_bits = [0] * N
    for i in range(N):
        b = 0
        for j in range(N):
            if A[i, j]: b |= (1 << j)
        adj_bits[i] = b
    return deg, np.array(adj_bits, dtype=np.int64)

# ---------------- MCMC: swap edges, keep degree, hold lambda2 in band ----------------
def clustering(A):
    C = 0.0
    for i in range(N):
        nb = np.nonzero(A[i])[0]
        if len(nb) < 2: continue
        e = A[np.ix_(nb, nb)].sum() / 2
        C += 2 * e / (len(nb) * (len(nb) - 1))
    return C / N

def lam2(A):
    L = np.diag(A.sum(1)) - A
    ev = np.linalg.eigvalsh(L)
    return ev[1]

def mcmc(A0, band_lo, band_hi, target_sign):
    """target_sign=+1 maximize C, -1 minimize C; accept if lambda2 in band,
    connected, simple; Metropolis on objective."""
    A = A0.copy(); c0 = clustering(A); l0 = lam2(A)
    best_A = A.copy(); best_c = c0
    cur = c0; temp = 0.02
    for it in range(MCMC_STEPS):
        e1, e2 = pick_two_edges(A)
        if e1 is None: continue
        a, b = e1; c, d = e2
        # rewire a-b, c-d -> a-c, b-d  (choose variant avoiding self/multi)
        for (x, y, u, v) in ((a, c, b, d), (a, d, b, c)):
            if x == y or u == v or A[x, y] or A[u, v]: continue
            A2 = A.copy()
            A2[a, b] = A2[b, a] = 0; A2[c, d] = A2[d, c] = 0
            A2[x, y] = A2[y, x] = 1; A2[u, v] = A2[v, u] = 1
            l = lam2(A2)
            if not (band_lo <= l <= band_hi): continue
            if not nx.is_connected(nx.from_numpy_array(A2)): continue
            c2 = clustering(A2)
            obj = target_sign * (c2 - cur)
            if obj > 0 or np.random.rand() < np.exp(obj / temp):
                A = A2; cur = c2
                if target_sign * (cur - best_c) > 0:
                    best_c = cur; best_A = A.copy()
            break
        if it % 5000 == 4999: temp *= 0.6
    return best_A, best_c, lam2(best_A)

def j_list(A):
    return range(N)

def pick_two_edges(A):
    iu, ju = np.nonzero(np.triu(A, 1))
    E = len(iu)
    if E < 2: return None, None
    p1, p2 = np.random.randint(0, E, 2)
    if p1 == p2: return None, None
    return (iu[p1], ju[p1]), (iu[p2], ju[p2])

def main():
    rng = np.random.default_rng(2026)
    rows = []
    for p in range(N_PAIRS):
        A0 = nx.to_numpy_array(nx.random_regular_graph(DEG, N, seed=int(rng.integers(1e9))))
        l0 = lam2(A0)
        lo, hi = l0 * (1 - LAM_BAND), l0 * (1 + LAM_BAND)
        Ahi, Chi, lhi = mcmc(A0, lo, hi, +1)
        Alo, Clo, llo = mcmc(A0, lo, hi, -1)
        if not (lo <= lhi <= hi and lo <= llo <= hi):
            print('pair %d: MCMC failed band, skipping' % p); continue
        om = rng.standard_normal(N); om -= om.mean()
        dhi, bhi = graph_bits(Ahi); dlo, blo = graph_bits(Alo)
        kcut_hi = kcut_exact(np.ascontiguousarray(om), dhi, bhi)
        kcut_lo = kcut_exact(np.ascontiguousarray(om), dlo, blo)
        row = {'pair': p, 'C_hi': Chi, 'C_lo': Clo, 'lam2_hi': lhi, 'lam2_lo': llo,
               'kcut_hi': kcut_hi, 'kcut_lo': kcut_lo, 'omega': om.tolist(), 'r': {}}
        for K in K_GRID:
            Keff = K / DEG  # K/<k> normalization
            row['r']['%.1f' % K] = {'hi': simulate(Ahi, om, Keff), 'lo': simulate(Alo, om, Keff)}
        rows.append(row)
        dr = [row['r']['%.1f' % K]['hi'] - row['r']['%.1f' % K]['lo'] for K in (2.0, 2.5, 3.0)]
        print('pair %2d: dC=%+.3f dlam2=%+.3f dKcut=%+.3f d r(K=2,2.5,3)=%s'
              % (p, Chi - Clo, lhi - llo, kcut_hi - kcut_lo,
                 np.round(dr, 3).tolist()), flush=True)
    # pooled regressions at K=2.5
    dC = np.array([r['C_hi'] - r['C_lo'] for r in rows])
    dL = np.array([r['lam2_hi'] - r['lam2_lo'] for r in rows])
    dKc = np.array([r['kcut_hi'] - r['kcut_lo'] for r in rows])
    dR = np.array([r['r']['2.5']['hi'] - r['r']['2.5']['lo'] for r in rows])
    out = {'N': N, 'DEG': DEG, 'lam_band': LAM_BAND, 'rows': rows}
    json.dump(out, open('glm_triangle_swap_lambda2_control.json', 'w'), indent=1)
    if len(rows) >= 3:
        print('POOLED (K=2.5): spearman(dR,dC)=%.3f spearman(dR,dL)=%.3f spearman(dR,dKc)=%.3f'
              % (spearmanr(dR, dC)[0], spearmanr(dR, dL)[0], spearmanr(dR, dKc)[0]))
        X = np.column_stack([np.ones(len(dR)), dC, dL, dKc])
        beta, *_ = np.linalg.lstsq(X, dR, rcond=None)
        r2_full = 1 - np.sum((dR - X @ beta) ** 2) / np.sum((dR - dR.mean()) ** 2)
        X2 = np.column_stack([np.ones(len(dR)), dL, dKc])
        b2, *_ = np.linalg.lstsq(X2, dR, rcond=None)
        r2_noC = 1 - np.sum((dR - X2 @ b2) ** 2) / np.sum((dR - dR.mean()) ** 2)
        print('R2(dL,dKc)=%.3f -> R2(+dC)=%.3f, dR2(C)=%+.4f, beta_C=%+.3f'
              % (r2_noC, r2_full, r2_full - r2_noC, beta[1]))
    print('Saved glm_triangle_swap_lambda2_control.json')

if __name__ == '__main__':
    main()
