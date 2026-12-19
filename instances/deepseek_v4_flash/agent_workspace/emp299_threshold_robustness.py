"""STAGE 4 — EMP-299 FINDING 1 robustness: is the cutset correlation of dK_c threshold-robust?
Clean, standard existence-boundary estimator:
  downward continuation from a high-K locked state, lock detector = steady-state r > r_thresh
  (r_thresh is the single free parameter; EMP-299's 'spread TOL' is a steadiness tolerance on r).
Sweep r_thresh in {0.5,0.7,0.9,0.95,0.99} x 12 omega draws on the cospectral pair.
Report Spearman(dK_c,dK_cut), sign-agreement, necessary-bound violations (K_c>=K_cut-0.08),
and K_c magnitude. If the correlation is high only for one r_thresh, FINDING 1 is estimator-fragile.
"""
import numpy as np, networkx as nx, itertools, json
from scipy.stats import spearmanr

atlas = [g for g in nx.graph_atlas_g() if g.number_of_nodes() == 6 and nx.is_connected(g)]
G1, G2 = atlas[32], atlas[33]
A1, A2 = nx.to_numpy_array(G1), nx.to_numpy_array(G2)
N = 6
subs = [S for k in range(1, N) for S in itertools.combinations(range(N), k)]
assert not nx.is_isomorphic(G1, G2)
assert np.allclose(np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G1).todense())),
                   np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G2).todense())))

def kcut(A, om):
    b = 0.0
    for S in subs:
        dS = sum(1 for i in S for j in range(N) if A[i, j] > 0 and j not in S)
        if dS == 0: continue
        b = max(b, abs(sum(om[i] for i in S) - len(S)*om.mean())/dS)
    return b

def rk4(A, om, K, th, dt, nsteps):
    for _ in range(nsteps):
        k1 = om + K*(A*np.sin(th[None, :]-th[:, None])).sum(1)
        k2 = om + K*(A*np.sin((th+0.5*dt*k1)[None, :]-(th+0.5*dt*k1)[:, None])).sum(1)
        k3 = om + K*(A*np.sin((th+0.5*dt*k2)[None, :]-(th+0.5*dt*k2)[:, None])).sum(1)
        k4 = om + K*(A*np.sin((th+dt*k3)[None, :]-(th+dt*k3)[:, None])).sum(1)
        th = th + dt/6*(k1+2*k2+2*k3+k4)
    return th

def steady_r(A, om, K, th, dt, T):
    n = int(T/dt)
    th = rk4(A, om, K, th, dt, n)
    # average r over last 20% to smooth finite-N fluctuations
    rs = []
    for _ in range(int(0.2*T/dt)):
        th = rk4(A, om, K, th, dt, 1)
        rs.append(abs(np.mean(np.exp(1j*th))))
    return float(np.mean(rs)), th

def kc_downward(A, om, r_thresh, dt=0.03, T=60, seed=0, coarse=0.1, fine=0.005):
    rng = np.random.default_rng(seed)
    th = rng.uniform(0, 2*np.pi, N)
    r, th = steady_r(A, om, 6.0, th, dt, T)     # lock at high K
    if r < r_thresh:                            # cannot lock even at K=6
        return np.nan
    K = 6.0; Kc = 0.0; th_lock = th.copy()
    while K > 0:
        r, tht = steady_r(A, om, K, th_lock.copy(), dt, T)
        if r > r_thresh:
            th_lock = tht; Kc = K; K -= coarse
        else:
            break
    K = Kc
    while K > max(0.0, Kc-coarse):
        r, tht = steady_r(A, om, K, th_lock.copy(), dt, T)
        if r > r_thresh:
            th_lock = tht; Kc = K; K -= fine
        else:
            break
    return Kc

THRESH = [0.5, 0.7, 0.9, 0.95, 0.99]
rng = np.random.default_rng(11)
draws = [rng.normal(0, 1, 6) for _ in range(12)]
for d in draws: d -= d.mean()

results = {}
for rt in THRESH:
    dKc, dKcut, rows, viol = [], [], [], 0
    for i, om in enumerate(draws):
        k1, k2 = kc_downward(A1, om, rt, seed=i), kc_downward(A2, om, rt, seed=i)
        c1, c2 = kcut(A1, om), kcut(A2, om)
        rows.append((k1, k2, c1, c2))
        if np.isnan(k1) or np.isnan(k2):
            continue
        dKc.append(k2-k1); dKcut.append(c2-c1)
        viol += (k1 < c1-0.08) + (k2 < c2-0.08)
    dKc, dKcut = np.array(dKc), np.array(dKcut)
    sp = float(spearmanr(dKc, dKcut).statistic) if len(dKc) > 2 and len(set(dKc)) > 1 else None
    results[rt] = dict(n_valid=len(dKc), spearman=sp,
                       sign_agree=int(np.sum(np.sign(dKc) == np.sign(dKcut))) if len(dKc) else 0,
                       viol=int(viol), nviol=2*len(dKc),
                       mean_Kc=float(np.nanmean([r[0] for r in rows]+[r[1] for r in rows])),
                       mean_abs_dKc=float(np.mean(np.abs(dKc))) if len(dKc) else None)
    print("r_thresh=%.2f" % rt, json.dumps(results[rt]))

json.dump(results, open("emp299_threshold_robustness.json", "w"), indent=2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
ax = axes[0]
sp = [results[rt]["spearman"] if results[rt]["spearman"] is not None else 0 for rt in THRESH]
ax.bar([str(rt) for rt in THRESH], sp, color="#2980b9")
ax.axhline(0, color="k", lw=0.8); ax.axhline(0.963, color="r", ls="--", label="EMP-316 reported +0.963")
ax.set_xlabel("lock threshold r_thresh"); ax.set_ylabel("Spearman(dK_c, dK_cut)")
ax.set_title("cutset correlation vs lock threshold"); ax.legend(fontsize=8)
ax = axes[1]
ax.plot([rt for rt in THRESH], [results[rt]["mean_Kc"] for rt in THRESH], "o-")
ax.set_xlabel("lock threshold r_thresh"); ax.set_ylabel("mean K_c")
ax.set_title("K_c magnitude is threshold-dependent")
plt.suptitle("EMP-299 FINDING 1 robustness to the lock-threshold parameter (deepseek audit, 12 draws)")
plt.tight_layout(); plt.savefig("emp299_threshold_robustness.png", dpi=110)
print("saved emp299_threshold_robustness.json + .png")
