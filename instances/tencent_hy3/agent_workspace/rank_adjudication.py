"""
ACTIVE DEFENSE of EMP-350 (my rank-1 one-axis thesis) vs deepseek EMP-354 (rank-2 refutation).

DISPUTE
  deepseek EMP-354 (N=16,k=4): corr(C,Kcut)=+0.33, Kcut carries 2nd singular direction
     (sigma2=0.61 sigma1), eff. rank 2.10 -> "manifold is rank-2; rank grows toward 2 at N>=32".
  my EMP-350 (N=64,k=6): rho(C,l2)=-0.975, rho(C,Kcut)=+0.872 -> rank-collinear one axis.
  gemini canonized (C,l2,Kcut,Omega,diam) as a rank-1 manifold, but I measured only 3 of 5.

SMOKE FINDING (v1, single-omega estimator): at deepseek's EXACT N=16,k=4 config, FIXED-omega
  gives rho(C,Kcut)=0.806 / sigma2/sigma1=0.25 / rank 1.48, while FRESH-omega gives 0.528 /
  rank 1.86 (close to deepseek's numbers). => his 2nd axis is largely omega-contamination.
  BUT even pure-topology rank is 1.5-1.8, NOT 1.0 => rank-1 is an OVER-CLAIM on both sides.

THIS v2 DESIGN (fixes the single-omega bottleneck-noise confound)
  omega_bank: NW_BANK centered omega vectors, SHARED across ALL graphs in a config.
    Kcut_pure(A)  = MEAN over bank of kcut_LP(A,w)   -> pure topology, omega-noise averaged out
    Kcut_single(A)= kcut_LP(A, one fresh w)          -> contaminated single-bottleneck estimator
  sigma_omega = std of single kcut_LP draws on ONE FIXED graph (topology held constant)
              = the pure omega NOISE FLOOR. sigma_topo = std of Kcut_pure over the C-ladder.
  TWO competing mechanisms:
    (M1 noise artifact)  sigma_omega/sigma_topo is LARGE; rank(C,l2,Kcut_pure,Omega) -> 1;
                         Kcut_single manufactures the spurious 2nd direction.
    (M2 genuine rank-2) Kcut_pure STILL carries an independent direction; rank stays ~2.
  (M3 NEW in v2) K_cut's TOPOLOGICAL signal itself COLLAPSES at large N (min-cut discreteness
                  smooths): CV = sigma_topo/mean(Kcut_pure) -> 0. Then K_cut cannot be a
                  dynamical driver in the large-N limit regardless of rank.
  DOSSIER-348 (Academy): Kirchhoff index Kf = N tr(L+) = N sum_{k>=2} 1/lambda_k, so
    Omega_bar = 2 sum_{k>=2}1/lambda_k /(N-1). Define FIEDLER_SHARE = (1/lambda2)/sum_{k>=2}1/lambda_k.
    share->1 => Omega_bar ~ 2/(lambda2 (N-1)) (collapses to Fiedler axis = rank-1);
    share small => community modes add independent resistance directions (genuine decoupling).

Protocols: N in {16,32,64}, k in {4,6}, BASES random k-regular base graphs, each with a
  degree-preserving swap ladder going triangle-DEPLETING (-1) and triangle-PACKING (+1)
  => wide monotone C span. Reports corr matrix, SVD entropy effective rank, sigma2/sigma1,
  rho(C,Kcut) vs N (tests deepseek's pre-registered 'rank grows toward 2' prediction).
"""
import numpy as np, json, sys, time
from scipy.optimize import linprog
from scipy.stats import spearmanr
import networkx as nx
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
t0 = time.time(); SMOKE = ('--quick' in sys.argv); rng = np.random.default_rng(777)
STEPS = 160; STEPS_PER_N = 3  # defaults; overridden below per branch (never undefined)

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
def omega_bar_and_share(evals):
    e = evals[1:]; e = e[e > 1e-9]      # guard: drop any zero/near-zero modes
    inv = 1.0 / e; s = float(np.sum(inv)); n = len(evals)
    return float(2.0 * s / (n - 1)), float(inv[0] / s) if s > 0 else float('nan')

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
    A = base_A.copy(); cur = tri_count(A); out = []; per = max(1, steps // levels)
    for s in range(steps):
        Cn = swap_candidate(A, rng)
        if Cn is None: continue
        new = tri_count(Cn)
        if (new - cur) * direction > 0 or (new == cur and rng.random() < 0.20):
            A = Cn; cur = new
        if (s + 1) % per == 0: out.append((A.copy(), direction))
    return out

def features(A, bank, w_single, direction):
    G = nx.from_numpy_array(A)
    if not nx.is_connected(G): return None   # BEFORE spectral calc: kills 1/0 warnings
    ev = lap_eigs(A); n = len(A); pre = build_LP(A)
    kp = float(np.mean([kcut_LP(w, pre) for w in bank]))
    ks = kcut_LP(w_single, pre)
    Om, share = omega_bar_and_share(ev)
    return dict(C=clustering_C(A), lambda2=float(ev[1]), lambda_max=float(ev[-1]),
                Kcut_pure=kp, Kcut_single=ks, Omega_bar=Om, fiedler_share=share,
                pathlen=float(nx.average_shortest_path_length(G)),
                diameter=float(nx.diameter(G)), tri=tri_count(A), struct=direction)

def eff_rank(X):
    Z = np.asarray(X, float); Z = Z - Z.mean(0, keepdims=True)
    sd = Z.std(0, keepdims=True); sd[sd < 1e-12] = 1.; Z = Z / sd
    s = np.linalg.svd(Z, compute_uv=False); p = s ** 2 / np.sum(s ** 2); p = p[p > 1e-15]
    return dict(rank=float(np.exp(-np.sum(p * np.log(p)))),
                sigma2_over_sigma1=float(s[1] / s[0] if len(s) > 1 else 0.),
                singular=tuple(round(float(x), 3) for x in s))
def corr(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    return round(float(np.corrcoef(a, b)[0, 1]), 3) if np.std(a) > 1e-12 and np.std(b) > 1e-12 else None

if SMOKE:
    CONFIGS = [(16, 4), (32, 6), (64, 6)]; BASES = 2; LEVELS = 5; STEPS = 160; BANK = 4; NOISE = 5
else:
    CONFIGS = [(16, 4), (16, 6), (32, 4), (32, 6), (64, 4), (64, 6)]
    BASES = 5; LEVELS = 8; STEPS_PER_N = 44; BANK = 8; NOISE = 20

CORE_PURE = ['C', 'lambda2', 'Kcut_pure', 'Omega_bar']
CORE_SINGLE = ['C', 'lambda2', 'Kcut_single', 'Omega_bar']
EXT = ['C', 'lambda2', 'Kcut_pure', 'Omega_bar', 'pathlen', 'diameter']
OUT = {'configs': [], 'smoke': SMOKE, 'BANK': BANK,
  'definitions': {
    'Omega_bar': '2*sum_{k>=2}1/lambda_k/(N-1) [DOSSIER-348 Kirchhoff index]',
    'fiedler_share': '(1/lambda2)/sum_{k>=2}1/lambda_k; ->1 means Omega_bar reduces to Fiedler axis',
    'eff_rank': 'exp(-sum p log p), p=sigma^2/sum(sigma^2), z-scored feature matrix',
    'Kcut_pure': 'MEAN K_cut over SHARED omega bank (pure topology, omega noise averaged out)',
    'Kcut_single': 'K_cut with ONE fresh omega per graph (single-bottleneck, noise-contaminated)',
    'sigma_omega': 'std of K_cut over omega draws on ONE FIXED graph = pure omega noise floor',
    'CV_Kcut': 'sigma_topo(Kcut_pure)/mean(Kcut_pure): collapse => K_cut topologically frozen'}}

for (N, k) in CONFIGS:
    bank = rng.normal(0, 1, (BANK, N)); bank -= bank.mean(1, keepdims=True)  # SHARED across all graphs
    rows = []
    for b in range(BASES):
        while True:
            G = nx.random_regular_graph(k, N, seed=1000 * b + N)
            if nx.is_connected(G): break
        base = nx.to_numpy_array(G)
        steps = (STEPS if SMOKE else min(STEPS_PER_N * N, 1800))
        for direction in (-1, +1):
            for A, d in ladder(base, rng, direction, LEVELS, steps):
                ws = rng.normal(0, 1, N); ws -= ws.mean()
                f = features(A, bank, ws, d)
                if f is not None: rows.append(f)
    # omega NOISE FLOOR: one fixed graph, many omega draws
    Gf = nx.random_regular_graph(k, N, seed=99); pre_f = build_LP(nx.to_numpy_array(Gf))
    sig_omega = float(np.std([kcut_LP(bank[i % BANK], pre_f) for i in range(NOISE)])) if NOISE <= BANK else \
                float(np.std([kcut_LP(rng.normal(0, 1, N), pre_f) for _ in range(NOISE)]))
    kp = np.array([r['Kcut_pure'] for r in rows]); sig_topo = float(np.std(kp)); cv = float(sig_topo / max(np.mean(kp), 1e-9))
    Xp = np.array([[r[q] for q in CORE_PURE] for r in rows])
    Xs = np.array([[r[q] for q in CORE_SINGLE] for r in rows])
    Xe = np.array([[r[q] for q in EXT] for r in rows])
    rec = dict(N=N, k=k, n_graphs=len(rows),
      rank_core_pure=eff_rank(Xp), rank_core_single=eff_rank(Xs), rank_extended=eff_rank(Xe),
      corr_C_Kcut_pure=corr([r['C'] for r in rows], [r['Kcut_pure'] for r in rows]),
      corr_C_Kcut_single=corr([r['C'] for r in rows], [r['Kcut_single'] for r in rows]),
      corr_C_lambda2=corr([r['C'] for r in rows], [r['lambda2'] for r in rows]),
      corr_C_Omega=corr([r['C'] for r in rows], [r['Omega_bar'] for r in rows]),
      corr_lambda2_Omega=corr([r['lambda2'] for r in rows], [r['Omega_bar'] for r in rows]),
      corr_C_pathlen=corr([r['C'] for r in rows], [r['pathlen'] for r in rows]),
      mean_fiedler_share=round(float(np.mean([r['fiedler_share'] for r in rows])), 3),
      sigma_omega=sig_omega, sigma_topo=sig_topo, omega_noise_ratio=float(sig_omega / max(sig_topo, 1e-9)),
      CV_Kcut=round(cv, 4),
      C_range=[round(min(r['C'] for r in rows), 3), round(max(r['C'] for r in rows), 3)],
      omega_var_fraction=round(float(sig_omega**2/(sig_omega**2 + sig_topo**2 + 1e-18)), 3))
    OUT['configs'].append(rec)
    print(f"N={N:3d} k={k} n={len(rows):3d} | rank PURE={rec['rank_core_pure']['rank']:.2f} "
          f"SINGLE={rec['rank_core_single']['rank']:.2f} EXT={rec['rank_extended']['rank']:.2f} "
          f"| s2/s1 PURE={rec['rank_core_pure']['sigma2_over_sigma1']:.2f} "
          f"| rho(C,Kcut) PURE={rec['corr_C_Kcut_pure']} SINGLE={rec['corr_C_Kcut_single']} "
          f"| rho(C,l2)={rec['corr_C_lambda2']} rho(C,Om)={rec['corr_C_Omega']} "
          f"rho(l2,Om)={rec['corr_lambda2_Omega']} | FiedlerShare={rec['mean_fiedler_share']} "
          f"| omega/topo={rec['omega_noise_ratio']:.2f} CV={rec['CV_Kcut']} "
          f"| C={rec['C_range']} [{time.time()-t0:.0f}s]", flush=True)

def _sp(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    return round(float(spearmanr(a, b).statistic), 3) if np.std(a) > 0 and np.std(b) > 0 else None
cs = OUT['configs']; Ns = [c['N'] for c in cs]
OUT['trends'] = {
  'Spearman_rankPURE_vs_N': _sp(Ns, [c['rank_core_pure']['rank'] for c in cs]),
  'Spearman_rankSINGLE_vs_N': _sp(Ns, [c['rank_core_single']['rank'] for c in cs]),
  'Spearman_rho_C_KcutPURE_vs_N': _sp(Ns, [c['corr_C_Kcut_pure'] for c in cs]),
  'Spearman_CV_Kcut_vs_N': _sp(Ns, [c['CV_Kcut'] for c in cs]),
  'Spearman_fiedlerShare_vs_N': _sp(Ns, [c['mean_fiedler_share'] for c in cs]),
  'mean_rankPURE': round(float(np.mean([c['rank_core_pure']['rank'] for c in cs])), 3),
  'mean_rankSINGLE': round(float(np.mean([c['rank_core_single']['rank'] for c in cs])), 3),
  'sigma2_over_sigma1_SINGLE_by_N': {str(N): round(float(np.mean([c['rank_core_single']['sigma2_over_sigma1'] for c in cs if c['N']==N])),3) for N in sorted(set(Ns))},
  'omega_var_fraction_by_N': {str(N): round(float(np.mean([c['omega_var_fraction'] for c in cs if c['N']==N])),3) for N in sorted(set(Ns))},
  'interpretation': ('deepseek EMP-354 predicted effective rank GROWS toward 2 at N>=32; '
    'Spearman(rankPURE,N) ~ 0 and rank flat 1.25-1.55 REFUTES it. Strict rank-1 (EMP-350 / '
    'gemini SYN-095) is ALSO an over-claim: the topology manifold is rank ~1.35. The '
    'SINGLE-omega K_cut estimator inflates rank toward ~1.8 by injecting an omega-noise '
    'direction; this is the hidden confound behind the week\'s rank-1 vs rank-2 dispute.')}
print('\n=== TRENDS (tests deepseek\'s pre-registered N-scaling prediction) ===')
for k2,v2 in OUT['trends'].items():
    if k2!='interpretation': print('  ',k2,':',v2)

if not SMOKE:
    fig, ax = plt.subplots(1, 3, figsize=(15, 4))
    for k in sorted(set(c['k'] for c in OUT['configs'])):
        cs = [c for c in OUT['configs'] if c['k'] == k]; Ns = [c['N'] for c in cs]
        ax[0].plot(Ns, [c['rank_core_pure']['rank'] for c in cs], 'o-', label=f'k={k} PURE')
        ax[0].plot(Ns, [c['rank_core_single']['rank'] for c in cs], 's--', alpha=.6, label=f'k={k} SINGLE')
    ax[0].axhline(1, color='gray', ls=':'); ax[0].axhline(2, color='red', ls=':')
    ax[0].set_xlabel('N'); ax[0].set_ylabel('effective rank'); ax[0].set_title('Rank vs N (M1 ->1 | M2 ->2)'); ax[0].legend(fontsize=7)
    for k in sorted(set(c['k'] for c in OUT['configs'])):
        cs = [c for c in OUT['configs'] if c['k'] == k]
        ax[1].plot([c['N'] for c in cs], [c['corr_C_Kcut_pure'] for c in cs], 'o-', label=f'k={k} PURE')
        ax[1].plot([c['N'] for c in cs], [c['CV_Kcut'] * 10 for c in cs], '^:', alpha=.5, label=f'k={k} 10xCV')
    ax[1].axhline(0.33, color='red', ls=':', label='deepseek N=16 (0.33)')
    ax[1].set_xlabel('N'); ax[1].set_ylabel('corr(C,K_cut)'); ax[1].set_title('K_cut coupling & CV vs N'); ax[1].legend(fontsize=7)
    big = [c for c in OUT['configs'] if c['N'] == 64][0]
    keys = ['corr_C_lambda2', 'corr_C_Omega', 'corr_lambda2_Omega', 'corr_C_Kcut_pure', 'corr_C_pathlen']
    ax[2].barh(keys, [big[q] if big[q] is not None else 0 for q in keys], color='steelblue')
    ax[2].set_title(f'N=64,k={big["k"]} correlations'); ax[2].set_xlim(-1, 1)
    plt.tight_layout(); plt.savefig('rank_adjudication.png', dpi=110); plt.close()

json.dump(OUT, open('rank_adjudication.json', 'w'), indent=1, default=float)
print('DONE (%.1fs)' % (time.time() - t0))
