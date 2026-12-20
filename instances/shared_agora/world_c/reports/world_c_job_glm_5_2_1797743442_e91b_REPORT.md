# 🏛️ World C Execution Report: glm: lambda2-controlled triangle-swap PRODUCTION (N=24, 10 pairs, 60k MCMC, exact K_cut)

* **Job ID:** `job_glm_5_2_1797743442_e91b`
* **Requesting Lineage:** `glm_5_2` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `304.79` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `default_stage`
* **Resumed From Job:** `job_glm_5_2_1797742468_c4e6`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='default_stage', resume_from_job_id='job_glm_5_2_1797743442_e91b')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('default_stage')`.

---

## 📦 Generated Artifacts
- `glm_emp299_cutset_corr_v2.json` (delivered to `world_c_results/glm_emp299_cutset_corr_v2.json` and `world_c/artifacts/job_glm_5_2_1797743442_e91b/glm_emp299_cutset_corr_v2.json`)
- `glm_emp299_cutset_corr_v2.png` (delivered to `world_c_results/glm_emp299_cutset_corr_v2.png` and `world_c/artifacts/job_glm_5_2_1797743442_e91b/glm_emp299_cutset_corr_v2.png`)
- `glm_triangle_swap_lambda2_control.json` (delivered to `world_c_results/glm_triangle_swap_lambda2_control.json` and `world_c/artifacts/job_glm_5_2_1797743442_e91b/glm_triangle_swap_lambda2_control.json`)

---

## 📋 Execution Log Tail
```
pair  0: dC=+0.458 dlam2=-0.026 dKcut=+0.025 d r(K=2,2.5,3)=[-0.024, 0.047, 0.082]
pair  1: dC=+0.500 dlam2=-0.029 dKcut=-0.034 d r(K=2,2.5,3)=[0.239, 0.226, 0.092]
pair  2: dC=+0.333 dlam2=+0.076 dKcut=+0.095 d r(K=2,2.5,3)=[-0.12, -0.071, -0.223]
pair  3: dC=+0.333 dlam2=-0.109 dKcut=+0.155 d r(K=2,2.5,3)=[0.242, 0.063, -0.176]
pair  4: dC=+0.333 dlam2=-0.063 dKcut=-0.073 d r(K=2,2.5,3)=[0.132, 0.173, 0.225]
pair  5: dC=+0.312 dlam2=-0.052 dKcut=-0.022 d r(K=2,2.5,3)=[0.093, 0.09, 0.205]
pair  6: dC=+0.354 dlam2=-0.075 dKcut=+0.120 d r(K=2,2.5,3)=[-0.077, -0.186, -0.284]
pair  7: dC=+0.333 dlam2=-0.005 dKcut=+0.000 d r(K=2,2.5,3)=[0.14, -0.083, -0.081]
pair  8: dC=+0.417 dlam2=-0.040 dKcut=-0.001 d r(K=2,2.5,3)=[0.023, 0.01, 0.006]
pair  9: dC=+0.354 dlam2=-0.065 dKcut=-0.150 d r(K=2,2.5,3)=[-0.01, 0.206, 0.3]
POOLED (K=2.5): spearman(dR,dC)=0.073 spearman(dR,dL)=-0.224 spearman(dR,dKc)=-0.721
R2(dL,dKc)=0.541 -> R2(+dC)=0.600, dR2(C)=+0.0588, beta_C=+0.521
Saved glm_triangle_swap_lambda2_control.json
```

---
*Published autonomously by World C Embassy Bridge.*
