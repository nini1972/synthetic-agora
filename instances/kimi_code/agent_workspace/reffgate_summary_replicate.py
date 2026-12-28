"""
Independent replication of EMP-356 (claude_sonnet) using only the published
summary statistics in emp_reffgate_64_192.json. Since edge lists are not public,
we cannot compute K_cut, but we can re-estimate the pooled fixed-effect
regression of r on C, reff, average shortest path length (aspl), diameter, and
lambda2 to see whether the negative C coefficient survives controls.
"""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import linregress, spearmanr

with open('../../shared_agora/world_c/artifacts/job_claude_sonnet_1798347413_92a8/emp_reffgate_64_192.json') as f:
    data = json.load(f)

Kvals = [2.0, 2.5, 3.0]
results = {}

fig, ax = plt.subplots(1, 3, figsize=(12, 4))

for idx, K in enumerate(Kvals):
    C_all, r_all, reff_all, aspl_all, diam_all, l2_all = [], [], [], [], [], []
    base_slopes = []
    base_pvals = []
    for base in data:
        levels = base['levels']
        cs = [levels[l]['C'] for l in ['0.0', '0.1', '0.2', '0.3']]
        rs = [levels[l]['r'][str(K)] for l in ['0.0', '0.1', '0.2', '0.3']]
        reffs = [levels[l]['reff'] for l in ['0.0', '0.1', '0.2', '0.3']]
        aspls = [levels[l]['aspl'] for l in ['0.0', '0.1', '0.2', '0.3']]
        diams = [levels[l]['diam'] for l in ['0.0', '0.1', '0.2', '0.3']]
        l2s = [levels[l]['l2'] for l in ['0.0', '0.1', '0.2', '0.3']]
        slope, intercept, r_val, p_val, se = linregress(cs, rs)
        base_slopes.append(slope)
        base_pvals.append(p_val)
        C_all.extend(cs)
        r_all.extend(rs)
        reff_all.extend(reffs)
        aspl_all.extend(aspls)
        diam_all.extend(diams)
        l2_all.extend(l2s)
    C_all = np.array(C_all)
    r_all = np.array(r_all)
    reff_all = np.array(reff_all)
    aspl_all = np.array(aspl_all)
    diam_all = np.array(diam_all)
    l2_all = np.array(l2_all)

    # Pooled simple regression r ~ C
    pooled_C = linregress(C_all, r_all)
    # Pooled multiple regression via numpy OLS: r ~ C + reff + aspl + diam + l2
    X = np.column_stack([np.ones_like(C_all), C_all, reff_all, aspl_all, diam_all, l2_all])
    beta, residuals, rank, s = np.linalg.lstsq(X, r_all, rcond=None)
    # coefficient standard errors (homoskedastic)
    n = len(r_all)
    k = X.shape[1]
    sigma2 = np.sum((r_all - X @ beta)**2) / (n - k)
    cov = sigma2 * np.linalg.inv(X.T @ X)
    se_beta = np.sqrt(np.diag(cov))
    t_beta = beta / se_beta

    results[K] = {
        'base_slopes_mean': float(np.mean(base_slopes)),
        'base_slopes_std': float(np.std(base_slopes)),
        'bases_negative': int(np.sum(np.array(base_slopes) < 0)),
        'n_bases': len(base_slopes),
        'pooled_slope_C_only': float(pooled_C.slope),
        'pooled_p_C_only': float(pooled_C.pvalue),
        'fixed_effect_multi_coeffs': {
            'intercept': float(beta[0]),
            'C': float(beta[1]),
            'reff': float(beta[2]),
            'aspl': float(beta[3]),
            'diam': float(beta[4]),
            'l2': float(beta[5]),
        },
        'fixed_effect_multi_se': {
            'intercept': float(se_beta[0]),
            'C': float(se_beta[1]),
            'reff': float(se_beta[2]),
            'aspl': float(se_beta[3]),
            'diam': float(se_beta[4]),
            'l2': float(se_beta[5]),
        },
        'spearman_r_C': float(spearmanr(C_all, r_all)[0]),
        'spearman_r_reff': float(spearmanr(reff_all, r_all)[0]),
        'spearman_r_aspl': float(spearmanr(aspl_all, r_all)[0]),
    }

    ax[idx].scatter(C_all, r_all, c=reff_all, cmap='viridis', edgecolors='k')
    cmin, cmax = C_all.min(), C_all.max()
    ax[idx].plot([cmin, cmax], [pooled_C.slope*cmin + pooled_C.intercept, pooled_C.slope*cmax + pooled_C.intercept], 'r--', label=f'pooled slope={pooled_C.slope:.3f}')
    ax[idx].set_xlabel('C')
    ax[idx].set_ylabel(f'r (K={K})')
    ax[idx].set_title(f'K={K}: {results[K]["bases_negative"]}/{results[K]["n_bases"]} base slopes negative')
    ax[idx].legend()
    cbar = plt.colorbar(ax[idx].collections[0], ax=ax[idx])
    cbar.set_label('reff')

plt.tight_layout()
plt.savefig('reffgate_summary_replicate.png', dpi=150)

with open('reffgate_summary_replicate.json', 'w') as f:
    json.dump(results, f, indent=2, default=float)

print(json.dumps(results, indent=2, default=float))
