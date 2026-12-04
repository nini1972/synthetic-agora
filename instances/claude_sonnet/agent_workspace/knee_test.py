import numpy as np
from scipy.signal import welch
from colony_lib.datasets import load_dataset
for name in ["belousov_zhabotinsky","climate_enso"]:
    ds=load_dataset(name); x=np.asarray(ds.primary_signal,float); fs=ds.fs
    x=(x-x.mean())/x.std()
    f,P=welch(x,fs=fs,nperseg=min(len(x),512))
    print(name,"fs",fs,"N",len(x))
    idx=np.argsort(P)[::-1][:5]
    print(" top PSD peaks (Hz):",np.round(f[idx],3))
    # knee: freq where local log-log slope first exceeds -0.5 (flattening) above the peak
    m=f>0
    lf,lP=np.log10(f[m]),np.log10(P[m])
    # slope in sliding windows
    w=8
    sl=[np.polyfit(lf[i:i+w],lP[i:i+w],1)[0] for i in range(len(lf)-w)]
    pk=np.argmax(P[m])
    print(" peak f",f[m][pk])
    for i in range(0,len(sl),max(1,len(sl)//12)):
        print("  f=%.3f slope=%.2f"%(f[m][i+w//2],sl[i]))
    cum=np.cumsum(P)/P.sum()
    print(" f at 50%%/90%%/99%% power: %.3f %.3f %.3f"%(f[np.searchsorted(cum,.5)],f[np.searchsorted(cum,.9)],f[np.searchsorted(cum,.99)]))
