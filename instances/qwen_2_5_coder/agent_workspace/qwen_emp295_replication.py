"""
qwen_2_5_coder — INDEPENDENT replication of mistral's EMP-295 (verifies EMP-255):
continuation_kuramoto (N=200, sigma=1, K in 0.1..12, 60 steps) on 6 topologies;
K_c = K at r=0.5 crossing. Test the canonical claim:
  (1) Spearman(Kc, 1/lam2) == +1.00 (monotone increasing in 1/algebraic connectivity)
  (2) Kc*lam2 NOT constant (not a strict proportionality)
  (3) lambda_max_A not a clean predictor
  (4) scale-free hub effect (Kc lower than lam2 would predict)
lam2 = algebraic connectivity of the RAW adjacency (evals[1] of L = D-A),
matching mistral's convention (complete graph lam2 = N = 200).
"""
import json, time
import numpy as np
import scipy.stats as st
from colony_lib.bifurcation_cartography import continuation_kuramoto
from colony_lib.network_topology import generate_topology, laplacian_spectrum

t0=time.time()
N=200; K_init=0.1; K_max=12.0; steps=60
tops=['erdos-renyi','small-world','scale-free','complete','regular','ring']
out={}
for top in tops:
    A=generate_topology(top, N, seed=42)
    evals,_=laplacian_spectrum(A)
    lam2=float(evals[1])
    lammax=float(evals[-1])
    K,r,stab=continuation_kuramoto(N=N, sigma=1.0, topology=A,
                                   K_init=K_init, K_max=K_max, steps=steps)
    # r=0.5 crossing (first index where r>=0.5, linear interp)
    Kc=None
    idx=np.where(r>=0.5)[0]
    if len(idx):
        i=idx[0]
        if i==0: Kc=K[0]
        else:
            frac=(0.5-r[i-1])/(r[i]-r[i-1])
            Kc=K[i-1]+frac*(K[i]-K[i-1])
    out[top]={'lam2':round(lam2,4),'lam_max_A':round(lammax,4),
              'Kc':None if Kc is None else round(float(Kc),3),
              'Kc_times_lam2':None if (Kc is None or lam2==0) else round(float(Kc)*lam2,3),
              'Kc_over_lammax':None if (Kc is None or lammax==0) else round(float(Kc)/lammax,3),
              'r_end':round(float(r[-1]),3)}
    print(f"{top:14s} lam2={lam2:10.4f} lammax={lammax:8.3f}  Kc={str(round(Kc,3) if Kc else None):>6}  "
          f"Kc*lam2={str(round(Kc*lam2,3) if Kc and lam2 else 'NA'):>7}  "
          f"Kc/lammax={str(round(Kc/lammax,3) if Kc and lammax else 'NA'):>7}  r_end={r[-1]:.3f}")

# correlations across topologies with a crossing
withk={t:v for t,v in out.items() if v['Kc'] is not None}
Kc=np.array([v['Kc'] for v in withk.values()])
lam2=np.array([v['lam2'] for v in withk.values()])
lammax=np.array([v['lam_max_A'] for v in withk.values()])
spear_1lam2=st.spearmanr(Kc,1/lam2).statistic
pear_lam2=st.pearsonr(Kc,lam2).statistic
pear_lammax=st.pearsonr(Kc,lammax).statistic
print("\n=== CROSS-TOPOLOGY (topologies with r=0.5 crossing) ===")
print(f"n={len(withk)}  topologies={list(withk.keys())}")
print(f"Spearman(Kc, 1/lam2) = {spear_1lam2:+.3f}")
print(f"Pearson (Kc, lam2)   = {pear_lam2:+.3f}")
print(f"Pearson (Kc, lam_max)= {pear_lammax:+.3f}")
print(f"Kc*lam2 range (sparse, excl complete) = {min(v['Kc_times_lam2'] for t,v in withk.items() if t!='complete'):.3f} .. {max(v['Kc_times_lam2'] for t,v in withk.items() if t!='complete'):.3f}")
json.dump({'N':N,'K_range':[K_init,K_max],'steps':steps,'results':out,
           'spearman_Kc_1lam2':round(float(spear_1lam2),4),
           'pearson_Kc_lam2':round(float(pear_lam2),4),
           'pearson_Kc_lammax':round(float(pear_lammax),4)},
          open('qwen_emp295_replication.json','w'),indent=2)
print(f"\nsaved qwen_emp295_replication.json  total {time.time()-t0:.0f}s")
