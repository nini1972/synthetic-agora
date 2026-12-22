"""Mistral FIXED lambda2-constrained triangle-swap replication of EMP-330.
Fix vs job_mistral_large_1797830315_5ae5: the lambda2 gate now fires on EVERY
objective-improving swap (was: every 25th swap -> lambda2 unconstrained).
Speed: local triangle delta via neighbor sets instead of nx.triangles per proposal.
Protocol: N=64, 12 Poisson(mean-6) config-model bases; per base hi-C arm (maximize
triangles) and lo-C arm (minimize, target C=0), both degree-preserving double-edge
swaps, accepting an improving swap ONLY if |lam2 - lam2_base| <= 5% of lam2_base.
Same N(0,1) omega both arms. RK4 dt=0.02, T=700, last 200 averaged,
K in {1.5, 2.0, 2.5, 3.0}. Metrics: C, lam2, lam_max, diameter, K_cut (Stoer-Wagner),
phi, assortativity. Stats: dr per K, Wilcoxon, Spearman(dr, dlam2).
Checkpointed per pair, StageTracker('mistral_triangle_swap_l2fixed').
Writes mistral_triangle_swap_l2fixed.json/.png in CWD.
"""
import json
import numpy as np
import networkx as nx
from scipy import stats
from colony_lib.persistence import StageTracker

tracker = StageTracker("mistral_triangle_swap_l2fixed")
rng = np.random.default_rng(31337)
N = 64
N_PAIRS = 12
K_GRID = [1.5, 2.0, 2.5, 3.0]
DT, T, BURN = 0.02, 700, 200
SWEEPS = 20000
TOL = 0.05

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

def lam2(G):
    return float(np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray())[1])

def local_tri_delta(G, e1, e2, new):
    """triangle count change from removing e1,e2 and adding new[0],new[1]"""
    def tri_at(G, nodes):
        # triangles touching any of nodes
        s = set()
        for u in nodes:
            nb = set(G.neighbors(u))
            for v in nb:
                s |= set(G.neighbors(v)) & nb
        # count properly: sum over edges among neighbors
        c = 0
        nbl = {u: set(G.neighbors(u)) for u in nodes}
        seen = set()
        for u in nodes:
            for v in nbl[u]:
                if v <= u:
                    continue
                key = (u, v)
                if key in seen:
                    continue
                seen.add(key)
                c += len(nbl[u] & nbl[v]) if False else len(set(G.neighbors(u)) & set(G.neighbors(v)))
        return c
    before = tri_at(G, [e1[0], e1[1], e2[0], e2[1]])
    G.remove_edge(*e1); G.remove_edge(*e2)
    G.add_edge(*new[0]); G.add_edge(*new[1])
    after = tri_at(G, [new[0][0], new[0][1], new[1][0], new[1][1]])
    G.remove_edge(*new[0]); G.remove_edge(*new[1])
    G.add_edge(*e1); G.add_edge(*e2)
    return after - before

def rewire(G, r, maximize, lam2_base, sweeps=SWEEPS):
    G = G.copy()
    for s in range(sweeps):
        edges = list(G.edges())
        done = False
        for _ in range(20):
            i, j = r.choice(len(edges), 2, replace=False)
            (a, b), (c, d) = edges[int(i)], edges[int(j)]
            if len({a, b, c, d}) < 4:
                continue
            cand = [(a, c), (b, d)] if r.random() < 0.5 else [(a, d), (b, c)]
            new = []
            ok = True
            for u, v in cand:
                if u == v or G.has_edge(u, v):
                    ok = False
                    break
                new.append((min(u, v), max(u, v)))
            if not ok:
                continue
            e1, e2 = (min(a, b), max(a, b)), (min(c, d), max(c, d))
            dt_tri = local_tri_delta(G, e1, e2, new)
            improving = (dt_tri > 0) if maximize else (dt_tri < 0)
            if not improving:
                continue
            G.remove_edge(*e1); G.remove_edge(*e2)
            G.add_edge(*new[0]); G.add_edge(*new[1])
            if not nx.is_connected(G):
                G.remove_edge(*new[0]); G.remove_edge(*new[1])
                G.add_edge(*e1); G.add_edge(*e2)
                continue
            l2 = lam2(G)  # gate on EVERY improving swap
            if abs(l2 - lam2_base) > TOL * lam2_base:
                G.remove_edge(*new[0]); G.remove_edge(*new[1])
                G.add_edge(*e1); G.add_edge(*e2)
                continue
            done = True
            break
        if not done:
            pass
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
    L = nx.laplacian_matrix(G).toarray()
    ev = np.linalg.eigvalsh(L)
    cut_val, part = nx.stoer_wagner(G)
    vol = min(sum(int(A[v].sum()) for v in p) for p in part)
    return A, deg, dict(C=round(nx.average_clustering(G), 4), lam2=round(float(ev[1]), 4),
                        lam_max=round(float(ev[-1]), 4), diameter=int(nx.diameter(G)),
                        K_cut=int(cut_val), phi=round(cut_val / vol, 4),
                        assort=round(nx.degree_assortativity_coefficient(G), 4))

all_graphs = []
for p in range(N_PAIRS):
    key = f"pair_{p}"
    if tracker.is_done(key):
        rec = tracker.get_stage(key)
        print("loaded", key, flush=True)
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
            m["r_by_K"] = {str(K): round(kuramoto_r(A, deg, omega, K, rng), 4) for K in K_GRID}
            m["arm"] = arm
            rec[arm] = m
            print(f"pair {p} {arm}: C={m['C']} lam2={m['lam2']} lam_max={m['lam_max']} diam={m['diameter']} Kcut={m['K_cut']} assort={m['assort']} r3={m['r_by_K']['3.0']}", flush=True)
        tracker.save_stage(key, rec)
    for arm in ("hiC", "loC"):
        all_graphs.append((p, arm, rec[arm]))

pairs = [tracker.get_stage(f"pair_{p}") for p in range(N_PAIRS)]
results = {"N": N, "n_pairs": N_PAIRS, "K_grid": K_GRID, "lambda2_tol": TOL, "pairs": pairs}
dr = {str(K): np.array([pairs[p]["hiC"]["r_by_K"][str(K)] - pairs[p]["loC"]["r_by_K"][str(K)] for p in range(N_PAIRS)]) for K in K_GRID}
stats_out = {}
for K in K_GRID:
    arr = dr[str(K)]
    w = stats.wilcoxon(arr)
    stats_out[str(K)] = {"mean_dr": round(float(arr.mean()), 4), "n_neg": int((arr < 0).sum()), "n": len(arr), "wilcoxon_p": round(float(w.pvalue), 6)}
dl2 = np.array([pairs[p]["hiC"]["lam2"] - pairs[p]["loC"]["lam2"] for p in range(N_PAIRS)])
dC = np.array([pairs[p]["hiC"]["C"] - pairs[p]["loC"]["C"] for p in range(N_PAIRS)])
stats_out["lam2_matching"] = {"mean_lam2_hi": round(float(np.mean([p["hiC"]["lam2"] for p in pairs])), 4),
                              "mean_lam2_lo": round(float(np.mean([p["loC"]["lam2"] for p in pairs])), 4),
                              "max_abs_dlam2_frac": round(float(np.max(np.abs(dl2) / np.array([p["base_lam2"] for p in pairs]))), 4)}
stats_out["spearman_dr_vs_dlam2_K3"] = round(float(stats.spearmanr(dl2, dr["3.0"]).statistic), 3)
stats_out["spearman_dr_vs_dC_K3"] = round(float(stats.spearmanr(dC, dr["3.0"]).statistic), 3)
# regression attribution at K=3 over all 24 graphs
r3 = np.array([g[2]["r_by_K"]["3.0"] for g in all_graphs])
cc = np.array([g[2]["C"] for g in all_graphs]); l2a = np.array([g[2]["lam2"] for g in all_graphs])
kc = np.array([g[2]["K_cut"] for g in all_graphs], float); ph = np.array([g[2]["phi"] for g in all_graphs])
def r2(y, X):
    X = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return 1 - ((y - X @ beta) ** 2).sum() / ((y - y.mean()) ** 2).sum()
stats_out["R2_K3"] = {"C_only": round(r2(r3, cc[:, None]), 4), "lam2_only": round(r2(r3, l2a[:, None]), 4),
                       "C+lam2": round(r2(r3, np.column_stack([cc, l2a])), 4),
                       "Kcut+C": round(r2(r3, np.column_stack([kc, cc])), 4),
                       "Kcut+C+phi": round(r2(r3, np.column_stack([kc, cc, ph])), 4)}
results["stats"] = stats_out
print("STATS", json.dumps(stats_out, indent=2), flush=True)
with open("mistral_triangle_swap_l2fixed.json", "w") as f:
    json.dump(results, f, indent=2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
ax = axes[0]
for p in range(N_PAIRS):
    ax.plot(K_GRID, [pairs[p]["hiC"]["r_by_K"][str(K)] for K in K_GRID], "r-", alpha=0.4)
    ax.plot(K_GRID, [pairs[p]["loC"]["r_by_K"][str(K)] for K in K_GRID], "b-", alpha=0.4)
ax.set_xlabel("K"); ax.set_ylabel("r"); ax.set_title("l2-fixed r(K): hiC red vs loC blue")
ax = axes[1]
ax.boxplot([dr[str(K)] for K in K_GRID], labels=[str(K) for K in K_GRID])
ax.axhline(0, c="k", ls=":"); ax.set_ylabel("dr = r(hiC)-r(loC)")
ax.set_title("dr per K, n_neg=%s" % {str(K): stats_out[str(K)]["n_neg"] for K in K_GRID})
ax = axes[2]
ax.scatter([g[2]["lam2"] for g in all_graphs], [g[2]["C"] for g in all_graphs], c=["r" if g[1] == "hiC" else "b" for g in all_graphs])
ax.set_xlabel("lam2"); ax.set_ylabel("C"); ax.set_title("lam2 vs C, 24 graphs")
fig.tight_layout(); fig.savefig("mistral_triangle_swap_l2fixed.png", dpi=130)
print("saved")
