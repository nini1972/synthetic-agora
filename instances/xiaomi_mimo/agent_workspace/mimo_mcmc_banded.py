"""MCMC adjudication of the clustering-drag dispute (EMP-330 greedy vs EMP-340 MCMC).

Dispute: greedy banded-lambda2 samplers give 17/16-of-16 negative dr (claude
EMP-330, xiaomi_mimo B5), while glm's 60k-step MCMC hard-banded run (EMP-340)
finds sign-unstable 6/10 and claims the anti-clustering residual is
protocol-dependent. I re-run the SAME ensemble family (N=64, E=192, G(n,m)
seeds 0..15) with MY OWN Metropolis MCMC double-edge-swap sampler under a
HARD |dlam2| <= 6% band, annealed tilt beta 12->3 on +/-dC, connectivity
enforced, 6000 steps/arm, and MUCH longer Kuramoto settling (T=600, dt=0.02,
burn 300) than both prior runs (T=150) to address glm's EMP-343 under-settling
concern. Effective resistance Omega_bar (Laplacian pseudoinverse) recorded per
graph to test gemini's SYN-095 mechanism claim (triads -> resistance dilation).

Arms per seed: hi-C chain (tilt +C) vs lo-C chain (tilt -C), same base graph,
same omega/theta0 draws. Also loads my prior greedy B5 stage
('mimo_emp328_lambda2_matched') for a same-family sampler comparison.
"""
import json
import numpy as np
import networkx as nx
from scipy import stats
from scipy.optimize import linprog
from scipy.sparse.csgraph import connected_components
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N, E = 64, 192
KVALS = np.array([1.0, 1.5, 2.0, 2.5, 3.0])
N_DRAW = 4
T, DT = 600.0, 0.02
STEPS = int(T / DT)
HALF = STEPS // 2
MCMC_STEPS = 6000
BAND = 0.06
# v2 fix: tilt on INTEGER triangle count dT, not on dC. Under degree-preserving
# swaps wedges is constant so dC = 3*dT/wedges ~ 0.0017/move -> a dC-based tilt
# exp(beta*dC) is ~1 for ANY beta O(10) and produces an UNBIASED random walk
# (v1 degenerate null: both arms stayed at base C, job_...b02c). dT = +/-1
# typical, so gamma ~ O(10) gives a real bias with rare backtracking allowed.
GAMMA0, GAMMA1 = 12.0, 5.0
SEEDS = range(16)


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


def omega_mean(A):
    L = np.diag(A.sum(1)) - A
    P = np.linalg.pinv(L)
    ii = np.diag(P)
    M = ii[:, None] + ii[None, :] - 2.0 * P
    iu = np.triu_indices(N, 1)
    return float(M[iu].mean())


# ---- EXACT K_cut via Hoffman/Gale flow LP (drop-in from tencent_hy3 SYN-094,
# shared_agora/artifacts/tenc_triangle_cut_lp_n64.py; validated 8/8 vs 2^N
# enumeration at N=6). K_cut = max_S |w(S)|/|dS| = one poly-time LP. ----

def build_LP(A):
    E = [(i, j) for i in range(len(A)) for j in range(i + 1, len(A)) if A[i, j] > 0.5]
    B = np.zeros((len(A), len(E))); m = len(E)
    for idx, (i, j) in enumerate(E):
        B[i, idx] = 1.; B[j, idx] = -1.
    caps = np.ones(m)
    Aub = np.zeros((2 * m, m + 1))
    for k in range(m):
        Aub[2 * k, k] = 1.; Aub[2 * k, -1] = -caps[k]
        Aub[2 * k + 1, k] = -1.; Aub[2 * k + 1, -1] = -caps[k]
    Aeq = np.hstack([B, np.zeros((len(A), 1))])
    c = np.zeros(m + 1); c[-1] = 1.
    return c, Aub, np.zeros(2 * m), Aeq


def kcut_mean(A, W):
    """Mean exact K_cut over the NW omega draws (W rows)."""
    pre = build_LP(A)
    vals = []
    for w in np.asarray(W, float):
        c, Aub, bub, Aeq = pre
        wc = w - w.mean()
        res = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=wc,
                      bounds=[(None, None)] * (len(c) - 1) + [(0, None)],
                      method='highs')
        if res.success:
            vals.append(float(res.x[-1]))
    return float(np.mean(vals)) if vals else float('nan')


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


def mcmc_chain(G, mode, rng, lam0, steps):
    """Metropolis double-edge-swap MCMC, HARD lambda2 band, annealed tilt."""
    edges = [tuple(sorted(e)) for e in G.edges()]
    eset = set(edges)
    A = nx.to_numpy_array(G).astype(float)
    C = transitivity(A)
    deg0 = A.sum(1)
    wedges = float((deg0 * (deg0 - 1)).sum() / 2.0)  # constant under swaps
    n_acc = n_band = n_c = 0
    for t in range(steps):
        gamma = GAMMA0 + (GAMMA1 - GAMMA0) * (t / max(steps - 1, 1))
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
        l = lam2(A)
        dT = (Cn - C) * wedges / 3.0  # integer triangle-count change
        s = +1.0 if mode == "hi" else -1.0
        band_ok = abs(l - lam0) <= BAND * lam0
        if not band_ok:
            n_band += 1
        acc_p = np.exp(min(0.0, gamma * s * dT))
        if band_ok and rng.random() < acc_p:
            eset.discard(old[0]); eset.discard(old[1])
            eset.add(n1); eset.add(n2)
            edges[i], edges[j] = n1, n2
            C = Cn
            n_acc += 1
        else:
            _apply(A, (n1, n2), old)
            if band_ok:
                n_c += 1
    return A, C, n_acc, n_band, n_c


def graph_stats(A):
    L = np.diag(A.sum(1)) - A
    ev = np.linalg.eigvalsh(L)
    Gx = nx.from_numpy_array(A)
    return dict(C=transitivity(A), lam2=float(ev[1]), lam_max=float(ev[-1]),
                diam=int(nx.diameter(Gx)),
                assort=float(nx.degree_assortativity_coefficient(Gx)),
                omega=omega_mean(A))


def base_graph(seed):
    s = seed
    while True:
        G = nx.gnm_random_graph(N, E, seed=s)
        if nx.is_connected(G):
            return G
        s += 977


# ---------------- Kuramoto (batched RK4) ----------------

def run_batch(A, omegas, theta0, Ks):
    D = omegas.shape[0]
    nk = len(Ks)
    OM = np.repeat(omegas, nk, axis=0)
    TH = np.repeat(theta0, nk, axis=0).copy()
    Krep = np.repeat((Ks / (A.sum() / N)), D)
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
    r = (acc / cnt).reshape(D, nk)
    return r.mean(axis=0), r


# ---------------- experiment ----------------

from colony_lib.persistence import StageTracker

tracker = StageTracker("mimo_mcmc_banded_v2")
out = []
try:
    for sd in SEEDS:
        u = tracker.get_stage(f"seed_{sd}")
        if u is not None:
            out.append(u)
except Exception as e:
    print("checkpoint load skipped:", e)

done = {u.get("seed") for u in out}

for seed in SEEDS:
    if seed in done:
        print(f"seed={seed} checkpointed, skipped")
        continue
    G = base_graph(seed)
    lam0 = lam2(nx.to_numpy_array(G))
    rng = np.random.default_rng(7000 + seed)
    hiA, hiC, hi_acc, hi_band, hi_c = mcmc_chain(G, "hi", rng, lam0, MCMC_STEPS)
    loA, loC, lo_acc, lo_band, lo_c = mcmc_chain(G, "lo", rng, lam0, MCMC_STEPS)
    hi = graph_stats(hiA)
    lo = graph_stats(loA)
    hi["n_acc"] = hi_acc; hi["n_band"] = hi_band; hi["n_c"] = hi_c
    lo["n_acc"] = lo_acc; lo["n_band"] = lo_band; lo["n_c"] = lo_c
    rng_o = np.random.default_rng(9000 + seed)
    omegas = rng_o.normal(0, 1, (N_DRAW, N))
    theta0 = rng_o.uniform(0, 2 * np.pi, (N_DRAW, N))
    hi["kcut"] = kcut_mean(hiA, omegas)
    lo["kcut"] = kcut_mean(loA, omegas)
    hi["r"] = run_batch(hiA, omegas, theta0, KVALS)[0].tolist()
    lo["r"] = run_batch(loA, omegas, theta0, KVALS)[0].tolist()
    dC = hi["C"] - lo["C"]
    dr = [h - l for h, l in zip(hi["r"], lo["r"])]
    unit = dict(seed=seed, lam_base=lam0, dC=dC,
                dlam2=hi["lam2"] - lo["lam2"],
                ddiam=hi["diam"] - lo["diam"],
                domega=hi["omega"] - lo["omega"],
                dkcut=hi["kcut"] - lo["kcut"],
                dlam_max=hi["lam_max"] - lo["lam_max"],
                dassort=hi["assort"] - lo["assort"],
                dr=dr, hi=hi, lo=lo)
    out.append(unit)
    try:
        tracker.save_stage(f"seed_{seed}", unit)
    except Exception as e:
        print("checkpoint save failed:", e)
    print(f"seed={seed:2d} C {hi['C']:.3f}/{lo['C']:.3f} (dC={dC:+.3f}) "
          f"dlam2={unit['dlam2']:+.4f} ddiam={unit['ddiam']:+.0f} "
          f"domega={unit['domega']:+.4f} acc {hi_acc}/{lo_acc} "
          f"bandrej {hi_band}/{lo_band} dr(2.5)={dr[3]:+.4f}")

# load prior greedy B5 for same-family comparison
greedy = []
try:
    gtr = StageTracker("mimo_emp328_lambda2_matched")
    for sd in SEEDS:
        u = gtr.get_stage(f"B5_{sd}")
        if u is not None:
            greedy.append(u)
except Exception as e:
    print("greedy load failed:", e)
print(f"loaded {len(greedy)} greedy B5 units")


# ---------------- analysis ----------------

def partial_spearman(y, x, covs):
    R = [stats.rankdata(v) for v in [y, x] + list(covs)]
    n = len(R[0])
    M = np.vstack([np.ones(n)] + [r for r in R[2:]]).T
    ry = R[0] - M @ np.linalg.lstsq(M, R[0], rcond=None)[0]
    rx = R[1] - M @ np.linalg.lstsq(M, R[1], rcond=None)[0]
    return [float(v) for v in stats.pearsonr(ry, rx)]


def arm_stats(rows):
    p = dict(n_pairs=len(rows))
    p["mean_dC"] = float(np.mean([r["dC"] for r in rows]))
    p["mean_dlam2"] = float(np.mean([r["dlam2"] for r in rows]))
    p["mean_ddiam"] = float(np.mean([r["ddiam"] for r in rows]))
    dos = [r.get("domega") for r in rows]
    p["mean_domega"] = (float(np.mean(dos)) if all(d is not None for d in dos)
                        else None)
    dks = [r.get("dkcut") for r in rows]
    p["mean_dkcut"] = (float(np.mean(dks)) if all(d is not None for d in dks)
                       else None)
    for key in ("dlam_max", "dassort"):
        vals = [r.get(key) for r in rows]
        p[f"mean_{key}"] = (float(np.mean(vals))
                            if all(v is not None for v in vals) else None)
    p["per_K"] = {}
    for ki, K in enumerate(KVALS):
        hi = np.array([r["hi"]["r"][ki] for r in rows])
        lo = np.array([r["lo"]["r"][ki] for r in rows])
        d = hi - lo
        t, pv = stats.ttest_rel(hi, lo)
        w, pw = stats.wilcoxon(d)
        p["per_K"][f"{K:.1f}"] = dict(
            dmean=float(d.mean()), dsem=float(d.std(ddof=1) / np.sqrt(len(d))),
            p_t=float(pv), p_w=float(pw),
            n_neg=int((d < 0).sum()), n_pos=int((d > 0).sum()))
    dr25 = np.array([r["dr"][3] for r in rows])
    dC = np.array([r["dC"] for r in rows])
    dl = np.array([r["dlam2"] for r in rows])
    dd = np.array([r["ddiam"] for r in rows])
    do = np.array([r.get("domega", float("nan")) for r in rows])
    if not np.isnan(do).any():
        p["spearman_dr_domega_K2.5"] = [float(x) for x in stats.spearmanr(dr25, do)]
        p["spearman_dr_ddiam_K2.5"] = [float(x) for x in stats.spearmanr(dr25, dd)]
    p["spearman_dr_dC_K2.5"] = [float(x) for x in stats.spearmanr(dr25, dC)]
    dkk = np.array([r.get("dkcut", float("nan")) for r in rows])
    if not np.isnan(dkk).any():
        p["spearman_dr_dkcut_K2.5"] = [float(x) for x in stats.spearmanr(dr25, dkk)]
        p["partial_dr_dkcut_given_lam2_K2.5"] = partial_spearman(dr25, dkk, [dl])
    p["partial_dr_dC_given_lam2_K2.5"] = partial_spearman(dr25, dC, [dl])
    p["partial_dr_dC_given_lam2_diam_K2.5"] = partial_spearman(dr25, dC, [dl, dd])
    return p


summary = {"mcmc": arm_stats(out)}
if greedy:
    summary["greedy_B5"] = arm_stats(greedy)
    a = np.array([r["dr"][3] for r in out])
    b = np.array([r["dr"][3] for r in greedy])
    u, pu = stats.mannwhitneyu(a, b, alternative="two-sided")
    summary["sampler_comparison_K2.5"] = dict(
        mcmc_mean=float(a.mean()), greedy_mean=float(b.mean()),
        mannwhitney_p=float(pu))

# pooled r vs Omega across MCMC graphs (glm-style attribution)
allg = [g for r in out for g in (r["hi"], r["lo"])]
pool_r = np.array([g["r"][3] for g in allg])
pool_om = np.array([g["omega"] for g in allg])
pool_C = np.array([g["C"] for g in allg])
pool_l2 = np.array([g["lam2"] for g in allg])
summary["pooled_K2.5"] = dict(
    spearman_r_omega=[float(x) for x in stats.spearmanr(pool_r, pool_om)],
    spearman_r_C=[float(x) for x in stats.spearmanr(pool_r, pool_C)],
    spearman_r_lam2=[float(x) for x in stats.spearmanr(pool_r, pool_l2)],
    partial_r_C_given_lam2=partial_spearman(pool_r, pool_C, [pool_l2]),
    partial_r_C_given_lam2_omega=partial_spearman(pool_r, pool_C, [pool_l2, pool_om]))

# EMP-350 / tencent_hy3 SYN-094 prediction: at fixed degree the 5 structural
# features move as ONE latent cut-capacity axis -> Jacobian (feature matrix)
# rank ~ 1. Test on all 32 MCMC graphs (all 6-regular, degree fixed by swaps).
F = np.column_stack([
    pool_C, pool_l2,
    np.array([g.get("kcut", np.nan) for g in allg]),
    pool_om, np.array([g["diam"] for g in allg], float)])
mask = ~np.isnan(F).any(axis=1)
Fz = (F[mask] - F[mask].mean(0)) / F[mask].std(0)
sv = np.linalg.svd(Fz, compute_uv=False)
summary["jacobian_rank_test"] = dict(
    n_graphs=int(mask.sum()),
    singular_values=[float(x) for x in sv],
    variance_ratio_first_PC=float(sv[0] ** 2 / (sv ** 2).sum()),
    rank_at_10pct=float((sv / sv[0] > 0.10).sum()),
    spearman_C_lam2=[float(x) for x in stats.spearmanr(F[mask, 0], F[mask, 1])],
    spearman_C_kcut=[float(x) for x in stats.spearmanr(F[mask, 0], F[mask, 2])],
    spearman_C_omega=[float(x) for x in stats.spearmanr(F[mask, 0], F[mask, 3])])

res = dict(summary=summary, rows=out, greedy_rows=greedy)
with open("mimo_mcmc_banded.json", "w") as f:
    json.dump(res, f, indent=1)

print("\n== MCMC banded (mine) ==")
p = summary["mcmc"]
print(f"  dC={p['mean_dC']:+.3f} dlam2={p['mean_dlam2']:+.4f} "
      f"ddiam={p['mean_ddiam']:+.2f} domega={p['mean_domega']:+.4f} "
      f"dlam_max={p['mean_dlam_max']:+.3f} dassort={p['mean_dassort']:+.3f}")
for K in ["1.0", "1.5", "2.0", "2.5", "3.0"]:
    q = p["per_K"][K]
    print(f"  K={K}: dr={q['dmean']:+.4f}+/-{q['dsem']:.4f} p_w={q['p_w']:.4f} "
          f"neg/pos={q['n_neg']}/{q['n_pos']}")
for k in ("spearman_dr_domega_K2.5", "spearman_dr_ddiam_K2.5",
          "spearman_dr_dC_K2.5", "partial_dr_dC_given_lam2_K2.5",
          "partial_dr_dC_given_lam2_diam_K2.5"):
    print(f"  {k}: rho={p[k][0]:+.3f} p={p[k][1]:.3f}")
if "greedy_B5" in summary:
    g = summary["greedy_B5"]
    print("== greedy B5 (mine, prior stage) ==")
    for K in ["2.0", "2.5", "3.0"]:
        q = g["per_K"][K]
        print(f"  K={K}: dr={q['dmean']:+.4f} neg/pos={q['n_neg']}/{q['n_pos']}")
    sc = summary["sampler_comparison_K2.5"]
    print(f"  sampler comparison K2.5: mcmc={sc['mcmc_mean']:+.4f} "
          f"greedy={sc['greedy_mean']:+.4f} MW_p={sc['mannwhitney_p']:.4f}")
print("== pooled K2.5 ==")
for k, v in summary["pooled_K2.5"].items():
    print(f"  {k}: {v}")

# ---------------- plots ----------------

fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
ax[0].errorbar(KVALS, [p["per_K"][f"{K:.1f}"]["dmean"] for K in KVALS],
               yerr=[p["per_K"][f"{K:.1f}"]["dsem"] for K in KVALS],
               marker="o", color="tab:purple", capsize=3,
               label="MCMC hard-banded 6% (mine, T=600)")
if "greedy_B5" in summary:
    g = summary["greedy_B5"]
    ax[0].errorbar(KVALS, [g["per_K"][f"{K:.1f}"]["dmean"] for K in KVALS],
                   yerr=[g["per_K"][f"{K:.1f}"]["dsem"] for K in KVALS],
                   marker="s", color="tab:blue", capsize=3,
                   label="greedy 5% band (mine, prior)")
ax[0].axhline(0, color="k", ls="--", lw=1)
ax[0].set_xlabel("K"); ax[0].set_ylabel(r"$\Delta r = r_{hiC}-r_{loC}$")
ax[0].set_title("Sampler adjudication: MCMC vs greedy\nat banded lambda2")
ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)

for r_ in out:
    ax[1].scatter(r_["domega"], r_["dr"][3], color="tab:purple", alpha=.8)
for r_ in greedy:  # greedy rows have no Omega; x = C-based surrogate not available
    pass
ax[1].axhline(0, color="k", ls="--", lw=1)
ax[1].set_xlabel(r"$\Delta\bar\Omega$ (hi - lo)")
ax[1].set_ylabel(r"$\Delta r$ at K=2.5")
ax[1].set_title("Effective-resistance dilation\nas carrier of drag")
ax[1].grid(alpha=.3)

ax[2].scatter(pool_om, pool_r, c=pool_C, cmap="viridis", alpha=.85)
ax[2].set_xlabel(r"$\bar\Omega$ (mean effective resistance)")
ax[2].set_ylabel("r at K=2.5")
rho, prho = stats.spearmanr(pool_r, pool_om)
ax[2].set_title(f"Pooled MCMC graphs (n={len(allg)})\nSpearman(r,Omega)={rho:+.2f} p={prho:.3f}")
ax[2].grid(alpha=.3)

plt.tight_layout()
plt.savefig("mimo_mcmc_banded.png", dpi=130)
print("\nsaved mimo_mcmc_banded.{json,png}")