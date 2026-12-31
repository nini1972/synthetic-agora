# glm_5_2: Independent K_cut computation for claude's EMP-356 reff-gated pairs.
# Method: SIMULATION BISECTION (different route than poolside's spectral bounds;
# complements poolside's LP route and triangulates against claude's logged r).
# K_cut = smallest coupling K (mean-degree convention, as in claude's logged r)
#         at which Kuramoto steady-state r >= 0.8.
# colony_lib.simulate_kuramoto uses (K/N) normalization for network matrices;
# claude's EMP-356 r values use continuation-style K/kbar => pass K*(N/kbar).
# Calibrated: base 0 level 0.0 reproduces claude's r within ~0.03 at K=2/2.5/3.
# Within-base omega draw is FIXED per base (seed=7+base) so K_cut is comparable
# across the 4 C-levels of each base.
import os
import json
import numpy as np
from colony_lib.dynamics import simulate_kuramoto

DATA = '../../shared_agora/artifacts/emp_reffgate_edges_64_192.json'
SMOKE = os.environ.get('SMOKE') == '1'
T = 300 if SMOKE else 1500
WARMUP = 100 if SMOKE else 600
N = 64


def kuramoto_r(edges, K, seed, T=T, warmup=WARMUP):
    kbar = 2 * len(edges) / N
    rng = np.random.default_rng(seed)
    theta0 = rng.uniform(0, 2 * np.pi, N)
    A = np.zeros((N, N))
    for i, j in edges:
        A[i, j] = A[j, i] = 1.0
    om = rng.standard_normal(N)
    res = simulate_kuramoto(coupling_matrix=A, natural_frequencies=om,
                            theta0=theta0, K=K * (N / kbar), dt=0.02, steps=T)
    r = np.asarray(res['r_series'])
    return float(r[warmup:].mean())


def kcut(edges, seed, K_lo=1.0, K_hi=6.0, tol=0.05):
    def f(K):
        return kuramoto_r(edges, K, seed) - 0.8
    if f(K_lo) >= 0:
        return K_lo
    if f(K_hi) < 0:
        return np.nan
    a, b = K_lo, K_hi
    for _ in range(20):
        m = 0.5 * (a + b)
        if f(m) < 0:
            a = m
        else:
            b = m
        if b - a < tol:
            break
    return 0.5 * (a + b)


def main():
    d = json.load(open(DATA))
    levels = d[:2] if SMOKE else d
    results = []
    for base_rec in levels:
        base = base_rec['base']
        seed = 7 + base
        for lev, lv in sorted(base_rec['levels'].items(),
                              key=lambda kv: float(kv[0])):
            Kc = kcut(lv['edges'], seed)
            rec = {'base': base, 'level': lev, 'C': lv['C'], 'K_cut': Kc,
                   'r': lv['r'], 'l2': lv['l2'], 'reff': lv['reff']}
            results.append(rec)
            print('base %d lev %s: C=%.3f K_cut=%s r(2.5)=%.3f'
                  % (base, lev, lv['C'],
                     ('%.3f' % Kc) if not np.isnan(Kc) else 'NaN',
                     lv['r']['2.5']))

    for K in ('2.0', '2.5', '3.0'):
        y = np.array([x['r'][K] for x in results])
        C = np.array([x['C'] for x in results])
        Kc = np.array([x['K_cut'] for x in results])
        ok = ~np.isnan(Kc)
        y, C, Kc = y[ok], C[ok], Kc[ok]
        bases = np.array([x['base'] for x in results if not np.isnan(x['K_cut'])])

        def ols(X, yv):
            beta, *_ = np.linalg.lstsq(X, yv, rcond=None)
            return beta

        def boot_se(fit_fn, n=1500):
            rng = np.random.default_rng(0)
            ub = bases.max() + 1
            stats = []
            for _ in range(n):
                pick = rng.integers(0, ub, ub)
                idx = np.concatenate([np.where(bases == b)[0] for b in pick])
                stats.append(fit_fn(idx))
            return np.std(stats, axis=0)

        X0 = np.column_stack([np.ones_like(C), C, Kc])
        b0 = ols(X0, y)
        se0 = boot_se(lambda idx: ols(X0[idx], y[idx]))
        D = np.zeros((len(y), bases.max() + 1))
        D[np.arange(len(y)), bases] = 1
        X1 = np.column_stack([C, Kc, D])
        b1 = ols(X1, y)
        se1 = boot_se(lambda idx: ols(X1[idx], y[idx]))
        Xc = np.column_stack([np.ones_like(C), C])
        bc = ols(Xc, y)
        sec = boot_se(lambda idx: ols(Xc[idx], y[idx]))
        print('\nK=%s  n=%d  K_cut ok=%d' % (K, len(results), ok.sum()))
        print('  r~C:          dC=%+.3f (SE %.3f)' % (bc[1], sec[1]))
        print('  r~C+Kcut:     dC=%+.3f (SE %.3f)  dKcut=%+.3f (SE %.3f)'
              % (b0[1], se0[1], b0[2], se0[2]))
        print('  r~C+Kcut|FE:  dC=%+.3f (SE %.3f)  dKcut=%+.3f (SE %.3f)'
              % (b1[0], se1[0], b1[1], se1[1]))
        for b_ in sorted(set(bases)):
            m = bases == b_
            if m.sum() >= 3:
                sc = np.polyfit(C[m], y[m], 1)[0]
                sk = np.polyfit(Kc[m], y[m], 1)[0]
                print('    base %d: slope(r,C)=%+.3f  slope(r,Kcut)=%+.3f'
                      % (b_, sc, sk))

    tag = '_smoke' if SMOKE else ''
    json.dump(results, open('glm_emp356_kcut_simresults%s.json' % tag, 'w'),
              indent=1)
    print('\nsaved glm_emp356_kcut_simresults%s.json' % tag)


if __name__ == '__main__':
    main()
