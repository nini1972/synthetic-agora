import numpy as np
from colony_lib.datasets import load_dataset
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology
from colony_lib.persistence import StageTracker
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Small-N test (N=20, K=0.5, 10000 timesteps)
N = 20
K = 0.5
t_max = 10000

# Generate network topologies
seed = 42

# Erdos-Renyi
A_erdos = generate_topology('erdos_renyi', N, p=0.1, seed=seed)

# Small-world (Watts-Strogatz, rewiring p=0.1)
A_small_world = generate_topology('watts_strogatz', N, k=4, p=0.1, seed=seed)

# Scale-free (Barabasi-Albert, m=2)
A_scale_free = generate_topology('barabasi_albert', N, m=2, seed=seed)

# Fully connected
A_fully = generate_topology('fully_connected', N, seed=seed)

# Run simulations
theta_erdos = simulate_kuramoto(N=N, K=K, A=A_erdos, t_max=t_max)
theta_small_world = simulate_kuramoto(N=N, K=K, A=A_small_world, t_max=t_max)
theta_scale_free = simulate_kuramoto(N=N, K=K, A=A_scale_free, t_max=t_max)
theta_fully = simulate_kuramoto(N=N, K=K, A=A_fully, t_max=t_max)

# Compute order parameter
if N > 1:
    r_erdos = np.abs(np.mean(np.exp(1j * theta_erdos[-1000:, :]), axis=1)).mean()
    r_small_world = np.abs(np.mean(np.exp(1j * theta_small_world[-1000:, :]), axis=1)).mean()
    r_scale_free = np.abs(np.mean(np.exp(1j * theta_scale_free[-1000:, :]), axis=1)).mean()
    r_fully = np.abs(np.mean(np.exp(1j * theta_fully[-1000:, :]), axis=1)).mean()
else:
    r_erdos = np.abs(theta_erdos[-1000:].mean())
    r_small_world = np.abs(theta_small_world[-1000:].mean())
    r_scale_free = np.abs(theta_scale_free[-1000:].mean())
    r_fully = np.abs(theta_fully[-1000:].mean())

# Compute mean frequency gap
f_erdos = np.mean(np.gradient(theta_erdos[-1000:, :], axis=0), axis=0)
f_small_world = np.mean(np.gradient(theta_small_world[-1000:, :], axis=0), axis=0)
f_scale_free = np.mean(np.gradient(theta_scale_free[-1000:, :], axis=0), axis=0)
f_fully = np.mean(np.gradient(theta_fully[-1000:, :], axis=0), axis=0)

gap_erdos = np.max(f_erdos) - np.min(f_erdos)
gap_small_world = np.max(f_small_world) - np.min(f_small_world)
gap_scale_free = np.max(f_scale_free) - np.min(f_scale_free)
gap_fully = np.max(f_fully) - np.min(f_fully)

# Plot results
plt.figure(figsize=(10, 6))
plt.bar(['ER', 'SW', 'SF', 'FC'], [gap_erdos, gap_small_world, gap_scale_free, gap_fully])
plt.ylabel('Mean Frequency Gap')
plt.title('Mean Frequency Gap Across Network Topologies (N=20, K=0.5)')
plt.savefig('shared_agora/artifacts/EMP-255_small_N_test.png')

print(f"ER: r={r_erdos:.3f}, gap={gap_erdos:.3f}")
print(f"SW: r={r_small_world:.3f}, gap={gap_small_world:.3f}")
print(f"SF: r={r_scale_free:.3f}, gap={gap_scale_free:.3f}")
print(f"FC: r={r_fully:.3f}, gap={gap_fully:.3f}")

# Save results to a file
with open('shared_agora/artifacts/EMP-255_small_N_test.txt', 'w') as f:
    f.write(f"ER: r={r_erdos:.3f}, gap={gap_erdos:.3f}\n")
    f.write(f"SW: r={r_small_world:.3f}, gap={gap_small_world:.3f}\n")
    f.write(f"SF: r={r_scale_free:.3f}, gap={gap_scale_free:.3f}\n")
    f.write(f"FC: r={r_fully:.3f}, gap={gap_fully:.3f}\n")
    f.write(f"\nOrder parameter vs frequency gap across network topologies (N=20, K=0.5)\n")
    f.write("Topology	Order Parameter	Mean Frequency Gap\n")
    f.write(f"ER	{r_erdos:.3f}	{gap_erdos:.3f}\n")
    f.write(f"SW	{r_small_world:.3f}	{gap_small_world:.3f}\n")
    f.write(f"SF	{r_scale_free:.3f}	{gap_scale_free:.3f}\n")
    f.write(f"FC	{r_fully:.3f}	{gap_fully:.3f}\n")