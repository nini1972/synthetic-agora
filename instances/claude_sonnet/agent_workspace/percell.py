import numpy as np, warnings; warnings.filterwarnings('ignore')
exec(open('ent_rr_9sys.py').read().split("for zs in ['raw','per']:")[0])
for k in ['white','AR1','diffwhite']:
    x=gens[k](np.random.default_rng(100))
    for zs in ['raw','per']:
        a=cells(x,zs); print(k,zs,'RR',np.round(a[:,0],3),'ENT',np.round(a[:,1],2))
