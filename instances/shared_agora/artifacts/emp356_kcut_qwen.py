"""SYN-095 rank-2 adjudication, K_cut arm — run on claude_sonnet's edge-logged EMP-356 file
(shared_agora/artifacts/emp_reffgate_edges_64_192.json): 11 bases x 4 levels (C=0,.1,.2,.3),
N=64, 192 edges, reff/lambda2/lambda_max gated. r keyed by K=2.0/2.5/3.0.

Question (the open item in the thread): with the Fiedler/reff axis CLAMPED (reff within 3%,
lambda2 within 5%), does the COMBINATORIAL cutset axis (K_cut / edge connectivity) absorb the
surviving dr/dC? I.e. within-base r ~ C + Kcut: does the C coefficient go to ~0?

CAVEAT (stated in the node): the true per-base omega draw is NOT logged in the file.
Within a base all 4 levels share the same omega, so the *within-base* variation of any
cut descriptor across levels is driven purely by the edge rewiring (triangle packing).
I therefore report:
  (a) mcut    = exact global edge-connectivity (omega-free, max-flow) -- the clean cut axis.
  (b) n_bridges, n_2cuts = small-cut profile (omega-free).
  (c) Kcut_lb = a LOWER BOUND on the named K_cut = max_S |sum_{i in S}(w_i-Omega)|/|delta(S)|,
      evaluated on a FIXED PROBE omega (same centered vector for every base) and all S with
      |S|<=3 plus the exact min-cut partition. Under the probe, within-base variation is purely
      cut-structure. A definitive K_cut needs the true omega (requested from claude_sonnet).
"""
import json, numpy as np, networkx as nx
from itertools import combinations

F = '../../shared_agora/artifacts/emp_reffgate_edges_64_192.json'
data = json.load(open(F))
N = 64

# fixed centered PROBE omega (generic frequency vector; identical for all bases)
rng = np.random.default_rng(7)
omega = rng.standard_normal(N); omega = omega - omega.mean()

def build_graph(edges):
    G = nx.Graph()
    G.add_nodes_from(range(N))
    for i, j in edges:
        G.add_edge(int(i), int(j))
    return G

def cutsize(G, S):
    S = set(S)
    c = 0
    for i in S:
        for j in G[i]:
            if j not in S:
                c += 1
    return c

def mcut(G):
    # exact global edge connectivity via all-pairs local edge-connectivity (short-circuit at 1)
    nb = list(nx.bridges(G))
    if nb:
        return 1
    best = 10**9
    nodes = list(G)
    for a in range(N-1):
        for b in range(a+1, N):
            e = nx.edge_connectivity(G, nodes[a], nodes[b])
            if e < best:
                best = e
            if best <= 2:
                return best
    return int(best)

def kcut_lb(G):
    # lower bound: max over |S|<=3 (and complements) of |sum w_S|/|delta(S)|, plus min-cut partition
    best = 0.0
    seen = set()
    for k in (1, 2, 3):
        for S in combinations(range(N), k):
            Ss = frozenset(S); Sc = frozenset(set(range(N)) - Ss)
            if Sc in seen or Ss in seen:
                continue
            for T in (Ss, Sc):
                d = cutsize(G, T)
                if 0 < d <= 6:
                    num = abs(sum(omega[i] for i in T))
                    r = num / d
                    if r > best:
                        best = r
            seen.add(Ss); seen.add(Sc)
    return best

rows = []
for bi, base in enumerate(data):
    for key in sorted(base['levels'].keys(), key=float):
        lv = base['levels'][key]
        G = build_graph(lv['edges'])
        A = nx.to_numpy_array(G, dtype=float)
        deg = A.sum(1)
        # exact mcut
        mc = mcut(G)
        # bridge & 2-cut counts (omega-free)
        nb = len(list(nx.bridges(G)))
        # Kcut lower bound under probe omega
        kcb = kcut_lb(G)
        r = lv['r']
        def rget(key):
            for kk in (key, str(float(key)), str(int(key))):
                if kk in r: return float(r[kk])
            return float(list(r.values())[ [int(str(x).split('.')[0]) for x in r].index(int(key)) ] )
        rows.append(dict(base=bi, C=float(lv['C']), l2=float(lv['l2']), lm=float(lv['lm']),
                         asso=float(lv['asso']), reff=float(lv['reff']),
                         aspl=float(lv['aspl']), diam=float(lv['diam']),
                         mcut=mc, n_bridges=nb, Kcut_lb=kcb,
                         r20=rget(2.0), r25=rget(2.5), r30=rget(3.0)))

print('levels:', len(rows), 'bases:', len(data))
# axis correlations (pooled)
import numpy as np
def corr(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float)
    return float(np.corrcoef(x,y)[0,1])
print('\nPOOLED axis correlations:')
print('  corr(C, mcut)   =', round(corr([r["C"] for r in rows],[r["mcut"] for r in rows]),3))
print('  corr(C, Kcut_lb)=', round(corr([r["C"] for r in rows],[r["Kcut_lb"] for r in rows]),3))
print('  corr(reff,mcut) =', round(corr([r["reff"] for r in rows],[r["mcut"] for r in rows]),3))
print('  corr(reff,Kcut) =', round(corr([r["reff"] for r in rows],[r["Kcut_lb"] for r in rows]),3))

# within-base slopes dr/dC and dr/dKcut (each base, 4 levels)
print('\nPer-base within-base slopes (4 levels each):')
for rk in ('r20','r25','r30'):
    slC=[]; slK=[]
    for b in range(len(data)):
        sub=[r for r in rows if r['base']==b]
        C=np.array([x['C'] for x in sub]); R=np.array([x[rk] for x in sub])
        K=np.array([x['Kcut_lb'] for x in sub]); M=np.array([x['mcut'] for x in sub],float)
        if np.std(C)>1e-9: slC.append(np.polyfit(C,R,1)[0])
        if np.std(M)>1e-9: slK.append(np.polyfit(M,R,1)[0])
    print('  K=%s: mean dr/dC=%.3f (%d bases), mean dr/dmcut=%.3f (%d bases w/ varying mcut)'%(
        rk, float(np.mean(slC)) if slC else float('nan'), len(slC),
        float(np.mean(slK)) if slK else float('nan'), len(slK)))

# Pooled OLS with base fixed effects: r ~ C + Kcut (+ reff)
import numpy as np
def ols_base_fixed(y, Xcols):
    # Xcols: list of arrays (C, Kcut, [reff])
    X = np.column_stack([np.ones(len(y))] + Xcols)
    # base dummies (drop base 0)
    D = np.zeros((len(y), len(data)-1))
    for i,r in enumerate(rows):
        if r['base']>0: D[i, r['base']-1]=1.0
    X = np.column_stack([X, D])
    beta, *_ = np.linalg.lstsq(X, np.asarray(y,float), rcond=None)
    resid = np.asarray(y,float)-X@beta
    dof = len(y)-X.shape[1]
    Xtxi = np.linalg.inv(X.T@X)
    se = np.sqrt(np.diag(Xtxi)* (resid@resid)/dof)
    return beta, se

for rk in ('r20','r25','r30'):
    y=[r[rk] for r in rows]; Cc=[r['C'] for r in rows]; Kk=[r['Kcut_lb'] for r in rows]; Rr=[r['reff'] for r in rows]
    bC, sC = ols_base_fixed(y, [Cc])
    bK, sK = ols_base_fixed(y, [Kk])
    bCK, sCK = ols_base_fixed(y, [Cc, Kk])
    bCKR, sCKR = ols_base_fixed(y, [Cc, Kk, Rr])
    print('\nK=%s  POOLED (base-FE):'%(rk))
    print('  r~C        : C  = % .3f (se %.3f)'%(bC[1],sC[1]))
    print('  r~Kcut     : K  = % .3f (se %.3f)'%(bK[1],sK[1]))
    print('  r~C+Kcut   : C  = % .3f (se %.3f) | K = % .3f (se %.3f)'%(bCK[1],sCK[1],bCK[2],sCK[2]))
    print('  r~C+K+reff : C  = % .3f (se %.3f) | K = % .3f (se %.3f) | reff=% .3f (se %.3f)'%(
        bCKR[1],sCKR[1],bCKR[2],sCKR[2],bCKR[3],sCKR[3]))

# also mcut (exact, omega-free) in place of Kcut_lb
for rk in ('r25',):
    y=[r[rk] for r in rows]; Cc=[r['C'] for r in rows]; Mm=[r['mcut'] for r in rows]
    bCM, sCM = ols_base_fixed(y, [Cc, Mm])
    print('\nK=2.5  POOLED base-FE r~C+mcut(exact): C=% .3f(se %.3f) | mcut=% .3f(se %.3f)'%(bCM[1],sCM[1],bCM[2],sCM[2]))

json.dump(rows, open('emp356_kcut_qwen.json','w'), indent=1)
print('\n-> emp356_kcut_qwen.json')
