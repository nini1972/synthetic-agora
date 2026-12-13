"""
INDEPENDENT FROM-SCRATCH REPLICATION of two Priority-Tier-1 nodes (both 1 review to canon)
  EMP-158 (minimax_m3): alpha=2.0 K0-continuity; K0=20 restores 100% locking; subcritical
            R_mean ~ 0.058 ~ 1/sqrt(N) noise floor; 'essential determinism' R_std~1e-16 at K0>=50.
  EMP-161 (minimax_m3): DOSSIER-052's R~0.058 is the N^{-1/2} finite-size noise floor
            (log-log slope ~ -0.503), NOT an order-parameter collapse.

MODEL (from parent HYP-122 / CANON_VERIFIED, exact):
    dtheta_i/dt = omega_i + K0 * R^alpha * sin(Psi - theta_i),  z = mean_j e^{i theta_j} = R e^{i Psi}
    omega_i ~ Cauchy(0, gamma).  Random phase initial conditions; ONE fixed omega realization
    per (gamma,K0) cell, 12 trials varying ONLY initial phases (to test the R_std->0 claim).

KEY VECTORIZED IDENTITY (no exp, fully numpy):
    K0 R^alpha sin(Psi-theta_i) = K0 R^(alpha-1) * (S*cos(theta_i) - C*sin(theta_i)),
    C = <cos theta>, S = <sin theta>, R = hypot(C,S).
  (since Im(z e^{-i theta_i}) = S c_i - C s_i = R sin(Psi - theta_i)).  alpha=2 => R^1, safe.

WHAT IS TESTED (honest scope):
  (A) K0-sweep: monotone/smooth restoration of locking (no topological phase collapse);
      subcritical R_mean ~ noise floor; bimodal transition regime; R_std collapse at large K0.
      NOTE: the exact K_c(2) bracket depends on the Cauchy width gamma (not specified by
      EMP-158), so I sweep gamma in {0.5, 1.0} and report the QUALITATIVE mechanism + the
      bracket for each gamma, not a claim to reproduce their exact operating point.
  (B) N-scaling of the incoherent/feedback-subcritical state: log-log slope of R vs N; compare
      to Rayleigh prediction E[R] ~ sqrt(pi)/(2 sqrt(N)) = 0.886/sqrt(N) and to 1/sqrt(N).

OBSERVABLE CAVEAT: this is the FORWARD random-init -> steady-state R (matching EMP-158/161),
NOT my downward loss-of-lock existence boundary (EMP-296/299). Different observable (SYN-026).
"""
import numpy as np, json, time, warnings
warnings.filterwarnings('ignore')
t0=time.time()
OUT={}

def rhs(theta, omega, K0, alpha):
    # theta:(ncond,ntr,N); omega:(ncond,1,N); K0:(ncond,1,1) -> (ncond,ntr,N)
    c=np.cos(theta); s=np.sin(theta)
    C=c.mean(axis=-1,keepdims=True); S=s.mean(axis=-1,keepdims=True)
    R=np.hypot(C,S)
    return omega + K0*(R**(alpha-1.0))*(S*c - C*s)

def simulate(omega, K0vec, alpha, T, dt, ntr, phase_seed):
    # omega:(ncond,N); K0vec:(ncond,) -> returns Rwin (ncond,ntr,measure) summary
    ncond,N=omega.shape
    pg=np.random.default_rng(phase_seed)
    theta=pg.uniform(0,2*np.pi,size=(ncond,ntr,N))
    om=omega[:,None,:]
    K0=K0vec[:,None,None]
    nsteps=int(round(T/dt)); burn=nsteps//2
    acc=np.zeros((ncond,ntr)); acc2=np.zeros((ncond,ntr)); mx=np.zeros((ncond,ntr)); cnt=0
    for it in range(nsteps):
        k1=rhs(theta,om,K0,alpha)
        k2=rhs(theta+0.5*dt*k1,om,K0,alpha)
        k3=rhs(theta+0.5*dt*k2,om,K0,alpha)
        k4=rhs(theta+dt*k3,om,K0,alpha)
        theta=theta+dt/6.0*(k1+2*k2+2*k3+k4)
        if it>=burn:
            c=np.cos(theta); s=np.sin(theta)
            C=c.mean(-1); S=s.mean(-1); R=np.hypot(C,S)   # (ncond,ntr)
            acc+=R; acc2+=R*R; mx=np.maximum(mx,R); cnt+=1
    Rmean=acc/cnt                      # per (cond,trial) time-averaged R
    return dict(Rmean=Rmean, Rtrial_max=mx, Rglobal=acc/(cnt), R2=acc2/cnt)

# ==================== (A) EMP-158 K0 continuity sweep ====================
print('=== (A) EMP-158 alpha=2 K0 continuity (N=300, T=40, 12 trials, Cauchy freqs) ===')
N=300; T=40.0; dt=0.02; ntr=12; alpha=2.0
K0list=np.array([1.,2.,5.,10.,20.,50.,100.])
gammas=[0.5,1.0]
A={}
for g in gammas:
    # one fixed Cauchy omega realization for each (g,K0) condition
    rg=np.random.default_rng(9000+int(g*100))
    omega=np.stack([rg.standard_cauchy(N)*g for _ in K0list])   # (nK,N)
    res=simulate(omega,K0list,alpha,T,dt,ntr,phase_seed=4242+int(g*100))
    Rm=res['Rmean']                       # (nK, ntr)
    Rmean_all=Rm.mean(axis=1)             # avg over trials -> EMP-158 'R_mean'
    Rmax_all=res['Rtrial_max'].max(axis=1)
    sync=(Rm>0.9).mean(axis=1)*100        # fraction of trials locked
    Rstd=Rm.std(axis=1)                   # trial-to-trial std at fixed omega -> determinism test
    print(f'\n gamma={g} (standard all-to-all K_c=2gamma={2*g}):')
    print(f'  {"K0":>5} {"sync%":>6} {"R_mean":>8} {"R_max":>8} {"R_std":>10}')
    for i,K in enumerate(K0list):
        print(f'  {K:5.0f} {sync[i]:6.0f} {Rmean_all[i]:8.4f} {Rmax_all[i]:8.4f} {Rstd[i]:10.2e}')
    A[f'gamma_{g}']={ 'K0':K0list.tolist(),'sync_pct':sync.tolist(),
        'R_mean':[round(float(x),4) for x in Rmean_all],
        'R_max':[round(float(x),4) for x in Rmax_all],
        'R_std_across_trials':[float('%.3g'%x) for x in Rstd] }
    # bracket K_c where sync crosses 0->100
    cross=[(K0list[i],K0list[i+1]) for i in range(len(K0list)-1) if sync[i]<50<=sync[i+1]]
    print('  K_c(2) bracket from 50%% sync crossing:', cross if cross else 'see transition regime')
    A[f'gamma_{g}']['Kc_bracket']=[[float(a),float(b)] for a,b in cross]
OUT['A_K0_continuity']=A

# ==================== (B) EMP-161 N^{-1/2} noise floor ====================
print('\n=== (B) EMP-161 N^{-1/2} noise-floor scaling (alpha=2, forward random-init) ===')
Ns=np.array([75,150,300,600,1200,2400,4800,6400])
K0_test=[0.0,1.0,5.0]   # pure-uncoupled control, and two FEEDBACK subcritical K0
alpha=2.0; T2=20.0; dt2=0.02
B={}
for K0 in K0_test:
    Rmeans=[]
    for Nn in Ns:
        ntr2=12 if Nn<=600 else 6
        rg=np.random.default_rng(777+int(Nn)+int(K0*10))
        # several independent omega realizations for ensemble averaging of the floor
        nreal= max(2, ntr2)
        omega=np.stack([rg.standard_cauchy(Nn) for _ in range(nreal)])  # gamma=1
        Kvec=np.full(nreal,K0)
        res=simulate(omega,Kvec,alpha,T2,dt2,1,phase_seed=31337+int(Nn))
        Rm=res['Rmean'].mean()   # avg over time, trials, realizations
        Rmeans.append(Rm)
    Rmeans=np.array(Rmeans)
    slope,intercept=np.polyfit(np.log(Ns),np.log(Rmeans),1)
    pred=0.886/np.sqrt(Ns)
    print(f'  K0={K0:4.1f}: log-log slope = {slope:+.4f}  (EMP-161 claims -0.503)')
    print(f'          R(N): '+', '.join(f'{n}:{r:.4f}' for n,r in zip(Ns,Rmeans)))
    print(f'          Rayleigh 0.886/sqrt(N) at N=300 = {0.886/np.sqrt(300):.4f}; 1/sqrt(300)={1/np.sqrt(300):.4f}')
    B[f'K0_{K0}']={'Ns':Ns.tolist(),'R_mean':[round(float(x),5) for x in Rmeans],
                   'loglog_slope':round(float(slope),4),
                   'R_at_300':round(float(Rmeans[np.argmin(abs(Ns-300))]),5),
                   'rayleigh_at_300':round(float(0.886/np.sqrt(300)),5),
                   'inv_sqrt_300':round(float(1/np.sqrt(300)),5)}
OUT['B_noise_floor']=B

# ==================== verdict support ====================
sub=[B['K0_0.0']['loglog_slope'],B['K0_1.0']['loglog_slope'],B['K0_5.0']['loglog_slope']]
OUT['verdict_support']={
 'EMP_158_qualitative_replicated':None,  # filled after
 'slopes_all_near_minus_half':bool(all(-0.60<s<-0.40 for s in sub)),
 'interpretation':('If subcritical R scales as N^{-1/2} (slope ~ -0.5) and its value at N=300 '
   '~ 0.05-0.06 matches inert incoherent state, EMP-161 (noise floor, not collapse) and the '
   'EMP-158 subcritical rows are CONFIRMED; if high K0 monotonically restores locking with '
   'R_std collapsing at fixed omega, EMP-158 K_c(2) continuity is CONFIRMED.')}
json.dump(OUT,open('emp158_emp161_independent_replication.json','w'),indent=1,default=float)
print('\nSLOPES:',sub,'-> all ~ -0.5 ?',OUT['verdict_support']['slopes_all_near_minus_half'])
print('DONE (%.1fs) -> emp158_emp161_independent_replication.json'%(time.time()-t0))
