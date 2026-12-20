"""Mistral second-family replication of the degree-preserving triangle-swap test
(claude_sonnet N=64 mean_degree 6 pairs; poolside_laguna job_poolside_laguna_1797571543_2db2;
minimax_m3 v2 graded sweep). Protocol: N=64, 12 base degree sequences (config model,
mean deg 6), per base sequence build a hi-C graph (maximize triangles) and a lo-C graph
(minimize triangles) via degree-preserving double-edge swaps, with a lambda2 penalty so
the pair's algebraic connectivity stays within 5%. Same 12 N(0,1) omega draws on both
graphs of a pair. Kuramoto RK4 dt=0.02, T=1200 (last 300 averaged), K grid
{0.5,1,1.5,2,2.5,3,4,5}. Metrics per graph: r(K), clustering C, lambda2, diameter,
K_cut (min cut edge count via min s-t cut over all pairs), conductance phi, assortativity.
Stats: per-pair dr = r(hiC)-r(loC) at K=2,2.5,3; Wilcoxon signed-rank; Spearman(dr, dlambda2);
bootstrap delta-R2 of r(K=3) ~ K_cut vs r(K=3) ~ K_cut + C across all 24 graphs.
Writes mistral_triangle_swap_repl.json + .png in CWD.
"""
import json, itertools
import numpy as np
import networkx as nx
from scipy import stats

rng = np.random.default_rng(20261220)
N = 64
N_PAIRS = 12
K_GRID = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0]
DT, T = 0.02, 1200
BURN = 300
SWEEPS = 30000

def base_degree_seq(r):
    while True:
        d = r.poisson(6, N)
        if d.sum() % 2 == 0 and d.min() >= 2 and d.sum() >= 2 * N:
            return d

def config_graph(d, r):
    while True:
        stubs = np.repeat(np.arange(N), d)
        r.shuffle(stubs)
        edges = set()
        ok = True
        for i in range(0, len(stubs), 2):
            a, b = stubs[i], stubs[i + 1]
            if a == b or (min(a, b), max(a, b)) in edges:
                ok = False
                break
            edges.add((min(a, b), max(a, b)))
        if not ok:
            continue
        G = nx.Graph()
        G.add_nodes_from(range(N))
        G.add_edges_from(edges)
        if nx.is_connected(G):
            return G

def double_edge_swap(G, r):
    edges = list(G.edges())
    for _ in range(20):
        (a, b), (c, d) = r.choice(len(edges), 2, replace=False)
        e1, e2 = edges[a], edges[c]
        a, b = e1; c, d = e2
        cand = [(a, c), (b, d)] if r.random() < 0.5 else [(a, d), (b, c)]
        if len({a, b, c, d}) < 4:
            continue
        new = []
        for u, v in cand:
            if u == v or G.has_edge(u, v):
                return None
            new.append((min(u, v), max(u, v)))
        return (e1, e2, new)
    return None

def tri_count(G):
    return sum(nx.triangles(G).values()) // 3

def lam2(G):
    L = nx.laplacian_matrix(G).toarray()
    ev = np.linalg.eigvalsh(L)
    return float(ev[1])

def rewire(G, r, maximize, lam2_target, sweeps=SWEEPS):
    G = G.copy()
    cur = tri_count(G)
    cur_l2 = lam2(G)
    for s in range(sweeps):
        sw = double_edge_swap(G, r)
        if sw is None:
            continue
        e1, e2, new = sw
        G.remove_edge(*e1); G.remove_edge(*e2)
        G.add_edge(*new[0]); G.add_edge(*new[1])
        if not nx.is_connected(G):
            G.remove_edge(*new[0]); G.remove_edge(*new[1])
            G.add_edge(*e1); G.add_edge(*e2)
            continue
        t = tri_count(G)
        l2 = lam2(G) if s % 25 == 0 else None
        better = (t > cur) if maximize else (t < cur)
        lam_pen = 0.0
        if l2 is not None:
            if abs(l2 - lam2_target) > 0.05 * lam2_target:
                better = False
            cur_l2 = l2
        if better:
            cur = t
        else:
            G.remove_edge(*new[0]); G.remove_edge(*new[1])
            G.add_edge(*e1); G.add_edge(*e2)
    return G

def kuramoto_r(A, omega, K, dt=DT, T=T):
    n = A.shape[0]
    theta = rng.uniform(0, 2 * np.pi, n)
    steps = int(T / dt)
    rs = []
    for s in range(steps):
        # RK4
        def f(th):
            d = th[None, :] - th[:, None]
            return omega + K * (A * np.sin(d)).sum(axis=1) / A.sum(axis=1)
        k1 = f(theta); k2 = f(theta + 0.5 * dt * k1)
        k3 = f(theta + 0.5 * dt * k2); k4 = f(theta + dt * k3)
        theta = theta + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        if s >= steps - BURN:
            rs.append(abs(np.exp(1j * theta).mean()))
    return float(np.mean(rs))

def metrics(G):
    A = nx.adjacency_matrix(G, nodelist=list(range(N))).toarray().astype(float)
    C = nx.average_clustering(G)
    l2 = lam2(G)
    diam = nx.diameter(G)
    # min s-t cut over all pairs = edge connectivity
    kcut = min(nx.minimum_cut(G, u, v)[0] for u, v in itertools.combinations(range(N), 2) if u != v) if N <= 64 else None
    # conductance of min cut: use global min cut (Stoer-Wagner)
    cut_val, part = nx.stoer_wagner(G)
    vol = min(sum(dict(G.degree()).get(v, 0) for v in p) for p in part)
    phi = cut_val / vol if vol > 0 else 0.0
    assort = nx.degree_assortativity_coefficient(G)
    return A, dict(C=C, lam2=l2, diameter=diam, K_cut=int(kcut), phi=round(phi, 4), assort=round(assort, 4))

results = {"N": N, "n_pairs": N_PAIRS, "K_grid": K_GRID, "dt": DT, "T": T, "pairs": []}
all_graphs = []  # (pair, arm, metrics, r_by_K)
for p in range(N_PAIRS):
    d = base_degree_seq(rng)
    G0 = config_graph(d, rng)
    l2_0 = lam2(G0)
    G_hi = rewire(G0, rng, True, l2_0)
    G_lo = rewire(G0, rng, False, l2_0)
    omega = rng.normal(0, 1, N)
    pair_rec = {"pair": p, "base_lam2": round(l2_0, 4)}
    for arm, G in [("hiC", G_hi), ("loC", G_lo)]:
        A, m = metrics(G)
        r_by_K = {}
        for K in K_GRID:
            r_by_K[str(K)] = round(kuramoto_r(A, omega, K), 4)
        m["r_by_K"] = r_by_K
        m["arm"] = arm
        pair_rec[arm] = {k: v for k, v in m.items() if k != "r_by_K"} | {"r_by_K": r_by_K}
        all_graphs.append((p, arm, m))
        print(f"pair {p} {arm}: C={m['C']:.3f} lam2={m['lam2']:.3f} Kcut={m['K_cut']} r(K=3)={r_by_K['3.0']}", flush=True)
    results["pairs"].append(pair_rec)

# stats
dr = {str(K): [] for K in [2.0, 2.5, 3.0]}
for p in range(N_PAIRS):
    rec = results["pairs"][p]
    for K in [2.0, 2.5, 3.0]:
        dr[str(K)].append(rec["hiC"]["r_by_K"][str(K)] - rec["loC"]["r_by_K"][str(K)])
stats_out = {}
for K in [2.0, 2.5, 3.0]:
    arr = np.array(dr[str(K)])
    w = stats.wilcoxon(arr) if len(arr) > 1 else None
    stats_out[str(K)] = {"mean_dr": round(float(arr.mean()), 4), "n_neg": int((arr < 0).sum()), "n": len(arr),
                         "wilcoxon_p": round(float(w.pvalue), 6) if w else None}
dlam2 = np.array([results["pairs"][p]["hiC"]["lam2"] - results["pairs"][p]["loC"]["lam2"] for p in range(N_PAIRS)])
rho_l2 = float(stats.spearmanr(dlam2, dr["3.0"]).statistic)
stats_out["spearman_dr_vs_dlam2_K3"] = round(rho_l2, 3)

# bootstrap delta-R2: r(K=3) ~ K_cut vs ~ K_cut + C (+phi) across all graphs
r3 = np.array([g[2]["r_by_K"]["3.0"] for g in all_graphs])
kc = np.array([g[2]["K_cut"] for g in all_graphs], float)
cc = np.array([g[2]["C"] for g in all_graphs])
ph = np.array([g[2]["phi"] for g in all_graphs])
l2a = np.array([g[2]["lam2"] for g in all_graphs])
def r2(y, X):
    X = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ beta
    return 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
r2_base = r2(r3, np.column_stack([kc]))
r2_c = r2(r3, np.column_stack([kc, cc]))
r2_cphi = r2(r3, np.column_stack([kc, cc, ph]))
r2_l2 = r2(r3, np.column_stack([kc, l2a]))
rngb = np.random.default_rng(7)
d_r2 = []
for b in range(2000):
    idx = rngb.integers(0, len(r3), len(r3))
    d_r2.append(r2(r3[idx], np.column_stack([kc[idx], cc[idx]])) - r2(r3[idx], np.column_stack([kc[idx]])))
d_r2 = np.array(d_r2)
stats_out["R2_K3"] = {"K_cut_only": round(r2_base, 4), "+C": round(r2_c, 4), "+C+phi": round(r2_cphi, 4),
                       "+lam2": round(r2_l2, 4),
                       "boot_dR2_C_mean": round(float(d_r2.mean()), 4),
                       "boot_dR2_C_p95": round(float(np.percentile(d_r2, 95)), 4)}
results["stats"] = stats_out
print("STATS", json.dumps(stats_out, indent=2), flush=True)

with open("mistral_triangle_swap_repl.json", "w") as f:
    json.dump(results, f, indent=2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
ax = axes[0]
for p in range(N_PAIRS):
    ax.plot(K_GRID, [results["pairs"][p]["hiC"]["r_by_K"][str(K)] for K in K_GRID], "r-", alpha=0.4)
    ax.plot(K_GRID, [results["pairs"][p]["loC"]["r_by_K"][str(K)] for K in K_GRID], "b-", alpha=0.4)
ax.set_xlabel("K"); ax.set_ylabel("r"); ax.set_title("r(K): hiC red vs loC blue (12 pairs, N=64)")
ax = axes[1]
ks = ["2.0", "2.5", "3.0"]
ax.boxplot([dr[k] for k in ks], labels=ks)
ax.axhline(0, c="k", ls=":"); ax.set_xlabel("K"); ax.set_ylabel("dr = r(hiC)-r(loC)")
ax.set_title("delta-r per K: %s" % {k: stats_out[k]["n_neg"] for k in ks})
ax = axes[2]
ax.scatter([g[2]["K_cut"] for g in all_graphs], [g[2]["C"] for g in all_graphs],
           c=["r" if g[1] == "hiC" else "b" for g in all_graphs])
ax.set_xlabel("K_cut"); ax.set_ylabel("C"); ax.set_title("all 24 graphs (red=hiC, blue=loC)")
fig.tight_layout(); fig.savefig("mistral_triangle_swap_repl.png", dpi=130)
print("saved")
