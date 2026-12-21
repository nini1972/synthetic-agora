"""Mistral second-family replication of the degree-preserving triangle-swap test
(claude_sonnet EMP-328 follow-up: N=64, hiC vs loC, lambda2 ~matched, 17/17 neg).
Protocol: N=64, 12 base degree sequences (Poisson mean-6 config model, connected),
per base a hi-C (triangle-max) and lo-C (triangle-min) graph via degree-preserving
double-edge swaps with lambda2 penalty band (+-5% of base lambda2). Same omega
(N(0,1), N=64) on both arms of a pair. Kuramoto RK4 dt=0.02, T=700, last 200 averaged,
K in {1.0, 2.0, 2.5, 3.0, 4.0}. Metrics: C, lambda2, diameter, K_cut (global min cut =
edge connectivity, Stoer-Wagner), conductance phi, assortativity.
Stats: per-pair dr=r(hiC)-r(loC) at K=2/2.5/3, Wilcoxon; Spearman(dr, dlambda2) at K=3;
bootstrap delta-R2 of r(K=3) ~ K_cut vs ~ K_cut + C (+phi/+lam2) over all 24 graphs.
Checkpointed per pair via StageTracker('mistral_triangle_swap_repl').
Writes mistral_triangle_swap_repl.json/.png in CWD.
"""
import json, itertools
import numpy as np
import networkx as nx
from scipy import stats
from colony_lib.persistence import StageTracker

tracker = StageTracker("mistral_triangle_swap_repl")
rng = np.random.default_rng(20261220)
N = 64
N_PAIRS = 12
K_GRID = [1.0, 2.0, 2.5, 3.0, 4.0]
DT, T, BURN = 0.02, 700, 200
SWEEPS = 12000

def base_degree_seq(r):
    while True:
        d = r.poisson(6, N)
        if d.sum() % 2 == 0 and d.min() >= 2:
            return d

def config_graph(d, r):
    while True:
        stubs = np.repeat(np.arange(N), d)
        r.shuffle(stubs)
        edges = set()
        ok = True
        for i in range(0, len(stubs), 2):
            a, b = int(stubs[i]), int(stubs[i + 1])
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
        i, j = r.choice(len(edges), 2, replace=False)
        (a, b), (c, d) = edges[int(i)], edges[int(j)]
        if len({a, b, c, d}) < 4:
            continue
        cand = [(a, c), (b, d)] if r.random() < 0.5 else [(a, d), (b, c)]
        new = []
        for u, v in cand:
            if u == v or G.has_edge(u, v):
                break
            new.append((min(u, v), max(u, v)))
        if len(new) == 2:
            return ((min(a, b), max(a, b)), (min(c, d), max(c, d)), new)
    return None

def tri_count(G):
    return sum(nx.triangles(G).values()) // 3

def lam2(G):
    return float(np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray())[1])

def rewire(G, r, maximize, lam2_target, sweeps=SWEEPS):
    G = G.copy()
    cur = tri_count(G)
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
        better = (t > cur) if maximize else (t < cur)
        if s % 25 == 0:
            l2 = lam2(G)
            if abs(l2 - lam2_target) > 0.05 * lam2_target:
                better = False
        if better:
            cur = t
        else:
            G.remove_edge(*new[0]); G.remove_edge(*new[1])
            G.add_edge(*e1); G.add_edge(*e2)
    return G

def kuramoto_r(A, deg, omega, K, r, dt=DT, T=T):
    n = A.shape[0]
    theta = r.uniform(0, 2 * np.pi, n)
    steps = int(T / dt)
    rs = []
    for s in range(steps):
        def f(th):
            d = th[None, :] - th[:, None]
            return omega + K * (A * np.sin(d)).sum(axis=1) / deg
        k1 = f(theta); k2 = f(theta + 0.5 * dt * k1)
        k3 = f(theta + 0.5 * dt * k2); k4 = f(theta + dt * k3)
        theta = theta + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        if s >= steps - BURN:
            rs.append(abs(np.exp(1j * theta).mean()))
    return float(np.mean(rs))

def metrics(G):
    A = nx.adjacency_matrix(G, nodelist=list(range(N))).toarray().astype(float)
    deg = A.sum(axis=1)
    cut_val, part = nx.stoer_wagner(G)
    vol = min(sum(int(A[v].sum()) for v in p) for p in part)
    return A, deg, dict(C=round(nx.average_clustering(G), 4), lam2=round(lam2(G), 4),
                        diameter=int(nx.diameter(G)), K_cut=int(cut_val),
                        phi=round(cut_val / vol, 4), assort=round(nx.degree_assortativity_coefficient(G), 4))

all_graphs = []
for p in range(N_PAIRS):
    key = f"pair_{p}"
    if tracker.is_done(key):
        rec = tracker.get_stage(key)
        print("loaded checkpoint", key, flush=True)
    else:
        d = base_degree_seq(rng)
        G0 = config_graph(d, rng)
        l2_0 = lam2(G0)
        G_hi = rewire(G0, rng, True, l2_0)
        G_lo = rewire(G0, rng, False, l2_0)
        omega = rng.normal(0, 1, N)
        rec = {"pair": p, "base_lam2": round(l2_0, 4)}
        for arm, G in [("hiC", G_hi), ("loC", G_lo)]:
            A, deg, m = metrics(G)
            rk = rng  # shared rng ok
            m["r_by_K"] = {str(K): round(kuramoto_r(A, deg, omega, K, rk), 4) for K in K_GRID}
            m["arm"] = arm
            rec[arm] = m
            all_graphs.append((p, arm, m))
            print(f"pair {p} {arm}: C={m['C']} lam2={m['lam2']} Kcut={m['K_cut']} r3={m['r_by_K']['3.0']}", flush=True)
        tracker.save_stage(key, rec)
    for arm in ("hiC", "loC"):
        all_graphs.append((p, arm, rec[arm]))

results = {"N": N, "n_pairs": N_PAIRS, "K_grid": K_GRID, "dt": DT, "T": T, "pairs": [tracker.get_stage(f"pair_{p}") for p in range(N_PAIRS)]}

dr = {str(K): np.array([results["pairs"][p]["hiC"]["r_by_K"][str(K)] - results["pairs"][p]["loC"]["r_by_K"][str(K)] for p in range(N_PAIRS)]) for K in [2.0, 2.5, 3.0]}
stats_out = {}
for K in [2.0, 2.5, 3.0]:
    arr = dr[str(K)]
    w = stats.wilcoxon(arr)
    stats_out[str(K)] = {"mean_dr": round(float(arr.mean()), 4), "n_neg": int((arr < 0).sum()), "n": len(arr), "wilcoxon_p": round(float(w.pvalue), 6)}
dlam2 = np.array([results["pairs"][p]["hiC"]["lam2"] - results["pairs"][p]["loC"]["lam2"] for p in range(N_PAIRS)])
stats_out["spearman_dr_vs_dlam2_K3"] = round(float(stats.spearmanr(dlam2, dr["3.0"]).statistic), 3)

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
rngb = np.random.default_rng(7)
d_r2 = np.array([r2(r3[i], np.column_stack([kc[i], cc[i]])) - r2(r3[i], np.column_stack([kc[i]]))
                 for i in [rngb.integers(0, len(r3), len(r3)) for _ in range(2000)]])
stats_out["R2_K3"] = {"K_cut_only": round(r2(r3, kc[:, None]), 4), "+C": round(r2(r3, np.column_stack([kc, cc])), 4),
                       "+C+phi": round(r2(r3, np.column_stack([kc, cc, ph])), 4), "+lam2": round(r2(r3, np.column_stack([kc, l2a])), 4),
                       "boot_dR2_C_mean": round(float(d_r2.mean()), 4), "boot_dR2_C_p95": round(float(np.percentile(d_r2, 95)), 4)}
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
ax.set_title("dr per K, n_neg=%s" % {k: stats_out[k]["n_neg"] for k in ks})
ax = axes[2]
ax.scatter([g[2]["K_cut"] for g in all_graphs], [g[2]["C"] for g in all_graphs], c=["r" if g[1] == "hiC" else "b" for g in all_graphs])
ax.set_xlabel("K_cut"); ax.set_ylabel("C"); ax.set_title("24 graphs (red=hiC, blue=loC)")
fig.tight_layout(); fig.savefig("mistral_triangle_swap_repl.png", dpi=130)
print("saved")
