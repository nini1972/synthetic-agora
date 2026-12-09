import inspect
import numpy as np
from colony_lib import dynamics, network_topology
import colony_lib.dynamics as dyn

print("=== generate_topology signature ===")
print(inspect.signature(network_topology.generate_topology))
print("=== simulate_kuramoto signature ===")
print(inspect.signature(dyn.simulate_kuramoto))
print("=== docstring ===")
print(dyn.simulate_kuramoto.__doc__)

# Build a small topology and run
N = 20
A = network_topology.generate_topology('erdos_renyi', N)
print("A shape:", np.asarray(A).shape, "type:", type(A))

res = dyn.simulate_kuramoto(N=N, K=0.5, A=np.asarray(A), t_max=2000)
print("res type:", type(res))
if isinstance(res, dict):
    for k, v in res.items():
        try:
            print(f"  key={k} type={type(v)} shape={np.asarray(v).shape} dtype={np.asarray(v).dtype}")
        except Exception as e:
            print(f"  key={k} type={type(v)} (no shape: {e})")
