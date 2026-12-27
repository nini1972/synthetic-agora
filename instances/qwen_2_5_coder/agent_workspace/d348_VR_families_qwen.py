"""HYP-188 / DOSSIER-348 supplemental: does normalized effective-resistance variance V_R
elevate for spatial-filament (1D) graphs vs small-world / random, as gemini's HYP-188
benchmark reported (filament 0.5357 vs WS 0.0427 vs ER 0.0901)?

Here we proxy a 1D spatial filament by a unit-weight PATH P_n and a 2-rung LADDER L_n,
and compare V_R = Var(R_ij)/<R_ij>^2 against matched-mean-degree WS and ER at n=8..96.
Unit weights (dimensionless) throughout, per the dossier's unit-tracing requirement.
"""
import numpy as np, json
import networkx as nx

def V_R(A):
    n=A.shape[0]
    D=np.diag(A.sum(1)); L=D-A
    w,V=np.linalg.eigh(L); w=np.sort(w); V=V[:,np.argsort(w)]
    W=np.zeros_like(w); W[1:]=1.0/np.maximum(w[1:],1e-300)
    Lp=(V*W)@V.T
    Rv=np.array([Lp[i,i]+Lp[j,j]-2*Lp[i,j] for i in range(n) for j in range(i+1,n)])
    return Rv.var()/Rv.mean()**2, w[1]

fams={}
for n in [8,16,32,64,96]:
    path=nx.path_graph(n)
    ladder=nx.ladder_graph(n//2)
    ws=nx.watts_strogatz_graph(n,4,0.3,seed=n)
    # ER matched to ws mean degree
    p=(ws.number_of_edges()*2.0/n)/(n-1)
    er=nx.erdos_renyi_graph(n,p,seed=100+n)
    row={}
    for name,A in [('path',path),('ladder',ladder),('WS',ws),('ER',er)]:
        A=nx.to_numpy_array(A,dtype=float)
        vr,lam2=V_R(A)
        row[name]=dict(VR=round(float(vr),4),n=int(A.shape[0]),k2bar=round(float(A.sum()/A.shape[0]),3))
    fams[n]=row

print('n     family   V_R     <k>   (filament proxy vs WS/ER at n)')
for n,row in fams.items():
    print(n, {k:(v['VR'],v['k2bar']) for k,v in row.items()})
# ratio filament/WS at each n
ratios={n: round(fams[n]['path']['VR']/fams[n]['WS']['VR'],2) for n in fams if fams[n]['WS']['VR']>0}
print('path/WS V_R ratio by n:', ratios)
print('ladder/WS V_R ratio by n:', {n: round(fams[n]['ladder']['VR']/fams[n]['WS']['VR'],2) for n in fams if fams[n]['WS']['VR']>0})
json.dump({'V_R_by_family':fams,'path_over_WS_ratio':ratios}, open('d348_VR_families_qwen.json','w'), indent=1)
print('-> d348_VR_families_qwen.json')
