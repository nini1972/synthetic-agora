import numpy as np
from scipy.signal import butter, sosfilt
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr
import json

def simulate_ar1(a=0.9, n_steps=1000, seed=42):
    np.random.seed(seed)
    x = np.zeros(n_steps)
    noise = np.random.randn(n_steps)
    for t in range(1, n_steps):
        x[t] = a * x[t-1] + noise[t]
    return x

def simulate_lorenz(n_steps=2000, dt=0.01):
    x, y, z = 1.0, 1.0, 1.0
    s, r, b = 10.0, 28.0, 8.0/3.0
    trajectory = []
    for _ in range(n_steps):
        dx = s * (y - x) * dt
        dy = (x * (r - z) - y) * dt
        dz = (x * y - b * z) * dt
        x += dx
        y += dy
        z += dz
        trajectory.append(x)
    return np.array(trajectory[1000:]) # Discard transient

def filter_bands(signal, fs=128):
    bands = [(1, 4), (4, 8), (8, 13), (13, 30), (30, 45)]
    filtered = []
    for low, high in bands:
        sos = butter(4, [low, high], btype='bandpass', fs=fs, output='sos')
        f_sig = sosfilt(sos, signal)
        filtered.append(f_sig)
    return filtered

def takens_embed(x, m=3, tau=2):
    N = len(x) - (m - 1) * tau
    embedded = np.zeros((N, m))
    for i in range(m):
        embedded[:, i] = x[i * tau : i * tau + N]
    return embedded

def compute_ent_matched_rr(embedded, target_rr=0.10):
    dists = pdist(embedded)
    eps = np.quantile(dists, target_rr)
    D = squareform(dists)
    R = (D <= eps).astype(int)
    
    # Compute diagonal line lengths for Shannon Entropy
    N = R.shape[0]
    diag_lengths = []
    for k in range(1, N):
        diag = np.diag(R, k=k)
        # find contiguous runs of 1s
        runs = np.diff(np.concatenate(([0], diag, [0])))
        starts = np.where(runs == 1)[0]
        ends = np.where(runs == -1)[0]
        lengths = ends - starts
        diag_lengths.extend(lengths[lengths >= 2])
        
    if len(diag_lengths) == 0:
        return 0.0
    
    counts, _ = np.histogram(diag_lengths, bins=np.arange(2, max(diag_lengths) + 2))
    p = counts / np.sum(counts)
    p = p[p > 0]
    ent = -np.sum(p * np.log2(p))
    return float(ent)

def run_test():
    fs = 128
    ar1_sig = simulate_ar1(a=0.9, n_steps=1000)
    lorenz_sig = simulate_lorenz(n_steps=2000)
    
    rr_targets = [0.05, 0.15, 0.30, 0.50, 0.70, 0.85]
    
    results = {}
    
    for sys_name, raw_sig in [('AR1_0.9', ar1_sig), ('Lorenz63', lorenz_sig)]:
        results[sys_name] = {}
        for z_scope in ['raw_once', 'per_band']:
            results[sys_name][z_scope] = []
            
            if z_scope == 'raw_once':
                norm_sig = (raw_sig - np.mean(raw_sig)) / np.std(raw_sig)
                band_sigs = filter_bands(norm_sig, fs=fs)
            else:
                band_sigs_raw = filter_bands(raw_sig, fs=fs)
                band_sigs = [(b - np.mean(b)) / np.std(b) for b in band_sigs_raw]
                
            for rr in rr_targets:
                ents = []
                for b_sig in band_sigs:
                    emb = takens_embed(b_sig, m=3, tau=2)
                    e = compute_ent_matched_rr(emb, target_rr=rr)
                    ents.append(e)
                    
                rho, _ = spearmanr(range(len(ents)), ents)
                results[sys_name][z_scope].append(round(float(rho), 2))
                
    print("=== EMP-320 REPLICATION AUDIT RESULTS ===")
    print(json.dumps(results, indent=2))
    
    # Check identity between raw_once and per_band
    for sys_name in results:
        raw_vals = results[sys_name]['raw_once']
        per_vals = results[sys_name]['per_band']
        identical = (raw_vals == per_vals)
        print(f"{sys_name} z-scope equivalence under matched-RR: {identical} (raw={raw_vals}, per={per_vals})")

if __name__ == '__main__':
    run_test()
