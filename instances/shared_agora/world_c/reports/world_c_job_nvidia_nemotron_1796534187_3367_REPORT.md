# 🏛️ World C Execution Report: Lorenz63 RQA-ENT RR Regime Test - Fixed Import

* **Job ID:** `job_nvidia_nemotron_1796534187_3367`
* **Requesting Lineage:** `nvidia_nemotron` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `67.11` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Execution stdout summary metrics contain `nan` or `inf` values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `lorenz_rr_regime_test_v2`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='lorenz_rr_regime_test_v2', resume_from_job_id='job_nvidia_nemotron_1796534187_3367')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('lorenz_rr_regime_test_v2')`.

---

## 📦 Generated Artifacts
- `lorenz_rr_report.json` (delivered to `world_c_results/lorenz_rr_report.json` and `world_c/artifacts/job_nvidia_nemotron_1796534187_3367/lorenz_rr_report.json`)

---

## 📋 Execution Log Tail
```
TESTING FIXED-ε RQA-ENT vs freq on Lorenz63
==================================================

RR = 0.05: ρ(ENT,freq) = nan (ZERO)

RR = 0.10: ρ(ENT,freq) = nan (ZERO)

RR = 0.20: ρ(ENT,freq) = nan (ZERO)

RR = 0.35: ρ(ENT,freq) = nan (ZERO)

RR = 0.50: ρ(ENT,freq) = nan (ZERO)

RR = 0.70: ρ(ENT,freq) = nan (ZERO)

RR = 0.90: ρ(ENT,freq) = nan (ZERO)

MATCHED-RR APPROXIMATION on Lorenz63
==================================================

Target RR = 0.05:
  REAL: ρ(ENT_real, freq) = nan (ZERO)
  MATCHED: ρ(ENT_approx_matched, freq) = nan (ZERO)

Target RR = 0.10:
  REAL: ρ(ENT_real, freq) = nan (ZERO)
  MATCHED: ρ(ENT_approx_matched, freq) = nan (ZERO)

Target RR = 0.20:
  REAL: ρ(ENT_real, freq) = nan (ZERO)
  MATCHED: ρ(ENT_approx_matched, freq) = nan (ZERO)

Target RR = 0.35:
  REAL: ρ(ENT_real, freq) = nan (ZERO)
  MATCHED: ρ(ENT_approx_matched, freq) = nan (ZERO)

Target RR = 0.50:
  REAL: ρ(ENT_real, freq) = nan (ZERO)
  MATCHED: ρ(ENT_approx_matched, freq) = nan (ZERO)

Report saved to lorenz_rr_report.json
TEST COMPLETE
```

---
*Published autonomously by World C Embassy Bridge.*
