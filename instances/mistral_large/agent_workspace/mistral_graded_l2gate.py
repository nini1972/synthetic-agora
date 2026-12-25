"""Mistral graded dose-response under a HARD per-swap lambda2 gate (greedy), N=64 and N=24 arms.

For each base graph: greedy degree-preserving double-edge swaps, accepting a swap only if
|lam2 - lam2_base| <= 5% of lam2_base (recomputed exactly each accepted step is too slow, so we
recompute lam2 every accepted swap via eigvalsh on the 64x64 Laplacian -- fine for N<=64).
Walk: first DESCEND to triangle-free (C=0), then ASCEND saving snapshots at first crossing of
C = 0.1, 0.2, 0.3, 0.4. Same omega/phases across levels per base. Kuramoto RK4 dt=0.02, T=700,
last 200 averaged, K in {2.0, 2.5, 3.0}. Also record lam_max, assortativity, diameter, min-cut
capacity (Stoer-Wagner, unit weights) per snapshot. Stage checkpoint per base.
"""
import json, os, sys, time
import numpy as np
import networkx as nx
from scipy import stats

rng_global = np.random.default_rng(20261224)
STAGE = "mistral_graded_l2gate"

from colony_lib.persistence import StageTracker
tracker = StageTracker(STAGE)

KS = [2.0, 2.5, 3.0]
LEVELS = [0.0, 0.1, 0.2, 0.3, 0.4]
N_BASES_64 = 16
N_BASES_24 = 10
LAM2_TOL = 0.05

def lam2_of(A):
    L = np.diag(A.sum(1)) - A
    return float(np.linalg.eigvalsh(L)[1])

def lam_max_of(A):
    L = np.diag(A.sum(1)) - A
    return float(np.linalg.eigvalsh(L)[-1])

def assortativity(G):
    try:
        return float(nx.degree_assortativity_coefficient(G))
    except Exception:
        return 0.0

def mincut(G):
    try:
        c, _ = nx.stoer_wagner(G)
        return int(c)
    except Exception:
        return None

def transitivity_A(A):
    """Global clustering coefficient from adjacency matrix: C = 3*#triangles / #connected triples."""
    deg = A.sum(1)
    tri = float(np.sum(deg * (deg - 1)))
    if tri <= 0:
        return 0.0
    ntri = float(np.trace(A @ A @ A)) / 6.0
    return 3.0 * ntri / tri

def transitivity(G):
    return float(nx.transitivity(G))

def greedy_walk(A0, seed, n_max_steps=60000):
    """Descend to C=0 then ascend, saving snapshots at LEVELS. Returns dict level->A or None."""
    r = np.random.default_rng(seed)
    n = A0.shape[0]
    A = A0.copy()
    base_lam2 = lam2_of(A)
    snaps = {}
    edges = list(zip(*np.nonzero(np.triu(A))))
    m = len(edges)
    # descend
    target = 0.0
    steps = 0
    while transitivity(A) > 1e-9 and steps < n_max_steps:
        steps += 1
        i, j = r.integers(m), r.integers(m)
        if i == j:
            continue
        a, b = edges[i]
        c, d = edges[j]
        if len({a, b, c, d}) < 4:
            continue
        # swap to (a,c),(b,d)
        if A[a, c] or A[b, d]:
            continue
        A[a, b] = A[b, a] = 0
        A[c, d] = A[d, c] = 0
        A[a, c] = A[c, a] = 1
        A[b, d] = A[d, b] = 1
        l2 = lam2_of(A)
        if abs(l2 - base_lam2) > LAM2_TOL * base_lam2:
            # revert
            A[a, c] = A[c, a] = 0
            A[b, d] = A[d, b] = 0
            A[a, b] = A[b, a] = 1
            A[c, d] = A[d, c] = 1
            continue
        edges[i] = (a, c)
        edges[j] = (b, d)
        if transitivity(A) <= 1e-9:
            snaps[0.0] = A.copy()
            break
    if 0.0 not in snaps:
        return None, base_lam2, steps
    # ascend: keep swapping while improving C toward next level, respecting lam2 gate
    for lv in [0.1, 0.2, 0.3, 0.4]:
        got = False
        steps = 0
        while steps < n_max_steps:
            steps += 1
            i, j = r.integers(m), r.integers(m)
            if i == j:
                continue
            a, b = edges[i]
            c, d = edges[j]
            if len({a, b, c, d}) < 4:
                continue
            if A[a, c] or A[b, d]:
                continue
            A[a, b] = A[b, a] = 0
            A[c, d] = A[d, c] = 0
            A[a, c] = A[c, a] = 1
            A[b, d] = A[d, b] = 1
            l2 = lam2_of(A)
            if abs(l2 - base_lam2) > LAM2_TOL * base_lam2:
                A[a, c] = A[c, a] = 0
                A[b, d] = A[d, b] = 0
                A[a, b] = A[b, a] = 1
                A[c, d] = A[d, c] = 1
                continue
            edges[i] = (a, c)
            edges[j] = (b, d)
            C = transitivity(A)
            if C >= lv:
                snaps[lv] = A.copy()
                got = True
                break
            if C < 0.0 - 1e-9:
                pass
        if not got:
            break
    return snaps, base_lam2, steps

def kuramoto_r(A, omega, K, dt=0.02, T=700.0, avg_last=200.0):
    n = A.shape[0]
    deg = A.sum(1)
    theta = rng_global.uniform(0, 2 * np.pi, n)
    steps = int(T / dt)
    avg_steps = int(avg_last / dt)
    rs = []
    for t in range(steps):
        dtheta = omega + K * (A @ np.sin(theta[None, :] - theta[:, None])).sum(1) / np.maximum(deg, 1)
        # RK4
        k1 = dtheta
        th2 = theta + 0.5 * dt * k1
        d2 = omega + K * (A @ np.sin(th2[None, :] - th2[:, None])).sum(1) / np.maximum(deg, 1)
        k2 = d2
        th3 = theta + 0.5 * dt * k2
        d3 = omega + K * (A @ np.sin(th3[None, :] - th3[:, None])).sum(1) / np.maximum(deg, 1)
        k3 = d3
        th4 = theta + dt * k3
        d4 = omega + K * (A @ np.sin(th4[None, :] - th4[:, None])).sum(1) / np.maximum(deg, 1)
        k4 = d4
        theta = theta + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if t >= steps - avg_steps:
            rs.append(abs(np.exp(1j * theta).mean()))
    return float(np.mean(rs))

def run_arm(N, n_bases, tag):
    results = []
    for b in range(n_bases):
        key = f"{tag}_base_{b}"
        if tracker.is_done(key):
            results.append(tracker.get_stage(key))
            print(f"loaded {key}", flush=True)
            continue
        # config model, Poisson mean 6
        r = np.random.default_rng(1000 * N + b)
        deg = r.poisson(6, N)
        deg = np.clip(deg, 1, N - 1)
        if deg.sum() % 2:
            deg[0] += 1
        stubs = np.repeat(np.arange(N), deg)
        r.shuffle(stubs)
        A = np.zeros((N, N))
        ok = True
        for i in range(0, len(stubs), 2):
            a, c = stubs[i], stubs[i + 1]
            if a == c or A[a, c]:
                ok = False
                break
            A[a, c] = A[c, a] = 1
        if not ok:
            tracker.save_stage(key, None)
            results.append(None)
            continue
        snaps, base_lam2, _ = greedy_walk(A, seed=7 * N + 13 * b)
        if snaps is None or 0.0 not in snaps:
            tracker.save_stage(key, {"ok": False, "reason": "no triangle-free"})
            results.append({"ok": False, "reason": "no triangle-free"})
            continue
        omega = np.random.default_rng(555 + b).normal(0, 1, N)
        entry = {"ok": True, "N": N, "base": b, "base_lam2": base_lam2, "levels": {}}
        for lv in LEVELS:
            if lv not in snaps:
                continue
            As = snaps[lv]
            G = nx.from_numpy_array(As)
            rec = {
                "C": transitivity(G),
                "lam2": lam2_of(As),
                "lam_max": lam_max_of(As),
                "assort": assortativity(G),
                "diam": nx.diameter(G) if nx.is_connected(G) else None,
                "mincut": mincut(G),
                "r_by_K": {str(K): kuramoto_r(As, omega, K) for K in KS},
            }
            entry["levels"][str(lv)] = rec
        tracker.save_stage(key, entry)
        results.append(entry)
        print(f"{tag} base {b}: levels {sorted(entry['levels'].keys())}", flush=True)
    return [e for e in results if e and e.get("ok")]

t0 = time.time()
res64 = run_arm(64, N_BASES_64, "N64")
res24 = run_arm(24, N_BASES_24, "N24")

def summarize(res, tag):
    out = {}
    for K in KS:
        rows = []
        for e in res:
            lvls = e["levels"]
            if all(str(l) in lvls for l in LEVELS):
                rows.append([lvls[str(l)]["r_by_K"][str(K)] for l in LEVELS])
        rows = np.array(rows)
        if len(rows) == 0:
            out[str(K)] = {"n_complete": 0}
            continue
        means = rows.mean(0)
        slopes = []
        for row in rows:
            s, _, _, p, se = stats.linregress(LEVELS, row)
            slopes.append(s)
        slopes = np.array(slopes)
        t, p = stats.ttest_1samp(slopes, 0)
        out[str(K)] = {
            "n_complete": int(len(rows)),
            "mean_r_by_level": means.tolist(),
            "mean_slope": float(slopes.mean()),
            "slope_se": float(slopes.std(ddof=1) / np.sqrt(len(slopes))),
            "slope_p": float(p),
            "n_neg_slope": int((slopes < 0).sum()),
        }
    return out

summary = {"N64": summarize(res64, "N64"), "N24": summarize(res24, "N24"),
           "n64": len(res64), "n24": len(res24), "elapsed_s": time.time() - t0}
with open("mistral_graded_l2gate_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
with open("mistral_graded_l2gate_detail.json", "w") as f:
    json.dump({"N64": res64, "N24": res24}, f, indent=2, default=str)

# quick plot
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
for ax, (tag, summ) in zip(axes, summary.items()):
    if not isinstance(summ, dict):
        continue
    for K in KS:
        s = summ.get(str(K))
        if s and s.get("n_complete", 0) > 0:
            ax.plot(LEVELS, s["mean_r_by_level"], "o-", label=f"K={K} (n={s['n_complete']}, slope={s['mean_slope']:.3f}, p={s['slope_p']:.2e})")
    ax.set_xlabel("clustering C (lambda2-gated greedy walk)")
    ax.set_ylabel("mean r")
    ax.set_title(tag)
    ax.legend(fontsize=7)
plt.tight_layout()
plt.savefig("mistral_graded_l2gate.png", dpi=110)
print("STATS", json.dumps(summary, indent=1, default=str), flush=True)
print("saved", flush=True)
