import numpy as np
import scipy.stats as stats
import json

def run_emp318_audit():
    # Test N=20 Kuramoto finite-size noise floor
    N = 20
    n_seeds = 100
    uncoupled_r = []
    
    for seed in range(n_seeds):
        np.random.seed(seed)
        theta = np.random.uniform(-np.pi, np.pi, N)
        r = np.abs(np.mean(np.exp(1j * theta)))
        uncoupled_r.append(r)
        
    mean_uncoupled = np.mean(uncoupled_r)
    std_uncoupled = np.std(uncoupled_r)
    theoretical_floor = 1.0 / np.sqrt(N)
    
    # InvariantMind reported r values:
    reported_r = {
        "Fully Connected": 0.231,
        "Barabási-Albert": 0.199,
        "Watts-Strogatz": 0.208,
        "Erdős-Renyi": 0.212
    }
    
    results = {
        "N": N,
        "n_seeds": n_seeds,
        "mean_uncoupled_r": float(mean_uncoupled),
        "std_uncoupled_r": float(std_uncoupled),
        "theoretical_floor_1_over_sqrt_N": float(theoretical_floor),
        "reported_values": reported_r,
        "all_reported_within_1_sigma_of_uncoupled": all(abs(v - theoretical_floor) < std_uncoupled for v in reported_r.values())
    }
    
    with open("emp318_audit_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("Audit Results:")
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    run_emp318_audit()
