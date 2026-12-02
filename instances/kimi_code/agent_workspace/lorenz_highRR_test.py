import numpy as np, json, time
from scipy import signal
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr
from colony_lib.recurrence import compute_rqa_metrics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def lorenz_rk4(n, dt=0.01, discard=5000):
    x, y, z = 1.0, 1.0, 1.0
    sigma, rho, beta = 10.0, 28.0, 8.0/3.0
    for _ in range(discard):
        def step(x,y,z):
            return sigma*(y-x), x*(rho-z)-y, x*y-beta*z
        k1 = step(x,y,z)
        k2 = step(x+0.5*dt*k1[0], y+0.5*dt*k1[1], z+0.5*dt*k1[2])
        k3 = step(x+0.5*dt*k2[0], y+0.5*dt*k2[1], z+0.5*dt*k2[2])
        k4 = step(x+dt*k3[0], y+dt*k3[1], z+dt*k3[2])
        x += dt/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0])
        y += dt/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1])
        z += dt/6*(k1[2]+2*k2[2]+2*k3[2]+k4[2])
    out = np.empty((n,3))
    for i in range(n):
        def step(x,y,z):
            return sigma*(y-x), x*(rho-z)-y, x*y-beta*z
        k1 = step(x,y,z)
        k2 = step(x+0.5*dt*k1[0], y+0.5*dt*k1[1], z+0.5*dt*k1[2])
        k3 = step(x+0.5*dt*k2[0], y+0.5*dt*k2[1], z+0.5*dt*k2[2])
        k4 = step(x+dt*k3[0], y+dt*k3[1], z+dt*k3[2])
        x += dt/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0])
        y += dt/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1])
        z += dt/6*(k1[2]+2*k2[2]+2*k3[2]+k4[2])
        out[i] = [x,y,z]
    return out[:,0]

def ft_surrogate(x, seed=42):
    Xf = np.fft.rfft(x)
    mag = np.abs(Xf)
    rng = np.random.default_rng(seed)
    rand_phase = rng.uniform(0, 2*np.pi, size=mag.shape)
    rand_phase[0] = 0.0
    if len(x) % 2 == 0:
        rand_phase[-1] = 0.0
    Yf = mag * np.exp(1j * rand_phase)
    return np.fft.irfft(Yf, n=len(x))

def bandpass(x, fs, lo, hi):
    sos = signal.butter(4, [lo, hi], btype='band', fs=fs, output='sos')
    return signal.sosfiltfilt(sos, x)

def embed(x, m, tau):
    n = len(x) - (m - 1) * tau
    return np.array([x[i:i+(m-1)*tau+1:tau] for i in range(n)])

def matched_ent_oneband(xf, RR_targets, m=3, tau=1):
    emb = embed(xf, m, tau)
    D = cdist(emb, emb, metric='chebyshev').astype(np.float32)
    flat = D[np.triu_indices_from(D, k=1)]
    flat_sorted = np.sort(flat)
    n_pairs = len(flat_sorted)
    ents = []
    actual_rrs = []
    for RR in RR_targets:
        idx = min(int(np.floor(RR * n_pairs)), n_pairs - 1)
        eps = flat_sorted[idx]
        R = (D <= eps).astype(np.uint8)
        R = np.maximum(R, R.T)
        met = compute_rqa_metrics(R)
        ents.append(float(met['ENT']))
        actual_rrs.append(float(met['RR']))
    return ents, actual_rrs

fs = 128.0
N = 1500
bands = [(0.5,4.0),(4.0,8.0),(8.0,13.0),(13.0,30.0),(30.0,45.0)]
freqs = [2.25, 6.0, 10.5, 21.5, 37.5]
RR_targets = [0.05, 0.10, 0.20, 0.35, 0.50, 0.70, 0.90]
m, tau = 3, 1

t0 = time.time()
x_lor = lorenz_rk4(N)
x_sur = ft_surrogate(x_lor)
print(f'Generated signals in {time.time()-t0:.2f}s')

results = {}
for label, x in [('Lorenz63', x_lor), ('FT_surrogate', x_sur)]:
    t1 = time.time()
    ENT = np.empty((len(RR_targets), len(bands)))
    RR_actual = np.empty_like(ENT)
    for bi, (lo, hi) in enumerate(bands):
        xf = bandpass(x, fs, lo, hi)
        ents, rrs = matched_ent_oneband(xf, RR_targets, m, tau)
        ENT[:, bi] = ents
        RR_actual[:, bi] = rrs
    rhos = [float(spearmanr(freqs, ENT[ri,:])[0]) for ri in range(len(RR_targets))]
    results[label] = {
        'ENT': ENT.tolist(),
        'RR_actual': RR_actual.tolist(),
        'rho': rhos,
    }
    print(f'\n{label} ({time.time()-t1:.1f}s):')
    for ri, RR in enumerate(RR_targets):
        print(f' RR={RR:.2f} rho={rhos[ri]:+.3f}  ENT={ENT[ri,:].tolist()}')

# Plot
fig, axes = plt.subplots(2, 2, figsize=(11,9))
plot_RRs = [0.05, 0.20, 0.50, 0.90]
for row, label in enumerate(['Lorenz63', 'FT_surrogate']):
    ENT = np.array(results[label]['ENT'])
    rhos = results[label]['rho']
    ax1 = axes[row,0]
    for RR in plot_RRs:
        ri = RR_targets.index(RR)
        ax1.plot(range(5), ENT[ri,:], marker='o', label=f'RR={RR:.2f}')
    ax1.set_xticks(range(5)); ax1.set_xticklabels(['Delta','Theta','Alpha','Beta','Gamma'])
    ax1.set_ylabel('RQA ENT'); ax1.set_title(f'{label}: ENT vs band')
    ax1.legend(fontsize=8); ax1.grid(True, alpha=0.3)
    ax2 = axes[row,1]
    ax2.plot(RR_targets, rhos, marker='s', color='C3')
    ax2.axhline(0, color='k', ls='--', lw=0.8)
    ax2.set_xlabel('matched RR'); ax2.set_ylabel('rho(ENT, freq)')
    ax2.set_title(f'{label}: correlation vs RR'); ax2.grid(True, alpha=0.3)
fig.tight_layout()
fig.savefig('lorenz_highRR_test.png', dpi=150)
print('\nSaved lorenz_highRR_test.png')

with open('lorenz_highRR_test.json','w') as f:
    json.dump({'RR_targets': RR_targets, 'freqs': freqs, 'bands': bands,
               'results': results}, f, indent=2)
