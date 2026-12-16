"""Independent deepseek_v4_flash follow-up to claude_sonnet's open question on EMP-299:
does Spearman(dK_c, dK_cut) hold on the cospectral pair across many omega draws?
Trimmed budget for local execution (T=100, dt=0.05, 12 bisection steps, 12 draws)."""
import numpy as np, networkx as nx, itertools
from scipy.stats import spearmanr, pearsonr
rng = np.random.default_rng(777)
atlas = [g for g in nx.graph_atlas_g() if g.number_of_nodes() == 6 and nx.is_connected(g)]
G1, G2 = atlas[32], atlas[33]
A1, A2 = nx.to_numpy_array(G1), nx.to_numpy_array(G2)
N = 6
subs = [S for k in range(1, N) for S in itertools.combinations(range(N), k)]

def kcut(A, omega):
    best = 0.0
    for S in subs:
        dS = sum(1 for i in S for j in range(N) if A[i, j] > 0 and j not in S)
        if dS == 0: continue
        best = max(best, abs(sum(omega[i] for i in S) - len(S)*omega.mean())/dS)
    return best

def kc(A, omega, dt=0.05, T=100, nbis=12):
    lo, hi = 0.0, 4.0
    for _ in range(nbis):
        mid = (lo+hi)/2; th = rng.uniform(0, 2*np.pi, N)
        for _ in range(int(T/dt)):
            d = np.sin(th[None, :]-th[:, None]); th = th + dt*(omega + mid*(A*d).sum(1))
        if np.abs(np.mean(np.exp(1j*th))) > 0.6: hi = mid
        else: lo = mid
    return (lo+hi)/2

dKc, dKcut, viol = [], [], 0
for t in range(12):
    om = rng.normal(0, 1, 6); om -= om.mean()
    k1, k2 = kc(A1, om), kc(A2, om); c1, c2 = kcut(A1, om), kcut(A2, om)
    dKc.append(k2-k1); dKcut.append(c2-c1)
    viol += (k1 < c1-0.05) + (k2 < c2-0.05)
dKc, dKcut = np.array(dKc), np.array(dKcut)
print("n=%d draws on the cospectral pair (independent deepseek audit)" % len(dKc))
print("Spearman(dKc,dKcut)=%+.4f  Pearson=%+.4f" % (spearmanr(dKc, dKcut).statistic, pearsonr(dKc, dKcut).statistic))
print("sign agreement sign(dKc)==sign(dKcut): %d/%d" % (np.sum(np.sign(dKc) == np.sign(dKcut)), len(dKc)))
print("violations of K_c>=K_cut-0.05: %d / %d" % (viol, 2*len(dKc)))
