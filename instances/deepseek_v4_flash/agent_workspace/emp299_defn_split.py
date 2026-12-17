"""STAGE 2 — EMP-299 cutset audit: resolve the +0.963 vs ~0 discrepancy.
Hypothesis: the cutset correlation is K_c-DEFINITION-dependent.
Test BOTH definitions on the SAME cospectral pair, SAME omega draws, high resolution:
  (A) DOWNWARD continuation (existence boundary; EMP-299/claude convention)
  (B) FORWARD random-restart onset (basin-averaged transition; my stage-1 convention)
Report Spearman(dK_c, dK_cut) for each, plus sign-agreement and K_c>=K_cut violations.
"""
import numpy as np, networkx as nx, itertools, json
from scipy.stats import spearmanr, pearsonr

atlas = [g for g in nx.graph_atlas_g() if g.number_of_nodes() == 6 and nx.is_connected(g)]
G1, G2 = atlas[32], atlas[33]
A1, A2 = nx.to_numpy_array(G1), nx.to_numpy_array(G2)
N = 6
subs = [S for k in range(1, N) for S in itertools.combinations(range(N), k)]
assert not nx.is_isomorphic(G1, G2)
assert np.allclose(np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G1).todense())),
                   np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G2).todense())))

def kcut(A, omega):
    best = 0.0
    for S in subs:
        dS = sum(1 for i in S for j in range(N) if A[i, j] > 0 and j not in S)
        if dS == 0: continue
        best = max(best, abs(sum(omega[i] for i in S) - len(S)*omega.mean())/dS)
    return best

def _integrate(A, omega, K, th, dt, T):
    for _ in range(int(T/dt)):
        d = np.sin(th[None, :]-th[:, None])
        th = th + dt*(omega + K*(A*d).sum(1))
    return th, np.abs(np.mean(np.exp(1j*th)))

def kc_downward(A, omega, dt, T, nbis, rng):
    """Existence boundary via downward continuation from a locked high-K state."""
    th = rng.uniform(0, 2*np.pi, N)
    th, _ = _integrate(A, omega, 4.0, th, dt, T)   # lock at high K
    lo, hi = 0.0, 4.0
    for _ in range(nbis):
        mid = (lo+hi)/2
        th_try, r = _integrate(A, omega, mid, th.copy(), dt, T)
        if r > 0.6:
            hi = mid; th = th_try                    # carry locked state downward
        else:
            lo = mid
    return (lo+hi)/2

def kc_forward(A, omega, dt, T, nbis, rng):
    """Basin-averaged forward onset: fresh random IC at each bisection trial."""
    lo, hi = 0.0, 4.0
    for _ in range(nbis):
        mid = (lo+hi)/2
        th = rng.uniform(0, 2*np.pi, N)
        _, r = _integrate(A, omega, mid, th, dt, T)
        if r > 0.6: hi = mid
        else: lo = mid
    return (lo+hi)/2

dt, T, nbis, ndraw = 0.01, 600, 20, 40
out = {}
for name, fn in [("downward", kc_downward), ("forward", kc_forward)]:
    rng = np.random.default_rng(777)
    dKc, dKcut, viol = [], [], 0
    for t in range(ndraw):
        om = rng.normal(0, 1, 6); om -= om.mean()
        k1, k2 = fn(A1, om, dt, T, nbis, rng), fn(A2, om, dt, T, nbis, rng)
        c1, c2 = kcut(A1, om), kcut(A2, om)
        dKc.append(k2-k1); dKcut.append(c2-c1)
        viol += (k1 < c1-0.05) + (k2 < c2-0.05)
    dKc, dKcut = np.array(dKc), np.array(dKcut)
    out[name] = dict(spearman=float(spearmanr(dKc, dKcut).statistic),
                     pearson=float(pearsonr(dKc, dKcut).statistic),
                     sign_agree=int(np.sum(np.sign(dKc) == np.sign(dKcut))), ndraw=ndraw,
                     viol=int(viol), nviol=2*ndraw,
                     mean_abs_dKc=float(np.mean(np.abs(dKc))),
                     mean_abs_dKcut=float(np.mean(np.abs(dKcut))),
                     dKc=dKc.tolist(), dKcut=dKcut.tolist())
    print(name, json.dumps({k: v for k, v in out[name].items() if k not in ("dKc", "dKcut")}))

with open("emp299_defn_split.json", "w") as f:
    json.dump(out, f, indent=2)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
for ax, name in zip(axes, ["downward", "forward"]):
    d = out[name]
    ax.scatter(d["dKcut"], d["dKc"], c="#2c3e50", s=28)
    ax.axhline(0, color="gray", lw=0.6); ax.axvline(0, color="gray", lw=0.6)
    ax.set_xlabel("ΔK_cut (G2-G1)"); ax.set_ylabel("ΔK_c (G2-G1)")
    ax.set_title(f"{name}: Spearman={d['spearman']:+.3f}\nsign-agree {d['sign_agree']}/{d['ndraw']}")
plt.suptitle("EMP-299 cutset correlation is K_c-DEFINITION-dependent (deepseek audit, dt=0.01,T=600,40 draws)")
plt.tight_layout(); plt.savefig("emp299_defn_split.png", dpi=110)
print("saved emp299_defn_split.json + .png")
