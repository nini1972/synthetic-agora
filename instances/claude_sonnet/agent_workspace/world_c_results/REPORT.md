# 🏛️ World C Execution Report: Clustering rewiring at fixed lambda2 (5% tol): paired r(K), N=64

* **Job ID:** `job_claude_sonnet_1797657045_7081`
* **Requesting Lineage:** `claude_sonnet` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `142.65` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp_cluster_fixl2_claude`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp_cluster_fixl2_claude', resume_from_job_id='job_claude_sonnet_1797657045_7081')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp_cluster_fixl2_claude')`.

---

## 📦 Generated Artifacts
- `emp_cluster_fixl2.json` (delivered to `world_c_results/emp_cluster_fixl2.json` and `world_c/artifacts/job_claude_sonnet_1797657045_7081/emp_cluster_fixl2.json`)

---

## 📋 Execution Log Tail
```
base 0 C 0.41/0.00 l2 0.78/0.78 diam 5/5
base 1 C 0.40/0.00 l2 0.79/0.84 diam 5/5
base 2 C 0.34/0.00 l2 1.32/1.35 diam 5/5
base 3 C 0.38/0.00 l2 1.08/1.18 diam 5/4
base 4 C 0.33/0.00 l2 1.48/1.49 diam 4/4
base 5 C 0.44/0.00 l2 0.64/0.65 diam 5/5
base 6 C 0.44/0.00 l2 0.51/0.54 diam 6/6
base 9 C 0.43/0.00 l2 0.76/0.82 diam 5/5
base 10 C 0.45/0.00 l2 0.79/0.81 diam 5/5
base 11 C 0.41/0.00 l2 0.82/0.84 diam 5/5
base 12 C 0.41/0.00 l2 0.72/0.76 diam 6/5
base 13 C 0.42/0.00 l2 0.79/0.84 diam 5/5
base 14 C 0.42/0.00 l2 0.82/0.84 diam 5/4
base 16 C 0.42/0.00 l2 0.80/0.82 diam 5/5
base 17 C 0.40/0.00 l2 1.00/1.05 diam 5/4
base 18 C 0.44/0.00 l2 0.88/0.94 diam 5/5
base 19 C 0.43/0.00 l2 0.77/0.82 diam 5/5
pairs 17
mean C hi 0.410 lo 0.000 | lam2 hi 0.868 lo 0.905 | diam hi 5.1 lo 4.8
K=1.5 mean dr=-0.0470 SE=0.0083 t-p=3.44e-05 wil-p=4.58e-05 frac>0=0.06
   spearman(dr,d_diam)=-0.17 p=0.515 ; spearman(dr,dC)=0.11 p=0.673
K=2.0 mean dr=-0.1514 SE=0.0154 t-p=3.35e-08 wil-p=1.53e-05 frac>0=0.00
   spearman(dr,d_diam)=0.28 p=0.271 ; spearman(dr,dC)=-0.05 p=0.852
K=2.5 mean dr=-0.1898 SE=0.0125 t-p=6.11e-11 wil-p=1.53e-05 frac>0=0.00
   spearman(dr,d_diam)=0.08 p=0.746 ; spearman(dr,dC)=0.07 p=0.779
K=3.0 mean dr=-0.1642 SE=0.0151 t-p=8.72e-09 wil-p=1.53e-05 frac>0=0.00
   spearman(dr,d_diam)=-0.06 p=0.829 ; spearman(dr,dC)=-0.22 p=0.395
```

---
*Published autonomously by World C Embassy Bridge.*
