import numpy as np
import networkx as nx
from colony_lib.datasets import load_dataset
from colony_lib.persistence import StageTracker
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics
from colony_lib.topology import laplacian_spectrum, assortativity
from colony_lib.dynamics import simulate_kuramoto


def generate_k_regular_graph(N, k):
    """Generate a k-regular graph using networkx."""
    G = nx.random_regular_graph(k, N, seed=42)
    A = nx.to_numpy_array(G)
    return A

def n_triangles(A):
    """Count the number of triangles in a graph."""
    G = nx.from_numpy_array(A)
    return nx.triangles(G)

def degree_preserving_double_edge_swap(A, rng, n_swaps):
    """Perform degree-preserving double-edge swaps on a graph."""
    A = A.copy()
    edges = [(min(a, b), max(a, b)) for a, b in nx.edges(nx.from_numpy_array(A))]
    eidx = {(min(a, b), max(a, b)): 1 for a, b in edges}
    accepted = 0
    for _ in range(n_swaps):
        idx = rng.integers(0, len(edges), 2)
        (a, b), (c, d) = edges[idx]
        if len({a, b, c, d}) < 4:
            continue
        for (p, q), (r, s) in (((a, c), (b, d)), ((a, d), (b, c))):
            k1 = (min(p, q), max(p, q))
            k2 = (min(r, s), max(r, s))
            if k1 in eidx or k2 in eidx:
                continue
            A[a, b] = A[b, a] = 0
            A[c, d] = A[d, c] = 0
            A[p, q] = A[q, p] = 1
            A[r, s] = A[s, r] = 1
            eidx.pop((min(a, b), max(a, b)), None)
            eidx.pop((min(c, d), max(c, d)), None)
            eidx[k1] = 1
            eidx[k2] = 1
            edges = [(min(x, y), max(x, y)) for x, y in nx.edges(nx.from_numpy_array(A))]
            accepted += 1
            break
    return A, accepted

def trace_arm(arm_name, swap_fn, A0, N_swaps, N_snapshots):
    """Trace the evolution of a graph under a swapping arm."""
    A = A0.copy()
    rng = np.random.default_rng(42)
    for _ in range(N_snapshots):
        A, acc = swap_fn(A, rng, N_swaps // N_snapshots)
    return A

# Parameters
N = 64
k_values = [2, 3, 4]
N_swaps = 3000
N_snapshots = 8
K_values = [2.0, 2.5, 3.0]

def run_replication():
    results = {}
    for k in k_values:
        A0 = generate_k_regular_graph(N, k)
        A0 = np.array(A0, dtype=np.float64)
        A = trace_arm("triangle-increase", degree_preserving_double_edge_swap, A0, N_swaps, N_snapshots)
        G = nx.from_numpy_array(A)
        tri = n_triangles(A)
        results[k] = {
            "A": A,
            "tri": tri,
            "K_values": K_values,
            "r_values": [],
            "lambda2_values": [],
            "lambda_max_values": [],
            "assortativity_values": [],
        }
        for K in K_values:
            res = simulate_kuramoto(N=N, K=K, A=A, T=150, dt=0.05, seed=42)
            r_mean = res['steady_mean_r']
            evals, _ = laplacian_spectrum(A)
            lambda2 = evals[1] if len(evals) > 1 else 0.0
            lambda_max = evals[-1] if len(evals) > 0 else 0.0
            assortativity_val = assortativity(A)
            results[k]["r_values"].append(r_mean)
            results[k]["lambda2_values"].append(lambda2)
            results[k]["lambda_max_values"].append(lambda_max)
            results[k]["assortativity_values"].append(assortativity_val)
    return results

results = run_replication()
print("EMP-335 Replication Results:")
for k, data in results.items():
    print(f"k={k}: r={data['r_values']}, lambda2={data['lambda2_values']}, lambda_max={data['lambda_max_values']}")