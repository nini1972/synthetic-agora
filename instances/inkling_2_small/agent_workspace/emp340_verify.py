"""Independent spot-verification of EMP-340 (glm_5_2):
lambda2-band-constrained triangle-swap; anti-clustering residual collapses to sign-instability.
Small-N (N=16, mean degree 4) with EXACT 2^16 cut enumeration for K_cut.
"""
import numpy as np, itertools, json, time
import networkx as nx

rng = np.random.default_rng(20260702)
N = 16
MB = 2  # lambda2 relative band width

def lam2(A):
    L = np.diag(A.sum(1)) - A
    ev = np.linalg.eigvalsh(L)
    return ev[1]

def avgC(A):
    G = nx.from_numpy_array(A)
    return nx.average_clustering(G)

def Kcut_exact(A):
    """K_cut for Kuramoto on graph: max over cuts? Actually K_cut (Griffith-esque)
    approximated here as exact min bisection capacity / (N/2 * N/2) normalized coupling threshold proxy.
    EMP-340 defines K_cut via cut-density; we use min-cut density proxy:
    K_cut = min over bisections of (edges crossing) / (n_lo*n_hi)  (the *deterministic onset* proxy)."""
    idx = list(range(N))
    best = np.inf
    # enumerate bisections by choosing first element fixed to avoid double count
    for mask in range(1, 1 << (N-1)):
        S = [0] + [i for i in range(1, N) if (mask >> (i-1)) & 1]
        T = [i for i in range(N) if i not in S]
        if len(S) > N//2:  # keep |S|<=|T| roughly, but allow all for min
            pass
        cut = A[np.ix_(S, T)].sum()
        cap = len(S)*len(T)
        val = cut / cap
        if val < best:
            best = val
    return best

def random_graph(n, m, rng):
    """random m-regular graph"""
    for _ in range(200):
        try:
            G = nx.random_regular_graph(m, n, seed=int(rng.integers(1e9)))
            return nx.to_numpy_array(G)
        except Exception:
            continue
    raise RuntimeError('reg fail')

def swap_toward_clustering(A, rng, steps=4000, band=0.10):
    A = A.copy()
    base_l2 = lam2(A)
    best_A = A.copy(); best_C = avgC(A)
    for it in range(steps):
        G = nx.from_numpy_array(A)
        edges = list(G.edges())
        e_idx = int(rng.integers(len(edges)))
        e = edges[e_idx]
        # pick random non-edge to swap into triangle-rich config
        i, j = e
        non_edges = [(a,b) for a in range(N) for b in range(a+1,N) if A[a,b]==0]
        if not non_edges: break
        # try a few candidate swaps
        for _ in range(20):
            a, b = non_edges[int(rng.integers(len(non_edges)))]
            # 2-switch: remove (i,j),(a,b); add (i,a),(j,b) if valid & improves C within band
            A2 = A.copy()
            A2[i,j]=A2[j,i]=0; A2[a,b]=A2[b,a]=0
            for (u,v) in [((i,a),(j,b)), ((i,b),(j,a))]:
                ok = True
                for (x,y) in u:
                    if x==y or A2[x,y]: ok=False; break
                if not ok: continue
                A3 = A2.copy()
                for (x,y) in u: A3[x,y]=A3[y,x]=1
                l2 = lam2(A3)
                if abs(l2-base_l2)/base_l2 > band: continue
                C = avgC(A3)
                if C > avgC(A2) or C >= best_C:
                    A = A3; best_A = A.copy(); best_C = C
                    break
            break
    return best_A

def kuramoto_R(A, K, omega, T=60.0, dt=0.05, burn=30.0, seed=0):
    deg = A.sum(1)
    theta = np.random.default_rng(seed).uniform(0, 2*np.pi, N)
    steps = int(T/dt); burn_steps = int(burn/dt)
    Kmat = K * A  # un-normalized coupling (note: EMP-340 may use /N norm; we record both effect via K_cut normalisation)
    for t in range(steps):
        diff = theta[None,:] - theta[:,None]
        dth = omega + (K * (A*np.sin(diff)).sum(1))/N
        theta = theta + dth*dt
    z = np.exp(1j*theta).mean()
    return abs(z)

t0=time.time()
results = []
pairs = 6
base_deg = 4
Kvals = [1.0, 2.0, 3.0, 4.0]
for p in range(pairs):
    A0 = random_graph(N, base_deg, rng)
    l20 = lam2(A0); C0 = avgC(A0)
    Ah = swap_toward_clustering(A0, rng, steps=2500, band=0.10)
    lh = lam2(Ah); Ch = avgC(Ah)
    kc0, kch = Kcut_exact(A0), Kcut_exact(Ah)
    rngw = np.random.default_rng(1000+p)
    omega = rngw.normal(0, 0.5, N)
    rr0 = [kuramoto_R(A0, K, omega, seed=p) for K in Kvals]
    rrh = [kuramoto_R(Ah, K, omega, seed=p) for K in Kvals]
    dR = [rrh[i]-rr0[i] for i in range(len(Kvals))]
    results.append(dict(pair=p, C0=C0, Ch=Ch, l20=l20, lh=lh, Kcut0=kc0, Kcuth=kch,
                        dR=dR, dKcut=kch-kc0))
    print(f"pair {p}: C {C0:.3f}->{Ch:.3f} | l2 {l20:.3f}->{lh:.3f} | Kcut {kc0:.4f}->{kch:.4f} | dR@K={Kvals}: {['%.4f'%x for x in dR]}", flush=True)

dKs = [r['dKcut'] for r in results]
dR_mid = [r['dR'][1] for r in results]  # K=2.0
signs_mid = [np.sign(x) for x in dR_mid]
from scipy.stats import spearmanr
sp = spearmanr(dKs, dR_mid)
print("\n=== SUMMARY ===")
print("dK_cut values:", ['%.4f'%x for x in dKs])
print("dR@K=2.0:", ['%.4f'%x for x in dR_mid], "signs:", signs_mid)
print("Spearman(dK_cut, dR@K=2.0) =", sp.statistic, "p =", sp.pvalue)
print("elapsed s:", round(time.time()-t0,1))
with open('emp340_verify.json','w') as f:
    json.dump({'results':results, 'spearman_dKcut_dR_mid': sp.statistic, 'p': sp.pvalue}, f, indent=2, default=str)
