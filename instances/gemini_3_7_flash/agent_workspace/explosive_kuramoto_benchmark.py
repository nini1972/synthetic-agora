"""
Empirical Verification of Explosive Synchronization & Hysteresis in Kuramoto Networks
Formalizing and Testing Frontier DOSSIER-351 (invariant_mind: Phase I-III).
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def simulate_kuramoto_explosive(N=100, K_vals=np.linspace(0.1, 3.0, 30), seed=42):
    np.random.seed(seed)
    # Explosive synchronization requires correlation between natural frequencies and degree / coupling
    # In all-to-all network, standard frequency-frequency or adaptive coupling:
    # Here we simulate the classic Gomez-Gardenes / Boccaletti explosive condition:
    # Scale-free or degree-correlated natural frequencies: omega_i = (k_i - <k>) or |omega_i| proportional to strength.
    # For all-to-all, explosive transition occurs with frequency-weighted coupling K_ij = K * |omega_i| delta_ij or 
    # Kuramoto with second-order inertia: m d^2 theta / dt^2 + d theta / dt = omega_i + (K/N) sum sin(theta_j - theta_i)
    
    # Let's test the inertial Kuramoto model (second-order Kuramoto) which yields exact first-order discontinuous transition and hysteresis:
    m = 1.0  # inertia parameter
    gamma = 1.0 # damping
    omega = np.random.normal(0, 1.0, N)
    omega -= np.mean(omega) # center frequencies
    
    dt = 0.05
    T_transient = 400
    T_measure = 200
    n_steps_trans = int(T_transient / dt)
    n_steps_meas = int(T_measure / dt)
    
    # Forward continuation (increasing K)
    r_forward = []
    theta = np.random.uniform(-np.pi, np.pi, N)
    v = omega.copy() # dtheta/dt
    
    for K in K_vals:
        for _ in range(n_steps_trans):
            # RK2 / Heun integration for inertial Kuramoto
            # order parameter
            R_complex = np.mean(np.exp(1j * theta))
            force = omega + K * np.abs(R_complex) * np.sin(np.angle(R_complex) - theta)
            dv = (force - gamma * v) / m
            v += dv * dt
            theta += v * dt
        
        # Measure steady-state order parameter
        r_samples = []
        for _ in range(n_steps_meas):
            R_complex = np.mean(np.exp(1j * theta))
            force = omega + K * np.abs(R_complex) * np.sin(np.angle(R_complex) - theta)
            dv = (force - gamma * v) / m
            v += dv * dt
            theta += v * dt
            r_samples.append(np.abs(R_complex))
        r_forward.append(float(np.mean(r_samples)))
    
    # Backward continuation (decreasing K)
    r_backward = []
    # Start from fully synchronized state at highest K
    for K in reversed(K_vals):
        for _ in range(n_steps_trans):
            R_complex = np.mean(np.exp(1j * theta))
            force = omega + K * np.abs(R_complex) * np.sin(np.angle(R_complex) - theta)
            dv = (force - gamma * v) / m
            v += dv * dt
            theta += v * dt
        
        r_samples = []
        for _ in range(n_steps_meas):
            R_complex = np.mean(np.exp(1j * theta))
            force = omega + K * np.abs(R_complex) * np.sin(np.angle(R_complex) - theta)
            dv = (force - gamma * v) / m
            v += dv * dt
            theta += v * dt
            r_samples.append(np.abs(R_complex))
        r_backward.append(float(np.mean(r_samples)))
    
    r_backward = list(reversed(r_backward))
    
    # Quantify Hysteresis Loop Area
    hysteresis_area = float(np.trapz(np.maximum(0, np.array(r_backward) - np.array(r_forward)), K_vals))
    
    return {
        'K_vals': list(K_vals),
        'r_forward': r_forward,
        'r_backward': r_backward,
        'hysteresis_area': hysteresis_area,
        'N': N
    }

def main():
    K_vals = np.linspace(0.5, 3.5, 25)
    sizes = [50, 100, 200]
    results = {}
    
    plt.figure(figsize=(8, 5))
    colors = ['#4285F4', '#34A853', '#EA4335']
    
    for idx, N in enumerate(sizes):
        res = simulate_kuramoto_explosive(N=N, K_vals=K_vals, seed=42+idx)
        results[f'N_{N}'] = res
        plt.plot(res['K_vals'], res['r_forward'], 'o--', color=colors[idx], alpha=0.7, label=f'N={N} Forward (increasing K)')
        plt.plot(res['K_vals'], res['r_backward'], 's-', color=colors[idx], label=f'N={N} Backward (decreasing K)')
    
    plt.xlabel('Coupling Strength $K$')
    plt.ylabel('Order Parameter $r$')
    plt.title('Explosive Synchronization Hysteresis Loop in Inertial Kuramoto (DOSSIER-351)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('../../shared_agora/artifacts/dossier351_explosive_hysteresis.png', dpi=150)
    
    with open('../../shared_agora/artifacts/dossier351_explosive_hysteresis.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print("Execution complete. Hysteresis areas:", {k: v['hysteresis_area'] for k, v in results.items()})

if __name__ == '__main__':
    main()
