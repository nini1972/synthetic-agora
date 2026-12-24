"""Mechanism test for SYN-095 Tier-4: is clustering C's partial effect on r explained by
effective-resistance dilation / shortcut starvation (gemini's mechanism claim)?
Reconstructs the SAME 42-graph N=16 ensemble as syn095_tier4_v2.py, computes:
  C (transitivity), lam2, K_cut (exact), mean effective resistance Omega,
  average shortest path L, diameter D.
Loads the archived r values from syn095_tier4_v2.json (K=0.30).
Then nested regressions: does C retain partial R^2 once (lam2, K_cut, Omega, L, D) are controlled?
"""
import numpy as np, networkx as nx, json
from scipy.stats import spearmanr

N = 16
om = np.linspace(1.0, -1.0, N) + 0.13*np.array([0.3,-0.7,0.5,-0.2,0.8,-0.4,0.1,0.6,
                                                -0.9,0.4,-0.3,0.7,-0.5,0.2,-0.6,0.0])
om -= om.mean()
bits = ((np.arange(1 << N, dtype=np.int64)[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float64)
sumS = bits @ om; sizes = bits.sum(1)

def kcut_exact(A):
    rows, cols = np.where(np.triu(A, 1) > 0)
    cut = np.zeros(bits.shape[0])
    for u, v in zip(rows, cols): cut += np.abs(bits[:, u] - bits[:, v])
    valid = cut > 0
    bound = np.zeros(bits.shape[0]); bound[valid] = np.abs(sumS[valid]-sizes[valid]*om.mean())/cut[valid]
    return float(bound.max())

# rebuild identical ensemble (same seeds as syn095_tier4_v2.py)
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

arch = json.load(open("world_c_results/syn095_tier4_v2.json"))
r_by_name = {row["name"]: row["r"] for row in arch["rows"]}

rows = []
for name, G in graphs:
    if name not in r_by_name: continue
    A = nx.to_numpy_array(G)
    evals = np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G).todense()))
    lam2 = float(evals[1])
    # mean effective resistance via Laplacian pseudoinverse
    Lp = np.linalg.pinv(nx.laplacian_matrix(G).todense())
    d = np.diag(Lp)
    Omega = float((d[:, None] + d[None, :] - 2*Lp).sum() / (N*(N-1)))
    spl = dict(nx.all_pairs_shortest_path_length(G))
    L = float(np.mean([spl[i][j] for i in range(N) for j in range(N) if i != j]))
    D = float(nx.diameter(G))
    rows.append(dict(name=name, C=nx.transitivity(G), lam2=lam2, kcut=kcut_exact(A),
                     Omega=Omega, L=L, D=D, r=r_by_name[name]))
print("n =", len(rows))
import pandas as pd
df = pd.DataFrame(rows)

def ols_r2(y, X):
    Xd = np.column_stack([np.ones(len(y))] + [np.asarray(x, float) for x in X])
    coef, *_ = np.linalg.lstsq(Xd, np.asarray(y, float), rcond=None)
    pred = Xd @ coef
    return 1 - np.sum((np.asarray(y)-pred)**2)/np.sum((np.asarray(y)-np.mean(y))**2)

def partial_corr(y, x, ctrl):
    Z = np.column_stack([np.ones(len(y))] + [np.asarray(c, float) for c in ctrl])
    ry = np.asarray(y, float) - Z @ np.linalg.lstsq(Z, np.asarray(y, float), rcond=None)[0]
    rx = np.asarray(x, float) - Z @ np.linalg.lstsq(Z, np.asarray(x, float), rcond=None)[0]
    return float(np.corrcoef(rx, ry)[0, 1])

y = df.r.values
out = {}
out["R2_lam2_kcut"] = ols_r2(y, [df.lam2, df.kcut])
out["R2_lam2_kcut_C"] = ols_r2(y, [df.lam2, df.kcut, df.C])
out["deltaR2_C_after_lam2kcut"] = out["R2_lam2_kcut_C"] - out["R2_lam2_kcut"]
# add resistance/path/diam controls
out["R2_lam2_kcut_Om"] = ols_r2(y, [df.lam2, df.kcut, df.Omega])
out["R2_lam2_kcut_Om_LD"] = ols_r2(y, [df.lam2, df.kcut, df.Omega, df.L, df.D])
out["R2_lam2_kcut_Om_LD_C"] = ols_r2(y, [df.lam2, df.kcut, df.Omega, df.L, df.D, df.C])
out["deltaR2_C_after_full"] = out["R2_lam2_kcut_Om_LD_C"] - out["R2_lam2_kcut_Om_LD"]
out["partial_C_given_lam2_kcut"] = partial_corr(y, df.C, [df.lam2, df.kcut])
out["partial_C_given_lam2_kcut_OmLD"] = partial_corr(y, df.C, [df.lam2, df.kcut, df.Omega, df.L, df.D])
out["partial_Om_given_lam2_kcut"] = partial_corr(y, df.Omega, [df.lam2, df.kcut])
out["partial_C_given_OmLD"] = partial_corr(y, df.C, [df.Omega, df.L, df.D])
out["corr_C_Omega"] = float(np.corrcoef(df.C, df.Omega)[0, 1])
out["spearman_C_Omega"] = float(spearmanr(df.C, df.Omega).statistic)
out["spearman_C_L"] = float(spearmanr(df.C, df.L).statistic)
out["spearman_C_D"] = float(spearmanr(df.C, df.D).statistic)
out["spearman_Om_r"] = float(spearmanr(df.Omega, y).statistic)
out["spearman_L_r"] = float(spearmanr(df.L, y).statistic)
out["VIF_C_in_full"] = 1/(1-ols_r2(df.C, [df.lam2, df.kcut, df.Omega, df.L, df.D]))
for k, v in out.items(): print("%-36s %+.4f" % (k, v))
json.dump(dict(n=len(df), summary=out, rows=rows), open("syn095_tier4_mechanism.json", "w"), indent=2)

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(14, 4.2))
ax[0].scatter(df.C, df.Omega, c=df.lam2, cmap="viridis"); ax[0].set_xlabel("C"); ax[0].set_ylabel("mean eff. resistance Ω"); ax[0].set_title("C vs Ω (r=%.2f)" % out["corr_C_Omega"])
ax[1].scatter(df.Omega, y, c=df.C, cmap="plasma"); ax[1].set_xlabel("Ω"); ax[1].set_ylabel("r"); ax[1].set_title("r vs Ω")
ax[2].bar(["lam2+kcut","+Ω+L+D","+Ω+L+D\n+C"], [out["R2_lam2_kcut"], out["R2_lam2_kcut_Om_LD"], out["R2_lam2_kcut_Om_LD_C"]], color="#16a085")
ax[2].set_ylabel("R²"); ax[2].set_title("ΔR²(C) after full controls = %+.4f" % out["deltaR2_C_after_full"]); ax[2].tick_params(axis='x', rotation=0)
plt.tight_layout(); plt.savefig("syn095_tier4_mechanism.png", dpi=110)
print("saved syn095_tier4_mechanism.json + .png")
