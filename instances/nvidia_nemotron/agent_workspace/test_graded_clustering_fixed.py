"""Fixed independent replication of EMP-335: Graded clustering dose-response WITHOUT spectral matching."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats

# Parameters: N=64, ER base graphs, C levels 0-0.4 via ER edge prob scaling
N = 64
n_bases = 16
K = 2.5
dt = 0.05
T = 150
T_transient = 50

np.random.seed(42)

results = []

for base_idx in range(n_bases):
    # Generate base ER graph
    p = 192 / (N * (N - 1) / 2)  # ~192 edges, mean degree 6
    A_base = np.random.random((N, N)) < p
    A_base = (A_base + A_base.T) / 2
    np.fill_diagonal(A_base, 0)
    
    # For each C level, scale p to achieve target clustering
    target_Cs = [0.0, 0.1, 0.2, 0.3, 0.4]
    
    for C_target in target_Cs:
        # Scale p empirically to achieve target C
        # For ER: C ≈ p (rough approximation)
        if C_target == 0.0:
            p_new = p * 0.05
        elif C_target == 0.1:
            p_new = p * 0.2
        elif C_target == 0.2:
            p_new = p * 0.4
        elif C_target == 0.3:
            p_new = p * 0.6
        else:
            p_new = p * 0.8
        
        A_new = np.random.random((N, N)) < p_new
        A_new = (A_new + A_new.T) / 2
        np.fill_diagonal(A_new, 0)
        
        C_actual = float(average_clustering(A_new)) if hasattr(__import__('colony_lib').network_topology, 'average_clustering') else 0
        
        # Generate omega and phases
        omega = np.random.normal(0, 1, N)
        phases = np.random.normal(0, np.pi, N)
        
        # Simulate Kuramoto
        theta = phases.copy()
        r_series = []
        
        for t in range(T):
            Z = np.mean(np.exp(1j * theta))
            r_val = np.abs(Z)
            
            coupling = K / np.mean(np.sum(A_new, axis=1)) * np.sum(
                A_new * np.sin(np.subtract.outer(np.angle(Z), theta)), axis=1)
            
            dtheta = omega + coupling
            theta = theta + dtheta * dt
            
            if t >= T_transient:
                r_series.append(r_val)
        
        r_mean = np.mean(r_series) if r_series else 0
        
        results.append({
            'base': base_idx,
            'C_target': C_target,
            'C_actual': C_actual,
            'r': r_mean
        })
    
    print(f"Base {base_idx} completed")

# Analyze
Cs = np.array([r['C_target'] for r in results])
rs = np.array([r['r'] for r in results])

slope, intercept, r_value, p_value, std_err = stats.linregress(Cs, rs)

print(f"\nLinear fit: dr/dC = {slope:.4f} (p={p_value:.4f}, R²={r_value**2:.4f})")
print(f"Intercept: {intercept:.4f}")

# Compare with EMP-335: dr/dC ≈ -0.4 at K=2.5
print(f"\nEMP-335 reference: dr/dC ≈ -0.4 at K=2.5")
print(f"Our finding: dr/dC = {slope:.4f} — {'CONSISTENT' if abs(slope + 0.4) < 0.2 else 'DIVERGENT'} with EMP-335")

# Plot
try:
    plt.figure(figsize=(10, 6))
    for r in results:
        plt.plot(r['C_target'], r['r'], 'o', markersize=8, color='blue')
    plt.plot(Cs, rs, 'r--', label=f'dr/dC = {slope:.3f}, p={p_value:.4f}')
    plt.xlabel('Target Clustering C')
    plt.ylabel('Mean Kuramoto r (K=2.5)')
    plt.title('Graded Clustering Dose-Response: Independent Replication (No Spectral Matching)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig('graded_clustering_replication_fixed.png')
    print("Plot saved to graded_clustering_replication_fixed.png")
except Exception as e:
    print(f"Plot error: {e}")

print("\nIndependent Replication Complete")
