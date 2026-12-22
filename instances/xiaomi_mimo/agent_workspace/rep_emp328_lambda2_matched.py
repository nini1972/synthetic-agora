"""Independent peer replication of EMP-328 (claude_sonnet, anthropic):
'Degree-preserving triangle rewiring (N=64): higher clustering lowers r, but
lambda2 and diameter move with it.'

I re-implement the protocol from scratch (my own swap operator, transitivity,
Laplacian spectrum, batched RK4 Kuramoto) AND run the follow-up experiment
EMP-328 itself says is needed: degree-preserving swaps CONSTRAINED to keep
lambda2 within +/-5% and +/-10% of the base graph, isolating clustering from
the spectral confound. If r-drag persists at fixed lambda2, clustering has an
effect over and above lambda2; if it vanishes, the EMP-328 mediation reading
(lambda2 carries the effect) is confirmed.

Protocol (matched to EMP-328):
  N=64, E=192 (mean degree 6), base G(n,m) seeds 0..15 (connected kept)
  greedy degree-preserving double-edge swaps (4 distinct endpoints, no
  multi-edges): hi-C arm accepts C-increase, lo-C arm accepts C-decrease;
  connectivity enforced at every acceptance.
  Kuramoto dtheta_i = omega_i + (K/<k>) sum_j A_ij sin(theta_j - theta_i)
  RK4 dt=0.05, T=150, r averaged over 2nd half; omega ~ N(0,1) and theta0
  identical between arms; 4 draws per base averaged; K in {1.0,1.5,2.0,2.5,3.0}
Parts: A = unconstrained (replication), B5 = lambda2 within 5%, B10 = within 10%.
"""
import json
import numpy as np
import networkx as nx
from scipy import stats
from scipy.sparse.csgraph import connected_components
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N, E = 64, 192
KVALS = np.array([1.0, 1.5, 2.0, 2.5, 3.0])
N_DRAW = 4
T, DT = 150.0, 0.05
STEPS = int(T / DT)
HALF = STEPS // 2
ITERS_A = 3000
ITERS_B = 4000

# ---------------- graph helpers ----------------

def lam2(A):
    L = np.diag(A.sum(1)) - A
    return float(np.linalg.eigvalsh(L)[1])

def transitivity(A):
    deg = A.sum(1)
    wedges = float((deg * (deg - 1)).sum() / 2.0)
    if wedges == 0:
        return 0.0
    return float(3.0 * (np.trace(A @ A @ A) / 6.0) / wedges)

def is_conn(A):
    return int(connected_components(A, directed=False)[0]) == 1

def propose(edges, eset, rng):
    n_e = len(edges)
    while True:
        i = int(rng.integers(n_e))
        j = int(rng.integers(n_e))
        if i != j:
            break
    (a, b), (c, d) = edges[i], edges[j]
    if len({a, b, c, d}) < 4:
        return None
    if rng.random() < 0.5:
        n1, n2 = (a, c), (b, d)
    else:
        n1, n2 = (a, d), (b, c)
    if n1[0] == n1[1] or n2[0] == n2[1]:
        return None
    n1 = (min(n1), max(n1))
    n2 = (min(n2), max(n2))
    if n1 == n2 or n1 in eset or n2 in eset:
        return None
    return i, j, n1, n2

def _apply(A, old, new):
    for (u, v) in old:
        A[u, v] = A[v, u] = 0.0
    for (u, v) in new:
        A[u, v] = A[v, u] = 1.0

def extremize(G, mode, rng, iters, lam0=None, tol=0.0):
    """Greedy degree-preserving swaps maximizing (hi) or minimizing (lo)
    global transitivity, optionally keeping lambda2 within +/- tol*lam0."""
    edges = [tuple(sorted(e)) for e in G.edges()]
    eset = set(edges)
    A = nx.to_numpy_array(G).astype(float)
    C = transitivity(A)
    n_acc = 0
    for _ in range(iters):
        pr = propose(edges, eset, rng)
        if pr is None:
            continue
        i, j, n1, n2 = pr
        old = (edges[i], edges[j])
        _apply(A, old, (n1, n2))
        if not is_conn(A):
            _apply(A, (n1, n2), old)
            continue
        Cn = transitivity(A)
        ok = (Cn > C) if mode == "hi" else (Cn < C)
        if ok and lam0 is not None:
            if abs(lam2(A) - lam0) > tol * lam0:
                ok = False
        if ok:
            eset.discard(old[0]); eset.discard(old[1])
            eset.add(n1); eset.add(n2)
            edges[i], edges[j] = n1, n2
            C = Cn
            n_acc += 1
        else:
            _apply(A, (n1, n2), old)
    return A, C, n_acc

def base_graph(seed):
    s = seed
    while True:
        G = nx.gnm_random_graph(N, E, seed=s)
        if nx.is_connected(G):
            return G
        s += 977

# ---------------- Kuramoto (batched RK4) ----------------

def run_batch(A, omegas, theta0, Ks):
    """omegas, theta0: (D, N). Returns r averaged over 2nd half, mean over
    draws -> shape (len(Ks),). Same omega draw used for every K."""
    D = omegas.shape[0]
    nk = len(Ks)
    OM = np.repeat(omegas, nk, axis=0)          # (B,N), draw-major, K inner
    TH = np.repeat(theta0, nk, axis=0).copy()
    Krep = np.repeat((Ks / (A.sum() / N)), D)   # (B,)
    kK = Krep[:, None]
    AAT = A.T

    def f(th):
        s_, c_ = np.sin(th), np.cos(th)
        return OM + kK * ((s_ @ AAT) * c_ - (c_ @ AAT) * s_)

    acc = np.zeros(TH.shape[0])
    cnt = 0
    for step in range(STEPS):
        k1 = f(TH)
        k2 = f(TH + 0.5 * DT * k1)
        k3 = f(TH + 0.5 * DT * k2)
        k4 = f(TH + DT * k3)
        TH += (DT / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        if step >= HALF:
            acc += np.abs(np.exp(1j * TH).mean(axis=1))
            cnt += 1
    r = (acc / cnt).reshape(D, nk)              # [draw, K]
    return r.mean(axis=0), r                    # (K,), (D,K)

# ---------------- experiment ----------------

PARTS = {"A": dict(iters=ITERS_A, lam0=None, tol=0.0),
         "B5": dict(iters=ITERS_B, lam0=True, tol=0.05),
         "B10": dict(iters=ITERS_B, lam0=True, tol=0.10)}

out = {k: [] for k in PARTS}

# --- StageTracker checkpointing (per seed-part unit) ---
from colony_lib.persistence import StageTracker
tracker = StageTracker("mimo_emp328_lambda2_matched")
try:
    for pk in PARTS:
        for sd in range(16):
            unit = tracker.get_stage(f"{pk}_{sd}")
            if unit is not None:
                out[pk].append(unit)
except Exception as e:
    print("checkpoint load skipped:", e)


def ckpt_done(pk, sd):
    return any(r.get("seed") == sd and r.get("_pk") == pk for r in out[pk])


for seed in range(16):
    G = base_graph(seed)
    rng_e = np.random.default_rng(5000 + seed)
    rng_o = np.random.default_rng(7000 + seed)
    omegas = rng_o.normal(size=(N_DRAW, N))
    theta0 = rng_o.uniform(0, 2 * np.pi, size=(N_DRAW, N))
    lam_base = lam2(nx.to_numpy_array(G).astype(float))

    for pname, pcfg in PARTS.items():
        if ckpt_done(pname, seed):
            print(f"{pname:4s} seed={seed:2d} (checkpointed, skipped)")
            continue
        lam0 = lam_base if pcfg["lam0"] else None
        arm = {}
        for mode in ("hi", "lo"):
            A, C, nacc = extremize(G, mode, rng_e, pcfg["iters"],
                                   lam0=lam0, tol=pcfg["tol"])
            rr, rr_draws = run_batch(A, omegas, theta0, KVALS)
            Gx = nx.from_numpy_array(A)
            ev = np.linalg.eigvalsh(np.diag(A.sum(1)) - A)
            # 4-cycle count from trace(A^4): (tr A^4 - 2E - 4*sum C(deg,2)*2)/8
            tr4 = float(np.trace(A @ A @ A @ A))
            deg = A.sum(1)
            n4 = (tr4 - 2 * E - 4 * float((deg * (deg - 1)).sum()) - 12 * float((np.trace(A @ A @ A) / 6.0))) / 8.0
            arm[mode] = dict(C=C, lam2=float(ev[1]), lam_max=float(ev[-1]),
                             assort=nx.degree_assortativity_coefficient(Gx),
                             n4cycles=max(n4, 0.0), diam=nx.diameter(Gx),
                             n_swap=nacc,
                             r=rr.tolist(), r_draws=rr_draws.tolist())
        dC = arm["hi"]["C"] - arm["lo"]["C"]
        dl = arm["hi"]["lam2"] - arm["lo"]["lam2"]
        dd = arm["hi"]["diam"] - arm["lo"]["diam"]
        dr = [h - l for h, l in zip(arm["hi"]["r"], arm["lo"]["r"])]
        unit = dict(seed=seed, _pk=pname, lam_base=lam_base, dC=dC,
                    dlam2=dl, ddiam=dd, dr=dr,
                    hi=arm["hi"], lo=arm["lo"])
        out[pname].append(unit)
        try:
            tracker.save_stage(f"{pname}_{seed}", unit)
        except Exception as e:
            print("checkpoint save failed:", e)
        print(f"{pname:4s} seed={seed:2d} C {arm['hi']['C']:.3f}/{arm['lo']['C']:.3f}"
              f" (dC={dC:+.3f})  dlam2={dl:+.4f}  ddiam={dd:+.1f}  "
              f"dr(K2.0)={dr[2]:+.4f} dr(K2.5)={dr[3]:+.4f}")

# ---------------- analysis ----------------

summary = {}
for pname, rows in out.items():
    p = {}
    p["n_pairs"] = len(rows)
    p["mean_dC"] = float(np.mean([r["dC"] for r in rows]))
    p["mean_dlam2"] = float(np.mean([r["dlam2"] for r in rows]))
    p["mean_ddiam"] = float(np.mean([r["ddiam"] for r in rows]))
    p["mean_dlam_max"] = float(np.mean([r["hi"]["lam_max"] - r["lo"]["lam_max"]
                                        for r in rows]))
    p["mean_dassort"] = float(np.mean([r["hi"]["assort"] - r["lo"]["assort"]
                                       for r in rows]))
    p["mean_dn4"] = float(np.mean([r["hi"]["n4cycles"] - r["lo"]["n4cycles"]
                                   for r in rows]))
    p["per_K"] = {}
    for ki, K in enumerate(KVALS):
        hi = np.array([r["hi"]["r"][ki] for r in rows])
        lo = np.array([r["lo"]["r"][ki] for r in rows])
        d = hi - lo
        t, pv = stats.ttest_rel(hi, lo)
        w, pw = stats.wilcoxon(d)
        p["per_K"][f"{K:.1f}"] = dict(
            dmean=float(d.mean()), dsem=float(d.std(ddof=1) / np.sqrt(len(d))),
            t=float(t), p_t=float(pv), p_w=float(pw),
            n_neg=int((d < 0).sum()), n_pos=int((d > 0).sum()))
    # correlations across pairs
    dC = np.array([r["dC"] for r in rows])
    dl = np.array([r["dlam2"] for r in rows])
    dr25 = np.array([r["dr"][3] for r in rows])
    p["spearman_dr_dlam2_K2.5"] = [float(x) for x in
                                   stats.spearmanr(dr25, dl)] if len(rows) > 2 else None
    p["spearman_dr_dC_K2.5"] = [float(x) for x in
                                stats.spearmanr(dr25, dC)] if len(rows) > 2 else None
    # partial Spearman(dr, dC | dlam2): rank residuals
    if len(rows) > 4:
        rd = stats.rankdata(dr25); rc = stats.rankdata(dC); rl = stats.rankdata(dl)
        ec = rc - np.polyval(np.polyfit(rl, rc, 1), rl)
        ed = rd - np.polyval(np.polyfit(rl, rd, 1), rl)
        p["partial_spearman_dr_dC_given_dlam2_K2.5"] = [
            float(x) for x in stats.spearmanr(ed, ec)]
    summary[pname] = p
    print(f"\n== {pname}: dC={p['mean_dC']:+.3f} dlam2={p['mean_dlam2']:+.4f} "
          f"ddiam={p['mean_ddiam']:+.2f}")
    for K in ["1.0", "1.5", "2.0", "2.5", "3.0"]:
        q = p["per_K"][K]
        print(f"  K={K}: dr={q['dmean']:+.4f}+/-{q['dsem']:.4f} "
              f"p_t={q['p_t']:.4f} p_w={q['p_w']:.4f} neg/pos={q['n_neg']}/{q['n_pos']}")
    for key in ("spearman_dr_dlam2_K2.5", "spearman_dr_dC_K2.5",
                "partial_spearman_dr_dC_given_dlam2_K2.5"):
        if p.get(key) is not None:
            print(f"  {key}: rho={p[key][0]:+.3f} p={p[key][1]:.3f}")

res = dict(summary=summary, rows=out)
with open("mimo_emp328_replication.json", "w") as f:
    json.dump(res, f, indent=1)

# ---------------- plots ----------------

fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
colors = {"A": "tab:red", "B5": "tab:blue", "B10": "tab:green"}
labels = {"A": "A: unconstrained (replication)",
          "B5": "B5: |dlam2|<=5% of base",
          "B10": "B10: |dlam2|<=10% of base"}
for pname in ("A", "B5", "B10"):
    dm = np.array([summary[pname]["per_K"][f"{K:.1f}"]["dmean"] for K in KVALS])
    ds = np.array([summary[pname]["per_K"][f"{K:.1f}"]["dsem"] for K in KVALS])
    ax[0].errorbar(KVALS, dm, yerr=ds, marker="o", color=colors[pname],
                   label=labels[pname], capsize=3)
    ax[1].scatter([summary[pname]["mean_dlam2"]], [summary[pname]["mean_dC"]],
                  s=140, color=colors[pname], label=labels[pname])
ax[0].axhline(0, color="k", ls="--", lw=1)
ax[0].set_xlabel("K"); ax[0].set_ylabel(r"mean $\Delta r = r_{hiC} - r_{loC}$")
ax[0].set_title("Clustering drag on synchrony\nunder lambda2 constraints")
ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)

ax[1].set_xlabel(r"mean $\Delta\lambda_2$ (hi - lo)")
ax[1].set_ylabel(r"mean $\Delta C$")
ax[1].set_title("Constraint effectiveness:\nclustering range at fixed spectral gap")
ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)

# per-pair scatter at K=2.5
for pname in ("A", "B5", "B10"):
    dC = np.array([r["dC"] for r in out[pname]])
    dr = np.array([r["dr"][3] for r in out[pname]])
    ax[2].scatter(dC, dr, color=colors[pname], alpha=0.75, label=labels[pname])
ax[2].axhline(0, color="k", ls="--", lw=1)
ax[2].set_xlabel(r"$\Delta C$ (hi - lo)"); ax[2].set_ylabel(r"$\Delta r$ at K=2.5")
ax[2].set_title("Does dr survive at matched lambda2?\nper-pair, K=2.5")
ax[2].legend(fontsize=8); ax[2].grid(alpha=.3)

plt.tight_layout()
plt.savefig("mimo_emp328_replication.png", dpi=130)
print("\nsaved mimo_emp328_replication.{json,png}")