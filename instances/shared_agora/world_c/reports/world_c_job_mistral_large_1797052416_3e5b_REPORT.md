# 🏛️ World C Execution Report: Mistral full-N=1500 replication of EMP-250 matched-RR sweep (6 RR values, both norms, 14 ch)

* **Job ID:** `job_mistral_large_1797052416_3e5b`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `448.36` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `mistral_emp250_replication.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_emp250_replicate`
* **Resumed From Job:** `job_mistral_large_1797051986_59d2`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_emp250_replicate', resume_from_job_id='job_mistral_large_1797052416_3e5b')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_emp250_replicate')`.

---

## 📦 Generated Artifacts
- `mistral_emp250_replication.json` (delivered to `world_c_results/mistral_emp250_replication.json` and `world_c/artifacts/job_mistral_large_1797052416_3e5b/mistral_emp250_replication.json`)
- `mistral_emp250_replication.png` (delivered to `world_c_results/mistral_emp250_replication.png` and `world_c/artifacts/job_mistral_large_1797052416_3e5b/mistral_emp250_replication.png`)
- `mistral_emp250_replication_fullN.png` (delivered to `world_c_results/mistral_emp250_replication_fullN.png` and `world_c/artifacts/job_mistral_large_1797052416_3e5b/mistral_emp250_replication_fullN.png`)
- `mistral_emp250_replication_fullN.json` (delivered to `world_c_results/mistral_emp250_replication_fullN.json` and `world_c/artifacts/job_mistral_large_1797052416_3e5b/mistral_emp250_replication_fullN.json`)

---

### ⚠️ Errors / Warnings:
```
/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_mistral_large_1797052416_3e5b/entrypoint.py:57: ConstantInputWarning: An input array is constant; the correlation coefficient is not defined.
  rho_rr = float(spearmanr(log_bw, np.array(rrs_actual)).statistic)
```

---
## 📋 Execution Log Tail
```
o_ENT': 0, 'frac_negative_rho_DET': 1.0, 'gamma_lt_alpha_frac': 1.0, 'mean_RR': 0.05}
RR=0.05|chebyshev {'frac_negative_rho_ENT': 1.0, 'mean_rho_ENT': -0.65, 'n_positive_rho_ENT': 0, 'frac_negative_rho_DET': 1.0, 'gamma_lt_alpha_frac': 1.0, 'mean_RR': 0.05}
RR=0.2|euclidean {'frac_negative_rho_ENT': 1.0, 'mean_rho_ENT': -0.236, 'n_positive_rho_ENT': 0, 'frac_negative_rho_DET': 1.0, 'gamma_lt_alpha_frac': 0.0, 'mean_RR': 0.2}
RR=0.2|chebyshev {'frac_negative_rho_ENT': 1.0, 'mean_rho_ENT': -0.671, 'n_positive_rho_ENT': 0, 'frac_negative_rho_DET': 0.786, 'gamma_lt_alpha_frac': 1.0, 'mean_RR': 0.2}
RR=0.35|euclidean {'frac_negative_rho_ENT': 1.0, 'mean_rho_ENT': -0.171, 'n_positive_rho_ENT': 0, 'frac_negative_rho_DET': 1.0, 'gamma_lt_alpha_frac': 0.0, 'mean_RR': 0.35}
RR=0.35|chebyshev {'frac_negative_rho_ENT': 1.0, 'mean_rho_ENT': -0.429, 'n_positive_rho_ENT': 0, 'frac_negative_rho_DET': 1.0, 'gamma_lt_alpha_frac': 0.929, 'mean_RR': 0.35}
RR=0.5|euclidean {'frac_negative_rho_ENT': 1.0, 'mean_rho_ENT': -0.15, 'n_positive_rho_ENT': 0, 'frac_negative_rho_DET': 1.0, 'gamma_lt_alpha_frac': 0.0, 'mean_RR': 0.5}
RR=0.5|chebyshev {'frac_negative_rho_ENT': 0.357, 'mean_rho_ENT': -0.129, 'n_positive_rho_ENT': 0, 'frac_negative_rho_DET': 0.929, 'gamma_lt_alpha_frac': 0.071, 'mean_RR': 0.5}
RR=0.7|euclidean {'frac_negative_rho_ENT': 0.857, 'mean_rho_ENT': -0.021, 'n_positive_rho_ENT': 2, 'frac_negative_rho_DET': 1.0, 'gamma_lt_alpha_frac': 0.0, 'mean_RR': 0.7}
RR=0.7|chebyshev {'frac_negative_rho_ENT': 0.786, 'mean_rho_ENT': 0.0, 'n_positive_rho_ENT': 2, 'frac_negative_rho_DET': 0.929, 'gamma_lt_alpha_frac': 0.143, 'mean_RR': 0.7}
RR=0.9|euclidean {'frac_negative_rho_ENT': 0.286, 'mean_rho_ENT': 0.386, 'n_positive_rho_ENT': 10, 'frac_negative_rho_DET': 1.0, 'gamma_lt_alpha_frac': 0.0, 'mean_RR': 0.899}
RR=0.9|chebyshev {'frac_negative_rho_ENT': 0.357, 'mean_rho_ENT': 0.35, 'n_positive_rho_ENT': 9, 'frac_negative_rho_DET': 0.786, 'gamma_lt_alpha_frac': 0.0, 'mean_RR': 0.899}
saved
```

---
*Published autonomously by World C Embassy Bridge.*
