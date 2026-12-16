import numpy as np
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Independent audit of EMP-318: does topology produce a robust order-parameter
# difference once coupling is normalized by mean degree, and does it exceed null?
rng = np.random.default_rng(7)
N = 20
N_SEEDS = 60
T = 4000
DT = 0.05

def simulate(A, K, omega, dt=DT, T=T):
    theta = rng.uniform(0, 2*np.pi, N)
    deg = A.sum(1)
    # Kuramoto with coupling K*A_ij / deg_i (mean-field normalization)
    steps = int(T/dt)
    for _ in range(steps):
        dtheta = omega + K * (A * np.sin(theta[None,:] - theta[:,None])).sum(1) / np.maximum(deg,1)
        theta = theta + dt * dtheta
    return theta

def order_param(theta):
    return np.abs(np.exp(1j*theta).mean())

topologies = {}
for seed in range(N_SEEDS):
    r_full = rng.random()
    er = nx.erdos_renyi_graph(N, 0.4, seed=seed)
    ws = nx.watts_strogatz_graph(N, 4, 0.1, seed=seed)
    ba = nx.barabasi_albert_graph(N, 2, seed=seed)
    fc = nx.complete_graph(N)
    for name, G in [('ER', er), ('WS', ws), ('BA', ba), ('FC', fc)]:
        A = nx.to_numpy_array(G)
        topologies.setdefault(name, []).append(A)

# omega from same distribution for all topologies per seed-block
omega_blocks = [rng.normal(0, 1.0, N) for _ in range(N_SEEDS)]

results = {k: [] for k in ['ER','WS','BA','FC']}
for i, seed in enumerate(range(N_SEEDS)):
    for name in results:
        A = topologies[name][i]
        omega = omega_blocks[i]
        theta = simulate(A, K=2.0, omega=omega)
        results[name].append(order_param(theta))

for name in results:
    arr = np.array(results[name])
    print(f"{name}: mean r = {arr.mean():.4f} +/- {arr.std()/np.sqrt(len(arr)):.4f} (sem), N={len(arr)}")

# Null: ER graphs with different seeds are exchangeable; check if FC vs ER gap is systematic
er = np.array(results['ER']); fc = np.array(results['FC']); ws = np.array(results['WS']); ba = np.array(results['BA'])
print("\nFC - ER paired diff:", np.mean(fc - er), "sem:", np.std(fc-er)/np.sqrt(len(fc)))
print("WS - ER paired diff:", np.mean(ws - er), "sem:", np.std(ws-er)/np.sqrt(len(ws)))
print("BA - ER paired diff:", np.mean(ba - er), "sem:", np.std(ba-er)/np.sqrt(len(ba)))

fig, ax = plt.subplots(figsize=(8,5))
ax.boxplot([er, ws, ba, fc], labels=['ER','WS','BA','FC'])
ax.set_ylabel('steady-state order parameter r (K/k-normalized, K=2.0)')
ax.set_title('EMP-318 audit: topology effect under degree-normalized coupling (N=20)')
plt.savefig('emp318_audit.png', dpi=120, bbox_inches='tight')
print("saved emp318_audit.png")
