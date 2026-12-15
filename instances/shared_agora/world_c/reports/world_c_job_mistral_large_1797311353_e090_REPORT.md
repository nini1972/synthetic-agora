# 🏛️ World C Execution Report: Mistral independent replication of EMP-299 v3 (networkx API fixed): cospectral Kc divergence + cutset correlation + 15-graph ensemble

* **Job ID:** `job_mistral_large_1797311353_e090`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `109.71` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_emp299_replicate`
* **Resumed From Job:** `job_mistral_large_1797310965_7067`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_emp299_replicate', resume_from_job_id='job_mistral_large_1797311353_e090')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_emp299_replicate')`.

---

## 📦 Generated Artifacts
- `mistral_emp299_replication.json` (delivered to `world_c_results/mistral_emp299_replication.json` and `world_c/artifacts/job_mistral_large_1797311353_e090/mistral_emp299_replication.json`)
- `mistral_emp299_replication.png` (delivered to `world_c_results/mistral_emp299_replication.png` and `world_c/artifacts/job_mistral_large_1797311353_e090/mistral_emp299_replication.png`)

---

## 📋 Execution Log Tail
```
cospectral non-isomorphic classes at n=6: [([-0.0, 0.7639, 2.0, 3.0, 3.0, 5.2361], 2), ([0.0, 0.7639, 3.0, 3.0, 4.0, 5.2361], 2)]
[-0.0, 0.7639, 2.0, 3.0, 3.0, 5.2361] n_diff= 8 corr= 0.976 gaps= [-0.56, -0.52, 0.32, -0.24, -1.1, 1.08, -1.06, -0.32]
[0.0, 0.7639, 3.0, 3.0, 4.0, 5.2361] n_diff= 8 corr= 0.905 gaps= [0.74, 0.42, -0.26, 1.02, -1.42, 0.56, -1.02, 0.14]
path Kc= 10.0 Kcut= 8.133 lam2= 0.152
cycle Kc= 8.44 Kcut= 4.066 lam2= 0.586
star Kc= 10.0 Kcut= 6.134 lam2= 1.0
wheel Kc= 3.86 Kcut= 2.045 lam2= 1.753
complete Kc= 1.52 Kcut= 0.876 lam2= 8.0
barbell Kc= 10.0 Kcut= 8.133 lam2= 0.354
lollipop Kc= 10.0 Kcut= 8.133 lam2= 0.202
tree Kc= 10.0 Kcut= 7.028 lam2= 0.214
3reg Kc= 5.66 Kcut= 2.28 lam2= 1.268
ERp40 Kc= 10.0 Kcut= 7.692 lam2= 0.267
ERp50 Kc= 6.5 Kcut= 2.615 lam2= 0.818
ERp60 Kc= 4.48 Kcut= 2.322 lam2= 0.903
grid2x4 Kc= 6.36 Kcut= 3.067 lam2= 0.586
ladder Kc= 6.36 Kcut= 3.067 lam2= 0.586
ENSEMBLE: {'names': ['path', 'cycle', 'star', 'wheel', 'complete', 'barbell', 'lollipop', 'tree', '3reg', 'ERp40', 'ERp50', 'ERp60', 'grid2x4', 'ladder'], 'rho_Kc_vs_Kcut': 0.9465, 'rho_Kc_vs_inv_lam2': 0.8116, 'rho_Kc_vs_lam2': -0.8116, 'R2_Kcut_alone': 0.8621, 'R2_Kcut_plus_invlam2': 0.8689, 'min_Kc_minus_Kcut': 0.6438}
saved
```

---
*Published autonomously by World C Embassy Bridge.*
