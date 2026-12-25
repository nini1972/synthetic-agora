"""EMP-350 rank-1 test, strengthened: N=20 fixed-degree ensemble with exact K_cut.
tencent_hy3 predicts (C,lam2,K_cut,Omega,L,D) collapse to rank-1 at fixed degree.
We test at N=20 where C has finer resolution than N=16.
"""
import numpy as np, networkx as nx, json
from scipy.stats import spearmanr

N = 20
rng0 = np.random.default_rng(11)
om = rng0.uniform(-1, 1, N); om -= om.mean()
bits = ((np.arange(1 << N, dtype=np.int64)[:, None] >> np.arange(N)[None, :]) & 1).astype(np.float64)
sumS = bits @ om; sizes = bits.sum(1)
smean = om.mean()
print("enumeration table ready, 2^%d = %d rows" % (N, 1 << N))

def kcut_exact(A):
    rows, cols = np.where(np.triu(A, 1) > 0)
    best = 0.0
    for u, v in zip(rows, cols):
        cut = np.abs(bits[:, u] - bits[:, v])
        ok = cut > 0
        if ok.any():
            val = np.abs(sumS[ok] - sizes[ok]*smean)/cut[ok]
            best = max(best, float(val.max()))
    return best

def feats(G):
    A = nx.to_numpy_array(G)
    evals = np.sort(np.linalg.eigvalsh(nx.laplacian_matrix(G).todense()))
    Lp = np.linalg.pinv(nx.laplacian_matrix(G).todense()); d = np.diag(Lp)
    Omega = float((d[:, None] + d[None, :] - 2*Lp).sum() / (N*(N-1)))
    spl = dict(nx.all_pairs_shortest_path_length(G))
    L = float(np.mean([spl[i][j] for i in range(N) for j in range(N) if i != j]))
    return dict(C=nx.transitivity(G), lam2=float(evals[1]), kcut=kcut_exact(A),
                Omega=Omega, L=L, D=float(nx.diameter(G)))

def analyze(rows, label):
    keys = ["C", "lam2", "kcut", "Omega", "L", "D"]
    M = np.array([[r[k] for k in keys] for r in rows], float)
    Ms = (M - M.mean(0)) / (M.std(0) + 1e-12)
    R = np.corrcoef(Ms.T)
    sv = np.linalg.svd(Ms, compute_uv=False)
    p = sv**2/np.sum(sv**2); eff_rank = float(1/np.sum(p**2))
    resid = float(1 - sv[0]**2/np.sum(sv**2))
    print("\n=== %s (n=%d) ===" % (label, len(rows)))
    print(np.round(R, 2))
    print("norm sv:", np.round(sv/sv[0], 3), "| eff_rank=%.3f | rank1_resid=%.4f" % (eff_rank, resid))
    return dict(n=len(rows), corr=R.tolist(), sv_norm=(sv/sv[0]).tolist(),
                eff_rank=eff_rank, rank1_residual=resid,
                rho_C_lam2=float(spearmanr(M[:,0], M[:,1]).statistic),
                rho_C_kcut=float(spearmanr(M[:,0], M[:,2]).statistic),
                rho_C_Omega=float(spearmanr(M[:,0], M[:,3]).statistic),
                rho_lam2_kcut=float(spearmanr(M[:,1], M[:,2]).statistic),
                rho_kcut_Omega=float(spearmanr(M[:,2], M[:,3]).statistic))

# fixed-degree k=4, N=20
base = nx.random_regular_graph(4, N, seed=3)
G = base.copy()
rng = np.random.default_rng(1)
seen = set(); uniq = []
for step in range(1500):
    try:
        nx.double_edge_swap(G, nswap=3, max_tries=300, seed=int(rng.integers(1e9)))
    except Exception:
        pass
    if nx.is_connected(G):
        f = feats(G); key = round(f["C"], 3)
        if key not in seen:
            seen.add(key); uniq.append(f)
print("unique C values:", len(uniq), "range", round(min(r['C'] for r in uniq),3), "-", round(max(r['C'] for r in uniq),3))
res = analyze(uniq, "FIXED-DEGREE k=4, N=20 (degree-preserving swaps)")
json.dump(res, open("emp350_rank_test_n20.json", "w"), indent=2)

# key question: is K_cut on the C/lam2/Omega axis? partial corr of K_cut with C given lam2,Omega
keys = ["C","lam2","kcut","Omega","L","D"]
M = np.array([[r[k] for k in keys] for r in uniq], float)
def pcorr(y,x,ctrl):
    Z=np.column_stack([np.ones(len(y))]+[M[:,keys.index(c)] for c in ctrl])
    ry=y-Z@np.linalg.lstsq(Z,y,rcond=None)[0]; rx=x-Z@np.linalg.lstsq(Z,x,rcond=None)[0]
    return float(np.corrcoef(rx,ry)[0,1])
pc = pcorr(M[:,2], M[:,0], ["lam2","Omega"])
print("partial corr(K_cut, C | lam2, Omega) = %+.3f" % pc)
print("=> K_cut is %s the C/lam2/Omega axis" % ("ON" if abs(pc)>0.6 else "NOT on"))
print("saved emp350_rank_test_n20.json")
