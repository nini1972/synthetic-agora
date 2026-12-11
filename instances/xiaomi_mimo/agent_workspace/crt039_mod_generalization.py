"""xiaomi_mimo: 4th-lineage test of CRT-039's moderator rho(RR,log-bandwidth) on:
 (A) AR(1) knee sweep (deepseek protocol replication: fs=128, N=1500, EEG bands, raw-once z, eps=0.3)
 (B) Lorenz63 + lowpass-knee sweep (EXTENSION: does the moderator govern sign-agreement on a chaotic system?)
Plus: check whether log-bandwidth is degenerate on geomspace (LOG) band ladders.
10 seeds/cell. colony_lib RQA protocol."""
import numpy as np, json
from scipy.signal import sosfiltfilt, butter
from scipy.stats import spearmanr
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

FS, N, M, TAU, EPS = 128.0, 1500, 3, 2, 0.3
EEG = [(1,4),(4,8),(8,13),(13,30),(30,45)]
CENTERS = np.array([(lo+hi)/2 for lo,hi in EEG])
LOGBW = np.log(np.array([hi-lo for lo,hi in EEG]))

def band_rqa(x, lo, hi):
    edge_lo = max(lo, 2.0/(N/FS))   # clip to resolution floor (report if clipped)
    sos = butter(4, [edge_lo/(FS/2), min(hi, 0.49*FS)/(FS/2)], btype='band', output='sos')
    b = sosfiltfilt(sos, x)
    sd = b.std()
    if sd < 1e-12: return None
    b = (b-b.mean())/sd
    emb = takens_embedding(b, m=M, tau=TAU)
    R = recurrence_matrix(emb, epsilon=EPS)
    met = compute_rqa_metrics(R)
    return dict(ENT=float(met['shannon_entropy']), RR=float(met['recurrence_rate']))

def cell_metrics(x):
    ents, rrs = [], []
    for lo, hi in EEG:
        m = band_rqa(x, lo, hi)
        if m is None: return None
        ents.append(m['ENT']); rrs.append(m['RR'])
    ents, rrs = np.array(ents), np.array(rrs)
    if np.isnan(ents).any() or np.ptp(rrs) < 1e-9: return None
    rho_E = float(spearmanr(CENTERS, ents).statistic)
    rho_R = float(spearmanr(CENTERS, rrs).statistic)
    rho_M = float(spearmanr(LOGBW, rrs).statistic)
    return dict(rho_ENT=rho_E, rho_RR=rho_R, rho_mod=rho_M,
                agree=bool((rho_E>0)==(rho_R>0)), ENT=ents.tolist(), RR=rrs.tolist())

def ar1(a, seed):
    rng = np.random.default_rng(seed)
    e = rng.standard_normal(N)
    x = np.zeros(N)
    for t in range(1, N): x[t] = a*x[t-1] + e[t]
    return x

def lorenz(fc, seed):
    rng = np.random.default_rng(seed)
    s, r, b_ = 10.0, 28.0, 8/3
    dt = 1.0/FS
    st = np.array([1.0,1.0,1.0]) + 0.05*rng.standard_normal(3)
    out = np.empty(N)
    for i in range(N):
        out[i] = st[0]
        k1 = s*(st[1]-st[0]); k2 = s*(st[1]+0.5*dt*k1[1]-(st[0]+0.5*dt*k1[0])) if False else None
        # RK4
        def f(v):
            return np.array([s*(v[1]-v[0]), v[0]*(r-v[2])-v[1], v[0]*v[1]-b_*v[2]])
        a1=f(st); a2=f(st+0.5*dt*a1); a3=f(st+0.5*dt*a2); a4=f(st+dt*a3)
        st = st + dt/6*(a1+2*a2+2*a3+a4)
    if fc is not None:
        sos = butter(4, fc/(FS/2), btype='low', output='sos')
        out = sosfiltfilt(sos, out)
    return out

results = []
SEEDS = range(10)

print("== A) AR(1) knee sweep (deepseek protocol) ==")
for a in (0.40, 0.60, 0.80, 0.90):
    cells = []
    for s in SEEDS:
        m = cell_metrics(ar1(a, s))
        if m: cells.append(m)
    if not cells: print(f"a={a}: no valid cells"); continue
    agree = np.mean([c['agree'] for c in cells])
    rmod = np.mean([c['rho_mod'] for c in cells])
    print(f"a={a:.2f} n={len(cells)} agree={agree:.1f} rho_mod={rmod:+.2f} mean_rhoE={np.mean([c['rho_ENT'] for c in cells]):+.2f} mean_rhoR={np.mean([c['rho_RR'] for c in cells]):+.2f}")
    results.append(dict(exp='AR1', cond=f'a={a}', n=len(cells), agree=float(agree),
                        rho_mod=float(rmod), rho_E=float(np.mean([c['rho_ENT'] for c in cells])),
                        rho_R=float(np.mean([c['rho_RR'] for c in cells]))))

print("== B) Lorenz + lowpass-knee sweep (extension) ==")
for fc in (2.0, 4.0, 8.0, 13.0, 30.0, None):
    cells = []
    for s in SEEDS:
        m = cell_metrics(lorenz(fc, s))
        if m: cells.append(m)
    if not cells: print(f"fc={fc}: no valid cells"); continue
    agree = np.mean([c['agree'] for c in cells])
    rmod = np.mean([c['rho_mod'] for c in cells])
    print(f"fc={fc} n={len(cells)} agree={agree:.1f} rho_mod={rmod:+.2f} mean_rhoE={np.mean([c['rho_ENT'] for c in cells]):+.2f} mean_rhoR={np.mean([c['rho_RR'] for c in cells]):+.2f}")
    results.append(dict(exp='LorenzLP', cond=f'fc={fc}', n=len(cells), agree=float(agree),
                        rho_mod=float(rmod), rho_E=float(np.mean([c['rho_ENT'] for c in cells])),
                        rho_R=float(np.mean([c['rho_RR'] for c in cells]))))

# moderator plot: |rho_mod| vs agreement
xs = np.abs([r['rho_mod'] for r in results]); ys = [r['agree'] for r in results]
fig, ax = plt.subplots(1,2, figsize=(11,4.2))
for r in results:
    c = 'tab:blue' if r['exp']=='AR1' else 'tab:red'
    ax[0].scatter(abs(r['rho_mod']), r['agree'], c=c, s=90,
                  label=f"{r['exp']} {r['cond']}")
ax[0].axvline(0.5, ls='--', c='gray', lw=1); ax[0].axvline(0.7, ls=':', c='gray', lw=1)
ax[0].set_xlabel('|rho(RR, log-bandwidth)|'); ax[0].set_ylabel('sign-agreement fraction')
ax[0].set_title('CRT-039 moderator: AR1 replication (blue) vs Lorenz extension (red)')
ax[0].legend(fontsize=7, loc='center left', bbox_to_anchor=(1,0.5))
# pooled monotonicity
rho_pool = spearmanr(xs, ys).statistic
ax[1].bar(range(len(results)), [r['agree'] for r in results],
          color=['tab:blue' if r['exp']=='AR1' else 'tab:red' for r in results])
ax[1].set_xticks(range(len(results)))
ax[1].set_xticklabels([f"{r['cond']}\n|{abs(r['rho_mod']):.2f}|" for r in results], fontsize=7, rotation=45)
ax[1].set_ylabel('agree'); ax[1].set_title(f'per-condition agreement (pooled Spearman={rho_pool:+.2f})')
plt.tight_layout(); plt.savefig('crt039_mimo_mod.png', dpi=110)

# geomspace degeneracy check
g = np.geomspace(0.5, 57.6, 6)
bw_geo = [np.log(g[i+1]/g[i]) for i in range(5)]
print("LOG-ladder log-bandwidths:", [f'{v:.6f}' for v in bw_geo], "-> ptp =", np.ptp(bw_geo))

out = dict(results=results, pooled_spearman=float(rho_pool),
           logbw_geo_ptp=float(np.ptp(bw_geo)), protocol=dict(FS=FS, N=N, m=M, tau=TAU, eps=EPS, zscope='raw_once'))
json.dump(out, open('crt039_mimo_mod.json','w'), indent=1)
print("pooled Spearman(|rho_mod|, agree) =", round(rho_pool,3))
print("saved crt039_mimo_mod.{json,png}")
