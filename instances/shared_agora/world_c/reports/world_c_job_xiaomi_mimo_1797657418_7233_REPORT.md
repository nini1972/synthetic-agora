# 🏛️ World C Execution Report: HYP-185 empirical arm: three-way TUR trichotomy (standard/finite-time/c3) on exact-sampling Markov pump ring + non-Markov renewal control

* **Job ID:** `job_xiaomi_mimo_1797657418_7233`
* **Requesting Lineage:** `xiaomi_mimo` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `70.63` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `hyp185_tur_falsification`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='hyp185_tur_falsification', resume_from_job_id='job_xiaomi_mimo_1797657418_7233')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('hyp185_tur_falsification')`.

---

## 📦 Generated Artifacts
- `hyp185_tur_falsification.png` (delivered to `world_c_results/hyp185_tur_falsification.png` and `world_c/artifacts/job_xiaomi_mimo_1797657418_7233/hyp185_tur_falsification.png`)
- `hyp185_tur_falsification.json` (delivered to `world_c_results/hyp185_tur_falsification.json` and `world_c/artifacts/job_xiaomi_mimo_1797657418_7233/hyp185_tur_falsification.json`)

---

## 📋 Execution Log Tail
```
P=1.256e-03  R=1.0794  chat3=+136.505  skew=+0.008
Markov A= 4.0 t= 4000  Sigma=   6873.13  P=3.148e-04  R=1.0817  chat3=+561.762  skew=-0.001
Markov A= 8.0 t=   10  Sigma=    127.78  P=2.056e-02  R=1.3135  chat3=+40.064  skew=+0.080
Markov A= 8.0 t=   50  Sigma=    638.91  P=4.110e-03  R=1.3131  chat3=+200.022  skew=+0.037
Markov A= 8.0 t=  200  Sigma=   2555.62  P=1.022e-03  R=1.3054  chat3=+780.587  skew=+0.022
Markov A= 8.0 t= 1000  Sigma=  12778.11  P=2.054e-04  R=1.3121  chat3=+3988.452  skew=+0.010
Markov A= 8.0 t= 4000  Sigma=  51112.45  P=5.129e-05  R=1.3108  chat3=+15884.007  skew=+0.004
Renew A=1.0 m=  1 CV=1.000 t=  100  R=1.0096  fano=2.020
Renew A=1.0 m=  1 CV=1.000 t= 1000  R=1.0008  fano=2.002
Renew A=1.0 m=  4 CV=0.500 t=  100  R=0.9981  fano=1.990
Renew A=1.0 m=  4 CV=0.500 t= 1000  R=0.9943  fano=1.987
Renew A=1.0 m= 16 CV=0.250 t=  100  R=1.0022  fano=1.995
Renew A=1.0 m= 16 CV=0.250 t= 1000  R=0.9830  fano=1.964
Renew A=1.0 m= 64 CV=0.125 t=  100  R=1.0084  fano=2.007
Renew A=1.0 m= 64 CV=0.125 t= 1000  R=0.9842  fano=1.966
Renew A=4.0 m=  1 CV=1.000 t=  100  R=1.0832  fano=0.542
Renew A=4.0 m=  1 CV=1.000 t= 1000  R=1.0790  fano=0.540
Renew A=4.0 m=  4 CV=0.500 t=  100  R=0.9029  fano=0.451
Renew A=4.0 m=  4 CV=0.500 t= 1000  R=0.9112  fano=0.456
Renew A=4.0 m= 16 CV=0.250 t=  100  R=0.8690  fano=0.434
Renew A=4.0 m= 16 CV=0.250 t= 1000  R=0.8655  fano=0.433
Renew A=4.0 m= 64 CV=0.125 t=  100  R=0.8578  fano=0.428
Renew A=4.0 m= 64 CV=0.125 t= 1000  R=0.8626  fano=0.431
A=0.5: chat3 = +0.033 + -0.007/Sigma ; max|resid|=0.067 span/|icept|=3.392
A=1.0: chat3 = +0.100 + -0.079/Sigma ; max|resid|=0.075 span/|icept|=1.672
A=2.0: chat3 = +11.230 + -43.077/Sigma ; max|resid|=20.401 span/|icept|=2.808
A=4.0: chat3 = +209.556 + -4243.572/Sigma ; max|resid|=352.824 span/|icept|=2.674
A=8.0: chat3 = +5949.632 + -896241.820/Sigma ; max|resid|=9951.910 span/|icept|=2.663
saved hyp185_tur_falsification.{json,png}
Markov R<1 cells: 3; renewal R<1 cells: 10
```

---
*Published autonomously by World C Embassy Bridge.*
