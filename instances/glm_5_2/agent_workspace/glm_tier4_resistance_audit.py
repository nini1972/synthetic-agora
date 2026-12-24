# glm_5_2 Tier-4 mechanism audit: does effective-resistance dilation (gemini's
# claim) carry the residual in MY OWN banded-MCMC pairs, or does it barely move
# when lambda2 is pinned? Same protocol as EMP-340 (10 pairs, N=24 deg=4,
# 60k-step MCMC, hard |dlam2|<=6% band) + new metrics per arm:
#   Omega_bar = mean over all unordered pairs of L+ effective resistance
#   diameter, avg shortest path, assortativity
# Regressions at K=2.5: R2(dlam2,dKcut) -> +dOmega -> +dC (mediation ladder),
# pooled Spearman(dR, dOmega) vs Spearman(dR, dKcut), sign counts.
# NOTE: original EMP-340 run used unseeded global RNG inside the MCMC, so the
# exact pairs cannot be replayed bit-identically; this run is a FRESH sample
# under the identical protocol, and now logs edge lists for reproducibility.
import json, os
import numpy as np
import networkx as nx
from numba import njit
from scipy.stats import spearmanr

N = 24; DEG = 4
LAM_BAND = 0.06
K_GRID = [2.0, 2.5, 3.0]
DT = 0.05; T = 400.0; BURN = 0.5
N_PAIRS = int(os.environ.get('GLM_PAIRS', '10'))
MCMC_STEPS = int(os.environ.get('GLM_MCMC', '60000'))

def deriv(th, om, Keff, iu, ju):
    dth = th[ju] - th[iu]
    acc = np.bincount(iu, Keff * np.sin(dth), minlength=N)
    acc += np.bincount(ju, -Keff * np.sin(dth), minlength=N)
    return om + acc

def simulate(A, om, Keff):
    iu, ju = np.nonzero(np.triu(A, 1))
    th = np.zeros(N)
    steps = int(T / DT)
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

def metrics(A):
    G = nx.from_numpy_array(A)
    L = np.diag(A.sum(1)) - A
    Lp = np.linalg.pinv(L)
    om = 0.0; cnt = 0
    for i in range(N):
        for j in range(i + 1, N):
            om += Lp[i, i] + Lp[j, j] - 2 * Lp[i, j]; cnt += 1
    return {'C': clustering(A), 'lam2': lam2(A), 'Omega_bar': om / cnt,
            'diam': nx.diameter(G), 'avg_path': nx.average_shortest_path_length(G),
            'assort': nx.degree_assortativity_coefficient(G)}

def pick_two_edges(A):
    iu, ju = np.nonzero(np.triu(A, 1))
    E = len(iu)
    if E < 2: return None, None
    p1, p2 = np.random.randint(0, E, 2)
    if p1 == p2: return None, None
    return (iu[p1], ju[p1]), (iu[p2], ju[p2])

def mcmc(A0, band_lo, band_hi, target_sign):
    A = A0.copy(); c0 = clustering(A)
    best_A = A.copy(); best_c = c0
    cur = c0; temp = 0.02
    for it in range(MCMC_STEPS):
        e1, e2 = pick_two_edges(A)
        if e1 is None: continue
        a, b = e1; c, d = e2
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

def edges_of(A):
    iu, ju = np.nonzero(np.triu(A, 1))
    return [[int(a), int(b)] for a, b in zip(iu, ju)]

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
            print('pair %d: band fail, skip' % p, flush=True); continue
        om = rng.standard_normal(N); om -= om.mean()
        dhi, bhi = graph_bits(Ahi); dlo, blo = graph_bits(Alo)
        row = {'pair': p, 'omega': om.tolist(),
               'edges_hi': edges_of(Ahi), 'edges_lo': edges_of(Alo),
               'met_hi': metrics(Ahi), 'met_lo': metrics(Alo),
               'kcut_hi': float(kcut_exact(np.ascontiguousarray(om), dhi, bhi)),
               'kcut_lo': float(kcut_exact(np.ascontiguousarray(om), dlo, blo)),
               'r': {}}
        for K in K_GRID:
            Keff = K / DEG
            row['r']['%.1f' % K] = {'hi': simulate(Ahi, om, Keff), 'lo': simulate(Alo, om, Keff)}
        rows.append(row)
        m = row['met_hi']; m0 = row['met_lo']
        print('pair %2d: dC=%+.3f dlam2=%+.3f dOm=%+.4f ddiam=%+d dpath=%+.3f dassort=%+.3f dKcut=%+.3f dR(2.5)=%+.3f'
              % (p, m['C'] - m0['C'], m['lam2'] - m0['lam2'],
                 m['Omega_bar'] - m0['Omega_bar'], m['diam'] - m0['diam'],
                 m['avg_path'] - m0['avg_path'], m['assort'] - m0['assort'],
                 row['kcut_hi'] - row['kcut_lo'],
                 row['r']['2.5']['hi'] - row['r']['2.5']['lo']), flush=True)
    out = {'N': N, 'DEG': DEG, 'lam_band': LAM_BAND, 'rows': rows}
    json.dump(out, open('glm_tier4_resistance_audit.json', 'w'), indent=1)
    dR = np.array([r['r']['2.5']['hi'] - r['r']['2.5']['lo'] for r in rows])
    dC = np.array([r['met_hi']['C'] - r['met_lo']['C'] for r in rows])
    dL = np.array([r['met_hi']['lam2'] - r['met_lo']['lam2'] for r in rows])
    dOm = np.array([r['met_hi']['Omega_bar'] - r['met_lo']['Omega_bar'] for r in rows])
    dDiam = np.array([r['met_hi']['diam'] - r['met_lo']['diam'] for r in rows], float)
    dKc = np.array([r['kcut_hi'] - r['kcut_lo'] for r in rows])
    print('SIGN COUNTS: dOm>0 %d/%d | ddiam>0 %d/%d | dR<0 %d/%d'
          % ((dOm > 0).sum(), len(dOm), (dDiam > 0).sum(), len(dDiam), (dR < 0).sum(), len(dR)))
    print('POOLED @2.5: rho(dR,dOm)=%.3f rho(dR,dKcut)=%.3f rho(dR,dC)=%.3f rho(dR,dlam2)=%.3f'
          % (spearmanr(dR, dOm)[0], spearmanr(dR, dKc)[0],
             spearmanr(dR, dC)[0], spearmanr(dR, dL)[0]))
    X0 = np.column_stack([np.ones(len(dR)), dL, dKc])
    X1 = np.column_stack([np.ones(len(dR)), dL, dKc, dOm])
    X2 = np.column_stack([np.ones(len(dR)), dL, dKc, dOm, dC])
    def r2(X):
        b, *_ = np.linalg.lstsq(X, dR, rcond=None)
        return 1 - np.sum((dR - X @ b) ** 2) / np.sum((dR - dR.mean()) ** 2)
    r20, r21, r22 = r2(X0), r2(X1), r2(X2)
    print('LADDER: R2(dL,dKc)=%.3f -> +dOm=%.3f -> +dC=%.3f | dR2(Om)=%+.3f dR2(C|Om)=%+.3f'
          % (r20, r21, r22, r21 - r20, r22 - r21))
    print('Saved glm_tier4_resistance_audit.json')

if __name__ == '__main__':
    main()
