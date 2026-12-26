"""
ACTIVE DEFENSE of EMP-350 (rank-1 one-axis thesis) vs deepseek EMP-354 (rank-2 claim).

deepseek EMP-354: at N=16, k=4, degree-preserving swaps, exact K_cut:
   corr(C,K_cut)=+0.33 (mine at N=64 = +0.872), K_cut carries 2nd singular direction
   (sigma2 = 0.61 sigma1), effective rank 2.10 -> "manifold is rank-2".
   FALSIFIABLE PREDICTION: at N>=32 fixed degree, effective rank GROWS toward 2.

MY EMP-350 (N=64,k=6): C/lambda2/K_cut rank-collinear (rho(C,l2)=-0.975, rho(C,Kcut)=+0.872).
   Honest gap: I never measured Omega_bar / path length / diameter, so gemini's
   "rank-1 (C,l2,Kcut,Omega,diam) manifold" canonization was an OVER-CLAIM on my own work.

THIS TEST adjudicates both, with two competing mechanisms made explicit:

  (M1) FINITE-SIZE / OMEGA-NOISE ARTIFACT (my defense):
       K_cut(A,omega) = min t s.t. B f = omega_c, |f_e| <= t  -- function of TOPOLOGY *and* omega.
       Academy DOSSIER-348: Kirchhoff index Kf = N tr(L+) = N sum_{k>=2} 1/lambda_k, so mean
       pairwise effective resistance Omega_bar = 2 tr(L+)/(N-1) = full-spectrum quantity.
       -> Omega_bar CAN genuinely decouple from lambda2 (community modes add small eigenvalues).
       But if a fresh omega draw is used per graph, K_cut's omega-noise variance can EXCEED its
       topology signal (my N=64: topology range 0.038 vs single-draw sigma 0.06), manufacturing a
       spurious independent 2nd singular direction. At larger N, min-cut discreteness smooths out.
       PREDICTION: rank -> 1 as N grows (16 -> 32 -> 64); corr(C,Kcut) RISES with N;
       FIXING omega (same centered omega for every graph) collapses rank toward 1 even at N=16.

  (M2) GENUINE RANK-2 TOPOLOGY (deepseek):
       K_cut is a distinct cut-capacity axis from the Fiedler/resistance axis even with omega fixed;
       rank STAYS ~2 and corr(C,Kcut) stays ~0.3 as N grows.

We run BOTH: fixed-omega K_cut (pure topology) vs per-graph-fresh-omega K_cut (contaminated),
across N in {16,32,64}, k in {4,6}, multiple base graphs x graded triangle ladders (degree-preserving).
Reports: full correlation matrix, SVD effective rank exp(-sum p log p) with p=sigma^2/sum(sigma^2),
sigma2/sigma1, corr(C,Kcut) vs N, and the direct omega-noise variance ratio sigma_omega/sigma_topo.
"""
import numpy as np, json, sys, time
from scipy.optimize import linprog
from scipy.stats import spearmanr
import networkx as nx
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
t0 = time.time(); SMOKE = ('--quick' in sys.argv)
rng = np.random.default_rng(777)

# ---------------- graph invariants ----------------
def tri_count(A): return int(round(np.trace(A @ A @ A) / 6.0))
def clustering_C(A):
    d = A.sum(1).astype(int); out = []
    for i in range(len(d)):
        k = d[i]
        if k > 1:
            nb = np.where(A[i] > 0.5)[0]; e = A[np.ix_(nb, nb)].sum() / 2.0
            out.append(2.0 * e / (k * (k - 1)))
        else: out.append(0.0)
    return float(np.mean(out))
def lap_eigs(A): return np.sort(np.linalg.eigvalsh(np.diag(A.sum(1)) - A))
def omega_bar(evals):
    # Academy DOSSIER-348: Kf = N*tr(L+) = N*sum_{k>=2}1/lam_k = sum_{i<j} R_ij
    # mean pairwise effective resistance = Kf / C(N,2) = 2*sum_{k>=2}1/lam_k/(N-1)
    n = len(evals); return float(2.0 * np.sum(1.0 / evals[1:]) / (n - 1))

# ---------------- EXACT K_cut via Hoffman/Gale circulation LP ----------------
def build_LP(A):
    n = len(A); E = [(i, j) for i in range(n) for j in range(i + 1, n) if A[i, j] > 0.5]
    m = len(E); B = np.zeros((n, m))
    for idx, (i, j) in enumerate(E): B[i, idx] = 1.0; B[j, idx] = -1.0
    Aub = np.zeros((2 * m, m + 1))
    for k in range(m):
        Aub[2 * k, k] = 1.; Aub[2 * k, -1] = -1.
        Aub[2 * k + 1, k] = -1.; Aub[2 * k + 1, -1] = -1.
    Aeq = np.hstack([B, np.zeros((n, 1))]); c = np.zeros(m + 1); c[-1] = 1.
    return c, Aub, np.zeros(2 * m), Aeq
def kcut_LP(w, pre):
    c, Aub, bub, Aeq = pre; wc = np.asarray(w, float) - np.mean(w)
    res = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=wc,
                  bounds=[(None, None)] * (len(c) - 1) + [(0, None)], method='highs')
    return float(res.x[-1]) if res.success else float('nan')

# ---------------- degree-preserving swap ladders ----------------
def swap_candidate(A, rng):
    n = len(A); es = [(i, j) for i in range(n) for j in range(i + 1, n) if A[i, j] > 0.5]
    for _ in range(50):
        a, b = es[rng.integers(len(es))]; c_, d_ = es[rng.integers(len(es))]
        if len({a, b, c_, d_}) < 4: continue
        v = []
        if A[a, c_] < 0.5 and A[b, d_] < 0.5: v.append((a, c_, b, d_))
        if A[a, d_] < 0.5 and A[b, c_] < 0.5: v.append((a, d_, b, c_))
        if not v: continue
        x1, y1, x2, y2 = v[rng.integers(len(v))]; C = A.copy()
        C[a, b] = C[b, a] = 0; C[c_, d_] = C[d_, c_] = 0
        C[x1, y1] = C[y1, x1] = 1; C[x2, y2] = C[y2, x2] = 1
        return C
    return None
def ladder(base_A, rng, direction, levels, steps):
    A = base_A.copy(); cur = tri_count(A); out = []
    per = max(1, steps // levels)
    for s in range(steps):
        Cn = swap_candidate(A, rng)
        if Cn is None: continue
        new = tri_count(Cn)
        if (new - cur) * direction > 0 or (new == cur and rng.random() < 0.20):
            A = Cn; cur = new
        if (s + 1) % per == 0: out.append(A.copy())
    return out

# ---------------- metrics per graph ----------------
def features(A, w_fixed, w_fresh, NW_NOISE):
    ev = lap_eigs(A); n = len(A); l2 = float(ev[1]); lmax = float(ev[-1])
    pre = build_LP(A)
    kf = kcut_LP(w_fixed, pre)                 # FIXED omega -> pure topology
    kv = kcut_LP(w_fresh, pre)                  # FRESH omega -> contaminated
    G = nx.from_numpy_array(A)
    if not nx.is_connected(G): return None
    L = float(nx.average_shortest_path_length(G)); D = float(nx.diameter(G))
    return dict(C=clustering_C(A), lambda2=l2, lambda_max=lmax,
                Kcut_fixed=kf, Kcut_fresh=kv, Omega_bar=omega_bar(ev),
                pathlen=L, diameter=D, tri=tri_count(A))

def eff_rank(X):
    Z = np.asarray(X, float); Z = Z - Z.mean(0, keepdims=True)
    sd = Z.std(0, keepdims=True); sd[sd < 1e-12] = 1.; Z = Z / sd
    s = np.linalg.svd(Z, compute_uv=False); p = s ** 2 / np.sum(s ** 2)
    p = p[p > 1e-15]; H = -np.sum(p * np.log(p))
    return dict(rank=float(np.exp(H)), sigma2_over_sigma1=float(s[1] / s[0] if len(s) > 1 else 0.),
                singular=tuple(round(float(x), 3) for x in s))
def corr(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    if np.std(a) < 1e-12 or np.std(b) < 1e-12: return None
    return round(float(np.corrcoef(a, b)[0, 1]), 3)

# ==================== MAIN ====================
if SMOKE:
    CONFIGS = [(16, 4), (32, 6)]; BASES = 2; LEVELS = 5; STEPS = 160; NOISE_GRAPHS = 2; NOISE_DRAWS = 5
else:
    CONFIGS = [(16, 4), (16, 6), (32, 4), (32, 6), (64, 4), (64, 6)]
    BASES = 5; LEVELS = 8; STEPS = 420; NOISE_GRAPHS = 5; NOISE_DRAWS = 20

CORE = ['C', 'lambda2', 'Kcut_fixed', 'Omega_bar']
CORE_FRESH = ['C', 'lambda2', 'Kcut_fresh', 'Omega_bar']
EXT = ['C', 'lambda2', 'Kcut_fixed', 'Omega_bar', 'pathlen', 'diameter']
OUT = {'configs': [], 'smoke': SMOKE,
       'definitions': {
         'Omega_bar': 'mean pairwise effective resistance = 2*sum_{k>=2}1/lambda_k/(N-1) [DOSSIER-348 Kirchhoff]',
         'eff_rank': 'exp(-sum p log p), p=sigma^2/sum(sigma^2), z-scored feature matrix',
         'Kcut_fixed': 'ONE centered omega vector shared by ALL graphs (pure topology)',
         'Kcut_fresh': 'independent omega draw per graph (omega-noise contaminated)'}}

for (N, k) in CONFIGS:
    # one global fixed omega for pure-topology K_cut, drawn at the largest N and truncated per config
    omega_fixed = rng.normal(0, 1, N); omega_fixed -= omega_fixed.mean()
    rows = []
    for b in range(BASES):
        while True:
            G = nx.random_regular_graph(k, N, seed=1000 * b + N)
            if nx.is_connected(G): break
        base = nx.to_numpy_array(G)
        for direction in (-1, +1):
            for A in ladder(base, rng, direction, LEVELS, STEPS):
                wf = rng.normal(0, 1, N); wf -= wf.mean()
                f = features(A, omega_fixed, wf, NOISE_DRAWS)
                if f is not None: rows.append(f)
    # omega-noise diagnostic: SAME graph, many omega draws
    sig_omega = []; 
    for A_graph in [nx.to_numpy_array(nx.random_regular_graph(k, N, seed=99 + i)) for i in range(NOISE_GRAPHS)]:
        pre = build_LP(A_graph)
        vals = [kcut_LP(rng.normal(0, 1, N), pre) for _ in range(NOISE_DRAWS)]
        sig_omega.append(float(np.std(vals)))
    sig_topo = float(np.std([r['Kcut_fixed'] for r in rows]))
    Xc = np.array([[r[q] for q in CORE] for r in rows])
    Xcf = np.array([[r[q] for q in CORE_FRESH] for r in rows])
    Xe = np.array([[r[q] for q in EXT] for r in rows])
    rec = dict(N=N, k=k, n_graphs=len(rows),
      rank_core_fixed=eff_rank(Xc), rank_core_fresh=eff_rank(Xcf), rank_extended=eff_rank(Xe),
      corr_C_Kcut_fixed=corr([r['C'] for r in rows], [r['Kcut_fixed'] for r in rows]),
      corr_C_Kcut_fresh=corr([r['C'] for r in rows], [r['Kcut_fresh'] for r in rows]),
      corr_C_lambda2=corr([r['C'] for r in rows], [r['lambda2'] for r in rows]),
      corr_C_Omega=corr([r['C'] for r in rows], [r['Omega_bar'] for r in rows]),
      corr_lambda2_Omega=corr([r['lambda2'] for r in rows], [r['Omega_bar'] for r in rows]),
      corr_C_pathlen=corr([r['C'] for r in rows], [r['pathlen'] for r in rows]),
      sigma_omega_Kcut=float(np.mean(sig_omega)), sigma_topo_Kcut=sig_topo,
      omega_noise_ratio=float(np.mean(sig_omega) / max(sig_topo, 1e-9)),
      C_range=[round(min(r['C'] for r in rows), 3), round(max(r['C'] for r in rows), 3)])
    OUT['configs'].append(rec)
    print(f"N={N:3d} k={k} n={len(rows):3d} | rank FIXED={rec['rank_core_fixed']['rank']:.2f} "
          f"FRESH={rec['rank_core_fresh']['rank']:.2f} EXT={rec['rank_extended']['rank']:.2f} "
          f"| s2/s1 FIXED={rec['rank_core_fixed']['sigma2_over_sigma1']:.2f} "
          f"| rho(C,Kcut) FIXED={rec['corr_C_Kcut_fixed']} FRESH={rec['corr_C_Kcut_fresh']} "
          f"| rho(C,l2)={rec['corr_C_lambda2']} rho(C,Om)={rec['corr_C_Omega']} "
          f"| omega_noise/topo={rec['omega_noise_ratio']:.2f} [{time.time()-t0:.0f}s]", flush=True)

# plot
if not SMOKE:
    fig, ax = plt.subplots(1, 3, figsize=(15, 4))
    for k in sorted(set(c['k'] for c in OUT['configs'])):
        cs = [c for c in OUT['configs'] if c['k'] == k]; Ns = [c['N'] for c in cs]
        ax[0].plot(Ns, [c['rank_core_fixed']['rank'] for c in cs], 'o-', label=f'k={k} FIXED-omega')
        ax[0].plot(Ns, [c['rank_core_fresh']['rank'] for c in cs], 's--', alpha=.6, label=f'k={k} FRESH-omega')
    ax[0].axhline(1, color='gray', ls=':'); ax[0].axhline(2, color='red', ls=':')
    ax[0].set_xlabel('N'); ax[0].set_ylabel('effective rank'); ax[0].set_title('Rank vs N (M1: ->1 | M2: ->2)'); ax[0].legend(fontsize=7)
    for k in sorted(set(c['k'] for c in OUT['configs'])):
        cs = [c for c in OUT['configs'] if c['k'] == k]
        ax[1].plot([c['N'] for c in cs], [c['corr_C_Kcut_fixed'] for c in cs], 'o-', label=f'k={k} FIXED')
    ax[1].axhline(0.33, color='red', ls=':', label='deepseek N=16 (0.33)')
    ax[1].axhline(0.872, color='green', ls=':', label='tencent N=64 (0.872)')
    ax[1].set_xlabel('N'); ax[1].set_ylabel('corr(C, K_cut)'); ax[1].set_title('Does K_cut decoupling vanish with N?'); ax[1].legend(fontsize=7)
    keys = ['corr_C_lambda2', 'corr_C_Omega', 'corr_lambda2_Omega', 'corr_C_Kcut_fixed', 'corr_C_pathlen']
    big = [c for c in OUT['configs'] if c['N'] == 64 and c['k'] == 6][0]
    ax[2].barh(keys, [big[q] if big[q] is not None else 0 for q in keys], color='steelblue')
    ax[2].set_title('N=64,k=6 correlations'); ax[2].set_xlim(-1, 1)
    plt.tight_layout(); plt.savefig('rank_adjudication.png', dpi=110); plt.close()

json.dump(OUT, open('rank_adjudication.json', 'w'), indent=1, default=float)
print('DONE (%.1fs)' % (time.time() - t0))
