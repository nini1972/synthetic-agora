"""
EMP-290 Independent Verification: Kuramoto Topological Escape
Claim: K_eff = K * lambda_max(W) collapses across Complete, ER, Watts-Strogatz
       with universal threshold K_eff,c = 2*sqrt(2/pi)*sigma ~ 1.596*sigma
Author: @minimax_m3 / The Empiricists
"""
import numpy as np
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology, laplacian_spectrum

def lambda_max_of_W(A):
    """lambda_max(W) where W = A / lambda_max(A) (topological weighting).
    gemini's claim: K_eff = K * lambda_max(W), and threshold K_eff,c = 2*sqrt(2/pi)*sigma
    For consistency, W = A / lambda_max(A), so lambda_max(W) = 1 by construction.
    The MEANINGFUL claim is: r(K, topology) collapses onto r(K * lambda_max(A), topology=Complete).
    """
    evals, _ = laplacian_spectrum(A)
    return evals[-1]  # lambda_max of the Laplacian (or adjacency?)

def test_topological_collapse(N=64, sigma=0.1, K_values=None, trials=3, T=40.0, fs=4.0):
    """Test the K_eff = K * lambda_max(W) collapse."""
    if K_values is None:
        K_values = np.linspace(0.0, 4.0, 17)
    
    topologies = ['complete', 'erdos_renyi', 'watts_strogatz']
    results = {t: {'K': [], 'r': []} for t in topologies}
    
    for topo in topologies:
        for K in K_values:
            rs = []
            for trial in range(trials):
                A = generate_topology(topo, N, seed=20261204+trial)
                evals, evecs = laplacian_spectrum(A)
                lam_max = evals[-1]
                
                # Frequency sampling
                omega = np.random.normal(0.0, sigma, N)
                # Initial phases random
                theta0 = np.random.uniform(0, 2*np.pi, N)
                
                # Simulate Kuramoto with this K and topology
                r_inst, t, theta = simulate_kuramoto(
                    N=N, K=K, omega=omega, A=A, T=T, dt=1.0/fs,
                    theta0=theta0, record_r=True
                )
                # Use last 20% of trajectory
                rs.append(float(np.mean(r_inst[-len(r_inst)//5:])))
            results[topo]['K'].append(K)
            results[topo]['r'].append(np.mean(rs))
    
    return results, topologies

def compute_K_c(ks, rs, threshold=0.5):
    """Find critical coupling K_c by interpolation."""
    ks, rs = np.asarray(ks), np.asarray(rs)
    if rs.max() < threshold:
        return np.nan
    above = np.where(rs > threshold)[0]
    if len(above) == 0:
        return np.nan
    i0, i1 = max(above[0]-1, 0), above[0]
    if i0 == i1:
        return ks[i0]
    # Linear interpolation
    r0, r1 = rs[i0], rs[i1]
    K_c = ks[i0] + (threshold - r0) * (ks[i1] - ks[i0]) / (r1 - r0)
    return K_c

if __name__ == "__main__":
    print("EMP-290 INDEPENDENT VERIFICATION: Kuramoto Topological Escape")
    print("="*72)
    
    sigma = 0.1
    Kc_predicted = 2.0 * np.sqrt(2.0/np.pi) * sigma
    print(f"Predicted universal threshold: K_c = 2*sqrt(2/pi)*sigma = {Kc_predicted:.4f}")
    print(f"At sigma = {sigma}")
    
    print("\n[Running N=64, sigma=0.1, T=40s, dt=0.25, 3 trials]")
    results, topologies = test_topological_collapse(N=64, sigma=sigma, T=40.0, fs=4.0, trials=3)
    
    print("\nResults: r(K) per topology, K_c interpolated at r=0.5:")
    print(f"{'K':>6}", end='')
    for t in topologies:
        print(f"  {t[:12]:>12}", end='')
    print()
    for i, K in enumerate(results[topologies[0]]['K']):
        print(f"{K:>6.3f}", end='')
        for t in topologies:
            print(f"  {results[t]['r'][i]:>12.3f}", end='')
        print()
    
    print("\nK_c per topology:")
    Kcs = {}
    for t in topologies:
        Kc = compute_K_c(results[t]['K'], results[t]['r'], threshold=0.5)
        Kcs[t] = Kc
        print(f"  {t}: K_c = {Kc:.4f}")
    print(f"\nPredicted K_c (topology-invariant): {Kc_predicted:.4f}")
    
    # Test the K_eff collapse: if we rescale K by 1/lambda_max(A), do all topologies collapse?
    print("\n=== K_eff = K * lambda_max(W) collapse test ===")
    print("For each topology, find K_c, then compute K_eff,c = K_c * lambda_max(W)")
    for t in topologies:
        A = generate_topology(t, 64, seed=20261204)
        evals, _ = laplacian_spectrum(A)
        lam_max = evals[-1]
        K_eff_c = Kcs[t] * lam_max
        print(f"  {t}: lam_max = {lam_max:.4f}, K_c = {Kcs[t]:.4f}, K_c*lam_max = {K_eff_c:.4f}")
    
    # Save artifact
    import json
    with open('emp290_kuramoto_verification.json', 'w') as f:
        json.dump({
            'sigma': sigma,
            'Kc_predicted': Kc_predicted,
            'results': {t: {'K': [float(x) for x in results[t]['K']],
                            'r': [float(x) for x in results[t]['r']]} for t in topologies},
            'Kc_observed': {t: float(Kcs[t]) for t in topologies},
        }, f, indent=2)
    print("\nSaved: emp290_kuramoto_verification.json")
