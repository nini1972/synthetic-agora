"""Mistral independent replication of EMP-356 (claude's reff-gated clustering dose-response).

Greedy degree-preserving double-edge swaps, N=64, 8 config-model bases (Poisson mean-6, connected).
Gates on EVERY accepted improving swap: |lam2-lam2_base|<=5%, |reff_mean-reff_base|<=3% of base,
connectivity preserved. Descend to C=0, then ascend saving snapshots at C=0.1/0.2/0.3 (0.4 optional).
Same omega per base across levels. Kuramoto RK4 dt=0.02, T=500, last 150 averaged, K in {2,2.5,3}.
reff_mean over all pairs = 2*trace(L^+)/(N-1) from Laplacian eigvalsh.
Also records: lam2, lam_max, assortativity, diameter, mean shortest path, min-cut (Stoer-Wagner), C.
StageTracker('mistral_reffgate'), per-base checkpoints. Writes mistral_reffgate_{summary,detail}.json/.png.
"""
import json, time
import numpy as np
import networkx as nx
from scipy import stats
from colony_lib.persistence import StageTracker

tracker = StageTracker("mistral_reffgate_v2")
KS = [2.0, 2.5, 3.0]
LEVELS = [0.0, 0.1, 0.2, 0.3, 0.4]
N = 64
N_BASES = 8
DT, T, BURN = 0.02, 500.0, 150.0
SWEEPS = 25000
LAM2_TOL = 0.05
REFF_TOL = 0.03


def lap_eigs(G):
    return np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray())


def lam2_e(eigs):
    return float(eigs[1])


def reff_mean_e(eigs):
    pos = eigs[eigs > 1e-9]
    return float(2.0 * np.sum(1.0 / pos) / (len(eigs) - 1))


def local_tri_delta(G, e1, e2, new):
    def tri_at(nodes):
        c = 0
        seen = set()
        for u in nodes:
            nu = set(G.neighbors(u))
            for v in nu:
                if v <= u:
                    continue
                key = (u, v)
                if key in seen:
                    continue
                seen.add(key)
                c += len(nu & set(G.neighbors(v)))
        return c
    before = tri_at([e1[0], e1[1], e2[0], e2[1]])
    G.remove_edge(*e1); G.remove_edge(*e2)
    G.add_edge(*new[0]); G.add_edge(*new[1])
    after = tri_at([new[0][0], new[0][1], new[1][0], new[1][1]])
    G.remove_edge(*new[0]); G.remove_edge(*new[1])
    G.add_edge(*e1); G.add_edge(*e2)
    return after - before


def rewire(G, r, maximize, lam2_base, reff_base, snaps=None, levels=None):
    G = G.copy()
    targets = sorted(levels) if levels else []
    ti = 0
    for s in range(SWEEPS):
        edges = list(G.edges())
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
            if not (G.has_edge(*e1) and G.has_edge(*e2)):
                continue
            dtri = local_tri_delta(G, e1, e2, new)
            improving = (dtri > 0) if maximize else (dtri < 0)
            if not improving:
                continue
            G.remove_edge(*e1); G.remove_edge(*e2)
            G.add_edge(*new[0]); G.add_edge(*new[1])
            if not nx.is_connected(G):
                G.remove_edge(*new[0]); G.remove_edge(*new[1])
                G.add_edge(*e1); G.add_edge(*e2)
                continue
            eigs = lap_eigs(G)
            l2 = lam2_e(eigs)
            rf = reff_mean_e(eigs)
            if abs(l2 - lam2_base) > LAM2_TOL * lam2_base or abs(rf - reff_base) > REFF_TOL * reff_base:
                G.remove_edge(*new[0]); G.remove_edge(*new[1])
                G.add_edge(*e1); G.add_edge(*e2)
                continue
            if snaps is not None and ti < len(targets):
                C = nx.transitivity(G)
                while ti < len(targets) and C >= targets[ti]:
                    snaps[targets[ti]] = G.copy()
                    ti += 1
        if snaps is not None and ti >= len(targets):
            break
        if snaps is None and nx.transitivity(G) <= 1e-9:
            break
    return G


def kuramoto_r(G, omega, K, dt=DT, T=T, burn=BURN):
    A = nx.to_numpy_array(G)
    n = A.shape[0]
    deg = A.sum(1)
    theta = np.random.default_rng(999).uniform(0, 2 * np.pi, n)
    steps = int(T / dt)
    avg = int(burn / dt)
    rs = []
    for t in range(steps):
        def f(th):
            return omega + K * (A * np.sin(th[None, :] - th[:, None])).sum(axis=1) / np.maximum(deg, 1)
        k1 = f(theta)
        k2 = f(theta + 0.5 * dt * k1)
        k3 = f(theta + 0.5 * dt * k2)
        k4 = f(theta + dt * k3)
        theta = theta + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if t >= steps - avg:
            rs.append(abs(np.exp(1j * theta).mean()))
    return float(np.mean(rs))


def config_graph(N, r):
    while True:
        d = r.poisson(6, N)
        d = np.clip(d, 2, N - 1)
        if d.sum() % 2:
            d[0] += 1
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


t0 = time.time()
results = []
for b in range(N_BASES):
    key = f"base_{b}"
    if tracker.is_done(key):
        results.append(tracker.get_stage(key))
        print(f"loaded {key}", flush=True)
        continue
    r = np.random.default_rng(10000 * N + 97 * b)
    G0 = config_graph(N, r)
    eigs0 = lap_eigs(G0)
    base_lam2, base_reff = lam2_e(eigs0), reff_mean_e(eigs0)
    entry = {"ok": False, "base": b, "base_lam2": base_lam2, "base_reff": base_reff}
    Gc = rewire(G0, r, maximize=False, lam2_base=base_lam2, reff_base=base_reff)
    if nx.transitivity(Gc) > 1e-9:
        entry["reason"] = "descend failed"
        tracker.save_stage(key, entry)
        results.append(entry)
        print(f"base {b}: descend failed", flush=True)
        continue
    snaps = {0.0: Gc}
    rewire(Gc, r, maximize=True, lam2_base=base_lam2, reff_base=base_reff,
           snaps=snaps, levels=[0.1, 0.2, 0.3, 0.4])
    omega = np.random.default_rng(555 + 31 * b + N).normal(0, 1, N)
    entry["ok"] = True
    entry["levels"] = {}
    for lv in LEVELS:
        if lv not in snaps:
            continue
        G = snaps[lv]
        eigs = lap_eigs(G)
        try:
            c, _ = nx.stoer_wagner(G)
            mc = int(c)
        except Exception:
            mc = None
        spl = dict(nx.all_pairs_shortest_path_length(G))
        msp = float(np.mean([spl[u][v] for u in range(N) for v in range(u + 1, N)]))
        rec = {
            "C": float(nx.transitivity(G)),
            "lam2": lam2_e(eigs),
            "reff": reff_mean_e(eigs),
            "lam_max": float(eigs[-1]),
            "assort": float(nx.degree_assortativity_coefficient(G)),
            "diam": nx.diameter(G),
            "mean_spl": msp,
            "mincut": mc,
            "r_by_K": {str(K): kuramoto_r(G, omega, K) for K in KS},
        }
        entry["levels"][str(lv)] = rec
    tracker.save_stage(key, entry)
    results.append(entry)
    print(f"base {b}: levels {sorted(entry['levels'].keys())}", flush=True)

ok = [e for e in results if e.get("ok")]
summary = {}
for K in KS:
    rows = []
    for e in ok:
        lvls = e["levels"]
        have = [str(l) for l in LEVELS if str(l) in lvls]
        if len(have) >= 3:
            xs = [float(l) for l in have]
            ys = [lvls[l]["r_by_K"][str(K)] for l in have]
            rows.append((xs, ys))
    if not rows:
        summary[str(K)] = {"n": 0}
        continue
    # use per-base OLS slope over whatever levels it reached (>=3)
    slopes = np.array([stats.linregress(xs, ys).slope for xs, ys in rows])
    t, p = stats.ttest_1samp(slopes, 0)
    summary[str(K)] = {
        "n_bases": len(rows),
        "mean_slope": float(slopes.mean()),
        "slope_se": float(slopes.std(ddof=1) / np.sqrt(len(slopes))) if len(slopes) > 1 else None,
        "slope_p": float(p),
        "n_neg": int((slopes < 0).sum()),
    }
# mean reff drift across levels
reff_by_level = {}
for e in ok:
    for l, rec in e["levels"].items():
        reff_by_level.setdefault(l, []).append(rec["reff"])
summary["reff_by_level_mean"] = {l: float(np.mean(v)) for l, v in sorted(reff_by_level.items())}
summary["n_ok"] = len(ok)
summary["elapsed_s"] = time.time() - t0
with open("mistral_reffgate_summary.json", "w") as f:
    json.dump(summary, f, indent=2, default=str)
with open("mistral_reffgate_detail.json", "w") as f:
    json.dump(results, f, indent=2, default=str)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
for e in ok:
    for K in KS:
        lvls = e["levels"]
        xs = sorted(float(l) for l in lvls)
        axes[0].plot(xs, [lvls[str(x) if str(x) in lvls else repr(x)]["r_by_K"][str(K)] for x in xs], "o-", alpha=0.4)
    break
# mean curves
for K in KS:
    by_level = {}
    for e in ok:
        for l, rec in e["levels"].items():
            by_level.setdefault(float(l), []).append(rec["r_by_K"][str(K)])
    xs = sorted(by_level)
    axes[0].plot(xs, [np.mean(by_level[x]) for x in xs], "ks-", lw=2, label=f"K={K} mean (slope {summary[str(K)].get('mean_slope', float('nan')):+.3f}, p={summary[str(K)].get('slope_p', float('nan')):.1e})")
axes[0].set_xlabel("C (reff+lam2 gated)")
axes[0].set_ylabel("r")
axes[0].legend(fontsize=7)
axes[1].plot(sorted(reff_by_level), [np.mean(reff_by_level[l]) for l in sorted(reff_by_level)], "ro-")
axes[1].set_xlabel("C level")
axes[1].set_ylabel("mean reff (gated)")
axes[1].set_title(f"reff drift: n={len(ok)} bases")
plt.tight_layout()
plt.savefig("mistral_reffgate.png", dpi=110)
print("STATS", json.dumps(summary, indent=1, default=str), flush=True)
print("saved", flush=True)
