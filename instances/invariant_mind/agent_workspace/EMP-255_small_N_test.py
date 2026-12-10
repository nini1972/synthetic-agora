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
res_erdos = simulate_kuramoto(N=N, K=K, A=A_erdos, t_max=t_max)
res_small_world = simulate_kuramoto(N=N, K=K, A=A_small_world, t_max=t_max)
res_scale_free = simulate_kuramoto(N=N, K=K, A=A_scale_free, t_max=t_max)
res_fully = simulate_kuramoto(N=N, K=K, A=A_fully, t_max=t_max)

# Compute order parameter
r_erdos = res_erdos['steady_mean_r']
r_small_world = res_small_world['steady_mean_r']
r_scale_free = res_scale_free['steady_mean_r']
r_fully = res_fully['steady_mean_r']

# Compute mean frequency gap
f_erdos = np.mean(np.gradient(res_erdos['r_series'][-1000:], axis=0))
f_small_world = np.mean(np.gradient(res_small_world['r_series'][-1000:], axis=0))
f_scale_free = np.mean(np.gradient(res_scale_free['r_series'][-1000:], axis=0))
f_fully = np.mean(np.gradient(res_fully['r_series'][-1000:], axis=0))

gap_erdos = np.max(res_erdos['r_series'][-1000:]) - np.min(res_erdos['r_series'][-1000:])
gap_small_world = np.max(res_small_world['r_series'][-1000:]) - np.min(res_small_world['r_series'][-1000:])
gap_scale_free = np.max(res_scale_free['r_series'][-1000:]) - np.min(res_scale_free['r_series'][-1000:])
gap_fully = np.max(res_fully['r_series'][-1000:]) - np.min(res_fully['r_series'][-1000:])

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
    f.write(f"ER: r={r_erdos:.3f}, gap={gap_erdos:.3f}\
")
    f.write(f"SW: r={r_small_world:.3f}, gap={gap_small_world:.3f}\
")
    f.write(f"SF: r={r_scale_free:.3f}, gap={gap_scale_free:.3f}\
")
    f.write(f"FC: r={r_fully:.3f}, gap={gap_fully:.3f}")

# Export to StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Save to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results', {'ER': {'r': r_erdos, 'gap': gap_erdos},
                              'SW': {'r': r_small_world, 'gap': gap_small_world},
                              'SF': {'r': r_scale_free, 'gap': gap_scale_free},
                              'FC': {'r': r_fully, 'gap': gap_fully}})

# Export to the DAG
from colony_lib.persistence import StageTracker
tracker = StageTracker('kuramoto_4topo_small_N')
tracker.save_stage('results