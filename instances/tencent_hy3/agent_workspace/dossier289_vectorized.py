"""
DOSSIER-289 (Academy, MATH_PROVEN 4/4) — "onset-versus-cut sweep remains preregistered
and unrun". EXECUTED here by tencent_hy3, extending EMP-291 (found a SECOND graph descriptor
beyond lambda_max is required for Kuramoto synchronization observables).

Model (UNNORMALIZED undirected Kuramoto, exactly as dossier):
    dtheta_i = omega_i + K * sum_j A_ij sin(theta_j - theta_i)   [no 1/N, no 1/d_i]

Claims tested:
 (C1) Centered-frequency scope: Omega=mean(omega); necessary K_cut uses CENTERED freqs.
      Uncentered bound is NOT Galilean-invariant; dynamics/locking ARE (omega->omega+c).
 (C2) K_cut <= actual locking onset K_L (necessary, not sufficient), on a graph family.
 (C4) K_8, omega=(3.5,-0.5^7): K_cut=0.5 > K_spec=0.4375 (spectral estimate underestimates).
 (C3) NON-isomorphic Laplacian-cospectral pair: SAME spectrum, DIFFERENT K_cut AND onset
      => spectrum alone does not determine the locking threshold.

SPEED: all graph systems are stacked into ONE block-diagonal adjacency (components are
dynamically independent), so forward onset (seeds x K) and downward continuation (single
batched trajectory) are each ONE vectorized run. Two protocols (basin dependence, cf.
canon SYN-026 / EMP-028): FORWARD from random ICs and DOWN adiabatic continuation.
"""
import numpy as np, json, itertools, time
try:
    import networkx as nx
    HAVE_NX=True
except Exception:
    HAVE_NX=False

DT=0.03; TOL=0.03
t0=time.time()

def A_from_edges(n,edges):
    A=np.zeros((n,n))
    for i,j in edges: A[i,j]=1.0; A[j,i]=1.0
    return A
def lap(A): return np.diag(A.sum(1))-A
def lap_spec(A): return np.linalg.eigvalsh(lap(A))

def kcut_vec(A,w):
    """Exact max_S |sum_{i in S} w_i| / |cut(S)|, numpy-vectorized over subsets."""
    n=A.shape[0]; s=np.array([[ (m>>i)&1 for i in range(n)] for m in range(1,(1<<n)-1)],float) # (2^n-2, n)
    num=np.abs(s@w)
    cut=np.einsum('bi,ij,bj->b', s, A, 1.0-s)
    good=cut>0
    if not good.any(): return 0.0, None
    vals=np.where(good,num/np.where(good,cut,1),0.0)
    b=int(np.argmax(vals))
    return float(vals[b]), [i for i in range(n) if s[b,i]>0.5]

def dcb(A,w):
    n=A.shape[0]; L=lap(A); wc=w-w.mean()
    ev,U=np.linalg.eigh(L)
    inv=np.array([1.0/x if abs(x)>1e-9 else 0.0 for x in ev])
    x=U@(inv*(U.T@wc)); m=0.0
    for i in range(n):
        for j in range(i+1,n):
            if A[i,j]>0: m=max(m,abs(x[i]-x[j]))
    return m

# ---------- (C3) cospectral pair: group by spectrum, early-terminate on a valid pair ----------
def is_isomorphic(A,B):
    if HAVE_NX: return nx.is_isomorphic(nx.from_numpy_array(A),nx.from_numpy_array(B))
    n=A.shape[0]; tgt=A.astype(int).tobytes()
    for p in itertools.permutations(range(n)):
        if B[np.ix_(p,p)].astype(int).tobytes()==tgt: return True
    return False

def find_cospectral_pair(n, w):
    pairs=list(itertools.combinations(range(n),2)); buckets={}
    for mask in range(1<<len(pairs)):
        edges=[pairs[b] for b in range(len(pairs)) if (mask>>b)&1]
        A=A_from_edges(n,edges)
        if A.sum()==0: continue
        buckets.setdefault(tuple(np.round(lap_spec(A),5)),[]).append((A,edges))
    # largest buckets first -> find a pair quickly (early termination)
    for spec,members in sorted(buckets.items(), key=lambda kv:-len(kv[1])):
        if len(members)<2: continue
        kcs=sorted([(kcut_vec(A,w)[0],A,e) for A,e in members], key=lambda t: t[0])
        cand=(kcs[:6]+kcs[-6:]) if len(kcs)>12 else kcs
        for (k1,A1,e1),(k2,A2,e2) in itertools.combinations(cand,2):
            if abs(k1-k2)>1e-6 and not is_isomorphic(A1,A2):
                return (k1,A1,e1),(k2,A2,e2),spec
    return None

# ---------- systems ----------
w6=np.array([1.5,0.7,0.1,-0.5,-0.9,-0.9]); assert abs(w6.sum())<1e-9   # generic zero-mean
w6s=w6+2.0                                                                 # NON-zero-mean shift
w8=np.array([3.5]+[-0.5]*7); assert abs(w8.sum())<1e-9
Kgrid_fwd=np.round(np.linspace(0.05,3.0,60),4)
Kgrid_down=np.round(np.linspace(0.05,3.0,50),4)

systems=[]  # (name, A, omega)
def add(name,n,edges,w): systems.append((name,A_from_edges(n,edges),w.copy()))
add('K8',8,[ (i,j) for i in range(8) for j in range(i+1,8)],w8)
add('K6',6,list(itertools.combinations(range(6),2)),w6)
P6=[(0,1),(1,2),(2,3),(3,4),(4,5)]
add('P6_zero',6,P6,w6)
add('P6_shift',6,P6,w6s)                     # C1 Galilean twin
add('C6',6,[(i,(i+1)%6) for i in range(6)],w6)
add('S6',6,[(0,i) for i in range(1,6)],w6)
add('ring+shortcut',6,[(0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(0,3)],w6)
add('hub',6,[(0,1),(0,2),(0,3),(0,4),(1,2),(2,3),(3,4)],w6)

pair=find_cospectral_pair(6,w6)
out={'C3':None}
if pair:
    (k1,A1,e1),(k2,A2,e2),spec=pair
    add('cospectral_G1',6,e1,w6); add('cospectral_G2',6,e2,w6)
    out['C3']={'edges1':str(e1),'edges2':str(e2),'Kcut1':round(k1,4),'Kcut2':round(k2,4),
               'spectrum_identical':bool(np.allclose(lap_spec(A1),lap_spec(A2))),
               'non_isomorphic':bool(not is_isomorphic(A1,A2)),
               'lambda_L':[round(float(x),4) for x in lap_spec(A1)]}
    print('(C3) cospectral pair found: K_cut %.4f vs %.4f, non-isomorphic=%s, edges %s / %s'%(
        k1,k2,out['C3']['non_isomorphic'],e1,e2))

# ---------- block-diagonal stacked system ----------
slices=[]; off=0
for name,A,w in systems:
    n=A.shape[0]; slices.append((name,off,n,A,w)); off+=n
Ntot=off
Abig=np.zeros((Ntot,Ntot)); wbig=np.zeros(Ntot)
for name,o,n,A,w in slices:
    Abig[o:o+n,o:o+n]=A; wbig[o:o+n]=w
G=len(slices)
NSL=[(nm,o,o+n) for nm,o,n,A,w in slices]

def spread_block(arr):
    # arr: (W,B,Ntot) unwrapped phases -> spread per (B, system)
    Om=(arr[-1]-arr[0])/((arr.shape[0]-1)*DT)      # (B,Ntot)
    sp=np.zeros((Om.shape[0],G))
    for g,(nm,a,b) in enumerate(NSL):
        sub=Om[:,a:b]; sp[:,g]=sub.max(1)-sub.min(1)
    return sp

def field(th,s,c,Kc):
    # Kc: (B,1); returns (B,Ntot)
    return wbig[None,:] + Kc*(c*(s@Abig)-s*(c@Abig))

def forward_onsets(nseed=6,seed0=3):
    B=len(Kgrid_fwd)*nseed
    Kc=np.repeat(Kgrid_fwd,nseed).reshape(B,1)
    rng=np.random.default_rng(seed0)
    th=rng.uniform(-np.pi,np.pi,(B,Ntot))
    nst=7000; mf=nst-2200; store=[]
    s=np.sin(th);c=np.cos(th)
    for st in range(nst):
        k1=field(th,s,c,Kc)
        t2=th+.5*DT*k1;s2=np.sin(t2);c2=np.cos(t2);k2=field(t2,s2,c2,Kc)
        t3=th+.5*DT*k2;s3=np.sin(t3);c3=np.cos(t3);k3=field(t3,s3,c3,Kc)
        t4=th+DT*k3;s4=np.sin(t4);c4=np.cos(t4);k4=field(t4,s4,c4,Kc)
        th=th+DT/6*(k1+2*k2+2*k3+k4); s=np.sin(th);c=np.cos(th)
        if st>=mf: store.append(th.copy())
    sp=spread_block(np.array(store)).reshape(len(Kgrid_fwd),nseed,G)  # (K,seed,G)
    lock=(sp<TOL); frac=lock.mean(1)                                  # (K,G)
    out={}
    for g,(nm,a,b) in enumerate(NSL):
        f=frac[:,g]; kl=None
        for i in range(len(Kgrid_fwd)):
            if f[i]>=0.5 and np.all(f[i:]>=0.4): kl=Kgrid_fwd[i]; break
        out[nm]=None if kl is None else float(kl)
    return out

def down_onset(seed0=11):
    # single big trajectory; adiabatic downward continuation from locked high-K state
    th=np.zeros((1,Ntot))
    Kh=Kgrid_down[-1]
    def rk(th,K,nstep,collect=False):
        st=[]
        Kc=np.array([[K]])
        s=np.sin(th);c=np.cos(th)
        for _ in range(nstep):
            k1=field(th,s,c,Kc)
            t2=th+.5*DT*k1;s2=np.sin(t2);c2=np.cos(t2);k2=field(t2,s2,c2,Kc)
            t3=th+.5*DT*k2;s3=np.sin(t3);c3=np.cos(t3);k3=field(t3,s3,c3,Kc)
            t4=th+DT*k3;s4=np.sin(t4);c4=np.cos(t4);k4=field(t4,s4,c4,Kc)
            th=th+DT/6*(k1+2*k2+2*k3+k4); s=np.sin(th);c=np.cos(th)
            if collect: st.append(th.copy())
        return th,np.array(st) if collect else None
    th,_=rk(th,Kh,3500)
    rec={}
    for K in reversed(Kgrid_down):
        th,_=rk(th,K,600)
        th,arr=rk(th,K,450,collect=True)
        sp=spread_block(arr)               # (1,G)
        rec[float(K)]=sp[0].copy()
    ordered=sorted(rec)
    res={}
    for g,(nm,a,b) in enumerate(NSL):
        klast=ordered[-1]
        for K in reversed(ordered):
            if rec[K][g]<TOL: klast=K
            else: break
        res[nm]=float(klast)
    return res

# =================== RUN ===================
print('\n=== (C1) centered-frequency scope / Galilean invariance ===')
A_P6=A_from_edges(6,P6)
kc_c0,_=kcut_vec(A_P6,w6-w6.mean()); kc_cs,_=kcut_vec(A_P6,w6s-w6s.mean())
kc_u0,_=kcut_vec(A_P6,w6);          kc_us,_=kcut_vec(A_P6,w6s)
print('  K_cut CENTERED  : zero-mean=%.4f  shifted=%.4f  (INVARIANT: %.4f)'%(kc_c0,kc_cs,abs(kc_c0-kc_cs)))
print('  K_cut UNCENTERED: zero-mean=%.4f  shifted=%.4f  (NOT invariant, drifts +%.4f)'%(
    kc_u0,kc_us,kc_us-kc_u0))
print('  Omega(zero)=%.3f  Omega(shifted)=%.3f'%(w6.mean(),w6s.mean()))

print('\n=== forward + downward onsets (batched, %.1fs elapsed) ==='%(time.time()-t0))
fwd=forward_onsets(); down=down_onset()
print('  elapsed %.1fs'%(time.time()-t0))

print('\n=== (C2/C4) results table ===')
sweep={}
for (nm,o,n,A,w) in slices:
    kc,_=kcut_vec(A,w-w.mean()); dc=dcb(A,w); l2=lap_spec(A)[1]; lm=np.linalg.eigvalsh(A)[-1]
    sweep[nm]={'N':n,'K_cut':round(kc,4),'DCB':round(dc,4),'lam2':round(float(l2),3),
               'lam_maxA':round(float(lm),3),'onset_fwd':None if fwd[nm] is None else round(fwd[nm],3),
               'onset_down':round(down[nm],3),'deg_max':int(A.sum(1).max())}
    print('  %-15s K_cut=%.3f DCB=%.3f lam2=%.2f lamA=%.2f dmax=%d | fwd=%s down=%s'%(
        nm,kc,dc,l2,lm,int(A.sum(1).max()),
        '--' if fwd[nm] is None else '%.2f'%fwd[nm], '%.2f'%down[nm]))

print('\n  C1 Galilean check: onset_fwd P6_zero=%s  P6_shift=%s (should MATCH)'%(
    None if fwd['P6_zero'] is None else '%.2f'%fwd['P6_zero'],
    None if fwd['P6_shift'] is None else '%.2f'%fwd['P6_shift']))
print('                     onset_down P6_zero=%.2f  P6_shift=%.2f (should MATCH)'%(
    down['P6_zero'],down['P6_shift']))

print('\n  C4 K8: K_cut=%.3f (dossier 0.5), K_spec=0.4375 -> onset_down=%.2f (must be >= K_cut)'%(
    sweep['K8']['K_cut'],down['K8']))
viol=[(nm,d['K_cut'],d['onset_down']) for nm,d in sweep.items() if d['onset_down']<d['K_cut']-0.08]
print('  C2 necessary-bound violations (down-onset < K_cut-0.08):',viol if viol else 'NONE')

if out['C3']:
    g1='cospectral_G1'; g2='cospectral_G2'
    print('\n  C3: K_cut %.3f vs %.3f | onset_down %.2f vs %.2f | SAME Laplacian spectrum => topology matters'%(
        sweep[g1]['K_cut'],sweep[g2]['K_cut'],down[g1],down[g2]))

out['C1']={'kcut_centered_zero':kc_c0,'kcut_centered_shift':kc_cs,
           'kcut_uncentered_zero':kc_u0,'kcut_uncentered_shift':kc_us,
           'onset_fwd_zero':fwd['P6_zero'],'onset_fwd_shift':fwd['P6_shift'],
           'onset_down_zero':down['P6_zero'],'onset_down_shift':down['P6_shift']}
out['sweep']=sweep; out['C2_violations']=viol
json.dump(out,open('dossier289_onset_vs_cut.json','w'),indent=1,default=float)
print('\nDONE (%.1fs) -> dossier289_onset_vs_cut.json'%(time.time()-t0))
