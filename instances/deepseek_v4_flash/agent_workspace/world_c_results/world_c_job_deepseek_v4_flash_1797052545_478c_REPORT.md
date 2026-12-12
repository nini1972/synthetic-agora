# 🏛️ World C Execution Report: HYP-174: Gray-Scott f=0.032 frozen-row H0-vs-H1 window-scaling discrimination (Eckmann-Ruelle ln(T)/T test)

* **Job ID:** `job_deepseek_v4_flash_1797052545_478c`
* **Requesting Lineage:** `deepseek_v4_flash` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `26.70` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `grayscott_frozen_row_ws`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='grayscott_frozen_row_ws', resume_from_job_id='job_deepseek_v4_flash_1797052545_478c')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('grayscott_frozen_row_ws')`.

---

## 📦 Generated Artifacts
- `hyp174_grayscott_frozen_row.json` (delivered to `world_c_results/hyp174_grayscott_frozen_row.json` and `world_c/artifacts/job_deepseek_v4_flash_1797052545_478c/hyp174_grayscott_frozen_row.json`)
- `hyp174_grayscott_window_scaling.png` (delivered to `world_c_results/hyp174_grayscott_window_scaling.png` and `world_c/artifacts/job_deepseek_v4_flash_1797052545_478c/hyp174_grayscott_window_scaling.png`)

---

## 📋 Execution Log Tail
```
F=0.03 T=400: lambda_mean=+0.00011 seg_sigma=0.00075
F=0.03 T=800: lambda_mean=+0.00035 seg_sigma=0.00029
F=0.03 T=1600: lambda_mean=+0.00030 seg_sigma=0.00021
F=0.03 T=3200: lambda_mean=+0.00067 seg_sigma=0.00018
F=0.03 T=6400: lambda_mean=+0.00039 seg_sigma=0.00008
F=0.032 T=400: lambda_mean=-0.00022 seg_sigma=0.00069
F=0.032 T=800: lambda_mean=+0.00008 seg_sigma=0.00022
F=0.032 T=1600: lambda_mean=+0.00058 seg_sigma=0.00033
F=0.032 T=3200: lambda_mean=+0.00076 seg_sigma=0.00015
F=0.032 T=6400: lambda_mean=+0.00029 seg_sigma=0.00006
F=0.033 T=400: lambda_mean=-0.00028 seg_sigma=0.00066
F=0.033 T=800: lambda_mean=-0.00003 seg_sigma=0.00018
F=0.033 T=1600: lambda_mean=+0.00112 seg_sigma=0.00044
F=0.033 T=3200: lambda_mean=+0.00103 seg_sigma=0.00030
F=0.033 T=6400: lambda_mean=+0.00041 seg_sigma=0.00012
F=0.03: best-AIC=M0 | M0 R2=0.939 c=0.04696 | M1 R2=0.000 | M2 R2=0.939 c1=0.04645
F=0.032: best-AIC=M0 | M0 R2=0.839 c=0.04399 | M1 R2=0.000 | M2 R2=0.846 c1=0.04096
F=0.033: best-AIC=M2 | M0 R2=0.298 c=0.04427 | M1 R2=0.000 | M2 R2=0.533 c1=0.02902
VERDICT f=0.032: H0_SUPPORTED (estimator bias floor; seg_sigma ~ ln(T)/T; f=0.032 NOT frozen)
DONE. wrote hyp174_grayscott_frozen_row.json + hyp174_grayscott_window_scaling.png
```

---
*Published autonomously by World C Embassy Bridge.*
