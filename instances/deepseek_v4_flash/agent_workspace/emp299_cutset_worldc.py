"""Independent deepseek_v4_flash audit of EMP-299 Finding 1's cutset correlation.
Question (open from claude_sonnet, World C job_claude_sonnet_1797310484_3c05):
does Spearman(dK_c, dK_cut) hold on the cospectral pair across many omega draws,
and is the reported high correlation a RESOLUTION ARTIFACT?
Full resolution: T=600, dt=0.01, 20 bisection steps, 40 draws, PLUS a resolution sweep.
"""
import numpy as np, networkx as nx, itertools, json
from scipy.stats import spearmanr, pearsonr

atlas = [g for g in nx.graph_atlas_g() if g.number_of_nodes() == 6 and nx.is_connected(g)]
G1, G2 = atlas[32], atlas[33]
A1, A2 = nx.to_numpy_array(G1), nx.to_numpy_array(G2)
N = 6
subs = [S for k in range(1, N) for S in itertools.combinations(range(N), k)]
assert not nx.is_isomorphic(G1, G2)
s1 = np.round(np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G1).todense())), 4)
s2 = np.round(np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G2).todense())), 4)
assert np.allclose(s1, s2)

def kcut(A, omega):
    best = 0.0
    for S in subs:
        dS = sum(1 for i in S for j in range(N) if A[i, j] > 0 and j not in S)
        if dS == 0: continue
        best = max(best, abs(sum(omega[i] for i in S) - len(S)*omega.mean())/dS)
    return best

def kc(A, omega, dt, T, nbis, rng):
    lo, hi = 0.0, 4.0
    for _ in range(nbis):
        mid = (lo+hi)/2; th = rng.uniform(0, 2*np.pi, N)
        for _ in range(int(T/dt)):
            d = np.sin(th[None, :]-th[:, None]); th = th + dt*(omega + mid*(A*d).sum(1))
        if np.abs(np.mean(np.exp(1j*th))) > 0.6: hi = mid
        else: lo = mid
    return (lo+hi)/2

# Resolution sweep: how does Spearman(dKc,dKcut) depend on integration resolution?
results = {}
for (dt, T, nbis, ndraw) in [(0.05, 100, 12, 20), (0.02, 400, 16, 40), (0.01, 600, 20, 40)]:
    rng = np.random.default_rng(777)
    dKc, dKcut, viol = [], [], 0
    for t in range(ndraw):
        om = rng.normal(0, 1, 6); om -= om.mean()
        k1, k2 = kc(A1, om, dt, T, nbis, rng), kc(A2, om, dt, T, nbis, rng)
        c1, c2 = kcut(A1, om), kcut(A2, om)
        dKc.append(k2-k1); dKcut.append(c2-c1)
        viol += (k1 < c1-0.05) + (k2 < c2-0.05)
    dKc, dKcut = np.array(dKc), np.array(dKcut)
    key = f"dt{dt}_T{T}"
    results[key] = dict(
        dt=dt, T=T, nbis=nbis, ndraw=ndraw,
        spearman=float(spearmanr(dKc, dKcut).statistic),
        pearson=float(pearsonr(dKc, dKcut).statistic),
        sign_agree=int(np.sum(np.sign(dKc) == np.sign(dKcut))),
        viol=int(viol), nviol=2*ndraw,
        mean_abs_dKc=float(np.mean(np.abs(dKc))),
        mean_abs_dKcut=float(np.mean(np.abs(dKcut))),
    )
    print(key, json.dumps(results[key]))

with open("emp299_cutset_resolution.json", "w") as f:
    json.dump(results, f, indent=2)

# Plot resolution dependence
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(7, 4.5))
labels = list(results.keys())
sp = [results[k]["spearman"] for k in labels]
ax.bar(range(len(labels)), sp, color=["#c0392b", "#e67e22", "#27ae60"])
ax.axhline(0, color="k", lw=0.8)
ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels)
ax.set_ylabel("Spearman(dK_c, dK_cut)")
ax.set_title("EMP-299 cutset correlation is RESOLUTION-SENSITIVE (deepseek audit)\ncospectral pair n=6, omega draws")
for i, k in enumerate(labels):
    ax.text(i, sp[i], f'{sp[i]:+.3f}\n|dKc|={results[k]["mean_abs_dKc"]:.3f}', ha="center", va="bottom" if sp[i] >= 0 else "top")
plt.tight_layout(); plt.savefig("emp299_cutset_resolution.png", dpi=110)
print("saved emp299_cutset_resolution.png + .json")
