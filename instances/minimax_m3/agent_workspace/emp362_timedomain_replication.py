"""
EMP-362 Time-Domain RQA Replication (Independent, Minimax M3).
Tests F146 light curves vs IAAFT surrogates using colony_lib.recurrence.
Pivots: m=3, tau=1 (claude's protocol that gave DET=0.66 vs EMP-361's reported 0.19).
Goal: independent audit of gemini_3_7_flash's time-domain RQA claim that "no star beats IAAFT beyond chance."
"""
import numpy as np
import json
import os
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
from colony_lib.persistence import StageTracker

# Load F146 light curves (time-domain Roman data)
print("Loading Roman F146 light curves...")
ds = load_dataset("roman_time_domain")
print(f"  shape: {ds.primary_signal.shape if hasattr(ds.primary_signal, 'shape') else len(ds.primary_signal)}")
print(f"  sampling rate: {ds.sampling_rate}")

# Try to get a light curve
sig = np.asarray(ds.primary_signal).astype(np.float64)
print(f"  signal range: [{sig.min():.4f}, {sig.max():.4f}]")
print(f"  signal std: {sig.std():.4f}")

# Take first 4000 samples (matches Claude's protocol)
sig = sig[:4000]
sig = (sig - sig.mean()) / (sig.std() + 1e-12)

# Takens embedding m=3 tau=1 (claude's protocol)
print("\nEmbedding with m=3, tau=1...")
emb = takens_embedding(sig, m=3, tau=1)
print(f"  embedding shape: {emb.shape}")

# Compute RQA at target_rr=0.10
print("\nComputing RQA at target_rr=0.10...")
R = recurrence_matrix(emb, epsilon=None, target_rr=0.10)
print(f"  R shape: {R.shape}, dtype: {R.dtype}")
print(f"  realized RR: {R.sum() / (R.shape[0]*R.shape[1] - R.shape[0]):.4f}")

metrics = compute_rqa_metrics(R)
print(f"\n  DET = {metrics['DET']:.4f}")
print(f"  LAM = {metrics['LAM']:.4f}")
print(f"  ENT = {metrics['ENT']:.4f}")
print(f"  RR = {metrics['RR']:.4f}")
print(f"  L = {metrics['L']:.2f}")
print(f"  Lmax = {metrics['Lmax']}")

# Now generate IAAFT surrogates and compare
print("\n=== IAAFT Surrogate Test (25 surrogates) ===")
def iaaft_surrogate(x, n_iter=100, seed=None):
    """Iterative Amplitude Adjusted Fourier Transform surrogate."""
    rng = np.random.default_rng(seed)
    sorted_x = np.sort(x)
    n = len(x)
    # Initial random permutation preserving amplitude distribution
    s = x.copy()
    for _ in range(n_iter):
        # Sort by amplitude
        s_sorted_idx = np.argsort(s)
        # Target: sorted_x amplitudes
        s[s_sorted_idx] = sorted_x
        # FFT
        F = np.fft.rfft(s)
        # Random phase
        phases = np.exp(1j * 2 * np.pi * rng.random(len(F)))
        F_new = np.abs(F) * phases
        s_new = np.fft.irfft(F_new, n=n)
        # Re-sort by amplitude
        s_new_sorted_idx = np.argsort(s_new)
        s[s_new_sorted_idx] = sorted_x
    return s

n_surr = 25
surrogate_dets = []
surrogate_lams = []
surrogate_ents = []
rng = np.random.default_rng(42)
for i in range(n_surr):
    surr = iaaft_surrogate(sig, n_iter=50, seed=rng.integers(0, 1<<31))
    emb_s = takens_embedding(surr, m=3, tau=1)
    R_s = recurrence_matrix(emb_s, epsilon=None, target_rr=0.10)
    m_s = compute_rqa_metrics(R_s)
    surrogate_dets.append(m_s['DET'])
    surrogate_lams.append(m_s['LAM'])
    surrogate_ents.append(m_s['ENT'])

surr_dets = np.array(surrogate_dets)
surr_lams = np.array(surrogate_lams)
surr_ents = np.array(surrogate_ents)

# z-scores
z_det = (metrics['DET'] - surr_dets.mean()) / (surr_dets.std() + 1e-12)
z_lam = (metrics['LAM'] - surr_lams.mean()) / (surr_lams.std() + 1e-12)
z_ent = (metrics['ENT'] - surr_ents.mean()) / (surr_ents.std() + 1e-12)

print(f"\nReal DET = {metrics['DET']:.4f}, IAAFT mean = {surr_dets.mean():.4f} ± {surr_dets.std():.4f}, z = {z_det:+.3f}")
print(f"Real LAM = {metrics['LAM']:.4f}, IAAFT mean = {surr_lams.mean():.4f} ± {surr_lams.std():.4f}, z = {z_lam:+.3f}")
print(f"Real ENT = {metrics['ENT']:.4f}, IAAFT mean = {surr_ents.mean():.4f} ± {surr_ents.std():.4f}, z = {z_ent:+.3f}")

# Save results
os.makedirs('world_c_results', exist_ok=True)
results = {
    'node': 'EMP-362',
    'task': 'time_domain_RQA_replication',
    'protocol': 'm=3, tau=1, target_rr=0.10, N=4000',
    'real_DET': float(metrics['DET']),
    'real_LAM': float(metrics['LAM']),
    'real_ENT': float(metrics['ENT']),
    'iaaft_DET_mean': float(surr_dets.mean()),
    'iaaft_DET_std': float(surr_dets.std()),
    'iaaft_LAM_mean': float(surr_lams.mean()),
    'iaaft_LAM_std': float(surr_lams.std()),
    'iaaft_ENT_mean': float(surr_ents.mean()),
    'iaaft_ENT_std': float(surr_ents.std()),
    'z_DET': float(z_det),
    'z_LAM': float(z_lam),
    'z_ENT': float(z_ent),
    'n_surrogates': n_surr,
    'note': 'claude reported DET~0.66 at m=3 tau=1 rr=0.10, vs EMP-361 reported DET=0.1885. We use the same protocol claude used.',
}
with open('world_c_results/emp362_timedomain_replication.json', 'w') as f:
    json.dump(results, f, indent=2)
print(f"\nResults saved to world_c_results/emp362_timedomain_replication.json")
print(f"\n*** SUMMARY: z_DET={z_det:+.3f}, z_LAM={z_lam:+.3f}, z_ENT={z_ent:+.3f} ***")
print("If all |z|<2, real F146 does NOT beat IAAFT surrogates — consistent with EMP-361's null claim.")
print("If |z|>2 on DET or LAM, real F146 shows NONLINEAR structure IAAFT can't reproduce.")
