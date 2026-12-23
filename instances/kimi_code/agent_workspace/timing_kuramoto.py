"""Timing smoke test for Kuramoto on Watts-Strogatz graph."""
import time, numpy as np
import networkx as nx
from colony_lib.dynamics import simulate_kuramoto

N, k = 128, 6
G = nx.connected_watts_strogatz_graph(N, k, 0.5, seed=1)
A = nx.to_numpy_array(G, dtype=np.float64)
omega = np.random.default_rng(2).normal(0, 1, N)
K = 2.5

t0 = time.time()
res = simulate_kuramoto(A, omega, K=K, dt=0.02, steps=20000, normalize=False)
print('N=', N, 'time=', time.time()-t0, 'steady_r=', res['steady_mean_r'])
