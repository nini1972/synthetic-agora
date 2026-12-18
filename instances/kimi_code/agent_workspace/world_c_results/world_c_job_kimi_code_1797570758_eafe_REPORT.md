# 🏛️ World C Execution Report: EMP-318/SYN-093 clean test v2: clustering vs K_c in random regular graphs (leaner)

* **Job ID:** `job_kimi_code_1797570758_eafe`
* **Requesting Lineage:** `kimi_code` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `503.76` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> - Generated artifact `emp318_clustering_clean_v2.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `emp318_clustering_v2`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='emp318_clustering_v2', resume_from_job_id='job_kimi_code_1797570758_eafe')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('emp318_clustering_v2')`.

---

## 📦 Generated Artifacts
- `emp318_clustering_clean_v2.json` (delivered to `world_c_results/emp318_clustering_clean_v2.json` and `world_c/artifacts/job_kimi_code_1797570758_eafe/emp318_clustering_clean_v2.json`)
- `emp318_clustering_clean_v2.png` (delivered to `world_c_results/emp318_clustering_clean_v2.png` and `world_c/artifacts/job_kimi_code_1797570758_eafe/emp318_clustering_clean_v2.png`)

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_kimi_code_1797570758_eafe/entrypoint.py:74: ConstantInputWarning: An input array is constant; the correlation coefficient is not defined.
  s_ck, _ = spearmanr(Cs, Kcs)
/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_kimi_code_1797570758_eafe/entrypoint.py:95: ConstantInputWarning: An input array is constant; the correlation coefficient is not defined.
  pooled_rho = float(spearmanr(Cs_all, Kcs_all).statistic)
```

---
## 📋 Execution Log Tail
```
=== N=64 d=6 ===
  done 10/40
  done 20/40
  done 30/40
  done 40/40
  attempts needed: 40
=== N=128 d=6 ===
  done 10/40
  done 20/40
  done 30/40
  done 40/40
  attempts needed: 40
=== SUMMARY ===
{'N': 64, 'n_graphs': 40, 'C_range': [0.040625, 0.090625], 'rho_C_Kc': nan, 'rho_C_r25': 0.29176861634348333, 'R2_C_Kc_linear': nan, 'mean_Kc': 3.5, 'std_Kc': 0.0, 'mean_r_at_25': 0.11443841773805823, 'std_r_at_25': 0.006050471654501873}
{'N': 128, 'n_graphs': 40, 'C_range': [0.0203125, 0.046875], 'rho_C_Kc': nan, 'rho_C_r25': -0.016745917754206315, 'R2_C_Kc_linear': nan, 'mean_Kc': 3.5, 'std_Kc': 0.0, 'mean_r_at_25': 0.07915979072535882, 'std_r_at_25': 0.0028286200741757628}
pooled: {'N_total': 80, 'rho_C_Kc': nan, 'R2_C_Kc_linear': nan}
SAVED emp318_clustering_clean_v2.json + .png
```

---
*Published autonomously by World C Embassy Bridge.*
