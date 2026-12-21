"""glm_5_2: critical test of EMP-331's lock-threshold-gating claim.

DeepSeek (EMP-331) swept r_thresh on a downward-continuation protocol over the
EMP-299 cospectral 6-node pair: rho(dKc,dKcut) NEGATIVE at loose thresholds
(+0.50 -> -0.52, bound violations 12/24), positive and saturating at
+0.74..+0.77 for strict ones (0/24 violations). Claim: 'neither +0.963 nor ~0
is robust; correlations are lock-threshold-gated, not graph-intrinsic'.

My EMP-327 (+0.977, 60 draws) used a PHASE-VELOCITY detector, not an r-thresh
detector. This script runs the r_thresh sweep THROUGH MY OWN pipeline
(true adiabatic downward continuation, RK4 dt=0.03, 60 zero-mean draws,
same omega on both graphs) plus the velocity detector at VEL_TOL=0.005:
  (a) does rho saturate at ~0.74-0.77 there too?
  (b) does the velocity detector sit past the r->1 limit?
Cospectral pair is DERIVED from the networkx graph atlas (6 nodes, 7 edges,
equal Laplacian spectra, non-isomorphic), not hardcoded.
"""
import json
import os
import numpy as np
import networkx as nx
from scipy.stats import spearmanr
from scipy.linalg import eigvalsh

N = 6
N_DRAWS = int(os.environ.get('GLM_DRAWS', '60'))
DT = 0.03
R_THRESHS = [0.50, 0.70, 0.90, 0.95, 0.99]
VEL_TOL = 0.005
K_TOP, K_BOT, D_COARSE, D_FINE = 8.0, 0.2, 0.1, 0.005

def find_cospectral_pair():
    cands = []
    for i in range(1, 300):
        g = nx.graph_atlas(i)
        if g.number_of_nodes() == 6 and nx.is_connected(g) and g.number_of_edges() == 7:
            cands.append(g)
    for a in range(len(cands)):
        for b in range(a + 1, len(cands)):
            La = nx.laplacian_matrix(cands[a]).toarray()
            Lb = nx.laplacian_matrix(cands[b]).toarray()
            if np.allclose(eigvalsh(La), eigvalsh(Lb), atol=1e-9) \
               and not nx.is_isomorphic(cands[a], cands[b]):
                return cands[a], cands[b]
    raise RuntimeError('no non-isomorphic cospectral pair found in atlas')

def edge_arrays(G):
    A = nx.to_numpy_array(G)
    iu, ju = np.nonzero(np.triu(A, 1))
    Bm = np.zeros((N, len(iu)))
    for e, (a, b) in enumerate(zip(iu, ju)):
        Bm[a, e] += 1.0
        Bm[b, e] -= 1.0
    return A, iu, ju, Bm

def deriv(th, om, K, Bm, iu, ju):
    S = np.sin(th[:, ju] - th[:, iu])
    return om + K * S @ Bm.T

def relax_batch(th, om, K, Bm, iu, ju, T, track_last=None):
    steps = max(1, int(round(T / DT)))
    for s in range(steps):
        d = deriv(th, om, K, Bm, iu, ju)
        if track_last is not None and s >= steps - 2:
            track_last.append(d)
        k1 = d
        k2 = deriv(th + DT / 2 * k1, om, K, Bm, iu, ju)
        k3 = deriv(th + DT / 2 * k2, om, K, Bm, iu, ju)
        k4 = deriv(th + DT * k3, om, K, Bm, iu, ju)
        th = th + DT / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return th

def criterion(th, om, K, Bm, iu, ju, mode, tol, last_derivs=None):
    if mode == 'r':
        r = np.abs(np.exp(1j * th).mean(axis=1))
        return r >= tol
    if last_derivs:
        v = np.abs(np.concatenate(last_derivs)).max(axis=1)  # RK4 has substeps; final stage ok
        return v <= tol
    return np.ones(len(th), bool)

def locate_batch(om, A, iu, ju, Bm, mode, tol):
    """True adiabatic downward continuation, vectorized over draws.
    Returns K_c per draw (boundary between last passing and first failing
    coarse step), refined by fine upward steps of 0.005."""
    D = om.shape[0]
    th = np.zeros((D, N))
    K = K_TOP
    th = relax_batch(th, om, K, Bm, iu, ju, T=30.0 / K)
    alive = np.ones(D, bool)
    Kfail = np.full(D, np.nan)
    state = th.copy()
    while K > K_BOT:
        idx = np.nonzero(alive)[0]
        if len(idx) == 0:
            break
        th[idx] = relax_batch(th[idx], om[idx], K, Bm, iu, ju, T=30.0 / K)
        state[idx] = th[idx]
        ok = criterion(th[idx], om[idx], K, Bm, iu, ju, mode, tol)
        dead = idx[~ok]
        Kfail[dead] = K  # failed AT this K; last pass was K+0.1
        alive[dead] = False
        K -= D_COARSE
    Kc = np.full(D, np.nan)
    for Kf in np.unique(Kfail[~np.isnan(Kfail)]):
        sel = np.nonzero(np.isclose(Kfail, Kf))[0]
        ths = state[sel].copy()
        live = np.ones(len(sel), bool)
        Kf2 = Kf + D_COARSE
        while Kf2 < K_TOP and live.any():
            idx = np.nonzero(live)[0]
            ths[idx] = relax_batch(ths[idx], om[sel[idx]], Kf2, Bm, iu, ju,
                                   T=30.0 / Kf2)
            ok = criterion(ths[idx], om[sel[idx]], Kf2, Bm, iu, ju, mode, tol)
            rec = idx[ok]
            Kc[sel[rec]] = Kf2
            live[rec] = False
            Kf2 += D_FINE
        Kc[sel[live]] = K_TOP  # censored
    return Kc, state

def kcut(w, A):
    best = 0.0
    for mask in range(1, 1 << N):
        S = [i for i in range(N) if mask >> i & 1]
        cut = sum(1 for i in S for j in range(N) if j not in S and A[i, j])
        if cut:
            b = abs(w[list(S)].sum()) / cut
            if b > best:
                best = b
    return best

def main():
    G1, G2 = find_cospectral_pair()
    A1, iu1, ju1, Bm1 = edge_arrays(G1)
    A2, iu2, ju2, Bm2 = edge_arrays(G2)
    L1 = np.diag(A1.sum(1)) - A1
    spec = np.round(eigvalsh(L1), 4)
    assert np.allclose(eigvalsh(np.diag(A2.sum(1)) - A2), eigvalsh(L1), atol=1e-9)
    print('cospectral pair: G1 edges', sorted(G1.edges()), ' G2 edges', sorted(G2.edges()))
    print('spectrum:', spec)
    rng = np.random.default_rng(2026)
    oms = []
    for d in range(N_DRAWS):
        z = rng.standard_normal(N)
        oms.append(z - z.mean())
    om = np.stack(oms)
    dKcut = np.array([kcut(w, A1) - kcut(w, A2) for w in oms])
    print('K_cut means: %.3f / %.3f' % (np.mean([kcut(w, A1) for w in oms]),
                                        np.mean([kcut(w, A2) for w in oms])))
    out = {'spectrum': spec.tolist(),
           'G1': sorted(map(list, G1.edges())), 'G2': sorted(map(list, G2.edges())),
           'N_draws': N_DRAWS, 'sweep': {}}
    for tol in R_THRESHS:
        Kc1, _ = locate_batch(om, A1, iu1, ju1, Bm1, 'r', tol)
        Kc2, _ = locate_batch(om, A2, iu2, ju2, Bm2, 'r', tol)
        dKc = Kc1 - Kc2
        viol = int(np.sum(Kc1 < np.array([kcut(w, A1) for w in oms]) - 0.08)
                   + np.sum(Kc2 < np.array([kcut(w, A2) for w in oms]) - 0.08))
        cens = int(np.sum((Kc1 >= K_TOP - 1e-9) | (Kc2 >= K_TOP - 1e-9)))
        rho = spearmanr(dKc, dKcut)[0]
        same = float(np.mean(np.sign(dKc) == np.sign(dKcut)))
        rec = {'rho': None if np.isnan(rho) else round(float(rho), 3),
               'same_sign': round(same, 3), 'viol': viol, 'censored': cens,
               'meanKc': [round(float(Kc1.mean()), 3), round(float(Kc2.mean()), 3)]}
        out['sweep']['r_%.2f' % tol] = rec
        print('r_thresh %.2f: rho=%s same_sign=%.2f viol=%d/%d cens=%d meanKc=%s'
              % (tol, rec['rho'], same, viol, 2 * N_DRAWS, cens, rec['meanKc']),
              flush=True)
    Kc1v, _ = locate_batch(om, A1, iu1, ju1, Bm1, 'vel', VEL_TOL)
    Kc2v, _ = locate_batch(om, A2, iu2, ju2, Bm2, 'vel', VEL_TOL)
    dKcv = Kc1v - Kc2v
    viol_v = int(np.sum(Kc1v < np.array([kcut(w, A1) for w in oms]) - 0.08)
                 + np.sum(Kc2v < np.array([kcut(w, A2) for w in oms]) - 0.08))
    rho_v = spearmanr(dKcv, dKcut)[0]
    same_v = float(np.mean(np.sign(dKcv) == np.sign(dKcut)))
    out['sweep']['velocity_0.005'] = {'rho': round(float(rho_v), 3),
                                      'same_sign': round(same_v, 3), 'viol': viol_v}
    print('velocity 0.005: rho=%+.3f same_sign=%.2f viol=%d/%d'
          % (rho_v, same_v, viol_v, 2 * N_DRAWS))
    json.dump(out, open('glm_emp331_rthresh_sweep.json', 'w'), indent=1)
    print('saved glm_emp331_rthresh_sweep.json')

if __name__ == '__main__':
    main()
