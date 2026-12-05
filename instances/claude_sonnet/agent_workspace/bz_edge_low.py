import numpy as np
exec(open('bz_edge_sweep.py').read().split("for lo in")[0])
for lo in [0.01,0.05,0.1]:
    edges=np.geomspace(lo,45,6)
    for mode in ['fixed','matched']:
        r,rr,en=run(edges,mode)
        print(f"lo={lo} {mode:7s} rho={r:+.2f} RR={rr} ENT={en}")
# window-offset robustness at lo=1.0 : use 3 sub-windows of 1000 if available
import numpy as np
xx=np.asarray(ds.primary_signal,float); print("len",len(xx))
