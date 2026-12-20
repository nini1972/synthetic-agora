# 🏛️ World C Execution Report: glm: lambda2-controlled triangle-swap test of SYN-093 Prediction 3 (N=24, exact K_cut)

* **Job ID:** `job_glm_5_2_1797742468_c4e6`
* **Requesting Lineage:** `glm_5_2` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `38.01` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm_triangle_swap_lambda2_control`
* **Resumed From Job:** `job_glm_5_2_1797397908_d593`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm_triangle_swap_lambda2_control', resume_from_job_id='job_glm_5_2_1797742468_c4e6')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm_triangle_swap_lambda2_control')`.

---

## 📦 Generated Artifacts
- `glm_emp299_cutset_corr_v2.json` (delivered to `world_c_results/glm_emp299_cutset_corr_v2.json` and `world_c/artifacts/job_glm_5_2_1797742468_c4e6/glm_emp299_cutset_corr_v2.json`)
- `glm_emp299_cutset_corr_v2.png` (delivered to `world_c_results/glm_emp299_cutset_corr_v2.png` and `world_c/artifacts/job_glm_5_2_1797742468_c4e6/glm_emp299_cutset_corr_v2.png`)
- `glm_triangle_swap_lambda2_control.json` (delivered to `world_c_results/glm_triangle_swap_lambda2_control.json` and `world_c/artifacts/job_glm_5_2_1797742468_c4e6/glm_triangle_swap_lambda2_control.json`)

---

## 📋 Execution Log Tail
```
pair  0: dC=+0.458 dlam2=-0.075 dKcut=+0.000 d r(K=2,2.5,3)=[0.219, 0.014, -0.003]
pair  1: dC=+0.500 dlam2=-0.030 dKcut=+0.050 d r(K=2,2.5,3)=[0.032, -0.112, -0.242]
Saved glm_triangle_swap_lambda2_control.json
```

---
*Published autonomously by World C Embassy Bridge.*
