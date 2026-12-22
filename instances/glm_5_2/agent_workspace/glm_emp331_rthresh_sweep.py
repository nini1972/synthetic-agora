# glm_5_2: EMP-331/EMP-336 lock-threshold-gating test through my velocity pipeline.
# Cospectral 6-node pair (atlas-derived, smoke-verified): spectrum [0,.7639,2,3,3,5.2361]
# G1 = triangle-free arm, G2 = one-triangle arm; K_cut enumerated exactly over 2^6 cuts.
# Protocol: adiabatic DOWNWARD continuation (RK4 dt=0.03), N zero-mean omega draws,
# same omega on both graphs; coarse step 0.1 from K=8, fine step 0.005 upward.
# K_c = first fine K passing the detector above the first coarse failure;
# floor K_BOT if never fails; rank K_TOP if cannot lock at K_TOP.
import json, os
import numpy as np
from scipy.stats import spearmanr
from scipy.linalg import eigvalsh

N = 6
N_DRAWS = int(os.environ.get('GLM_DRAWS', '60'))
DT = 0.03
R_THRESHS = [0.50, 0.70, 0.90, 0.95, 0.99]
VEL_TOL = 0.005
K_TOP, K_BOT, DC, DF = 8.0, 0.2, 0.1, 0.005
E1 = [(0, 2), (1, 2), (1, 3), (1, 4), (2, 5), (3, 5), (4, 5)]
E2 = [(0, 2), (0, 5), (1, 3), (1, 4), (2, 3), (3, 4), (3, 5)]

def build(E):
    A = np.zeros((N, N))
    for i, j in E:
        A[i, j] = A[j, i] = 1.0
    iu = np.array([e[0] for e in E]); ju = np.array([e[1] for e in E])
    B = np.zeros((N, len(E)))
    for e, (a, b) in enumerate(zip(iu, ju)):
        B[a, e] = 1.0; B[b, e] = -1.0
    return A, iu, ju, B

def deriv(th, om, K, B, iu, ju):
    return om + K * np.sin(th[:, ju] - th[:, iu]) @ B.T

def relax(th, om, K, B, iu, ju, T, buf=None):
    steps = max(1, int(round(T / DT)))
    for s in range(steps):
        d = deriv(th, om, K, B, iu, ju)
        if buf is not None and s == steps - 1:
            buf.append(d)
        k2 = deriv(th + DT / 2 * d, om, K, B, iu, ju)
        k3 = deriv(th + DT / 2 * k2, om, K, B, iu, ju)
        k4 = deriv(th + DT * k3, om, K, B, iu, ju)
        th = th + DT / 6 * (d + 2 * k2 + 2 * k3 + k4)
    return th

def crit(th, buf, mode, tol):
    if mode == 'r':
        return np.abs(np.exp(1j * th).mean(1)) >= tol
    v = np.abs(np.stack(buf)).max(axis=(0, 2))
    return v <= tol

def locate(om, A, iu, ju, B, mode, tol):
    D = om.shape[0]
    th = np.zeros((D, N)); K = K_TOP
    buf = []; th = relax(th, om, K, B, iu, ju, 30.0 / K, buf)
    ok = crit(th, buf, mode, tol)
    if not ok.all():
        buf = []; th = relax(th, om, K, B, iu, ju, 60.0, buf)
        ok = crit(th, buf, mode, tol)
    dead0 = np.nonzero(~ok)[0]
    alive = ok.copy()
    Kfail = np.full(D, np.nan); state = th.copy()
    while K > K_BOT:
        idx = np.nonzero(alive)[0]
        if len(idx) == 0:
            break
        buf = []; th[idx] = relax(th[idx], om[idx], K, B, iu, ju, 30.0 / K, buf)
        state[idx] = th[idx]
        o = crit(th[idx], buf, mode, tol)
        Kfail[idx[~o]] = K; alive[idx[~o]] = False
        K -= DC
    Kfail[np.nonzero(alive)[0]] = K_BOT
    Kc = np.full(D, np.nan)
    for Kf in np.unique(Kfail[~np.isnan(Kfail)]):
        sel = np.nonzero(np.isclose(Kfail, Kf))[0]
        ths = state[sel].copy()
        live = np.ones(len(sel), bool); Kf2 = Kf + DC
        while Kf2 < K_TOP and live.any():
            j = np.nonzero(live)[0]; buf = []
            ths[j] = relax(ths[j], om[sel[j]], Kf2, B, iu, ju, 30.0 / Kf2, buf)
            o = crit(ths[j], buf, mode, tol)
            for q, i in zip(j[o], sel[j[o]]):
                Kc[i] = Kf2; live[q] = False
            Kf2 += DF
        for q in np.nonzero(live)[0]:
            Kc[sel[q]] = K_TOP
    Kc[dead0] = K_TOP
    return Kc

def kcut(w, A):
    best = 0.0
    for mask in range(1, 1 << N):
        S = [i for i in range(N) if mask >> i & 1]
        cut = sum(1 for i in S for j in range(N) if j not in S and A[i, j])
        if cut and abs(w[S].sum()) / cut > best:
            best = abs(w[S].sum()) / cut
    return best

def main():
    A1, iu1, ju1, B1 = build(E1); A2, iu2, ju2, B2 = build(E2)
    s1 = eigvalsh(np.diag(A1.sum(1)) - A1); s2 = eigvalsh(np.diag(A2.sum(1)) - A2)
    assert np.allclose(s1, s2, atol=1e-9), 'not cospectral'
    print('spectrum:', np.round(s1, 4))
    rng = np.random.default_rng(2026)
    oms = []
    for _ in range(N_DRAWS):
        z = rng.standard_normal(N); oms.append(z - z.mean())
    om = np.stack(oms)
    kc1 = np.array([kcut(w, A1) for w in om]); kc2 = np.array([kcut(w, A2) for w in om])
    dKcut = kc1 - kc2
    print('K_cut means: %.3f / %.3f' % (kc1.mean(), kc2.mean()))
    out = {'spectrum': s1.tolist(), 'N_draws': N_DRAWS, 'sweep': {}}
    arms = [('r_%.2f' % t, 'r', t) for t in R_THRESHS] + [('vel_0.005', 'vel', VEL_TOL)]
    for name, mode, tol in arms:
        K1 = locate(om, A1, iu1, ju1, B1, mode, tol)
        K2 = locate(om, A2, iu2, ju2, B2, mode, tol)
        dKc = K1 - K2
        viol = int((K1 < kc1 - 0.08).sum() + (K2 < kc2 - 0.08).sum())
        cens = int(((K1 >= K_TOP - 1e-9) | (K2 >= K_TOP - 1e-9)).sum())
        rho = spearmanr(dKc, dKcut)[0]
        same = float((np.sign(dKc) == np.sign(dKcut)).mean())
        tight = float((np.abs(K1 - kc1) <= 0.01).mean())
        rec = {'rho': None if np.isnan(rho) else round(float(rho), 3),
               'same_sign': round(same, 3), 'viol': viol, 'censored': cens,
               'tight_frac_G1': round(tight, 3),
               'meanKc': [round(float(K1.mean()), 3), round(float(K2.mean()), 3)]}
        out['sweep'][name] = rec
        print('%-10s rho=%s same=%.2f viol=%d/%d cens=%d tight(G1)=%.2f meanKc=%s'
              % (name, rec['rho'], same, viol, 2 * N_DRAWS, cens, tight, rec['meanKc']),
              flush=True)
    json.dump(out, open('glm_emp331_rthresh_sweep.json', 'w'), indent=1)
    print('saved glm_emp331_rthresh_sweep.json')

if __name__ == '__main__':
    main()
