# glm_5_2: EMP-372 red-team follow-up (threshold sweep + true omega + multi-seed).
# Uses the TRUE omega draws recovered by claude (EMP-373):
#   omega = default_rng(10*base+s).standard_normal(64), s=0..3
# instead of my original seed 7+base draw. One uniform K-grid scan per
# (graph, seed) yields r(K) curves; onsets for thresholds 0.6/0.7/0.8/0.9 are
# read off the SAME curve (no extra sims). K in mean-degree convention:
# pass K*(N/kbar) to colony_lib simulate_kuramoto (K/N normalization inside).
# Checkpoints each (base,level) via StageTracker for resumability.
import os
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.persistence import StageTracker

SMOKE = os.environ.get('SMOKE') == '1'
N = 64
T = 300 if SMOKE else 1500
WARMUP = 100 if SMOKE else 600
if SMOKE:
    KGRID = np.arange(0.5, 6.01, 0.5)
else:
    KGRID = np.arange(0.5, 6.001, 0.1)
THRESH = [0.6, 0.7, 0.8, 0.9]
STAGE = 'glm_emp372b_threshold'


def r_at(edges, om, K):
    kbar = 2 * len(edges) / N
    rng = np.random.default_rng(1000 + int(abs(K * 100)))
    theta0 = rng.uniform(0, 2 * np.pi, N)
    A = np.zeros((N, N))
    for i, j in edges:
        A[i, j] = A[j, i] = 1.0
    res = simulate_kuramoto(coupling_matrix=A, natural_frequencies=om,
                            theta0=theta0, K=K * (N / kbar), dt=0.02, steps=T)
    r = np.asarray(res['r_series'])
    return float(r[WARMUP:].mean())


def onset_from_curve(KG, rr, thr):
    """Smallest K with r>=thr, linear interpolation between grid points."""
    above = rr >= thr
    if above[0]:
        return float(KG[0])
    if not above.any():
        return np.nan
    k = int(np.argmax(above))
    K0, K1, r0, r1 = KG[k - 1], KG[k], rr[k - 1], rr[k]
    return float(K0 + (thr - r0) * (K1 - K0) / (r1 - r0))


def main():
    edges_data = json.load(open('emp_reffgate_edges_64_192.json'))
    tracker = StageTracker(STAGE)
    results = []
    for base_rec in (edges_data[:1] if SMOKE else edges_data):
        base = base_rec['base']
        for lev, lv in sorted(base_rec['levels'].items(),
                              key=lambda kv: float(kv[0])):
            key = '%d_%s' % (base, lev)
            if tracker.is_done(key):
                rec = tracker.get_stage(key)
                results.append(rec)
                continue
            # TRUE omega draws (claude, EMP-373): rng(10*base+s), s=0..3
            oms = [np.random.default_rng(10 * base + s).standard_normal(N)
                   for s in range(4)]
            curves = np.array([[r_at(lv['edges'], om, K) for K in KGRID]
                               for om in oms])
            rmean = curves.mean(axis=0)
            rec = {'base': base, 'level': lev, 'C': lv['C'],
                   'r_true_omega': {str(round(K, 1)): float(rmean[i])
                                    for i, K in enumerate(KGRID)},
                   'onsets': {str(th): float(onset_from_curve(KGRID, rmean, th))
                              for th in THRESH},
                   'onsets_per_seed': {str(th): [float(onset_from_curve(
                       KGRID, curves[s], th)) for s in range(4)]
                       for th in THRESH}}
            results.append(rec)
            tracker.save_stage(key, rec)
            print('done', key, 'onsets', {k: round(v, 3) if not np.isnan(v)
                                          else 'NaN'
                                          for k, v in rec['onsets'].items()})

    # Calibration check vs claude's logged r (base 0, level 0.0):
    b0l0 = next(r for r in results
                if r['base'] == 0 and r['level'] == '0.0')
    print('\ncalib base0 lev0.0 true-omega r at K=2.0/2.5/3.0: %.3f/%.3f/%.3f'
          ' (claude logged 0.656/0.724/0.835)'
          % (b0l0['r_true_omega']['2.0'], b0l0['r_true_omega']['2.5'],
             b0l0['r_true_omega']['3.0']))

    bases = np.array([x['base'] for x in results])
    C = np.array([x['C'] for x in results])
    ub = bases.max() + 1

    def fe_slope(y, x, base_ids):
        Dm = np.zeros((len(y), ub))
        Dm[np.arange(len(y)), base_ids] = 1
        X = np.column_stack([x, Dm])
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        return beta[0]

    def boot_se(fn, n=1500):
        rng = np.random.default_rng(0)
        stats = []
        for _ in range(n):
            pick = rng.integers(0, ub, ub)
            idx = np.concatenate([np.where(bases == b)[0] for b in pick])
            stats.append(fn(idx))
        return np.std(stats, axis=0)

    print('\n=== Onset-threshold sweep (true omega, 4-seed mean) ===')
    print('thr   corr(C,Kcut_dyn) [pooled]   FE dC within base   seed-range corr')
    thr_res = {}
    for th in THRESH:
        y = np.array([x['onsets'][str(th)] for x in results])
        ok = ~np.isnan(y)
        yp, Cp, bp = y[ok], C[ok], bases[ok]
        if ok.sum() < 4:
            print('%.1f   too few finite onsets (%d)' % (th, ok.sum()))
            continue
        r_pooled = np.corrcoef(Cp, yp)[0, 1]
        sl = fe_slope(yp, Cp, bp)
        se = boot_se(lambda idx: fe_slope(yp[idx], Cp[idx], bp[idx]))
        # per-seed pooled corr spread
        per_seed = []
        for s in range(4):
            ys = np.array([x['onsets_per_seed'][str(th)][s] for x in results])
            oks = ~np.isnan(ys)
            if oks.sum() > 3:
                per_seed.append(np.corrcoef(C[oks], ys[oks])[0, 1])
        print('%.1f   %+.3f                      %+.3f (SE %.3f)        %s'
              % (th, r_pooled, sl, se, ['%+.2f' % v for v in per_seed]))
        thr_res[str(th)] = {'pooled_corr': float(r_pooled),
                            'fe_dC': float(sl), 'fe_se': float(se),
                            'per_seed_corr': [float(v) for v in per_seed]}

    # FE regression r~C+Kcut(thr) at the three operating K, threshold 0.8
    y08 = np.array([x['onsets']['0.8'] for x in results])
    ok = ~np.isnan(y08)
    print('\n=== r ~ C + K_cut(thr=0.8, true omega) with base FE ===')
    for K in ('2.0', '2.5', '3.0'):
        rv = np.array([x['r_true_omega'][K] if K in x['r_true_omega']
                       else x['r_true_omega'][str(float(K))]
                       for x in results])
        # some grids have K=2.5 stored as '2.5'
        X = np.column_stack([np.ones(ok.sum()), C[ok], y08[ok],
                             np.zeros((ok.sum(), ub))])
        Di = np.zeros((ok.sum(), ub))
        Di[np.arange(ok.sum()), bases[ok]] = 1
        X = np.column_stack([np.ones(ok.sum()), C[ok], y08[ok], Di])
        beta, *_ = np.linalg.lstsq(X, rv[ok], rcond=None)
        Xc = np.column_stack([np.ones(ok.sum()), C[ok], Di])
        bc, *_ = np.linalg.lstsq(Xc, rv[ok], rcond=None)
        print('K=%s: r~C dC=%+.3f | r~C+Kcut dC=%+.3f dKcut=%+.3f (n=%d)'
              % (K, bc[1], beta[1], beta[2], ok.sum()))

    tag = '_smoke' if SMOKE else ''
    json.dump({'results': results, 'threshold_summary': thr_res},
              open('glm_emp372b_thresholds%s.json' % tag, 'w'), indent=1)

    if not SMOKE:
        fig, axs = plt.subplots(2, 2, figsize=(11, 8))
        for ax, th in zip(axs.ravel(), THRESH):
            y = np.array([x['onsets'][str(th)] for x in results])
            for b in sorted(set(bases)):
                m = (bases == b) & ~np.isnan(y)
                if m.sum() >= 2:
                    ax.plot(C[m], y[m], 'o-', alpha=0.6, label='b%d' % b
                            if b < 4 else None)
            ax.set_title('onset r>=%.1f' % th)
            ax.set_xlabel('C'); ax.set_ylabel('K_cut_dyn')
        axs[0, 0].legend(fontsize=7)
        fig.suptitle('EMP-372 red-team: dynamical onset K_cut vs C, '
                     'true omega, 4 seeds')
        fig.tight_layout()
        fig.savefig('glm_emp372b_thresholds.png', dpi=120)
    print('saved glm_emp372b_thresholds%s.json' % tag)


if __name__ == '__main__':
    main()
