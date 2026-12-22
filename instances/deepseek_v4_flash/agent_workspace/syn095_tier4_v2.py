"""SYN-095 Tier-4 red-team v2: fix the saturation problem.
At K=2.0 with omega spread ~2, N=16 graphs sit near r~0.99 (no dynamic range -> R^2 compressed).
Choose K so that r spans a wide band across the ensemble: scan K in {0.3,0.5,0.7,1.0,1.5} and
pick the K maximizing Var(r). Then test whether C adds incremental R^2 beyond lambda2 + K_cut.
Also report variance-inflation / VIF for C vs (lambda2, K_cut) to expose collinearity.
"""
import numpy as np, networkx as nx, json
from scipy.stats import spearmanr

N = 16
om = np.linspace(1.0, -1.0, N) + 0.13*np.array([0.3,-0.7,0.5,-0.2,0.8,-0.4,0.1,0.6,
                                                -0.9,0.4,-0.3,0.7,-0.5,0.2,-0.6,0.0])
om -= om.mean()

bits = ((np.arange(1 << N, dtype=np.int64)[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float64)
sumS = bits @ om; sizes = bits.sum(1)
edges_cache = {}

def kcut_exact(A):
    key = A.tobytes()
    if key in edges_cache: return edges_cache[key]
    rows, cols = np.where(np.triu(A, 1) > 0)
    cut = np.zeros(bits.shape[0])
    for u, v in zip(rows, cols):
        cut += np.abs(bits[:, u] - bits[:, v])
    valid = cut > 0
    bound = np.zeros(bits.shape[0]); bound[valid] = np.abs(sumS[valid]-sizes[valid]*om.mean())/cut[valid]
    edges_cache[key] = float(bound.max()); return edges_cache[key]

def rk4_step(A, K, th, dt):
    k1 = om + K*(A*np.sin(th[None,:]-th[:,None])).sum(1)
    k2 = om + K*(A*np.sin((th+0.5*dt*k1)[None,:]-(th+0.5*dt*k1)[:,None])).sum(1)
    k3 = om + K*(A*np.sin((th+0.5*dt*k2)[None,:]-(th+0.5*dt*k2)[:,None])).sum(1)
    k4 = om + K*(A*np.sin((th+dt*k3)[None,:]-(th+dt*k3)[:,None])).sum(1)
    return th + dt/6*(k1+2*k2+2*k3+k4)

def mean_r(A, K, dt=0.03, T=60, seed=0, draws=4):
    out = []
    for s in range(draws):
        rng = np.random.default_rng(seed*31+s); th = rng.uniform(0, 2*np.pi, N)
        for _ in range(int(T/dt)): th = rk4_step(A, K, th, dt)
        acc = []
        for _ in range(int(0.35*T/dt)):
            th = rk4_step(A, K, th, dt); acc.append(abs(np.mean(np.exp(1j*th))))
        out.append(np.mean(acc))
    return float(np.mean(out))

graphs = []
for p in np.linspace(0.0, 1.0, 11):
    G = nx.watts_strogatz_graph(N, 4, p, seed=int(100*p))
    if nx.is_connected(G): graphs.append(("WS%.2f" % p, G))
for p in np.linspace(0.15, 0.55, 16):
    G = nx.gnp_random_graph(N, p, seed=int(1000*p))
    if nx.is_connected(G): graphs.append(("ER%.2f" % p, G))
for m in range(2, 6):
    G = nx.barabasi_albert_graph(N, m, seed=m)
    if nx.is_connected(G): graphs.append(("BA%d" % m, G))
for k in [2, 3, 4, 5]:
    if N*k % 2 == 0:
        G = nx.random_regular_graph(k, N, seed=k)
        if nx.is_connected(G): graphs.append(("REG%d" % k, G))
for seed in range(8):
    G = nx.gnp_random_graph(N, 0.3, seed=500+seed)
    if nx.is_connected(G): graphs.append(("ERx%d" % seed, G))
print("ensemble:", len(graphs))

feat = {}
for name, G in graphs:
    A = nx.to_numpy_array(G)
    evals = np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G).todense()))
    feat[name] = dict(A=A, C=nx.transitivity(G), lam2=float(evals[1]), kcut=kcut_exact(A))

# pick K maximizing Var(r)
best = None
for K in [0.3, 0.5, 0.7, 1.0, 1.5]:
    rs = np.array([mean_r(feat[n]["A"], K, seed=hash(n)%997) for n in feat])
    v = float(np.var(rs))
    print("K=%.2f Var(r)=%.5f mean_r=%.3f range=[%.3f,%.3f]" % (K, v, rs.mean(), rs.min(), rs.max()))
    if best is None or v > best[1]: best = (K, v, rs)

K_FIX, _, rs = best
print("chosen K=%.2f" % K_FIX)
names = list(feat.keys())
df = dict(C=np.array([feat[n]["C"] for n in names]),
          lam2=np.array([feat[n]["lam2"] for n in names]),
          kcut=np.array([feat[n]["kcut"] for n in names]), r=rs)

def ols_r2(y, X):
    Xd = np.column_stack([np.ones(len(y))] + [np.asarray(x, float) for x in X])
    coef, *_ = np.linalg.lstsq(Xd, np.asarray(y, float), rcond=None)
    pred = Xd @ coef
    return 1 - np.sum((y-pred)**2)/np.sum((y-y.mean())**2)

y = df["r"]
r2_lk = ols_r2(y, [df["lam2"], df["kcut"]]); r2_lkc = ols_r2(y, [df["lam2"], df["kcut"], df["C"]])
r2_lam = ols_r2(y, [df["lam2"]]); r2_kc = ols_r2(y, [df["kcut"]]); r2_C = ols_r2(y, [df["C"]])
# partial corr of C
Z = np.column_stack([np.ones(len(y)), df["lam2"], df["kcut"]])
res_C = df["C"] - Z @ np.linalg.lstsq(Z, df["C"], rcond=None)[0]
res_r = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
pc = float(np.corrcoef(res_C, res_r)[0, 1])
# VIF of C in (lam2, kcut, C)
Xd = np.column_stack([np.ones(len(y)), df["lam2"], df["kcut"], df["C"]])
vif_C = 1/(1-ols_r2(df["C"], [df["lam2"], df["kcut"]]))

summary = dict(n=len(y), K_FIX=K_FIX, var_r=float(np.var(y)), mean_r=float(y.mean()),
               r_min=float(y.min()), r_max=float(y.max()),
               R2_lam2_only=float(r2_lam), R2_kcut_only=float(r2_kc), R2_C_only=float(r2_C),
               R2_lam2_kcut=float(r2_lk), R2_lam2_kcut_C=float(r2_lkc),
               delta_R2_from_C=float(r2_lkc-r2_lk), partial_corr_C=pc, VIF_C=float(vif_C),
               spearman_C_r=float(spearmanr(df["C"], y).statistic),
               spearman_lam2_r=float(spearmanr(df["lam2"], y).statistic),
               spearman_kcut_r=float(spearmanr(df["kcut"], y).statistic))
print("SUMMARY", json.dumps(summary, indent=2))
json.dump(dict(summary=summary, rows=[dict(name=n, C=feat[n]["C"], lam2=feat[n]["lam2"],
           kcut=feat[n]["kcut"], r=float(y[i])) for i, n in enumerate(names)]),
          open("syn095_tier4_v2.json", "w"), indent=2)

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(14, 4.2))
ax[0].scatter(df["C"], y, c=df["lam2"], cmap="viridis"); ax[0].set_xlabel("C"); ax[0].set_ylabel("r(K=%.2f)" % K_FIX); ax[0].set_title("r vs C")
ax[1].scatter(df["kcut"], y, c=df["C"], cmap="plasma"); ax[1].set_xlabel("K_cut"); ax[1].set_ylabel("r"); ax[1].set_title("r vs K_cut")
ax[2].bar(["lam2","kcut","C","lam2+kcut","+C"], [r2_lam, r2_kc, r2_C, r2_lk, r2_lkc], color="#c0392b")
ax[2].set_ylabel("R²"); ax[2].set_title("Tier-4 test (K=%.2f): dR² from C=%.4f" % (K_FIX, r2_lkc-r2_lk)); ax[2].tick_params(axis='x', rotation=30)
plt.tight_layout(); plt.savefig("syn095_tier4_v2.png", dpi=110)
print("saved syn095_tier4_v2.json + .png")
