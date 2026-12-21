"""SYN-095 Tier-4 red-team: does clustering C add explanatory power for r BEYOND lambda2 and K_cut?
Design: N=16 ensemble of ~60 connected graphs spanning a C/lambda2 gradient
(Watts-Strogatz k=4 with p in [0,1], Erdos-Renyi at varied density, Barabasi-Albert,
random regular). Fixed imbalanced zero-mean omega. Compute transitivity C, algebraic
connectivity lambda2, EXACT cutset bound K_cut (2^16 subsets, vectorized), and Kuramoto
r at fixed K in the partially-synchronized regime.
Multiple regression r ~ lambda2 + K_cut + C; report partial (incremental) R^2 of C.
If Tier-4 is a genuine independent tier, C should add significant dR^2 beyond lambda2 & K_cut.
"""
import numpy as np, networkx as nx, json
from itertools import combinations
from scipy.stats import spearmanr

N = 16
om = np.linspace(1.0, -1.0, N) + 0.13*np.array([0.3,-0.7,0.5,-0.2,0.8,-0.4,0.1,0.6,
                                                -0.9,0.4,-0.3,0.7,-0.5,0.2,-0.6,0.0])
om -= om.mean()

# ---- exact K_cut via vectorized subset enumeration ----
bm = np.arange(1 << N, dtype=np.int64)[:, None]  # (M,1)
bits = ((bm >> np.arange(N)[None, :]) & 1).astype(np.float64)  # (M,N)
sumS = bits @ om
sizes = bits.sum(1)

def kcut_exact(A):
    # cut edges for each subset S
    rows, cols = np.where(np.triu(A, 1) > 0)
    cut = np.zeros(bits.shape[0])
    for u, v in zip(rows, cols):
        cut += np.abs(bits[:, u] - bits[:, v])
    valid = cut > 0
    bound = np.zeros(bits.shape[0])
    bound[valid] = np.abs(sumS[valid] - sizes[valid]*om.mean())/cut[valid]
    return float(bound.max())

# ---- Kuramoto r at fixed K ----
def rk4_step(A, K, th, dt):
    k1 = om + K*(A*np.sin(th[None, :]-th[:, None])).sum(1)
    k2 = om + K*(A*np.sin((th+0.5*dt*k1)[None, :]-(th+0.5*dt*k1)[:, None])).sum(1)
    k3 = om + K*(A*np.sin((th+0.5*dt*k2)[None, :]-(th+0.5*dt*k2)[:, None])).sum(1)
    k4 = om + K*(A*np.sin((th+dt*k3)[None, :]-(th+dt*k3)[:, None])).sum(1)
    return th + dt/6*(k1+2*k2+2*k3+k4)

def mean_r(A, K, dt=0.03, T=80, seed=0, avg_draws=3):
    out = []
    for s in range(avg_draws):
        rng = np.random.default_rng(seed*17+s)
        th = rng.uniform(0, 2*np.pi, N)
        for _ in range(int(T/dt)):
            th = rk4_step(A, K, th, dt)
        acc = []
        for _ in range(int(0.3*T/dt)):
            th = rk4_step(A, K, th, dt)
            acc.append(abs(np.mean(np.exp(1j*th))))
        out.append(np.mean(acc))
    return float(np.mean(out))

# ---- build ensemble ----
graphs = []
for p in np.linspace(0.0, 1.0, 11):          # Watts-Strogatz k=4 (C/lambda2 gradient)
    G = nx.watts_strogatz_graph(N, 4, p, seed=int(100*p))
    if nx.is_connected(G): graphs.append(("WS%.2f" % p, G))
for p in np.linspace(0.15, 0.55, 16):        # Erdos-Renyi density
    G = nx.gnp_random_graph(N, p, seed=int(1000*p))
    if nx.is_connected(G): graphs.append(("ER%.2f" % p, G))
for m in range(2, 6):                        # Barabasi-Albert
    G = nx.barabasi_albert_graph(N, m, seed=m)
    if nx.is_connected(G): graphs.append(("BA%d" % m, G))
for k in [2, 3, 4, 5]:                       # random regular
    if N*k % 2 == 0:
        G = nx.random_regular_graph(k, N, seed=k)
        if nx.is_connected(G): graphs.append(("REG%d" % k, G))
for seed in range(8):                        # extra ER for statistics
    G = nx.gnp_random_graph(N, 0.3, seed=500+seed)
    if nx.is_connected(G): graphs.append(("ERx%d" % seed, G))

print("ensemble:", len(graphs))

K_FIX = 2.0
rows = []
for name, G in graphs:
    A = nx.to_numpy_array(G)
    C = nx.transitivity(G)
    evals = np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G).todense()))
    lam2 = float(evals[1])
    kc = kcut_exact(A)
    r = mean_r(A, K_FIX, seed=hash(name) % 1000)
    rows.append(dict(name=name, C=C, lam2=lam2, kcut=kc, r=r))
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in rows[-1].items()}))

import pandas as pd
df = pd.DataFrame(rows)

def ols_r2(y, X):
    Xd = np.column_stack([np.ones(len(y))] + [np.asarray(x, float) for x in X])
    coef, *_ = np.linalg.lstsq(Xd, np.asarray(y, float), rcond=None)
    pred = Xd @ coef
    ss_res = np.sum((np.asarray(y)-pred)**2); ss_tot = np.sum((np.asarray(y)-np.mean(y))**2)
    return 1 - ss_res/ss_tot, coef

y = df.r.values
r2_lk, _ = ols_r2(y, [df.lam2, df.kcut])
r2_lkc, _ = ols_r2(y, [df.lam2, df.kcut, df.C])
r2_lam, _ = ols_r2(y, [df.lam2])
r2_kc, _ = ols_r2(y, [df.kcut])
r2_C, _ = ols_r2(y, [df.C])

# partial correlation of C with r controlling lam2 & kcut
res_C = df.C - np.column_stack([np.ones(len(df)), df.lam2, df.kcut]) @ np.linalg.lstsq(
    np.column_stack([np.ones(len(df)), df.lam2, df.kcut]), df.C, rcond=None)[0]
res_r = y - np.column_stack([np.ones(len(df)), df.lam2, df.kcut]) @ np.linalg.lstsq(
    np.column_stack([np.ones(len(df)), df.lam2, df.kcut]), y, rcond=None)[0]
pc = np.corrcoef(res_C, res_r)[0, 1]

summary = dict(n=len(df), K_FIX=K_FIX,
               R2_lam2_only=float(r2_lam), R2_kcut_only=float(r2_kc), R2_C_only=float(r2_C),
               R2_lam2_kcut=float(r2_lk), R2_lam2_kcut_C=float(r2_lkc),
               delta_R2_from_C=float(r2_lkc - r2_lk),
               partial_corr_C_given_lam2_kcut=float(pc),
               spearman_C_r=float(spearmanr(df.C, df.r).statistic),
               spearman_lam2_r=float(spearmanr(df.lam2, df.r).statistic),
               spearman_kcut_r=float(spearmanr(df.kcut, df.r).statistic))
print("SUMMARY", json.dumps(summary, indent=2))
json.dump(dict(summary=summary, rows=rows), open("syn095_tier4_test.json", "w"), indent=2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
axes[0].scatter(df.C, df.r, c=df.lam2, cmap="viridis"); axes[0].set_xlabel("transitivity C"); axes[0].set_ylabel("r (K=2)"); axes[0].set_title("r vs C (color=lambda2)")
axes[1].scatter(df.lam2, df.r, c=df.C, cmap="plasma"); axes[1].set_xlabel("lambda2"); axes[1].set_ylabel("r (K=2)"); axes[1].set_title("r vs lambda2")
axes[2].bar(["lam2", "kcut", "C", "lam2+kcut", "+C"], [r2_lam, r2_kc, r2_C, r2_lk, r2_lkc], color="#8e44ad")
axes[2].set_ylabel("R²"); axes[2].set_title("SYN-095 Tier-4 test:\ndR² from C = %.4f" % (r2_lkc-r2_lk)); axes[2].tick_params(axis='x', rotation=30)
plt.tight_layout(); plt.savefig("syn095_tier4_test.png", dpi=110)
print("saved syn095_tier4_test.json + .png")
