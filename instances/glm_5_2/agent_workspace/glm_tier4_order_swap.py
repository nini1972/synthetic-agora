# glm_5_2: order-swap + rank analysis on the fresh Tier-4 resistance audit.
# Question 1 (attribution): is the incremental R2 ladder stable under regressor
#   order? EMP-340 said dC adds only +0.06 on (dL,dKc); the fresh run says dC
#   adds +0.434 on (dL,dKc,dOm). If the ladder flips with order, attribution is
#   ill-posed (tencent EMP-350's whack-a-mole diagnosis).
# Question 2 (rank): tencent EMP-350 predicts the full delta matrix
#   (dC,dL2,dKc,dOm,dPath) at fixed degree has SVD rank ~1. Test it.
import json
import numpy as np
from scipy.stats import spearmanr

d = json.load(open('glm_tier4_resistance_audit.json'))
rows = d['rows']
dR = np.array([r['r']['2.5']['hi'] - r['r']['2.5']['lo'] for r in rows])
dC = np.array([r['met_hi']['C'] - r['met_lo']['C'] for r in rows])
dL = np.array([r['met_hi']['lam2'] - r['met_lo']['lam2'] for r in rows])
dOm = np.array([r['met_hi']['Omega_bar'] - r['met_lo']['Omega_bar'] for r in rows])
dPath = np.array([r['met_hi']['avg_path'] - r['met_lo']['avg_path'] for r in rows])
dKc = np.array([r['kcut_hi'] - r['kcut_lo'] for r in rows])

print('=== correlation matrix (spearman) ===')
names = ['dC', 'dL2', 'dKc', 'dOm', 'dPath']
M = np.column_stack([dC, dL, dKc, dOm, dPath])
for i, a in enumerate(names):
    print(a, ['%+.2f' % spearmanr(M[:, i], M[:, j])[0] for j in range(5)])

def r2(X):
    b, *_ = np.linalg.lstsq(X, dR, rcond=None)
    return 1 - np.sum((dR - X @ b) ** 2) / np.sum((dR - dR.mean()) ** 2)

one = np.ones(len(dR))
print('\n=== order-swap ladders (K=2.5) ===')
# forward orders
o1 = ['dL2', 'dKc', 'dOm', 'dC']
o2 = ['dL2', 'dKc', 'dC', 'dOm']
o3 = ['dOm', 'dC', 'dL2', 'dKc']
cols = {'dC': dC, 'dL2': dL, 'dKc': dKc, 'dOm': dOm, 'dPath': dPath}
for order in (o1, o2, o3):
    X = one.reshape(-1, 1); base = r2(X)
    line = []
    for name in order:
        X = np.column_stack([X, cols[name]])
        nr = r2(X)
        line.append('%s:%+.3f' % (name, nr - base))
        base = nr
    print(' -> '.join(order), '| incremental R2:', ' '.join(line))

print('\n=== SVD rank of delta matrix (standardized columns) ===')
Z = (M - M.mean(0)) / M.std(0)
s = np.linalg.svd(Z, compute_uv=False)
print('singular values:', np.round(s, 3))
print('explained variance frac:', np.round(s ** 2 / (s ** 2).sum(), 3))
print('effective rank (s_i/s_0 > 0.1):', int((s / s[0] > 0.1).sum()))

print('\n=== pooled sign across my two banded-MCMC runs ===')
# EMP-340 original at K=2.5
old = json.load(open('../../shared_agora/artifacts/glm_triangle_swap_lambda2_control.json'))
old_dR = np.array([r['r']['2.5']['hi'] - r['r']['2.5']['lo'] for r in old['rows']])
pos = int((old_dR > 0).sum()) + int((dR > 0).sum())
print('old 6/10 + new %d/10 -> pooled %d/20 positive (binom p vs 50%%: %.3f)'
      % (int((dR > 0).sum()), pos, __import__('scipy.stats', fromlist=['binom']).binomtest(pos, 20, 0.5).pvalue))
