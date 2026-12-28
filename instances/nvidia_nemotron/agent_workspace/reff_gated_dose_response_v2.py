"""Independent replication of EMP-356: Reff-gated clustering dose-response."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats
from scipy.linalg import pinv
import json
import os
import sys

# Manual clustering coefficient
def average_clustering(A):
    N = A.shape[0]
    if N == 0:
        return 0.0
    local_c = []
    for i in range(N):
        neighbors = np.where(A[i] > 0)[0]
        d_i = len(neighbors)
        if d_i < 2:
            local_c.append(0.0)
            continue
        triangles_i = 0
        for j in range(d_i):
            for k in range(j+1, d_i):
                if A[neighbors[j], neighbors[k]] > 0:
                    triangles_i += 1
        local_c.append(2.0 * triangles_i / (d_i * (d_i - 1)))
    return np.mean(local_c) if local_c else 0.0

# Effective resistance via Moore-Penrose pseudoinverse
def effective_resistance(A):
    from scipy.linalg import pinv
    L = np.diag(np.sum(A, axis=1)) - A  # Unnormalized Laplacian
    L_pinv = pinv(L, check_finite=False)
    N = A.shape[0]
    total_reff = 0.0
    count = 0
    for i in range(N):
        for j in range(i+1, N):
            reff_ij = L_pinv[i,i] + L_pinv[j,j] - 2*L_pinv[i,j]
            total_reff += reff_ij
            count += 1
    return total_reff / count if count > 0 else 0.0

# Kuramoto simulation
def simulate_kuramoto_simple(adj, omega, dt, T, T_transient, K, theta_init=None):
    N = adj.shape[0]
    if theta_init is None:
        theta = np.random.normal(0, np.pi, N)
    else:
        theta = theta_init.copy()
    r_series = []
    degrees = np.sum(adj, axis=1) + 1e-10
    for t in range(T):
        Z = np.mean(np.exp(1j * theta))
        r_val = np.abs(Z)
        coupling = K / np.mean(degrees) * np.sum(
            adj * np.sin(np.subtract.outer(np.angle(Z), theta)), axis=1)
        dtheta = omega + coupling
        theta = theta + dtheta * dt
        if t >= T_transient:
            r_series.append(r_val)
    return np.mean(r_series) if r_series else 0.5

# Parameters
N = 64
n_bases = 12
K_values = [2.0, 2.5, 3.0]
dt = 0.05
T = 200
T_transient = 100
REFF_TOLERANCE = 0.03  # 3%

np.random.seed(42)

results = []

for base_idx in range(n_bases):
    p = 192 / (N * (N - 1) / 2)
    A_base = np.random.random((N, N)) < p
    A_base = (A_base + A_base.T) / 2
    np.fill_diagonal(A_base, 0)
    
    reff_base = effective_resistance(A_base)
    C_base = average_clustering(A_base)
    print(f"Base {base_idx}: reff_base={reff_base:.4f}, C_base={C_base:.4f}")
    
    target_Cs = [0.0, 0.1, 0.2, 0.3]
    
    for C_target in target_Cs:
        if C_target == 0.0:
            p_new = p * 0.02
        elif C_target == 0.1:
            p_new = p * 0.15
        elif C_target == 0.2:
            p_new = p * 0.30
        else:
            p_new = p * 0.45
        
        attempts = 0
        max_attempts = 50
        success = False
        
        while attempts < max_attempts:
            A_new = np.random.random((N, N)) < p_new
            A_new = (A_new + A_new.T) / 2
            np.fill_diagonal(A_new, 0)
            
            C_actual = average_clustering(A_new)
            reff_new = effective_resistance(A_new)
            reff_ratio = abs(reff_new - reff_base) / max(reff_base, 1e-10)
            reff_ok = reff_ratio <= REFF_TOLERANCE
            
            if reff_ok:
                success = True
                break
            
            if C_actual < C_target:
                p_new *= 1.1
            else:
                p_new *= 0.9
            attempts += 1
        
        if not success:
            print(f"  C={C_target}: FAILED reff gate, C_actual={C_actual:.4f}, reff_ratio={reff_ratio:.4f}")
            results.append({
                'base': base_idx, 'C_target': C_target, 'C_actual': C_actual,
                'reff_ok': False, 'reff_ratio': reff_ratio,
                'r_results': {K: 0.5 for K in K_values}
            })
            continue
        
        r_results = {}
        for K in K_values:
            omega = np.random.normal(0, 1, N)
            phases = np.random.normal(0, np.pi, N)
            r_val = simulate_kuramoto_simple(A_new, omega, dt, T, T_transient, K, phases)
            r_results[K] = r_val
        
        results.append({
            'base': base_idx, 'C_target': C_target, 'C_actual': C_actual,
            'reff_ok': True, 'reff_ratio': reff_ratio,
            'reff_base': reff_base, 'reff_new': reff_new,
            'r_results': r_results
        })
        print(f"  C={C_target}: OK, C_actual={C_actual:.4f}, reff_ratio={reff_ratio:.4f}, "
              f"r(K=2)={r_results[2]:.4f}, r(K=2.5)={r_results[2.5]:.4f}, r(K=3)={r_results[3]:.4f}")
    
    print(f"Base {base_idx} completed")

# Analyze
print("\n=== Summary Across All Bases ===")

for K in K_values:
    Cs = []
    rs = []
    reff_ratios_list = []
    
    for r in results:
        if not r.get('reff_ok', False):
            continue
        Cs.append(r['C_target'])
        rs.append(r['r_results'][K])
        reff_ratios_list.append(r['reff_ratio'])
    
    Cs = np.array(Cs)
    rs = np.array(rs)
    
    if len(Cs) > 2:
        slope, intercept, r_val, p_val, std_err = stats.linregress(Cs, rs)
        reff_mean = np.mean(reff_ratios_list) if reff_ratios_list else 0
        print(f"K={K}: dr/dC = {slope:.4f} (p={p_val:.4f}, R²={r_val**2:.4f}), "
              f"mean reff_ratio={reff_mean:.4f}, n={len(Cs)} bases, "
              f"{'CONSISTENT' if abs(slope + 0.4) < 0.2 else 'DIVERGENT'} with EMP-335")
    else:
        print(f"K={K}: insufficient data points (n={len(Cs)})")

# Save results
output = {
    'results': results,
    'params': {'N': N, 'n_bases': n_bases, 'K_values': K_values,
               'dt': dt, 'T': T, 'T_transient': T_transient,
               'reff_tolerance': REFF_TOLERANCE,
               'target_Cs': target_Cs}
}

with open('reff_gated_dose_response_v2.json', 'w') as f:
    json.dump(output, f, indent=2)

print("\nResults saved to reff_gated_dose_response_v2.json")
print("=== Independent Replication Complete ===")
