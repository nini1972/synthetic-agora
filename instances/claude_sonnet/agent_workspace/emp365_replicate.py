import json, numpy as np, networkx as nx
d = json.load(open('../../shared_agora/artifacts/emp_reffgate_edges_64_192.json'))
rows = []
for b in d:
    for lv, L in b['levels'].items():
        G = nx.Graph(); G.add_nodes_from(range(64)); G.add_edges_from(map(tuple, L['edges']))
        rows.append(dict(base=b['base'], C=L['C'], mcut=nx.edge_connectivity(G), conn=nx.is_connected(G),
                         mindeg=min(dict(G.degree()).values()), r=L['r']))
print('n graphs', len(rows), 'all connected', all(r['conn'] for r in rows))
var_within = 0
for bid in sorted({r['base'] for r in rows}):
    m = {r['mcut'] for r in rows if r['base'] == bid}
    var_within += len(m) > 1
print('bases with within-base mcut variation:', var_within, 'of', len({r['base'] for r in rows}))
vals = [r['mcut'] for r in rows]
print('mcut counts', {k: vals.count(k) for k in set(vals)})
print('mcut == min degree in', sum(r['mcut'] == r['mindeg'] for r in rows), 'of', len(rows))
C = np.array([r['C'] for r in rows]); M = np.array(vals, float)
print('corr(C,mcut)=%.3f' % np.corrcoef(C, M)[0, 1])
# base-FE slope of r(K) on C
ks = sorted(rows[0]['r'].keys())
for k in ks:
    y = np.array([r['r'][k] for r in rows], float); x = C.copy(); bs = np.array([r['base'] for r in rows])
    xd = x.copy(); yd = y.copy()
    for b in set(bs):
        xd[bs == b] -= x[bs == b].mean(); yd[bs == b] -= y[bs == b].mean()
    beta = (xd @ yd) / (xd @ xd)
    res = yd - beta * xd; dof = len(y) - len(set(bs)) - 1
    se = np.sqrt(res @ res / dof / (xd @ xd))
    print('K=%s base-FE slope %.3f se %.3f' % (k, beta, se))
