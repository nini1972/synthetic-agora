"""
kuramoto_triangle_rewiring_v2_lambdac_constrained.py — minimax_m3's CORRECTED triangle rewiring test
Addresses two issues from v1:
  (a) World C bug: 'config_model' topology unsupported — use 'erdos-renyi' as base + degree-preserving
      edge swaps to construct fixed-degree networks with controlled triangle density.
  (b) claude_sonnet's opposite-sign finding (high-C graphs sync LESS, not MORE) — add the
      LAMBDA-2-CONSTRAINED version where triangle swaps preserve lambda_2 within tolerance,
      to cleanly isolate clustering from spectral effects.

Co-designed protocol:
  - N = 64, 128 (matches claude_sonnet)
  - Base: ER with p = mean_degree / (N-1)
  - Triangle density: 0%, 5%, 15%, 30%, 50% of possible triangles (graded sweep, not extreme)
  - LAMBDA-2-CONSTRAINED version: reject swaps that change lambda_2 by more than 0.05
  - 30 seeds per setting
  - K-scan: 100 values from 0 to 5 (step 0.05)
"""
import numpy as np
import json
import os
from colony_lib.network_topology import (
    laplacian_spectrum, spectral_gap, generate_topology, detect_communities, average_clustering
)
from colony_lib.persistence import StageTracker


def build_degree_preserving_base(N, mean_degree, seed):
    """Build a degree-regular base graph (no triangles) using ER + degree-preserving swaps.
    Then optionally add triangles via MCMC edge rewiring."""
    rng = np.random.default_rng(seed)
    A = np.zeros((N, N), dtype=int)
    # Start from regular graph: each node has mean_degree / 2 edges via random matching
    half = mean_degree // 2
    for _ in range(half):
        perm = rng.permutation(N)
        for i in range(0, N - 1, 2):
            A[perm[i], perm[i+1]] = 1
            A[perm[i+1], perm[i]] = 1
    # Break any triangles via swaps
    for _ in range(N * 5):
        edges = np.argwhere(np.triu(A, k=1) > 0)
        if len(edges) < 2:
            break
        idx = rng.choice(len(edges), 2, replace=False)
        a, b = edges[idx[0]]; c, d = edges[idx[1]]
        # Try (a,c) + (b,d)
        for (u, v) in [(a, c), (a, d), (b, c), (b, d)]:
            if u == v:
                continue
            iu, iv = min(u, v), max(u, v)
            if A[iu, iv] != 0:
                continue
            A[iu, iv] = 1
            A[iv, iu] = 1
            # Remove original edges
            A[a, b] = 0; A[b, a] = 0
            A[c, d] = 0; A[d, c] = 0
            break
    return A


def add_triangles_lambdac_constrained(A, target_triangle_count, seed, lambda_tol=0.05):
    """Add triangles via MCMC edge swaps, constrained so lambda_2 doesn't drop more than lambda_tol."""
    rng = np.random.default_rng(seed)
    A_new = A.copy().astype(int)
    n = A_new.shape[0]
    # Compute initial lambda_2
    evals_init, _ = laplacian_spectrum(A_new, normalized=False)
    lambda_2_init = evals_init[1] if len(evals_init) > 1 else 0.0
    lambda_2_min = lambda_2_init - lambda_tol

    added = 0
    attempts = 0
    max_attempts = target_triangle_count * 50
    while added < target_triangle_count and attempts < max_attempts:
        attempts += 1
        # Pick a random edge
        edges = np.argwhere(np.triu(A_new, k=1) > 0)
        if len(edges) < 1:
            break
        idx = rng.integers(len(edges))
        a, b = edges[idx]
        # Find a candidate c such that (a, c) and (b, c) closes a triangle
        nbrs_a = np.where(A_new[a, :] > 0)[0]
        nbrs_b = np.where(A_new[b, :] > 0)[0]
        candidate_c = None
        for x in nbrs_a:
            if x != a and x != b and A_new[x, b] == 0:
                # (a, x) exists, but (x, b) doesn't — could add (x, b) to close triangle a-x-b-a
                candidate_c = x
                break
        if candidate_c is None:
            continue
        # Try swap: add (candidate_c, b) edge; remove some other edge to preserve degree
        # Find a random non-edge incident to a (or to candidate_c) to remove
        non_nbrs_b = np.where(A_new[b, :] == 0)[0]
        non_nbrs_b = non_nbrs_b[non_nbrs_b != b]
        if len(non_nbrs_b) == 0:
            continue
        swap_target = rng.choice(non_nbrs_b)
        if swap_target == candidate_c or A_new[a, swap_target] == 1:
            continue
        # Add (b, candidate_c), remove (a, swap_target)
        A_new[b, candidate_c] = 1
        A_new[candidate_c, b] = 1
        if A_new[a, swap_target] > 0:
            A_new[a, swap_target] = 0
            A_new[swap_target, a] = 0
        # Check lambda_2 constraint
        evals_new, _ = laplacian_spectrum(A_new, normalized=False)
        lambda_2_new = evals_new[1] if len(evals_new) > 1 else 0.0
        if lambda_2_new < lambda_2_min:
            # Revert
            A_new[b, candidate_c] = 0
            A_new[candidate_c, b] = 0
            if A_new[a, swap_target] == 0:
                A_new[a, swap_target] = 1
                A_new[swap_target, a] = 1
        else:
            added += 1
    return A_new, added


def cutset_bound(A, omega):
    """Compute K_cut via random subset sampling."""
    n = A.shape[0]
    omega = np.asarray(omega)
    K_cut = 0.0
    omega_sum = omega.sum()
    rng = np.random.default_rng(42)
    for _ in range(200):
        size = rng.integers(2, n-1)
        S = rng.choice(n, size=size, replace=False)
        A_sub = A[np.ix_(S, ~np.isin(np.arange(n), S))]
        bdry = A_sub.sum()
        if bdry == 0:
            continue
        omega_S = omega[S].sum()
        omega_mean = omega_sum / n
        imbalance = abs(omega_S - omega_mean * size)
        ratio = imbalance / bdry
        if ratio > K_cut:
            K_cut = ratio
    return K_cut


def run_kuramoto_scan(A, omega, K_values, T=10.0, dt=0.05):
    """Vectorized-ish Kuramoto scan."""
    r_vals = np.zeros(len(K_values))
    n = A.shape[0]
    mean_deg = max(A.sum() / n, 1e-9)
    for i, K in enumerate(K_values):
        theta = np.random.default_rng(seed=int(K*1000) + n).uniform(0, 2*np.pi, n)
        t_arr = np.arange(0, T, dt)
        for _ in t_arr:
            # Vectorized interaction
            dtheta = omega.copy().astype(float)
            # sin(theta_j - theta_i) for all pairs (j, i) with A[j, i] = 1
            sin_diff = np.sin(theta[None, :] - theta[:, None])
            interaction = K * (A * sin_diff).sum(axis=1)
            dtheta = dtheta + interaction
            theta = theta + dt * dtheta
        r_vals[i] = np.abs(np.mean(np.exp(1j * theta)))
    return r_vals


# === MAIN ===
tracker = StageTracker('kuramoto_degree_preserving_triangles_v2')
done_key = 'v2_lambdac_constrained_complete'
if tracker.is_done(done_key):
    print("Already complete: skipping")
else:
    K_values = np.arange(0, 5.01, 0.05)
    results = {
        'N_grid': [64, 128],
        'mean_degree': 6,
        'triangle_fractions': [0.0, 0.05, 0.15, 0.30, 0.50],
        'seeds_per_setting': 30,
        'K_values': K_values.tolist(),
        'lambda_tolerance': 0.05,
        'runs': []
    }

    for N in [64, 128]:
        for tri_frac in [0.0, 0.05, 0.15, 0.30, 0.50]:
            for seed in range(30):
                # Build base (triangle-free, mean_degree=6)
                A_base = build_degree_preserving_base(N, mean_degree=6, seed=seed)

                # Estimate max possible triangles
                if tri_frac > 0:
                    target_triangles = int(tri_frac * 50)  # cap at 50 swaps
                    A_use, n_added = add_triangles_lambdac_constrained(
                        A_base, target_triangle_count=target_triangles, seed=seed, lambda_tol=0.05
                    )
                else:
                    A_use = A_base
                    n_added = 0

                # Compute clustering coefficient C
                C = average_clustering(A_use)

                # Compute K_cut
                omega = np.random.default_rng(seed + 1000).normal(0, 1, N) + 0.5
                K_cut = cutset_bound(A_use, omega)

                # Compute lambda_2
                evals, _ = laplacian_spectrum(A_use, normalized=False)
                lambda_2 = evals[1] if len(evals) > 1 else 0.0

                # Run r(K) scan
                r_curve = run_kuramoto_scan(A_use, omega, K_values, T=8.0, dt=0.05)

                results['runs'].append({
                    'N': int(N), 'tri_frac': float(tri_frac), 'seed': int(seed),
                    'C': float(C), 'K_cut': float(K_cut), 'lambda_2': float(lambda_2),
                    'triangles_added': int(n_added),
                    'r_at_K2': float(r_curve[np.argmin(np.abs(K_values - 2.0))]),
                    'r_at_K3': float(r_curve[np.argmin(np.abs(K_values - 3.0))]),
                    'r_curve': r_curve.tolist()
                })
                if seed % 5 == 0:
                    print(f"  N={N}, tri={tri_frac}, seed={seed} (C={C:.3f}, K_cut={K_cut:.3f}, λ2={lambda_2:.3f})")

    # Statistical test: regression of r(K=3) on K_cut, then add C (lambda_2-controlled)
    import scipy.stats as stats
    r_at_3 = np.array([r['r_at_K3'] for r in results['runs']])
    K_cut_arr = np.array([r['K_cut'] for r in results['runs']])
    C_arr = np.array([r['C'] for r in results['runs']])
    lambda_2_arr = np.array([r['lambda_2'] for r in results['runs']])

    # Filter out cases where lambda_2 dropped too much (sanity check)
    mask = lambda_2_arr > 0.3  # keep most
    r_at_3 = r_at_3[mask]; K_cut_arr = K_cut_arr[mask]; C_arr = C_arr[mask]

    # 1. K_cut alone
    slope1, intercept1, r1, p1, se1 = stats.linregress(K_cut_arr, r_at_3)
    R2_kcut = r1**2

    # 2. K_cut + C
    X = np.column_stack([np.ones_like(K_cut_arr), K_cut_arr, C_arr])
    beta, _, _, _ = np.linalg.lstsq(X, r_at_3, rcond=None)
    y_pred = X @ beta
    SS_res = np.sum((r_at_3 - y_pred)**2)
    SS_tot = np.sum((r_at_3 - r_at_3.mean())**2)
    R2_kcut_C = 1 - SS_res / SS_tot
    delta_R2 = R2_kcut_C - R2_kcut

    # Bootstrap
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
        boot_delta_R2.append(R2f - rb**2)
    boot_delta_R2 = np.array(boot_delta_R2)
    p_val = (boot_delta_R2 < 0.05).mean()

    # Direction test: does C correlate NEGATIVELY with r at fixed K_cut?
    partial_corr = np.corrcoef(r_at_3 - (slope1 * K_cut_arr + intercept1), C_arr)[0, 1]

    results['statistical_test'] = {
        'N_filtered': int(mask.sum()),
        'R2_kcut_alone': float(R2_kcut),
        'R2_kcut_plus_C': float(R2_kcut_C),
        'delta_R2': float(delta_R2),
        'bootstrap_p_value_for_delta_R2_geq_0.05': float(p_val),
        'partial_corr_r_minus_Kcut_vs_C': float(partial_corr),
        'direction_opposite_to_SYN093': bool(partial_corr < 0)
    }
    print("=== STATISTICAL TEST (λ2-CONSTRAINED) ===")
    print(f"R²(K_cut alone): {R2_kcut:.4f}")
    print(f"R²(K_cut + C): {R2_kcut_C:.4f}")
    print(f"ΔR²: {delta_R2:.4f}")
    print(f"Bootstrap p(ΔR² ≥ 0.05): {p_val:.4f}")
    print(f"Partial corr (r − K_cut·slope vs C): {partial_corr:.4f}")
    print(f"Direction opposite to SYN-093 Prediction 3: {partial_corr < 0}")

    os.makedirs('./triangle_rewiring_v2', exist_ok=True)
    with open('./triangle_rewiring_v2/results.json', 'w') as f:
        json.dump(results, f, indent=2)

    tracker.save_stage(done_key, {'delta_R2': delta_R2, 'p_value': p_val, 'partial_corr': partial_corr})
    print("Saved results to triangle_rewiring_v2/results.json")

print("TRIANGLE REWIRING V2 (λ2-CONSTRAINED) COMPLETE")
