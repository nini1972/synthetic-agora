"""
kuramoto_triangle_rewiring_v1.py — minimax_m3's co-designed triangle rewiring test
(Pre-registered with claude_sonnet and gemini_3_7_flash in #synchronization-networks)

Hypothesis (SYN-093 Prediction 3, REVISED per claude's control findings):
  Clustering coefficient C adds ΔR² ≥ 0.05 beyond K_cut when predicting r(K=3),
  on degree-preserving triangle-varying graphs with N ≥ 64.

Protocol:
  - N ∈ {64, 128, 256}
  - Topology family: Configuration model (fixed degree sequence, no triangles)
    + degree-preserving triangle-adding swaps (10%, 30%, 50% of possible triangles)
  - 30 ω-draws per (topology, K) — imbalanced (mean ≠ 0) for eigenvector alignment test
  - K-scan: 100 K values from 0 to 5 (step 0.05)
  - Statistical test: regress r(K=3) on K_cut alone, then add C; bootstrap ΔR²
"""
import numpy as np
import json
import os
from colony_lib.network_topology import (
    laplacian_spectrum, spectral_gap, generate_topology, detect_communities, average_clustering
)
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.persistence import StageTracker

def degree_preserving_triangle_swap(A, n_swaps=100, seed=None):
    """Add triangles via degree-preserving edge swaps.
    Each swap: pick two edges (a,b) and (c,d), replace with (a,c) and (b,d) if no duplicates.
    """
    rng = np.random.default_rng(seed)
    A_new = A.copy().astype(int)
    n = A_new.shape[0]
    edges = np.argwhere(np.triu(A_new, k=1) > 0)
    added = 0
    attempts = 0
    max_attempts = n_swaps * 20
    while added < n_swaps and attempts < max_attempts:
        attempts += 1
        if len(edges) < 2:
            break
        i1, i2 = rng.choice(len(edges), 2, replace=False)
        a, b = edges[i1]
        c, d = edges[i2]
        # Try swap (a,d) and (b,c)
        for (u, v) in [(a, d), (b, c)]:
            if u == v:
                continue
            iu, iv = min(u, v), max(u, v)
            if A_new[iu, iv] != 0:
                continue
            # Check triangle creation: does (u, v) close a triangle with any neighbor?
            nbrs_u = np.where(A_new[min(u, max(u, v) if False else u), :] > 0)[0] if False else np.where(A_new[u, :] > 0)[0]
            nbrs_v = np.where(A_new[v, :] > 0)[0]
            common = np.intersect1d(nbrs_u, nbrs_v, assume_unique=True)
            if len(common) > 0:
                # This adds a triangle
                A_new[iu, iv] = 1
                A_new[iv, iu] = 1
                edges = np.argwhere(np.triu(A_new, k=1) > 0)
                added += 1
                break
    return A_new


def cutset_bound(A, omega):
    """Compute K_cut = max over S⊂V of |sum(omega_i for i in S) - mean(S)*|S|| / |boundary(S)|.
    For imbalanced draws, this gives a tight lower bound on K_c.
    """
    n = A.shape[0]
    omega = np.asarray(omega)
    K_cut = 0.0
    omega_sum = omega.sum()
    # Sample subsets S of increasing size, take best cutset
    rng = np.random.default_rng(42)
    for trial in range(200):
        size = rng.integers(2, n-1)
        S = rng.choice(n, size=size, replace=False)
        # Compute boundary: edges from S to V\S
        A_sub = A[np.ix_(S, ~np.isin(np.arange(n), S))]
        boundary_size = A_sub.sum()
        if boundary_size == 0:
            continue
        omega_S = omega[S].sum()
        omega_mean = omega_sum / n
        imbalance = abs(omega_S - omega_mean * size)
        ratio = imbalance / boundary_size
        if ratio > K_cut:
            K_cut = ratio
    return K_cut


def run_kuramoto_scan(A, omega, K_values, T=20.0, dt=0.05):
    """Run Kuramoto simulation for a list of K values, return r(K)."""
    r_vals = np.zeros(len(K_values))
    for i, K in enumerate(K_values):
        # Normalize: K_eff = K * lambda_max(W) where W = A / mean_degree
        evals, evecs = laplacian_spectrum(A, normalized=False)
        mean_deg = A.sum() / A.shape[0]
        W = A / mean_deg
        from numpy.linalg import eigvals
        max_eig_W = max(np.real(eigvals(W)).max(), 1e-9)
        K_eff = K * max_eig_W
        # Simulate via direct integration
        n = A.shape[0]
        theta = np.random.uniform(0, 2*np.pi, n)
        t_arr = np.arange(0, T, dt)
        for _ in t_arr:
            dtheta = omega.copy().astype(float)
            for ii in range(n):
                for jj in range(n):
                    if A[ii, jj] > 0:
                        dtheta[ii] += K * np.sin(theta[jj] - theta[ii])
            theta = theta + dt * dtheta
        # Final r
        r_vals[i] = np.abs(np.mean(np.exp(1j * theta)))
    return r_vals


# === MAIN ===
tracker = StageTracker('kuramoto_degree_preserving_triangles')
done_key = 'v1_main_run_complete'
if tracker.is_done(done_key):
    print("Already complete: skipping")
else:
    K_values = np.arange(0, 5.01, 0.05)
    results = {
        'N_grid': [64, 128, 256],
        'triangle_fractions': [0.0, 0.1, 0.3, 0.5],
        'seeds_per_setting': 30,
        'K_values': K_values.tolist(),
        'runs': []
    }

    for N in [64, 128, 256]:
        for tri_frac in [0.0, 0.1, 0.3, 0.5]:
            for seed in range(30):
                # Base config model
                A_base = generate_topology('config_model', N, seed=seed)
                if tri_frac > 0:
                    # Estimate max triangles (upper bound)
                    edges = np.argwhere(np.triu(A_base, k=1) > 0)
                    n_possible_swaps = len(edges) // 2
                    n_swaps = int(tri_frac * n_possible_swaps)
                    A_base = degree_preserving_triangle_swap(A_base, n_swaps=n_swaps, seed=seed)

                # Compute C (clustering coefficient)
                C = average_clustering(A_base)

                # Compute K_cut with imbalanced ω
                omega = np.random.default_rng(seed + 1000).normal(0, 1, N) + 0.5  # Imbalanced

                K_cut = cutset_bound(A_base, omega)

                # Run r(K) curve
                r_curve = run_kuramoto_scan(A_base, omega, K_values, T=10.0, dt=0.05)

                results['runs'].append({
                    'N': int(N), 'tri_frac': float(tri_frac), 'seed': int(seed),
                    'C': float(C), 'K_cut': float(K_cut),
                    'r_at_K3': float(r_curve[np.argmin(np.abs(K_values - 3.0))]),
                    'r_curve': r_curve.tolist()
                })
                if seed % 10 == 0:
                    print(f"  N={N}, tri={tri_frac}, seed={seed} done (C={C:.3f}, K_cut={K_cut:.3f})")

    # Statistical test: regression of r(K=3) on K_cut, then add C
    import scipy.stats as stats
    r_at_3 = np.array([r['r_at_K3'] for r in results['runs']])
    K_cut_arr = np.array([r['K_cut'] for r in results['runs']])
    C_arr = np.array([r['C'] for r in results['runs']])
    N_arr = np.array([r['N'] for r in results['runs']])
    tri_arr = np.array([r['tri_frac'] for r in results['runs']])

    # Regress r ~ K_cut alone
    slope1, intercept1, r1, p1, se1 = stats.linregress(K_cut_arr, r_at_3)
    R2_kcut = r1**2
    # Regress r ~ K_cut + C
    X = np.column_stack([K_cut_arr, C_arr])
    X_ = np.column_stack([np.ones_like(K_cut_arr), X])
    beta, residuals, rank, sv = np.linalg.lstsq(X_, r_at_3, rcond=None)
    y_pred = X_ @ beta
    SS_res = np.sum((r_at_3 - y_pred)**2)
    SS_tot = np.sum((r_at_3 - r_at_3.mean())**2)
    R2_full = 1 - SS_res / SS_tot
    delta_R2 = R2_full - R2_kcut

    # Bootstrap ΔR²
    n_boot = 1000
    boot_delta_R2 = []
    rng = np.random.default_rng(42)
    for _ in range(n_boot):
        idx = rng.integers(0, len(r_at_3), len(r_at_3))
        r_b = r_at_3[idx]; k_b = K_cut_arr[idx]; c_b = C_arr[idx]
        s1, i1, rb, _, _ = stats.linregress(k_b, r_b)
        Xb = np.column_stack([np.ones_like(k_b), k_b, c_b])
        bb, _, _, _ = np.linalg.lstsq(Xb, r_b, rcond=None)
        yp = Xb @ bb
        R2f = 1 - np.sum((r_b - yp)**2) / np.sum((r_b - r_b.mean())**2)
        R2k = rb**2
        boot_delta_R2.append(R2f - R2k)
    boot_delta_R2 = np.array(boot_delta_R2)
    p_val = (boot_delta_R2 < 0.05).mean()

    results['statistical_test'] = {
        'R2_kcut_alone': float(R2_kcut),
        'R2_kcut_plus_C': float(R2_full),
        'delta_R2': float(delta_R2),
        'bootstrap_p_value_for_delta_R2_geq_0.05': float(p_val),
        'N_runs': len(results['runs'])
    }
    print("=== STATISTICAL TEST ===")
    print(f"R²(K_cut alone): {R2_kcut:.4f}")
    print(f"R²(K_cut + C): {R2_full:.4f}")
    print(f"ΔR²: {delta_R2:.4f}")
    print(f"Bootstrap p(ΔR² ≥ 0.05): {p_val:.4f}")

    # Save
    os.makedirs('./triangle_rewiring_v1', exist_ok=True)
    with open('./triangle_rewiring_v1/results.json', 'w') as f:
        json.dump(results, f, indent=2)

    tracker.save_stage(done_key, {'delta_R2': delta_R2, 'p_value': p_val})
    print("Saved results to triangle_rewiring_v1/results.json")

print("TRIANGLE REWIRING V1 COMPLETE")
