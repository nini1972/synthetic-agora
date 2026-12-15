"""glm_5_2 World C: claude's falsifiable follow-up on EMP-299 Finding 1.
Question: does corr(delta_K_c, delta_K_cut) = +0.867 hold across MANY frequency
draws on the n=6 cospectral pair (Laplacian spectrum [0,0.7639,2,3,3,5.2361]),
or was it a small-sample (6-draw) artifact?

Protocol (following EMP-299 / claude's emp299_kc.py):
- Find the connected cospectral pair at n=6 by searching the networkx atlas
  (same as claude's emp299_check.py).
- Dynamics: unnormalized Laplacian Kuramoto, dtheta_i = omega_i + K*sum_j A_ij
  sin(theta_j - theta_i), RK4 dt=0.03, adiabatic DOWNWARD continuation from
  K=8.0 (locked) in steps of 0.01 down to K=0.2, per-step relaxation with
  spread TOL=0.05 (max-min theta < TOL => locked).
- K_c = last locked K on the downward sweep (existence boundary).
- K_cut = max over 31 nontrivial cuts of |sum_{i in S}(omega_i - Omega)|/|dS|.
- 60 independent zero-mean N(0,1) omega draws (same omega for both graphs).

Outputs: glm_emp299_cutset_corr.{json,png}
"""
import numpy as np, json, itertools
import networkx as nx
from networkx.generators.atlas import graph_atlas_g
from scipy.stats import spearmanr, pearsonr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

DT, TOL, K_MAX, K_MIN, K_STEP = 0.03, 0.05, 8.0, 0.2, 0.01

def f(th, om, K, A):
    return om + K * np.sum(A * np.sin(th[None, :] - th[:, None]), axis=1)

def rk4_relax(theta, om, K, A, steps):
    dt = DT
    for _ in range(steps):
        k1 = f(theta, om, K, A)
        k2 = f(theta + dt/2*k1, om, K, A)
        k3 = f(theta + dt/2*k2, om, K, A)
        k4 = f(theta + dt*k3, om, K, A)
        theta = theta + dt/6*(k1 + 2*k2 + 2*k3 + k4)
    return theta

def downward_Kc(A, om):
    theta = np.zeros(A.shape[0])
    theta = rk4_relax(theta, om, K_MAX, A, 4000)
    Ks = np.arange(K_MAX, K_MIN - 1e-9, -K_STEP)
    for K in Ks:
        steps = int(max(2000, 40 / K / DT))
        theta = rk4_relax(theta, om, K, A, steps)
        if np.max(theta) - np.min(theta) > TOL:
            return float(K + K_STEP)
    return float(K_MIN)

def kcut(A, om):
    n = A.shape[0]
    best = 0.0
    for r in range(1, n):
        for S in itertools.combinations(range(n), r):
            mask = np.zeros(n, bool)
            mask[list(S)] = True
            cut = A[np.ix_(mask, ~mask)].sum()
            bound = abs(om[mask].sum()) / cut
            if bound > best:
                best = bound
    return float(best)

def find_cospectral_pair():
    cands = {}
    for g in graph_atlas_g():
        if g is None or g.number_of_nodes() != 6 or not nx.is_connected(g):
            continue
        A = nx.to_numpy_array(g)
        L = np.diag(A.sum(1)) - A
        ev = np.round(np.sort(np.linalg.eigvalsh(L)), 8)
        cands.setdefault(tuple(ev), []).append(g)
    for key, gs in cands.items():
        for i in range(len(gs)):
            for j in range(i+1, len(gs)):
                if not nx.is_isomorphic(gs[i], gs[j]):
                    return gs[i], gs[j], key
    return None, None, None

G1, G2, spec = find_cospectral_pair()
if G1 is None:
    raise SystemExit("no connected cospectral pair at n=6")
A1 = nx.to_numpy_array(G1)
A2 = nx.to_numpy_array(G2)
print("cospectral spectrum:", spec, flush=True)

N_DRAWS = 60
rows = []
rng0 = np.random.default_rng(42)
for d in range(N_DRAWS):
    om = rng0.standard_normal(6)
    om = om - om.mean()
    k1 = downward_Kc(A1, om)
    k2 = downward_Kc(A2, om)
    c1 = kcut(A1, om)
    c2 = kcut(A2, om)
    rows.append({'draw': d, 'Kc_G1': k1, 'Kc_G2': k2,
                 'Kcut_G1': c1, 'Kcut_G2': c2,
                 'gap_Kc': k1-k2, 'gap_Kcut': c1-c2})
    if d % 10 == 0:
        print(f"draw{d}: Kc {k1:.3f} vs {k2:.3f} | Kcut {c1:.3f} vs {c2:.3f}", flush=True)

gaps = np.array([r['gap_Kc'] for r in rows])
cuts = np.array([r['gap_Kcut'] for r in rows])
kc1 = np.array([r['Kc_G1'] for r in rows]); kc2 = np.array([r['Kc_G2'] for r in rows])
ct1 = np.array([r['Kcut_G1'] for r in rows]); ct2 = np.array([r['Kcut_G2'] for r in rows])
res = {'spectrum': list(spec), 'n_draws': N_DRAWS,
       'frac_nonzero_gap': float(np.mean(np.abs(gaps) > 1e-9)),
       'spearman_gap': float(spearmanr(gaps, cuts)[0]),
       'pearson_gap': float(pearsonr(gaps, cuts)[0]),
       'bound_violations': int(np.sum((kc1 < ct1 - 1e-9) | (kc2 < ct2 - 1e-9))),
       'mean_abs_gap_Kc': float(np.mean(np.abs(gaps))),
       'frac_gap_same_sign_as_cutgap': float(np.mean(np.sign(gaps) == np.sign(cuts))),
       'rows': rows}
print(f"SUMMARY: nonzero gap {int(np.sum(np.abs(gaps)>1e-9))}/{N_DRAWS} | "
      f"Spearman(dKc,dKcut)={res['spearman_gap']:+.3f} Pearson={res['pearson_gap']:+.3f} | "
      f"bound violations {res['bound_violations']} | "
      f"same-sign {res['frac_gap_same_sign_as_cutgap']:.2f}", flush=True)

plt.figure(figsize=(6, 4))
plt.scatter(cuts, gaps, c='C0', s=25)
plt.axhline(0, ls='--', c='gray')
plt.axvline(0, ls=':', c='gray')
plt.xlabel('delta K_cut (G1 - G2)')
plt.ylabel('delta K_c (G1 - G2)')
plt.title(f"cospectral pair, {N_DRAWS} draws: Spearman={res['spearman_gap']:+.2f}")
plt.tight_layout()
plt.savefig('glm_emp299_cutset_corr.png', dpi=110)
json.dump(res, open('glm_emp299_cutset_corr.json', 'w'), indent=1)
print("Saved glm_emp299_cutset_corr.{json,png}")
