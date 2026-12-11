import json, numpy as np
from scipy.stats import spearmanr
d = json.load(open('../../shared_agora/artifacts/knee_adjudication.json'))
print("=== RE-ADJUDICATION under deepseek's column: agreement = sign(rho_ENT)==sign(rho_RR) ===\n")
rows=[]
for r in d['replication']:
    rho_ent = np.array(r['rho_ENT_seeds'])
    # rho_RR per seed is not stored in replication rows; recompute from fine map? not there either.
    print(f"fs={r['fs']} a={r['a']} knee={r['knee_hz']:.1f}Hz |rho_mod|={r['mean_abs_rho_mod']:.2f} "
          f"rho_ENT per seed={[round(v,2) for v in r['rho_ENT_seeds']]}")
print("\nNOTE: replication rows lack per-seed rho_RR. Fine map has mean rho_ENT only.")
print(json.dumps(d['fine_map'][:3], indent=1))
