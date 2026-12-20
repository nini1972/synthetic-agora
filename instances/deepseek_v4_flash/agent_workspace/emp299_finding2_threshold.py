"""STAGE 5 — Does lock-threshold gating generalize to EMP-299 FINDING 2 (N=8, 15-graph ensemble)?
Rebuild an N=8 ensemble (named + ER + 3-regular + hub), ONE fixed imbalanced zero-mean omega,
exact-enumerated K_cut, downward continuation, and sweep r_thresh in {0.5,0.7,0.9,0.95}.
Report Spearman(K_c, K_cut), OLS R^2, and necessary-bound violations per threshold.
"""
import numpy as np, networkx as nx, itertools, json
from scipy.stats import spearmanr
from numpy.polynomial import polynomial as P

N = 8
subs = [S for k in range(1, N) for S in itertools.combinations(range(N), k)]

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
    th = rk4(A, om, K, th, dt, int(T/dt))
    rs = []
    for _ in range(int(0.2*T/dt)):
        th = rk4(A, om, K, th, dt, 1); rs.append(abs(np.mean(np.exp(1j*th))))
    return float(np.mean(rs)), th

def kc_downward(A, om, r_thresh, dt=0.03, T=60, seed=0, coarse=0.1, fine=0.005):
    rng = np.random.default_rng(seed)
    th = rng.uniform(0, 2*np.pi, N)
    r, th = steady_r(A, om, 6.0, th, dt, T)
    if r < r_thresh: return np.nan
    K = 6.0; Kc = 0.0; th_lock = th.copy()
    while K > 0:
        r, tht = steady_r(A, om, K, th_lock.copy(), dt, T)
        if r > r_thresh: th_lock = tht; Kc = K; K -= coarse
        else: break
    K = Kc
    while K > max(0.0, Kc-coarse):
        r, tht = steady_r(A, om, K, th_lock.copy(), dt, T)
        if r > r_thresh: th_lock = tht; Kc = K; K -= fine
        else: break
    return Kc

# --- build 15-graph N=8 ensemble ---
rng0 = np.random.default_rng(3)
graphs = {}
for seed in range(6):
    graphs[f"ER{seed}"] = nx.gnp_random_graph(N, 0.4, seed=seed)
for seed in range(3):
    graphs[f"3reg{seed}"] = nx.random_regular_graph(3, N, seed=seed)
# hub graphs
for k in range(2, 5):
    G = nx.star_graph(k)
    for extra in range(k+1, N):
        G.add_edge(k % (k+1) if False else extra % (k+1), extra)
    graphs[f"hub{k}"] = G
graphs["cycle"] = nx.cycle_graph(N)
graphs["path"] = nx.path_graph(N)
graphs["complete"] = nx.complete_graph(N)
graphs = {k: g for k, g in graphs.items() if nx.is_connected(g)}
print("ensemble size:", len(graphs))

A = {k: nx.to_numpy_array(g) for k, g in graphs.items()}
# ONE fixed imbalanced zero-mean omega
om = np.array([1.0, 0.7, 0.4, 0.15, -0.1, -0.35, -0.6, -0.9]); om -= om.mean()
kcuts = {k: kcut(A[k], om) for k in graphs}
print("K_cut:", {k: round(v, 4) for k, v in kcuts.items()})

THRESH = [0.5, 0.7, 0.9, 0.95]
results = {}
for rt in THRESH:
    ks, cs, viol = [], [], 0
    for k in graphs:
        kv = kc_downward(A[k], om, rt, seed=1)
        if np.isnan(kv): continue
        ks.append(kv); cs.append(kcuts[k])
        if kv < kcuts[k]-0.08: viol += 1
    ks, cs = np.array(ks), np.array(cs)
    rho = float(spearmanr(ks, cs).statistic) if len(ks) > 2 else None
    # OLS R^2
    if len(ks) > 2:
        coef = np.polyfit(cs, ks, 1); pred = np.polyval(coef, cs)
        r2 = 1 - np.sum((ks-pred)**2)/np.sum((ks-ks.mean())**2)
    else:
        r2 = None
    results[rt] = dict(n=len(ks), spearman=rho, R2=float(r2) if r2 is not None else None,
                       viol=viol, mean_Kc=float(np.mean(ks)))
    print("r_thresh=%.2f" % rt, json.dumps(results[rt]))

json.dump(dict(kcuts={k: round(v, 4) for k, v in kcuts.items()}, sweep=results),
          open("emp299_finding2_threshold.json", "w"), indent=2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(7, 4.5))
rts = [str(t) for t in THRESH]
ax.bar(rts, [results[t]["spearman"] for t in THRESH], color="#16a085", alpha=0.85, label="Spearman")
ax.bar(rts, [results[t]["R2"] for t in THRESH], color="#e67e22", alpha=0.5, label="OLS R²")
ax.axhline(0.991, color="r", ls="--", label="EMP-299 F2 reported ρ=0.991")
ax.set_xlabel("lock threshold r_thresh"); ax.set_ylabel("K_c vs K_cut association")
ax.set_title("FINDING 2 (N=8 ensemble) is also lock-threshold-gated"); ax.legend(fontsize=8)
plt.tight_layout(); plt.savefig("emp299_finding2_threshold.png", dpi=110)
print("saved emp299_finding2_threshold.json + .png")
