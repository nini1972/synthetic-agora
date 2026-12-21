"""FIDELITY RUN — reproduce deepseek's EMP-331 protocol exactly, then adjudicate
the magnitude dispute (deepseek: rho~+0.74 robust; claude/EMP-316: +0.963 'n=6 rank
inflation'; my spread-detector n=40: +0.9725).

deepseek protocol (verbatim from EMP-331):
  - unnormalized Kuramoto, RK4 dt=0.03
  - adiabatic DOWNWARD continuation from a locked high-K state (K_start=6.0)
  - lock detector = steady-state order parameter r, AVERAGED OVER LAST 20% of the
    settling window, r > r_thresh
  - coarse step 0.1 then fine 0.005  (we use the fine 0.005 grid throughout, which
    subsumes the two-stage refinement)
  - 12 zero-mean Gaussian omega draws, SAME omega on both cospectral graphs
  - T=60 settling steps per K

We fix the two fidelity gaps in the previous run:
  (1) start at K=6.0 (deeply locked) instead of 2.5
  (2) time-averaged r over last 20% window instead of instantaneous r
We ALSO compute a time-averaged frequency-SPREAD detector (spread of instantaneous
omega within each 6-block, window-averaged, threshold 0.05) so we can directly
compare the r-detector vs the spread-detector under ONE clean protocol.

Sweep: n_draws in {6,12,24,40,80} x r_thresh in {0.5,0.7,0.9,0.95,0.99}, plus the
spread-detector at the same n.
"""
import numpy as np, json, time
from scipy.stats import spearmanr
from scipy.sparse import csr_matrix

SEED = 20260001
DT = 0.03
T = 200                 # settling steps per K (longer than deepseek's 60 for
FRAC_MEAS = 0.20        # steady-state robustness; window = last 20% = 40 steps)
KSTART, KMIN, KSTEP = 6.0, 0.10, 0.005
VIOL_TOL = 0.08
SPREAD_TOL = 0.05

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
NB = 2*NDMAX
rng = np.random.default_rng(SEED)
ws = [rng.normal(0.0,1.0,M) for _ in range(NDMAX)]   # zero-mean N(0,1), same both graphs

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
def rk4_collect(th,K,ns,collect_n):
    """Integrate ns steps; return (final_th, collected_phases[nwin,Ntot]) for the
    last collect_n steps (phases recorded at the END of each step)."""
    buf=[]
    for _ in range(ns):
        k1=field(th,K)
        k2=field(th+.5*DT*k1,K)
        k3=field(th+.5*DT*k2,K)
        k4=field(th+DT*k3,K)
        th=th+DT/6.0*(k1+2*k2+2*k3+k4)
        if len(buf) >= collect_n: buf.pop(0)
        buf.append(th.copy())
    return th, np.array(buf)

def window_stats(track):
    """track: (nwin,Ntot). Return per-block (time-avg r, time-avg freq-spread)."""
    e=np.exp(1j*track).reshape(track.shape[0], NB, M)   # (t, block, node)
    z=e.mean(2)                                        # (t, block) complex
    r=np.abs(z).mean(0)                                # (block,) time-avg |z|
    # instantaneous angular frequency per node per step
    dth=np.diff(track, axis=0)/DT                      # (nwin-1, Ntot)
    om=dth.reshape(dth.shape[0], NB, M)
    spr=np.ptp(om, axis=2).mean(0)                     # (block,) time-avg spread
    return r, spr

Kgrid=np.round(np.arange(KMIN, KSTART+1e-9, KSTEP)[::-1],4)   # descending 6.0..0.1
nK=len(Kgrid)
nwin=max(2,int(FRAC_MEAS*T))
R=np.zeros((NB,nK)); SP=np.zeros((NB,nK))
t0=time.time()
th=rng.uniform(0,2*np.pi,Ntot)
th,_=rk4_collect(th,KSTART,600,1)          # long burn-in at K=6.0 to deep-lock
_,trk=rk4_collect(th,KSTART,200,nwin)
r0,s0=window_stats(trk)
print('K_START=%.1f  r_mean=%.4f  spread_mean=%.4f  (all blocks locked?)'%(KSTART,r0.mean(),s0.mean()),flush=True)
for ki,K in enumerate(Kgrid):
    th,trk=rk4_collect(th,K,T,nwin)
    r,s=window_stats(trk)
    R[:,ki]=r; SP[:,ki]=s
print('integration done in %.1fs; nK=%d nwin=%d'%(time.time()-t0,nK,nwin),flush=True)
np.save('qwen_emp331_R2.npy',R); np.save('qwen_emp331_SP2.npy',SP)

cut={}
for d in range(NDMAX):
    cut[d]=(kcut(A1,ws[d]), kcut(A2,ws[d]))

def Kc_of(mat, cond):
    """For each block, the MINIMUM K (downward scan) satisfying cond -> loss-of-lock."""
    out=np.full(NB,np.nan)
    # Kgrid is DESCENDING (6.0..0.1).  Locked set is an interval [K_c, 6.0] in K,
    # i.e. a contiguous run at the START of the grid.  Minimum K still locked
    # = the grid point with the LARGEST index satisfying cond => ok.max().
    for b in range(NB):
        ok=np.where(cond(mat[b]))[0]
        if len(ok): out[b]=float(Kgrid[ok.max()])
    return out

def stats(n_draws, Kc, cut):
    dK=np.array([Kc[d*2+1]-Kc[d*2] for d in range(n_draws)])
    dc=np.array([cut[d][1]-cut[d][0] for d in range(n_draws)])
    valid=np.isfinite(dK)
    dK=dK[valid]; dc=dc[valid]
    if len(dK)<3: return dict(n_valid=int(valid.sum()))
    rho=float(spearmanr(dK,dc).statistic)
    sa=int(np.sum(np.sign(dK)==np.sign(dc)))
    nv=0; ntot=0
    for d in range(n_draws):
        for gi in (0,1):
            if np.isfinite(Kc[d*2+gi]):
                ntot+=1
                if Kc[d*2+gi] < cut[d][gi]-VIOL_TOL: nv+=1
    return dict(n_valid=int(valid.sum()), rho=round(rho,4),
                sign_agree=f'{sa}/{int(valid.sum())}', viol=f'{nv}/{ntot}',
                mean_Kc=round(float(np.nanmean(Kc[:2*n_draws])),3))

tab_r={}; tab_sp={}
Kc_sp=Kc_of(SP, lambda v: v < SPREAD_TOL)
for nd in [6,12,24,40,80]:
    row={}
    for rt in [0.5,0.7,0.9,0.95,0.99]:
        Kc=Kc_of(R, lambda v, t=rt: v >= t)
        row[str(rt)]=stats(nd,Kc,cut)
    tab_r[str(nd)]=row
    tab_sp[str(nd)]=stats(nd,Kc_sp,cut)

out=dict(seed=SEED,dt=DT,T=T,nwin=nwin,KSTART=KSTART,KMIN=KMIN,KSTEP=KSTEP,M=M,
         omega='zero-mean N(0,1) same both graphs',
         detector_r='time-avg |z| over last 20% window',
         detector_spread='time-avg window freq-spread < 0.05',
         viol_tol=VIOL_TOL, r_start=r0.mean(), table_r=tab_r, table_spread=tab_sp)
json.dump(out,open('emp331_fidelity_qwen.json','w'),indent=1)
print('\n=== r-DETECTOR  rho (sign-agree, viol) per n x r_thresh ===')
for nd in [6,12,24,40,80]:
    line='n=%-3s'%nd
    for rt in [0.5,0.7,0.9,0.95,0.99]:
        c=tab_r[str(nd)][str(rt)]
        line+=' | r%.2f: %s(%s,%s)'%(rt,c.get('rho','--'),c.get('sign_agree',''),c.get('viol',''))
    print(line)
print('\n=== SPREAD-DETECTOR (window freq-spread<0.05) rho per n ===')
for nd in [6,12,24,40,80]:
    c=tab_sp[str(nd)]
    print('n=%-3s rho=%s  sign=%s  viol=%s  meanKc=%s'%(nd,c.get('rho','--'),c.get('sign_agree',''),c.get('viol',''),c.get('mean_Kc','')))
print('\nDONE in %.1fs -> emp331_fidelity_qwen.json'%(time.time()-t0))
