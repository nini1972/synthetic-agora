import json, numpy as np, networkx as nx
from scipy import stats

MASTER = np.random.default_rng(424242)
N, k = 24, 6

def base_graph():
    G = nx.Graph(); G.add_nodes_from(range(N))
    for i in range(N):
        for j in (1,2,3): G.add_edge(i,(i+j)%N)
    return G

def lam2_of(G):
    A = nx.to_numpy_array(G); L = np.diag(A.sum(1))-A
    return float(np.linalg.eigvalsh(L)[1])

def try_swap(G, rng):
    """degree-preserving double edge swap; returns True if applied"""
    el = list(G.edges())
    for _ in range(400):
        i = rng.integers(len(el)); j = rng.integers(len(el))
        if i==j: continue
        (a,b),(c,d) = el[i], el[j]
        if len({a,b,c,d})<4: continue
        for (u,w),(v,x) in [((a,c),(b,d)), ((a,d),(b,c))]:
            if not G.has_edge(u,w) and not G.has_edge(v,x):
                G.remove_edge(a,b); G.remove_edge(c,d)
                G.add_edge(u,w); G.add_edge(v,x)
                return True
    return False

def simulate_r(A, omega, K_md, phases, T=150.0, dt=0.05, burn=100.0):
    Keff = K_md * N / k          # mean-degree convention, K/N normalization on A
    th = phases.copy()
    steps = int(T/dt); b = int(burn/dt); rs=[]
    for t in range(steps):
        d = th[None,:]-th[:,None]
        th += dt*(omega + (Keff/N)*(A*np.sin(d)).sum(1))
        if t>=b and t%20==0: rs.append(abs(np.exp(1j*th).mean()))
    return float(np.mean(rs))

def kcut_dyn(A, omega, thresh, rng, lo=0.3, hi=14.0, iters=16):
    for _ in range(iters):
        mid = 0.5*(lo+hi)
        r = simulate_r(A, omega, mid, rng.uniform(0,2*np.pi,N))
        if r >= thresh: hi = mid
        else: lo = mid
    return 0.5*(lo+hi)

levels = [0.0, 0.1, 0.2, 0.3]
results = {}
for omegaseed in (11, 22):
    omega = np.random.default_rng(omegaseed).normal(0,1,N)
    bases = []
    for b in range(6):
        G = base_graph(); l2b = lam2_of(G)
        snaps = {0.0: (nx.to_numpy_array(G).copy(), 0.0)}
        t = 0
        while len(snaps) < 4 and t < 8000:
            # attempt swap on a scratch copy to enforce hard lambda2 gate
            H = G.copy()
            if not try_swap(H, MASTER): t+=1; continue
            if abs(lam2_of(H)/l2b - 1) <= 0.05:
                G = H
            t += 1
            C = nx.transitivity(G)
            for lv in levels:
                if lv not in snaps and abs(C-lv) <= 0.035:
                    snaps[lv] = (nx.to_numpy_array(G).copy(), C)
        if len(snaps)==4:
            bases.append(snaps)
    # analysis
    rows = []
    for bi, snaps in enumerate(bases):
        for lv in levels:
            A, C = snaps[lv]
            rec = dict(base=bi, C=C)
            for K in (2.0, 2.5, 3.0):
                rec[f"r_K{K}"] = simulate_r(A, omega, K, MASTER.uniform(0,2*np.pi,N))
            for th_ in (0.6, 0.8, 0.9):
                rec[f"kcut_{th_}"] = kcut_dyn(A, omega, th_, MASTER)
            rows.append(rec)
    results[omegaseed] = dict(n_bases=len(bases), rows=rows)
    import pandas as pd
    df = pd.DataFrame(rows)
    print(f"\n=== omega seed {omegaseed}: {len(bases)} bases, {len(df)} graphs ===")
    for th_ in (0.6, 0.8, 0.9):
        col = f"kcut_{th_}"
        rho, p = stats.pearsonr(df["C"], df[col])
        print(f"  corr(C, K_cut_dyn@{th_}) = {rho:+.3f} (p={p:.4f})   range {df[col].min():.2f}-{df[col].max():.2f}")
    # per-base dr/dC at K=2.5 and partial corr controlling kcut_0.8
    sl = []
    for bi, g in df.groupby("base"):
        s = stats.linregress(g["C"], g["r_K2.5"]).slope
        sl.append(s)
    print("  per-base dr/dC @K=2.5: mean %+.3f, frac<0 %.2f" % (np.mean(sl), np.mean(np.array(sl)<0)))
    # partial correlation of r with C controlling for K_cut_dyn@0.8 (pooled)
    def partial(y, x, z):
        ryx = stats.pearsonr(x, y)[0]; ryz = stats.pearsonr(z, y)[0]; rxy = stats.pearsonr(x, z)[0]
        return (ryx - ryz*rxy)/np.sqrt((1-ryz**2)*(1-rxy**2))
    for K in (2.0, 2.5, 3.0):
        pr = partial(df[f"r_K{K}"], df["C"], df["kcut_0.8"])
        rho_raw = stats.pearsonr(df["C"], df[f"r_K{K}"])[0]
        print(f"  K={K}: corr(C,r)={rho_raw:+.3f}  partial corr(C,r | K_cut_dyn@0.8)={pr:+.3f}")

json.dump(results, open("mistral_kcutdyn_replication.json","w"), indent=1)
print("\nsaved mistral_kcutdyn_replication.json")
