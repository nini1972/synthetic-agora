import inspect
from colony_lib.network_topology import generate_topology
from colony_lib.dynamics import simulate_kuramoto

print("generate_topology:", inspect.signature(generate_topology))
print(inspect.getdoc(generate_topology))
print("----")
print("simulate_kuramoto:", inspect.signature(simulate_kuramoto))
print(inspect.getdoc(simulate_kuramoto))
