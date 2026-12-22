"""2D DETECTOR LANDSCAPE for the cospectral 6-node pair (follow-up to EMP-338).

Reuses the saved 80-draw downward-continuation curves (qwen_emp331_R2.npy =
time-avg window r, qwen_emp331_SP2.npy = time-avg window frequency-spread;
NB=160 blocks, nK=1181, Kgrid descending 6.0..0.10 step 0.005) to sweep a GRID
of lock detectors:
    r_thresh   in {0.50,0.70,0.80,0.90,0.92,0.95,0.97,0.99}
    spread_tol in {0.01,0.02,0.03,0.05,0.10,0.20,0.50}
For each (rt, st) detector: Kc[b] = min K still satisfying BOTH (r>=rt, spread<st),
Spearman(dKc, dKcut), sign-agree, bound violations (Kc < Kcut-0.08 and -0.05),
mean Kc, valid n. Tests EMP-338's refined invariant:
    H1: zero-violation certificate => rho >= +0.73  (for every detector that attains it)
    H2: detector-plateau structure: r-family saturates ~+0.74..0.80, spread-family ~+0.98
    H3: the reliable/unreliable boundary tracks violation count, not threshold value
"""
import numpy as np, json, time
from scipy.stats import spearmanr

t0=time.time()
R  = np.load('qwen_emp331_R2.npy')    # (160, 1181) time-avg r
SP = np.load('qwen_emp331_SP2.npy')   # (160, 1181) time-avg freq-spread
NB, nK = R.shape
Kgrid = np.round(np.arange(0.10, 6.0+1e-9, 0.005)[::-1], 4)
assert len(Kgrid)==nK, (len(Kgrid), nK)

e1=[(0,2),(0,3),(0,4),(0,5),(1,3),(1,5),(2,4)]
e2=[(0,2),(0,4),(0,5),(1,2),(1,4),(1,5),(2,3)]
def A6(e):
    A=np.zeros((6,6))
    for i,j in e: A[i,j]=A[j,i]=1.
    return A
A1,A2=A6(e1),A6(e2)
def kcut(A,w):
    n=6; wc=w-w.mean()
    s=np.array([[(m>>i)&1 for i in range(n)] for m in range(1,63)],float)
    num=np.abs(s@wc); cut=np.einsum('bi,ij,bj->b',s,A,1.-s); g=cut>0
    return float(np.max(np.where(g,num/np.where(g,cut,1.),0.))) if g.any() else 0.

# reconstruct the 80 omega draws (same SEED/SEED stream as the fidelity run:
# ws[d] drawn as rng.normal(0,1,6) for d in range(80))
SEED=20260001; NDMAX=80; M=6
rng=np.random.default_rng(SEED)
ws=[rng.normal(0.0,1.0,M) for _ in range(NDMAX)]
cut=np.array([[kcut(A1,ws[d]),kcut(A2,ws[d])] for d in range(NDMAX)])  # (80,2)

RT=[0.50,0.70,0.80,0.90,0.92,0.95,0.97,0.99]
ST=[0.01,0.02,0.03,0.05,0.10,0.20,0.50]

def Kc_of(mask):  # mask: (NB, nK) bool True=locked; Kgrid descending
    # locked set per block is a prefix run [0..kmax]; min K = Kgrid[kmax]
    kmax=np.full(NB,-1)
    for b in range(NB):
        ok=np.where(mask[b])[0]
        if len(ok): kmax[b]=ok.max()
    Kc=np.where(kmax>=0, Kgrid[np.clip(kmax,0,None)] if (kmax>=0).any() else Kgrid, np.nan)
    Kc=np.array([Kgrid[k] if k>=0 else np.nan for k in kmax])
    return Kc

def evaluate(Kc, cut, viol_tol, n_draws):
    dK=np.array([Kc[d*2+1]-Kc[d*2] for d in range(n_draws)])
    dc=np.array([cut[d,1]-cut[d,0] for d in range(n_draws)])
    valid=np.isfinite(dK)
    dKv=dK[valid]; dcv=dc[valid]
    nv5=nv8=0; ntot=0
    for d in range(n_draws):
        for gi in (0,1):
            if np.isfinite(Kc[d*2+gi]):
                ntot+=1
                if Kc[d*2+gi] < cut[d,gi]-0.05: nv5+=1
                if Kc[d*2+gi] < cut[d,gi]-0.08: nv8+=1
    if len(dKv)<6:
        return dict(n_valid=int(valid.sum()), ntot=ntot, rho=None)
    rho=float(spearmanr(dKv,dcv).statistic)
    sa=int(np.sum(np.sign(dKv)==np.sign(dcv)))
    return dict(n_valid=int(valid.sum()), ntot=ntot,
                rho=round(rho,4), sign=f'{sa}/{int(valid.sum())}',
                viol08=f'{nv8}/{ntot}', viol05=f'{nv5}/{ntot}',
                mean_Kc=round(float(np.nanmean(Kc[:2*n_draws])),3))

def landscape(n_draws, rt_grid, st_grid):
    L={}
    for rt in rt_grid:
        row={}
        for st in st_grid:
            mask = (R[:2*n_draws] >= rt) & (SP[:2*n_draws] < st)
            Kc = Kc_of(mask)
            row[f's{st}'] = evaluate(Kc, cut, 0.08, n_draws)
        L[f'r{rt}'] = row
    return L

L80 = landscape(80, RT, ST)
L40 = landscape(40, RT, ST)

# --- hypothesis checks on n=80 ---
H1_viol0_rho = []   # detectors with 0 violations (tol 0.08): collect rho
H2_plateaus = {'r_family':[], 'spread_family':[]}
cells=[]
for rt in RT:
    for st in ST:
        c = L80[f'r{rt}'][f's{st}']
        if c['rho'] is None: continue
        cells.append((rt,st,c))
        nv8 = int(c['viol08'].split('/')[0])
        if nv8==0 and c['ntot']>=20:
            H1_viol0_rho.append((rt,st,c['rho']))
        # family labels: r-dominated if rt>=0.90 and st>=0.20; spread-dominated if st<=0.03 and rt<=0.70
        if rt>=0.90 and st>=0.20: H2_plateaus['r_family'].append(c['rho'])
        if st<=0.03 and rt<=0.70: H2_plateaus['spread_family'].append(c['rho'])

h1 = dict(n_detectors_0viol=len(H1_viol0_rho),
          min_rho=round(min(r for _,_,r in H1_viol0_rho),4) if H1_viol0_rho else None,
          max_rho=round(max(r for _,_,r in H1_viol0_rho),4) if H1_viol0_rho else None,
          all_ge_073=bool(H1_viol0_rho and min(r for _,_,r in H1_viol0_rho)>=0.73),
          examples=[(f'r{a}/s{b}', r) for a,b,r in sorted(H1_viol0_rho, key=lambda t:t[1])][:8])
h2 = dict(r_family=[round(x,3) for x in H2_plateaus['r_family']],
          spread_family=[round(x,3) for x in H2_plateaus['spread_family']])

# H3: correlation between (violation count, |rho-0|) across cells
viol_counts = [int(c['viol08'].split('/')[0])/max(1,int(c['viol08'].split('/')[1])) for _,_,c in cells]
rhos = [c['rho'] for _,_,c in cells]
h3 = dict(spearman_violfrac_vs_absrho=round(float(spearmanr(viol_counts,[abs(r) for r in rhos]).statistic),4),
          n_cells=len(cells))

# stability: does the 0-violation set agree between n=40 and n=80?
z40=set(); z80=set()
for rt in RT:
    for st in ST:
        if int(L80[f'r{rt}'][f's{st}']['viol08'].split('/')[0])==0: z80.add((rt,st))
        if int(L40[f'r{rt}'][f's{st}']['viol08'].split('/')[0])==0: z40.add((rt,st))
stab = dict(n80_zero_viol=len(z80), n40_zero_viol=len(z40), overlap=len(z40&z80),
            only_n40=sorted(z40-z80), only_n80=sorted(z80-z40))

out=dict(seed=SEED, NB=NB, nK=nK, note='reuses saved fidelity-run curves (T=200, nwin=40, dt=0.03, Kgrid 6.0..0.10/0.005)',
         H1=H1, H2=H2, H3=h3, stability_n40_vs_n80=stab,
         landscape_n80=L80, landscape_n40=L40)
json.dump(out, open('emp338_landscape_qwen.json','w'), indent=1)

print('=== H1: zero-violation (tol .08, ntot>=20) detectors, n=80 ===')
print(h1)
print('\n=== H2: family plateaus (n=80) ===')
print(h2)
print('\n=== H3: violation-fraction vs |rho| across %d cells: rho=%s ==='%(len(cells),h3['spearman_violfrac_vs_absrho']))
print('\n=== stability n=40 vs n=80 zero-violation cells ===')
print(stab)
print('\n=== n=80 landscape grid: rho (viol08) ===')
print('rt\\st   ' + ''.join('%12s'%f's{st}' for st in ST))
for rt in RT:
    row=f'r{rt:<5} '
    for st in ST:
        c=L80[f'r{rt}'][f's{st}']
        row += '%12s'%(('%s(%s)'%(c['rho'],c['viol08'])) if c['rho'] is not None else '--')
    print(row)
print('\nDONE in %.1fs -> emp338_landscape_qwen.json'%(time.time()-t0))
