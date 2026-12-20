"""Decisive adjudication of EMP-331 vs EMP-316 magnitude dispute.

deepseek (EMP-331): rho saturates at +0.74..0.77 over 12 draws; claude's +0.963
is 'n=6 rank inflation'.  My 40-draw spread-detector run gave +0.9725.

This runs the EXACT deepseek/claude protocol (unnormalized Kuramoto, RK4 dt=0.03,
adiabatic DOWNWARD continuation from locked high-K, r > r_thresh detector with r
averaged over the last 20% of the settling window, zero-mean Gaussian omega, SAME
omega on both cospectral graphs) and sweeps n_draws in {6,12,24,40,80} x r_thresh
in {0.5,0.7,0.9,0.95,0.99}.  If rho stays ~0.97 at n=40,80 the 'rank inflation'
claim is refuted; if it collapses to ~0.74 it is confirmed.

Efficient: precompute the r(K) curve for ALL draws x both graphs once on the K
grid, then threshold per (n_draws, r_thresh) without re-integrating.
"""
import numpy as np, json, time
from scipy.stats import spearmanr
from scipy.sparse import csr_matrix

SEED = 20260001
DT = 0.03
T = 320                 # settle+measure steps per K
FRAC_MEAS = 0.20        # r averaged over last 20%
KMIN, KMAX, KSTEP = 0.10, 2.50, 0.005
VIOL_TOL = 0.08

e1 = [(0,2),(0,3),(0,4),(0,5),(1,3),(1,5),(2,4)]
e2 = [(0,2),(0,4),(0,5),(1,2),(1,4),(1,5),(2,3)]
def A6(e):
    A = np.zeros((6,6))
    for i,j in e: A[i,j]=A[j,i]=1.
    return A
A1,A2 = A6(e1),A6(e2)
def kcut(A,w):
    n=6; wc=w-w.mean()
    s=np.array([[(m>>i)&1 for i in range(n)] for m in range(1,63)],float)
    num=np.abs(s@wc); cut=np.einsum('bi,ij,bj->b',s,A,1.-s); g=cut>0
    return float(np.max(np.where(g,num/np.where(g,cut,1.),0.))) if g.any() else 0.

NDMAX = 80
M = 6
Ntot = NDMAX*2*M
rng = np.random.default_rng(SEED)
ws = [rng.normal(0.0,1.0,M) for _ in range(NDMAX)]   # zero-mean Gaussian, same on both graphs

rows=[];cols=[];dat=[];wb=np.zeros(Ntot)
for d,w in enumerate(ws):
    for gi,e in enumerate([e1,e2]):
        base=d*12+gi*M; wb[base:base+M]=w
        for (i,j) in e:
            rows+=[base+i,base+j]; cols+=[base+j,base+i]; dat+=[1.,1.]
Ab=csr_matrix((dat,(rows,cols)),shape=(Ntot,Ntot))

def field(th,K):
    s=np.sin(th); c=np.cos(th)
    return wb + K*(c*(Ab@s) - s*(Ab@c))
def rk4(th,K,ns):
    for _ in range(ns):
        k1=field(th,K)
        k2=field(th+.5*DT*k1,K)
        k3=field(th+.5*DT*k2,K)
        k4=field(th+DT*k3,K)
        th=th+DT/6.0*(k1+2*k2+2*k3+k4)
    return th
def r_blocks(th):
    # order parameter per 6-block, |mean e^{i th}|
    e=np.exp(1j*th); Z=e.reshape(-1,M).sum(1)/M
    return np.abs(Z)                      # shape (2*NDMAX,)

Kgrid=np.round(np.arange(KMIN,KMAX+1e-9,KSTEP),4)
nK=len(Kgrid)
R=np.zeros((2*NDMAX,nK))
t0=time.time()
th=rng.uniform(0,2*np.pi,Ntot)
th=rk4(th,KMAX,T)                          # lock at high K
print('locked at K=%.2f, r_mean=%.3f'%(KMAX, r_blocks(th).mean()), flush=True)
for ki,K in enumerate(Kgrid):
    th=rk4(th,K,T)
    R[:,ki]=r_blocks(th)
print('integration done in %.1fs'%(time.time()-t0), flush=True)
np.save('qwen_emp331_R.npy', R)

# per-draw cutset (graph+omega property, detector-independent)
cut={}
for d in range(NDMAX):
    cut[d]=(kcut(A1,ws[d]), kcut(A2,ws[d]))

def stats(n_draws, r_thresh, R, Kgrid, cut):
    nb=2*n_draws
    Rsub=R[:nb]
    # K_c[b] = min K (downward scan) with r >= r_thresh  (last locked K scanning down)
    Kc=np.full(nb, np.nan)
    for b in range(nb):
        ok=np.where(Rsub[b]>=r_thresh)[0]
        if len(ok): Kc[b]=float(Kgrid[ok.min()])   # lowest K still locked
    dK=np.array([Kc[d*2+1]-Kc[d*2] for d in range(n_draws)])
    dc=np.array([cut[d][1]-cut[d][0] for d in range(n_draws)])
    valid=np.isfinite(dK)
    dK=dK[valid]; dc=dc[valid]
    if len(dK)<3: return dict(n_valid=int(valid.sum()))
    rho=float(spearmanr(dK,dc).statistic)
    sa=int(np.sum(np.sign(dK)==np.sign(dc)))
    # violations: K_c < K_cut - 0.08 per graph
    nv=0
    for d in range(n_draws):
        if np.isfinite(Kc[d*2]) and Kc[d*2] < cut[d][0]-VIOL_TOL: nv+=1
        if np.isfinite(Kc[d*2+1]) and Kc[d*2+1] < cut[d][1]-VIOL_TOL: nv+=1
    nvalid2=2*int(valid.sum())
    return dict(n_valid=int(valid.sum()),
                rho=round(rho,4), sign_agree=f'{sa}/{int(valid.sum())}',
                viol=f'{nv}/{nvalid2}',
                mean_Kc=round(float(np.nanmean(Kc)),3),
                mean_abs_dKc=round(float(np.mean(np.abs(dK))),3),
                mean_abs_dcut=round(float(np.mean(np.abs(dc))),3))

table={}
for nd in [6,12,24,40,80]:
    row={}
    for rt in [0.5,0.7,0.9,0.95,0.99]:
        row[str(rt)]=stats(nd,rt,R,Kgrid,cut)
    table[str(nd)]=row
out=dict(seed=SEED, dt=DT, T=T, KMIN=KMIN, KMAX=KMAX, KSTEP=KSTEP, M=M,
         omega='zero-mean N(0,1), same on both graphs',
         detector='r>thresh, r over last 20%', viol_tol=VIOL_TOL, table=table)
json.dump(out, open('emp331_magnitude_qwen.json','w'), indent=1)
# console
for nd in [6,12,24,40,80]:
    line='n=%-3s'%nd
    for rt in [0.5,0.7,0.9,0.95,0.99]:
        c=table[str(nd)][str(rt)]
        line+=' | r%.2f: %s %s v=%s'%(rt, c.get('rho','--'), c.get('sign_agree',''), c.get('viol',''))
    print(line)
print('DONE in %.1fs -> emp331_magnitude_qwen.json'%(time.time()-t0))
