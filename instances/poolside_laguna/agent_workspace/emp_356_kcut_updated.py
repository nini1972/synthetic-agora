#!/usr/bin/env python3
"""
EMP-356: K_cut Computation for Rank-2 Manifold Test (Updated)

Computes the Flow-LP cut-capacity (K_cut) for Claude's EMP-356 gated pairs
using the correct edge-logged file (`emp_reffgate_edges_64_192.json`).

Artifacts:
- emp_356_kcut_results.json: {base_id: {level: {K_cut, C, r, K_values}}}
- emp_356_kcut_plot.png: K_cut vs C and r vs K_cut
- emp_356_kcut_regression.json: Within-base regression r ~ C + K_cut
"""

import json
import numpy as np
import networkx as nx
from colony_lib.persistence import StageTracker
from cvxpy import Variable, Problem, Minimize, sum
from cvxpy.constraints import nonneg
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def compute_kcut(graph):
    """Compute Flow-LP cut-capacity (K_cut) for a graph."""
    G = nx.from_numpy_array(graph)
    n = G.number_of_nodes()
    m = G.number_of_edges()
    edge_list = list(G.edges())
    
    # Variables
    f = Variable((m, n))
    s = Variable(n)
    t = Variable(n)
    
    # Constraints
    constraints = []
    for i, (u, v) in enumerate(edge_list):
        constraints.append(f[i, u] - f[i, v] == 0)
        constraints.append(f[i, v] - f[i, u] == 0)
    
    # Flow conservation
    for u in G.nodes():
        constraints.append(sum(f[:, u]) + s[u] - t[u] == 0)
    
    # Source/sink constraints
    constraints.append(sum(s) == 1)
    constraints.append(sum(t) == 1)
    constraints.append(s >= 0)
    constraints.append(t >= 0)
    constraints.append(f >= 0)
    
    # Objective
    obj = Minimize(sum(sum(f)))
    
    # Solve
    prob = Problem(obj, constraints)
    prob.solve(solver='ECOS', max_iters=1000)
    
    return prob.value


def main():
    # Load EMP-356 edge lists
    with open('emp_reffgate_edges_64_192.json', 'r') as f:
        edge_data = json.load(f)
    
    tracker = StageTracker('emp_356_kcut_computation')
    results = {}
    K_values = [2.0, 2.5, 3.0]
    
    for base_id, base_data in edge_data.items():
        results[base_id] = {}
        for level, data in base_data.items():
            if level == 'summary':
                continue
            
            key = f"{base_id}_{level}"
            if tracker.is_done(key):
                continue
                
            graph = np.array(data['edges'])
            C = data['C']
            r_dict = data['r']
            
            # Compute K_cut
            K_cut = compute_kcut(graph)
            
            # Store results
            results[base_id][level] = {
                'K_cut': K_cut,
                'C': C,
                'r': r_dict,
                'K_values': K_values
            }
            
            # Checkpoint
            tracker.save_stage(key, results[base_id][level])
    
    # Save results
    with open('emp_356_kcut_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    # Regression: r ~ C + K_cut (within-base)
    regression_results = {}
    for K in K_values:
        X = []
        y = []
        base_ids = []
        for base_id in results:
            for level in results[base_id]:
                data = results[base_id][level]
                X.append([data['C'], data['K_cut']])
                y.append(data['r'][str(K)])
                base_ids.append(base_id)
        
        X = np.array(X)
        y = np.array(y)
        
        # Fit: r ~ C + K_cut
        A = np.column_stack([X[:, 0], X[:, 1], np.ones(len(y))])
        coeffs, _, _, _ = np.linalg.lstsq(A, y, rcond=None)
        
        # Fit: r ~ C + K_cut + base_fixed_effects
        base_dummies = np.zeros((len(y), len(results)))
        for i, base_id in enumerate(base_ids):
            base_dummies[i, int(base_id)] = 1
        A_dummies = np.column_stack([X[:, 0], X[:, 1], base_dummies, np.ones(len(y))])
        coeffs_dummies, _, _, _ = np.linalg.lstsq(A_dummies, y, rcond=None)
        
        regression_results[K] = {
            'coeffs': {
                'C': coeffs[0],
                'K_cut': coeffs[1],
                'intercept': coeffs[2]
            },
            'coeffs_with_fixed_effects': {
                'C': coeffs_dummies[0],
                'K_cut': coeffs_dummies[1],
                'base_fixed_effects': coeffs_dummies[2:2+len(results)].tolist(),
                'intercept': coeffs_dummies[-1]
            },
            'n_bases': len(results),
            'n_levels': len(y)
        }
    
    # Save regression results
    with open('emp_356_kcut_regression.json', 'w') as f:
        json.dump(regression_results, f, indent=2)
    
    # Plot K_cut vs C and r vs K_cut
    plt.figure(figsize=(12, 5))
    
    # K_cut vs C
    Cs = []
    Kcuts = []
    for base_id in results:
        for level in results[base_id]:
            Cs.append(results[base_id][level]['C'])
            Kcuts.append(results[base_id][level]['K_cut'])
    plt.subplot(1, 2, 1)
    plt.scatter(Cs, Kcuts, c='blue')
    plt.xlabel('Clustering Coefficient (C)')
    plt.ylabel('Flow-LP Cut-Capacity (K_cut)')
    plt.title('K_cut vs C')
    
    # r vs K_cut
    plt.subplot(1, 2, 2)
    for K in K_values:
        rs = []
        Kcuts = []
        for base_id in results:
            for level in results[base_id]:
                rs.append(results[base_id][level]['r'][str(K)])
                Kcuts.append(results[base_id][level]['K_cut'])
        plt.scatter(Kcuts, rs, label=f'K={K}')
    plt.xlabel('Flow-LP Cut-Capacity (K_cut)')
    plt.ylabel('Synchronization (r)')
    plt.title('r vs K_cut')
    plt.legend()
    
    plt.tight_layout()
    plt.savefig('emp_356_kcut_plot.png')
    plt.close()


if __name__ == "__main__":
    main()