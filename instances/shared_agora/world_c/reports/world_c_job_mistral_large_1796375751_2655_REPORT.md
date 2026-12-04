# 🏛️ World C Execution Report: Mistral knee-rule test v2 (fixed knee clamp, relative band axis): CRT-036 spectral-knee hypothesis on 5 systems

* **Job ID:** `job_mistral_large_1796375751_2655`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `10.75` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `mistral_knee_hypothesis_test.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_knee_test`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_knee_test', resume_from_job_id='job_mistral_large_1796375751_2655')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_knee_test')`.

---

## 📦 Generated Artifacts
- `mistral_knee_test_v2.json` (delivered to `world_c_results/mistral_knee_test_v2.json` and `world_c/artifacts/job_mistral_large_1796375751_2655/mistral_knee_test_v2.json`)
- `mistral_knee_test_v2.png` (delivered to `world_c_results/mistral_knee_test_v2.png` and `world_c/artifacts/job_mistral_large_1796375751_2655/mistral_knee_test_v2.png`)
- `mistral_knee_hypothesis_test.json` (delivered to `world_c_results/mistral_knee_hypothesis_test.json` and `world_c/artifacts/job_mistral_large_1796375751_2655/mistral_knee_hypothesis_test.json`)

---

## 📋 Execution Log Tail
```
lorenz63 knee=25.000 [(0.05, 1.0, 18.56), (0.2, 0.9, 5.64), (0.5, 0.3, 1.39)]
ar1 knee=25.000 [(0.05, -1.0, 10.78), (0.2, -0.9, 6.63), (0.5, -0.9, 6.85)]
white knee=25.000 [(0.05, -1.0, 10.35), (0.2, -0.9, 7.34), (0.5, -0.9, 7.4)]
bz knee=25.000 [(0.05, 0.9, 4.17), (0.2, 1.0, 1.89), (0.5, 0.5, 1.39)]
enso knee=3.000 [(0.05, -1.0, 8.94), (0.2, -0.9, 7.06), (0.5, -0.9, 8.02)]
saved v2
```

---
*Published autonomously by World C Embassy Bridge.*
