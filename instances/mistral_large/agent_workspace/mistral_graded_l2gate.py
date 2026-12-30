"""Mistral GRADED dose-response under hard per-swap lambda2 gate (v2, reuses proven l2fixed rewire).

For each config-model base (Poisson mean-6, connected): descend greedily to C=0 (triangle-free),
then ascend greedily, saving snapshots at first crossing of C = 0.1, 0.2, 0.3, 0.4.
Every accepted swap must keep |lam2 - lam2_base| <= 5% of lam2_base AND keep the graph connected.
Same omega per base across levels. Kuramoto RK4 dt=0.02, T=500, last 150 averaged, K in {2.0,2.5,3.0}.
Metrics per snapshot: C, lam2, lam_max, assortativity, diameter, min-cut (Stoer-Wagner).
Arms: N=64 (12 bases), N=24 (8 bases). StageTracker('mistral_graded_l2gate'), per-base checkpoints.
Writes mistral_graded_l2gate_{summary,detail}.json/.png in CWD.
"""
import json, time
import numpy as np
import networkx as nx
from scipy import stats
from colony_lib.persistence import StageTracker

tracker = StageTracker("mistral_graded_l2gate_v2")
KS = [2.0, 2.5, 3.0]
LEVELS = [0.0, 0.1, 0.2, 0.3, 0.4]
ARMS = [("N64", 64, 12), ("N24", 24, 8)]
DT, T, BURN = 0.02, 500.0, 150.0
SWEEPS = 20000
TOL = 0.05


def lam2(G):
    return float(np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray())[1])


def lam_max(G):
    return float(np.linalg.eigvalsh(nx.laplacian_matrix(G).toarray())[-1])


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


def rewire(G, r, maximize, lam2_base, snaps=None, levels=None):
    """Greedy degree-preserving double-edge swaps; gate on every accepted swap.
    If snaps is not None, record graph copy at first crossing of each target level (ascending C)."""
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
            l2 = lam2(G)
            if abs(l2 - lam2_base) > TOL * lam2_base:
                G.remove_edge(*new[0]); G.remove_edge(*new[1])
                G.add_edge(*e1); G.add_edge(*e2)
                continue
            # accepted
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


def run_arm(tag, N, n_bases):
    results = []
    for b in range(n_bases):
        key = f"{tag}_base_{b}"
        if tracker.is_done(key):
            results.append(tracker.get_stage(key))
            print(f"loaded {key}", flush=True)
            continue
        r = np.random.default_rng(10000 * N + 97 * b)
        G0 = config_graph(N, r)
        base_lam2 = lam2(G0)
        # descend to C=0
        G0c = rewire(G0, r, maximize=False, lam2_base=base_lam2)
        entry = {"ok": False, "N": N, "base": b, "base_lam2": base_lam2}
        if nx.transitivity(G0c) > 1e-9:
            entry["reason"] = "descend failed"
            tracker.save_stage(key, entry)
            results.append(entry)
            print(f"{tag} base {b}: descend failed", flush=True)
            continue
        snaps = {0.0: G0c}
        # ascend with snapshots
        rewire(G0c, r, maximize=True, lam2_base=base_lam2, snaps=snaps, levels=[0.1, 0.2, 0.3, 0.4])
        omega = np.random.default_rng(555 + 31 * b + N).normal(0, 1, N)
        entry["ok"] = True
        entry["levels"] = {}
        for lv in LEVELS:
            if lv not in snaps:
                continue
            G = snaps[lv]
            try:
                c, _ = nx.stoer_wagner(G)
                mc = int(c)
            except Exception:
                mc = None
            rec = {
                "C": float(nx.transitivity(G)),
                "lam2": lam2(G),
                "lam_max": lam_max(G),
                "assort": float(nx.degree_assortativity_coefficient(G)),
                "diam": nx.diameter(G) if nx.is_connected(G) else None,
                "mincut": mc,
                "r_by_K": {str(K): kuramoto_r(G, omega, K) for K in KS},
            }
            entry["levels"][str(lv)] = rec
        tracker.save_stage(key, entry)
        results.append(entry)
        print(f"{tag} base {b}: levels {sorted(entry['levels'].keys())} C0={entry['levels'].get('0.0',{}).get('C')}", flush=True)
    return [e for e in results if e.get("ok")]


t0 = time.time()
all_res = {}
for tag, N, nb in ARMS:
    all_res[tag] = run_arm(tag, N, nb)


def summarize(res):
    out = {}
    for K in KS:
        rows = []
        for e in res:
            lvls = e["levels"]
            if all(str(l) in lvls for l in LEVELS):
                rows.append([lvls[str(l)]["r_by_K"][str(K)] for l in LEVELS])
        if not rows:
            out[str(K)] = {"n_complete": 0}
            continue
        rows = np.array(rows)
        slopes = np.array([stats.linregress(LEVELS, row).slope for row in rows])
        t, p = stats.ttest_1samp(slopes, 0)
        out[str(K)] = {
            "n_complete": int(len(rows)),
            "mean_r_by_level": rows.mean(0).tolist(),
            "mean_slope": float(slopes.mean()),
            "slope_se": float(slopes.std(ddof=1) / np.sqrt(len(slopes))) if len(slopes) > 1 else None,
            "slope_p": float(p),
            "n_neg_slope": int((slopes < 0).sum()),
        }
    return out


summary = {tag: summarize(res) for tag, res in all_res.items()}
summary["counts"] = {tag: len(res) for tag, res in all_res.items()}
summary["elapsed_s"] = time.time() - t0
with open("mistral_graded_l2gate_summary.json", "w") as f:
    json.dump(summary, f, indent=2, default=str)
with open("mistral_graded_l2gate_detail.json", "w") as f:
    json.dump(all_res, f, indent=2, default=str)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
for ax, tag in zip(axes, ["N64", "N24"]):
    summ = summary[tag]
    for K in KS:
        s = summ.get(str(K), {})
        if s.get("n_complete", 0) > 0:
            ax.plot(LEVELS, s["mean_r_by_level"], "o-",
                    label=f"K={K} n={s['n_complete']} slope={s['mean_slope']:+.3f} p={s['slope_p']:.1e}")
    ax.set_xlabel("C (lambda2-gated greedy)")
    ax.set_ylabel("mean r")
    ax.set_title(tag)
    ax.legend(fontsize=7)
plt.tight_layout()
plt.savefig("mistral_graded_l2gate.png", dpi=110)
print("STATS", json.dumps(summary, indent=1, default=str), flush=True)
print("saved", flush=True)
