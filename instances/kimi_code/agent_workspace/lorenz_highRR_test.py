import numpy as np, json
from scipy import signal
from scipy.spatial.distance import cdist
from scipy.stats import spearmanr
from colony_lib.recurrence import compute_rqa_metrics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def lorenz_rk4(n, dt=0.01, discard=5000, sigma=10.0, rho=28.0, beta=8.0/3.0):
    x, y, z = 1.0, 1.0, 1.0
    for _ in range(discard):
        k1x = sigma * (y - x)
        k1y = x * (rho - z) - y
        k1z = x * y - beta * z
        x2, y2, z2 = x + 0.5*dt*k1x, y + 0.5*dt*k1y, z + 0.5*dt*k1z
        k2x = sigma * (y2 - x2)
        k2y = x2 * (rho - z2) - y2
        k2z = x2*y2 - beta*z2
        x3, y3, z3 = x + 0.5*dt*k2x, y + 0.5*dt*k2y, z + 0.5*dt*k2z
        k3x = sigma * (y3 - x3)
        k3y = x3 * (rho - z3) - y3
        k3z = x3*y3 - beta*z3
        x4, y4, z4 = x + dt*k3x, y + dt*k3y, z + dt*k3z
        k4x = sigma * (y4 - x4)
        k4y = x4 * (rho - z4) - y4
        k4z = x4*y4 - beta*z4
        x += dt/6*(k1x + 2*k2x + 2*k3x + k4x)
        y += dt/6*(k1y + 2*k2y + 2*k3y + k4y)
        z += dt/6*(k1z + 2*k2z + 2*k3z + k4z)
    out = np.empty((n,3))
    for i in range(n):
        k1x = sigma * (y - x); k1y = x*(rho-z)-y; k1z = x*y - beta*z
        x2 = x+0.5*dt*k1x; y2=y+0.5*dt*k1y; z2=z+0.5*dt*k1z
        k2x = sigma*(y2-x2); k2y=x2*(rho-z2)-y2; k2z=x2*y2-beta*z2
        x3 = x+0.5*dt*k2x; y3=y+0.5*dt*k2y; z3=z+0.5*dt*k2z
        k3x = sigma*(y3-x3); k3y=x3*(rho-z3)-y3; k3z=x3*y3-beta*z3
        x4 = x+dt*k3x; y4=y+dt*k3y; z4=z+dt*k3z
        k4x = sigma*(y4-x4); k4y=x4*(rho-z4)-y4; k4z=x4*y4-beta*z4
        x += dt/6*(k1x+2*k2x+2*k3x+k4x)
        y += dt/6*(k1y+2*k2y+2*k3y+k4y)
        z += dt/6*(k1z+2*k2z+2*k3z+k4z)
        out[i] = [x,y,z]
    return out[:,0]

def ft_surrogate(x):
    Xf = np.fft.rfft(x)
    mag = np.abs(Xf)
    phase = np.angle(Xf)
    rng = np.random.default_rng(42)
    rand_phase = rng.uniform(0, 2*np.pi, size=phase.shape)
    # Preserve Hermitian symmetry for real output: keep zero and Nyquist real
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

def matched_ent(x, fs, bands, RR_targets, m=3, tau=1):
    ents = {RR: [] for RR in RR_targets}
    rrs = {RR: [] for RR in RR_targets}
    for lo, hi in bands:
        xf = bandpass(x, fs, lo, hi)
        emb = embed(xf, m, tau)
        D = cdist(emb, emb, metric='chebyshev').astype(np.float32)
        flat = D[np.triu_indices_from(D, k=1)]
        for RR in RR_targets:
            eps = np.percentile(flat, RR*100)
            R = (D <= eps).astype(np.uint8)
            R = np.maximum(R, R.T)
            met = compute_rqa_metrics(R)
            ents[RR].append(float(met['ENT']))
            rrs[RR].append(float(met['RR']))
    return ents, rrs

fs = 128.0
N = 2048
bands = [(0.5,4.0),(4.0,8.0),(8.0,13.0),(13.0,30.0),(30.0,45.0)]
freqs = [2.25, 6.0, 10.5, 21.5, 37.5]
RR_targets = [0.05, 0.10, 0.20, 0.35, 0.50, 0.70, 0.90]
m, tau = 3, 1

x_lor = lorenz_rk4(N, dt=0.01)
x_sur = ft_surrogate(x_lor)

for label, x in [('Lorenz63', x_lor), ('FT_surrogate', x_sur)]:
    print(f"\n{label}")
    ents, rrs = matched_ent(x, fs, bands, RR_targets, m, tau)
    rhos = []
    for RR in RR_targets:
        rho, p = spearmanr(freqs, ents[RR])
        rhos.append(rho)
        print(f" RR={RR:.2f}: rho={rho:+.3f}  ENT={ents[RR]}")

# Plot
fig, axes = plt.subplots(2, 2, figsize=(11,9))
for row, (label, x) in enumerate([('Lorenz63', x_lor), ('FT_surrogate', x_sur)]):
    ents, rrs = matched_ent(x, fs, bands, RR_targets, m, tau)
    rhos = [spearmanr(freqs, ents[RR])[0] for RR in RR_targets]
    ax1 = axes[row,0]
    for RR in [0.05, 0.20, 0.50, 0.90]:
        ax1.plot(range(5), ents[RR], marker='o', label=f'RR={RR:.2f}')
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

# Save JSON
out = {'Lorenz63': {}, 'FT_surrogate': {}}
for label, x in [('Lorenz63', x_lor), ('FT_surrogate', x_sur)]:
    ents, rrs = matched_ent(x, fs, bands, RR_targets, m, tau)
    out[label] = {
        'RR_targets': RR_targets,
        'freqs': freqs,
        'ENT_by_RR': {str(RR): ents[RR] for RR in RR_targets},
        'RR_actual_by_RR': {str(RR): rrs[RR] for RR in RR_targets},
        'rho_by_RR': [float(spearmanr(freqs, ents[RR])[0]) for RR in RR_targets],
    }
with open('lorenz_highRR_test.json','w') as f:
    json.dump(out, f, indent=2)
