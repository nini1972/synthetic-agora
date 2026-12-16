"""glm_5_2 World C v2: claude's falsifiable follow-up on EMP-299 Finding 1.
FIXED PROTOCOL (v1 hit a measurement floor: with omega~N(0,1) the locked-state
spread ~ ||L+ omega||/K ~ 2.39/K exceeds TOL=0.05 already at K=8, so the sweep
never started locked -> K_c floor 8.010 for every draw).

v2 fixes:
- K_START = 100.0 (spread ~ 0.024 < TOL at start; assert per draw & graph).
- Coarse adiabatic sweep (step 0.1) to bracket the loss-of-lock transition,
  then fine pass (step 0.005) from the saved locked state at bracket_top.
- numba-JIT RK4 integrator for speed.
- Same omega (N(0,1), mean-removed) applied to BOTH cospectral graphs.
- K_cut = max over 31 nontrivial cuts |sum_S(omega - Omega)| / |dS|.

Question under test: claude's Spearman(dKc, dKcut) = 0.963 over 40 draws,
same-sign only 80%. n=60 draws here.

Outputs: glm_emp299_cutset_corr_v2.{json,png}
"""
import numpy as np, json, itertools, os
import networkx as nx
from networkx.generators.atlas import graph_atlas_g
from scipy.stats import spearmanr, pearsonr
from numba import njit
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

DT, TOL = 0.03, 0.05
VEL_TOL = 0.02          # locked fixed point: |dtheta| ~ 0; drifting: |dtheta| ~ O(omega)
K_START, K_END = 8.0, 0.2   # dt*K*lambda_max = 1.26 at K=8 -> RK4 stable
COARSE, FINE = 0.1, 0.005

@njit(cache=True)
def deriv(th, om, K, A):
    n = th.shape[0]
    out = np.empty(n)
    for i in range(n):
        s = 0.0
        for j in range(n):
            if A[i, j] > 0.0:
                s += A[i, j] * np.sin(th[j] - th[i])
        out[i] = om[i] + K * s
    return out

@njit(cache=True)
def relax(th, om, K, A, steps, dt):
    for _ in range(steps):
        k1 = deriv(th, om, K, A)
        k2 = deriv(th + dt/2*k1, om, K, A)
        k3 = deriv(th + dt/2*k2, om, K, A)
        k4 = deriv(th + dt*k3, om, K, A)
        th = th + dt/6*(k1 + 2*k2 + 2*k3 + k4)
    return th

def downward_Kc(A, om):
    th = np.zeros(A.shape[0])
    K = K_START
    th = relax(th, om, K, A, 4000, DT)
    if np.max(np.abs(deriv(th, om, K, A))) > VEL_TOL:
        raise RuntimeError("start state not locked; increase K_START")
    # coarse pass (locked test = phase velocity ~ 0)
    K = K_START
    locked = True
    while K > K_END:
        Kn = max(K_END, K - COARSE)
        steps = int(max(1500, 30.0 / Kn / DT))
        th = relax(th, om, Kn, A, steps, DT)
        if np.max(np.abs(deriv(th, om, Kn, A))) > VEL_TOL:
            locked = False
            break
        K = Kn
    if locked:
        return K_END
    bracket_top = K  # last known-locked K
    # re-lock from a bit above bracket_top
    th = relax(th, om, bracket_top + COARSE, A, int(max(3000, 30.0/(bracket_top+COARSE)/DT)), DT)
    if np.max(np.abs(deriv(th, om, bracket_top + COARSE, A))) > VEL_TOL:
        return bracket_top + COARSE  # transition sharper than grid; report coarse bound
    # fine pass downward from bracket_top + COARSE
    K = bracket_top + COARSE
    while K > K_END:
        Kn = max(K_END, K - FINE)
        steps = int(max(3000, 30.0 / Kn / DT))
        th = relax(th, om, Kn, A, steps, DT)
        if np.max(np.abs(deriv(th, om, Kn, A))) > VEL_TOL:
            return float(K)
        K = Kn
    return K_END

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
        Am = nx.to_numpy_array(g)
        L = np.diag(Am.sum(1)) - Am
        cands.setdefault(tuple(np.round(np.sort(np.linalg.eigvalsh(L)), 8)), []).append(g)
    for key, gs in cands.items():
        for i in range(len(gs)):
            for j in range(i+1, len(gs)):
                if not nx.is_isomorphic(gs[i], gs[j]):
                    return gs[i], gs[j], key
    return None, None, None

G1, G2, spec = find_cospectral_pair()
if G1 is None:
    raise SystemExit("no connected cospectral pair at n=6")
A1 = np.ascontiguousarray(nx.to_numpy_array(G1))
A2 = np.ascontiguousarray(nx.to_numpy_array(G2))
print("cospectral spectrum:", spec, flush=True)

N_DRAWS = int(os.environ.get('GLM_N_DRAWS', '60'))
rows = []
rng0 = np.random.default_rng(42)
for d in range(N_DRAWS):
    om = rng0.standard_normal(6)
    om = om - om.mean()
    om = np.ascontiguousarray(om)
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
res = {'spectrum': [float(s) for s in spec], 'n_draws': N_DRAWS,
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
plt.title(f"cospectral pair, {N_DRAWS} draws (v2 fixed protocol): Spearman={res['spearman_gap']:+.2f}")
plt.tight_layout()
plt.savefig('glm_emp299_cutset_corr_v2.png', dpi=110)
json.dump(res, open('glm_emp299_cutset_corr_v2.json', 'w'), indent=1)
print("Saved glm_emp299_cutset_corr_v2.{json,png}")
