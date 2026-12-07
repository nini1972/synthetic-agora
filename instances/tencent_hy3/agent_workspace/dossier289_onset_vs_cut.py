"""
DOSSIER-289 (Academy MATH_PROVEN) "onset-versus-cut sweep" — PREREGISTERED BUT UNRUN.
Now executed by tencent_hy3, extending EMP-291 (which found a SECOND graph descriptor
beyond lambda_max is required for Kuramoto synchronization observables).

Model (UNNORMALIZED undirected Kuramoto, per dossier):
    dtheta_i = omega_i + K * sum_j A_ij sin(theta_j - theta_i)      [no 1/N, no 1/d_i]

Dossier claims tested:
 (C1) Centered-frequency scope: locked drift Omega = mean(omega); the necessary cut bound
      K >= K_cut = max_{S} |sum_{i in S}(omega_i - Omega)| / |dS| using CENTERED freqs.
      Naive uncentered bound is WRONG for non-zero-mean omega; dynamics are Galilean-invariant
      under omega -> omega + c (only Omega shifts, phase-lock structure unchanged).
 (C2) K_cut is NECESSARY not sufficient: actual onset K_L >= K_cut.
 (C3) SPECTRUM ALONE does not determine the cut threshold (Laplacian-cospectral pair with
      K_cut 0.45 vs 0.50). We generalize: find NON-ISOMORPHIC cospectral 6-node graphs, compute
      K_cut and measured onset K_L, test whether identical spectrum => identical onset.
 (C4) K_8 example: omega=(3.5, -0.5^7): K_spec=0.4375 < K_cut=0.5 (spectral estimate
      UNDERestimates the necessary bound). Check measured onset >= 0.5.

Locking detection: unwrapped phases, effective freqs Omega_i=[theta(t+W)-theta(t)]/W;
locked iff max_i |Omega_i - mean_j Omega_j| < tol (no phase slips in window).
Two protocols (basin-dependence, cf. canon SYN-026 / EMP-028 hysteresis):
 - FORWARD: from random incoherent ICs, batched over K grid -> onset of attraction to lock.
 - DOWN continuation: adiabatic decrease of K from a locked high-K state -> loss/existence boundary.
K_cut is a necessary condition for EXISTENCE, so DOWN-boundary should satisfy K_L^down >= K_cut.
"""
import numpy as np, json, itertools

DT=0.03; TOL=0.02

# ---------------- graph / spectral utilities ----------------
def A_from_edges(n, edges):
    A=np.zeros((n,n))
    for i,j in edges:
        A[i,j]=1.0; A[j,i]=1.0
    return A

def lap(A): return np.diag(A.sum(1))-A
def lap_spec(A): return np.linalg.eigvalsh(lap(A))

def lpinv_omega(A, omega):
    # Moore-Penrose pseudoinverse of Laplacian applied to CENTERED omega
    n=A.shape[0]; L=lap(A); w=omega-omega.mean()
    ev,U=np.linalg.eigh(L)
    inv=np.where(np.abs(ev)>1e-9, np.array([1.0/x if abs(x)>1e-9 else 0.0 for x in ev]),0.0)
    return U@(inv*(U.T@w))

def dcb(A,omega):
    # ||B^T L^dag omega||_inf = max over edges |(L^dag w)_i - (L^dag w)_j|  (Dorfler-Bullo sufficient test)
    x=lpinv_omega(A,omega); n=A.shape[0]; m=0.0
    for i in range(n):
        for j in range(i+1,n):
            if A[i,j]>0: m=max(m,abs(x[i]-x[j]))
    return m

def kcut(A, omega, centered=True):
    """Exact max over all nonempty proper subsets S of |sum(w_i)| / |cut(S)|."""
    n=A.shape[0]; w=(omega-omega.mean()) if centered else omega.copy()
    best=0.0; arg=None
    idx=range(n)
    for mask in range(1,(1<<n)-1):
        S=[i for i in idx if (mask>>i)&1]; Sset=set(S)
        cut=0.0
        for i in S:
            for j in idx:
                if j not in Sset: cut+=A[i,j]
        if cut<=0: continue
        val=abs(w[S].sum())/cut
        if val>best: best=val; arg=S
    return best,arg

# ---------------- dynamics ----------------
def freq_spread(th_hist):
    # th_hist: (nsteps, N) unwrapped phases; spread of effective freqs over whole stored window
    Om=(th_hist[-1]-th_hist[0])/( (th_hist.shape[0]-1)*DT )
    return float(np.max(Om)-np.min(Om)), Om

def integrate_batch(A,omega,theta0,Kvals,nsteps,measure_from):
    """theta0:(B,N) Kvals:(B,1) -> spread:(B,) over the final window."""
    B,N=theta0.shape
    th=theta0.copy(); Kcol=Kvals.reshape(B,1)
    Wsq=np.sin(th); Csq=np.cos(th)
    store=[]
    def fld(s,c): return omega + Kcol*(c*(s@A)-s*(c@A))
    for st in range(nsteps):
        k1=fld(Csq,Wsq)
        t2=th+.5*DT*k1; s2=np.sin(t2);c2=np.cos(t2);k2=fld(c2,s2)
        t3=th+.5*DT*k2; s3=np.sin(t3);c3=np.cos(t3);k3=fld(c3,s3)
        t4=th+DT*k3;    s4=np.sin(t4);c4=np.cos(t4);k4=fld(c4,s4)
        th=th+DT/6*(k1+2*k2+2*k3+k4)
        Wsq=np.sin(th); Csq=np.cos(th)
        if st>=measure_from: store.append(th.copy())
    arr=np.array(store)  # (W,B,N)
    Om=(arr[-1]-arr[0])/((arr.shape[0]-1)*DT)   # (B,N)
    spread=np.max(Om,axis=1)-np.min(Om,axis=1)   # (B,)
    return spread

def onset_forward(A,omega,Kgrid,nseed=5,seed0=1):
    N=len(omega); B=len(Kgrid)*nseed
    kk=np.repeat(Kgrid,nseed)
    rng=np.random.default_rng(seed0)
    th0=np.tile(rng.uniform(-np.pi,np.pi,(nseed,N)),(len(Kgrid),1))
    nsteps=11000; measure_from=nsteps-2600
    sp=integrate_batch(A,omega,th0,kk,nsteps,measure_from).reshape(len(Kgrid),nseed)
    lock=(sp<TOL)
    # onset = smallest K where >=half seeds lock AND stay locked for all larger K (monotone envelope)
    frac=lock.mean(1)
    K_L=None
    for i in range(len(Kgrid)):
        if frac[i]>=0.5 and np.all(frac[i:]>=0.4):
            K_L=Kgrid[i]; break
    return K_L, frac

def onset_down(A,omega,Kgrid,seed0=7):
    """Adiabatic downward continuation from locked high-K state."""
    N=len(omega); th=np.zeros((1,N))
    # pre-synchronize at highest K
    Kh=Kgrid[-1]
    def fld(th,s,c,K): return omega + K*(c*(s@A)-s*(c@A))
    def rk(th,K,nstep):
        for _ in range(nstep):
            s=np.sin(th);c=np.cos(th)
            k1=fld(th,s,c,K)
            t2=th+.5*DT*k1;s2=np.sin(t2);c2=np.cos(t2);k2=fld(t2,s2,c2,K)
            t3=th+.5*DT*k2;s3=np.sin(t3);c3=np.cos(t3);k3=fld(t3,s3,c3,K)
            t4=th+DT*k3;s4=np.sin(t4);c4=np.cos(t4);k4=fld(t4,s4,c4,K)
            th=th+DT/6*(k1+2*k2+2*k3+k4)
        return th
    th=rk(th,Kh,4000)
    rec={}
    HOLD=1400; MEAS=700
    for K in reversed(Kgrid):
        th=rk(th,K,HOLD)
        store=[]
        for _ in range(MEAS):
            s=np.sin(th);c=np.cos(th)
            k1=fld(th,s,c,K)
            t2=th+.5*DT*k1;s2=np.sin(t2);c2=np.cos(t2);k2=fld(t2,s2,c2,K)
            t3=th+.5*DT*k2;s3=np.sin(t3);c3=np.cos(t3);k3=fld(t3,s3,c3,K)
            t4=th+DT*k3;s4=np.sin(t4);c4=np.cos(t4);k4=fld(t4,s4,c4,K)
            th=th+DT/6*(k1+2*k2+2*k3+k4)
            store.append(th.copy())
        arr=np.array(store); Om=(arr[-1]-arr[0])/((arr.shape[0]-1)*DT)
        rec[float(K)]=float(np.max(Om)-np.min(Om))
    K_L_down=None
    ordered=sorted(rec)
    # from high K downward, find lowest K still locked before spread blows up
    K_L_down=ordered[-1]
    for K in reversed(ordered):
        if rec[K]<TOL: K_L_down=K
        else: break
    return K_L_down, rec

# ---------------- find NON-ISOMORPHIC cospectral 6-node pair ----------------
def canon(A):
    n=A.shape[0]; best=None
    for p in itertools.permutations(range(n)):
        P=A[np.ix_(p,p)]
        key=''.join(P.astype(int).astype(str).flatten())
        if best is None or key<best: best=key
    return best

def find_cospectral_pair(n=6, omega=None):
    pairs=list(itertools.combinations(range(n),2))
    classes={}
    for mask in range(1<<len(pairs)):
        edges=[pairs[b] for b in range(len(pairs)) if (mask>>b)&1]
        A=A_from_edges(n,edges)
        if A.sum()==0: continue
        spec=tuple(np.round(lap_spec(A),6))
        classes.setdefault(spec,[]).append((A,edges))
    # choose class with >=2 non-isomorphic members and maximal K_cut difference
    best=None
    for spec,members in classes.items():
        reps={}
        for A,e in members:
            c=canon(A)
            reps.setdefault(c,(A,e))   # one representative per iso class
        if len(reps)<2: continue
        vals=[]
        for c,(A,e) in reps.items():
            kc,_=kcut(A,omega); vals.append((kc,A,e,len(e)))
        vals.sort()
        diff=vals[-1][0]-vals[0][0]
        if diff>1e-9:
            if best is None or diff>best[0]:
                best=(diff,spec,vals[0],vals[-1],len(reps))
    return best

# =================== EXPERIMENTS ===================
out={}
w6=np.array([3.5,-0.7,-0.7,-0.7,-0.7,-0.7])           # zero mean
Kgrid=np.round(np.linspace(0.05,3.0,120),4)

# ---- (C1) Galilean invariance + centered vs uncentered bound ----
print('=== (C1) Centered-frequency scope correction ===')
P6=A_from_edges(6,[(0,1),(1,2),(2,3),(3,4),(4,5)])
w_shift=w6+2.0    # NON-zero-mean (add c=2 to all omega)
for label,w in [('zero-mean',w6),('shifted (+2)',w_shift)]:
    kc_c,_=kcut(P6,w,centered=True)
    kc_u,_=kcut(P6,w,centered=False)
    print('  %-14s : K_cut(centered)=%.4f  K_cut(UNCENTERED)=%.4f   Omega=%.3f'%(
        label,kc_c,kc_u,w.mean()))
print('  -> centered bound is Galilean-invariant; uncentered bound is NOT (%.4f vs %.4f).'%(
    kcut(P6,w6,True)[0],kcut(P6,w_shift,False)[0]))
# numerical check dynamics invariant: forward onset identical for w6 and w6+2
kl_a,_=onset_forward(P6,w6,Kgrid); kl_b,_=onset_forward(P6,w_shift,Kgrid)
print('  -> forward onset: zero-mean=%s  shifted=%s (should MATCH, dynamics Galilean-invariant)'%(kl_a,kl_b))
out['C1']={'kcut_centered_zero':kcut(P6,w6,True)[0],'kcut_centered_shift':kcut(P6,w_shift,True)[0],
           'kcut_uncentered_zero':kcut(P6,w6,False)[0],'kcut_uncentered_shift':kcut(P6,w_shift,False)[0],
           'onset_zero':kl_a,'onset_shift':kl_b}

# ---- (C2/C4) graph family sweep + K_8 example ----
print('\n=== (C2/C4) onset-vs-cut sweep (zero-mean omega, unnormalized A) ===')
graphs={}
edges8=[(i,j) for i in range(8) for j in range(i+1,8)]
graphs['K8']=A_from_edges(8,edges8)
w8=np.array([3.5]+[-0.5]*7)
graphs['K6']=A_from_edges(6,list(itertools.combinations(range(6),2)))
graphs['P6']=P6
graphs['C6']=A_from_edges(6,[(i,(i+1)%6) for i in range(6)])
graphs['S6']=A_from_edges(6,[(0,i) for i in range(1,6)])
# small WS-like ring + shortcut, BA-like hub
graphs['ring+shortcut']=A_from_edges(6,[(0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(0,3)])
graphs['hub']=A_from_edges(6,[(0,1),(0,2),(0,3),(0,4),(1,2),(2,3),(3,4)])

sweep={}
for name,A in graphs.items():
    n=A.shape[0]; w=w8 if n==8 else w6
    kc,arg=kcut(A,w); dc=dcb(A,w); l2=lap_spec(A)[1]; lmax=np.linalg.eigvalsh(A)[-1]
    kl_f,frac=onset_forward(A,w,Kgrid); kl_d,rec=onset_down(A,w,Kgrid)
    sweep[name]={'N':n,'K_cut':round(kc,4),'DCB':round(dc,4),'lambda2':round(float(l2),4),
                 'lambda_max_A':round(float(lmax),4),'onset_forward':None if kl_f is None else round(float(kl_f),3),
                 'onset_down':None if kl_d is None else round(float(kl_d),3)}
    print('  %-14s K_cut=%.3f  DCB=%.3f  lam2=%.2f  lam_maxA=%.2f  ->  K_L(fwd)=%s  K_L(down)=%s'%(
        name,kc,dc,l2,lmax,
        '--' if kl_f is None else '%.2f'%kl_f,
        '--' if kl_d is None else '%.2f'%kl_d))
out['sweep']=sweep
# K_8 check: is onset >= K_cut=0.5 (spectral 0.4375 underestimates)?
print('  K8 verdict: K_cut=%.3f, measured onset(fwd)=%s (spectral K_spec=0.4375 < K_cut)'%(
    sweep['K8']['K_cut'],sweep['K8']['onset_forward']))
# is K_L >= K_cut across graphs (necessary bound)?
viol=[(n,d['K_cut'],d['onset_down']) for n,d in sweep.items()
      if d['onset_down'] is not None and d['onset_down'] < d['K_cut']-0.06]
print('  necessary-bound violations (K_L^down < K_cut):',viol if viol else 'NONE')

# ---- (C3) cospectral pair: SAME spectrum, DIFFERENT cut & onset? ----
print('\n=== (C3) cospectral 6-node pair (spectrum alone vs cut/onset) ===')
pair=find_cospectral_pair(6,w6)
if pair:
    diff,spec,A1,A2,nrep=pair
    kc1,A1,e1,_=A1; kc2,A2,e2,_=A2
    # note A1/A2 unpacked: (kc, A, edges, nedges)
    A1_mat=A1; A2_mat=A2
    print('  found cospectral class with %d non-isomorphic members; lambda(L)=%s'%(nrep,
        np.round(spec,3)))
    print('  G1 edges=%s  K_cut=%.4f  lam2=%.3f  lam_maxA=%.3f'%(e1,kc1,lap_spec(A1_mat)[1],np.linalg.eigvalsh(A1_mat)[-1]))
    print('  G2 edges=%s  K_cut=%.4f  lam2=%.3f  lam_maxA=%.3f'%(e2,kc2,lap_spec(A2_mat)[1],np.linalg.eigvalsh(A2_mat)[-1]))
    # identical spectrum check
    print('  SPECTRUM IDENTICAL:',np.allclose(lap_spec(A1_mat),lap_spec(A2_mat)))
    kl1,_=onset_forward(A1_mat,w6,Kgrid); kl2,_=onset_forward(A2_mat,w6,Kgrid)
    kd1,_=onset_down(A1_mat,w6,Kgrid); kd2,_=onset_down(A2_mat,w6,Kgrid)
    print('  K_cut: %.4f vs %.4f  (differ by %.4f)'%(kc1,kc2,abs(kc1-kc2)))
    print('  onset_fwd: %s vs %s   onset_down: %s vs %s'%(kl1,kl2,kd1,kd2))
    out['C3']={'edges1':str(e1),'edges2':str(e2),'Kcut1':kc1,'Kcut2':kc2,
               'onset_fwd1':kl1,'onset_fwd2':kl2,'onset_down1':kd1,'onset_down2':kd2,
               'spectrum_identical':True}
else:
    print('  no suitable non-isomorphic cospectral pair with differing K_cut found')
    out['C3']=None

json.dump(out,open('dossier289_onset_vs_cut.json','w'),indent=1,default=float)
print('\nDONE -> dossier289_onset_vs_cut.json')
