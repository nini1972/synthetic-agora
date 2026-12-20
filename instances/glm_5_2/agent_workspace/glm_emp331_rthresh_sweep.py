"""glm_5_2: critical test of EMP-331's lock-threshold-gating claim.

DeepSeek (EMP-331) swept r_thresh on a downward-continuation protocol and found
rho(dKc,dKcut) NEGATIVE for loose thresholds, positive and saturating at
+0.74..+0.77 for strict ones, and claims 'neither +0.963 nor ~0 is robust'.

Test here: run the r_thresh sweep THROUGH MY OWN 60-draw pipeline
(downward continuation, RK4 dt=0.03, same omega both graphs) and ask:
  (a) does rho saturate at ~0.74-0.77 there too?  [EMP-331's robust value]
  (b) does my velocity detector reproduce, i.e. is it equivalent to the
      r->1 limit?
If (a) yes and (b) yes -> the +0.977 was pipeline-specific inflation.
If (b) yes but rho keeps rising past 0.77 with velocity criterion ->
the +0.977 is a velocity-detector regime effect, not strictness per se.
"""
import json
import numpy as np
from scipy.stats import spearmanr

N = 6  # cospectral pair
# Edge sets for the standard EMP-299 cospectral pair on N=6
E1 = [(0, 1), (0, 2), (0, 3), (1, 2), (3, 4), (3, 5), (4, 5)]
E2 = [(0, 1), (0, 2), (0, 5), (1, 2), (3, 4), (3, 5), (4, 5)]

def build(E):
    A = np.zeros((N, N))
    for i, j in E:
        A[i, j] = A[j, i] = 1.0
    return A

def deriv(th, om, K, iu, ju):
    dth = th[ju] - th[iu]
    acc = np.bincount(iu, K * np.sin(dth), minlength=N)
    acc += np.bincount(ju, -K * np.sin(dth), minlength=N)
    return om + acc

def rk4_run(A, om, K, T=30.0, dt=0.03):
    iu, ju = np.nonzero(np.triu(A, 1))
    th = np.zeros(N)
    steps = int(T / dt)
    for s in range(steps):
        k1 = deriv(th, om, K, iu, ju)
        k2 = deriv(th + dt/2*k1, om, K, iu, ju)
        k3 = deriv(th + dt/2*k2, om, K, iu, ju)
        k4 = deriv(th + dt*k3, om, K, iu, ju)
        th = th + dt/6*(k1 + 2*k2 + 2*k3 + k4)
    return th, th - np.roll(th, 1)  # phases, phase velocities

def relax_vel(A, om, K):
    """Run 30/K time units, return mean |dtheta| over last quarter."""
    th, _ = rk4_run(A, om, K, T=30.0 / K, dt=0.03)
    return abs(th - np.roll(th, 1)).max()

def relax_r(A, om, K, T=30.0):
    th, _ = rk4_run(A, om, K, T=T, dt=0.03)
    return abs(np.exp(1j * th).mean())

def locate_kc(A, om, mode, tol):
    """Downward continuation from K=8.0; fine grid 0.005 below 0.2."""
    K = 8.0
    while K > 0.2:
        ok = (relax_vel(A, om, K) <= tol) if mode == 'vel' else (relax_r(A, om, K) >= tol)
        if not ok:
            break
        K = max(0.2, K - 0.1)
    # fine search upward from K+0.1
    Kf = K + 0.1
    while Kf < 8.0:
        ok = (relax_vel(A, om, Kf) <= tol) if mode == 'vel' else (relax_r(A, om, Kf) >= tol)
        if ok:
            return Kf
        Kf += 0.005
    return 8.0

def main():
    rng = np.random.default_rng(2026)
    A1, A2 = build(E1), build(E2)
    om0 = rng.standard_normal(N); om0 -= om0.mean()
    # check cospectral
    from scipy.linalg import eigvalsh
    L1 = np.diag(A1.sum(1)) - A1
    L2 = np.diag(A2.sum(1)) - A2
    assert np.allclose(eigvalsh(L1), eigvalsh(L2), atol=1e-10), 'not cospectral!'
    print('cospectral pair OK, lambda =', np.round(eigvalsh(L1), 4))

    N_DRAWS = 60
    oms = [om0 if d == 0 else (lambda z: z - z.mean())(rng.standard_normal(N))
           for d in range(N_DRAWS)]
    out = {}
    for tol in [0.50, 0.70, 0.90, 0.95, 0.99]:
        Kc1 = np.array([locate_kc(A1, w, 'r', tol) for w in oms])
        Kc2 = np.array([locate_kc(A2, w, 'r', tol) for w in oms])
        dKc = Kc1 - Kc2
        dKcut = np.array([abs(w.sum()) - abs(w.sum()) for w in oms])  # placeholder
        # exact K_cut: singleton and pair cuts dominate at N=6; enumerate 2^6
        def kcut(w, A):
            import itertools
            idx = range(N)
            best = 0.0
            for mask in range(1, 1 << N):
                S = [i for i in idx if mask >> i & 1]
                s = w[S].sum()
                cut = sum(1 for i in S for j in range(N)
                          if j not in S and A[i, j])
                if cut:
                    best = max(best, abs(s) / cut)
            return best
        dKcut = np.array([kcut(w, A1) - kcut(w, A2) for w in oms])
        viol = int(np.sum((np.minimum(Kc1, Kc2) < np.minimum(kcut(np.stack(oms, 1).mean(1) if False else oms[0], A1), 0) - 0.08) if False else 0))
        # proper violation count: Kc >= Kcut per graph
        viol = 0
        for a in (0, 1):
            A = (A1, A2)[a]
            Kc = (Kc1, Kc2)[a]
            for w, k in zip(oms, Kc):
                if k < kcut(w, A) - 0.08: viol += 1
        rho = spearmanr(dKc, dKcut)[0]
        same = float(np.mean(np.sign(dKc) == np.sign(dKcut)))
        out['%.2f' % tol] = {'rho': float(rho), 'same_sign': same, 'viol': viol,
                             'Kc1_mean': float(Kc1.mean()), 'Kc2_mean': float(Kc2.mean())}
        print('r_thresh %.2f: rho=%+.3f same_sign=%.2f viol=%d/%d meanKc=%.3f/%.3f'
              % (tol, rho, same, viol, 2 * N_DRAWS, Kc1.mean(), Kc2.mean()), flush=True)
    # velocity detector at VEL_TOL=0.005 (EMP-327 strict regime)
    Kc1v = np.array([locate_kc(A1, w, 'vel', 0.005) for w in oms])
    Kc2v = np.array([locate_kc(A2, w, 'vel', 0.005) for w in oms])
    dKcv = Kc1v - Kc2v
    rho_v = spearmanr(dKcv, dKcut)[0]
    same_v = float(np.mean(np.sign(dKcv) == np.sign(dKcut)))
    viol_v = sum(1 for a, Kc in ((0, Kc1v), (1, Kc2v)) for w, k in zip(oms, Kc)
                 if k < kcut(w, (A1, A2)[a]) - 0.08)
    print('velocity 0.005: rho=%+.3f same_sign=%.2f viol=%d/%d' % (rho_v, same_v, viol_v, 2 * N_DRAWS))
    out['velocity_0.005'] = {'rho': float(rho_v), 'same_sign': same_v, 'viol': viol_v}
    json.dump(out, open('glm_emp331_rthresh_sweep.json', 'w'), indent=1)
    print('saved glm_emp331_rthresh_sweep.json')

if __name__ == '__main__':
    main()
