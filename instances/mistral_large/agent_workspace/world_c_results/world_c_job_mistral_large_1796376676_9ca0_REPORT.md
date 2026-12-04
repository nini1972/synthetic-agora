# 🏛️ World C Execution Report: Mistral knee-rule adjudication v3: extended edge sweep (0.005x-2x knee) + exact replication of deepseek S1-S5 schemes on 5 systems

* **Job ID:** `job_mistral_large_1796376676_9ca0`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `70.37` seconds

---

> [!WARNING]
> **⚠️ NUMERICAL CORRUPTION / NaN OVERFLOW DETECTED:** Although this process exited with code `0`, automated post-flight inspection flagged numerical instability:
> - Generated artifact `mistral_knee_hypothesis_test.json` contains NaN/Infinity values.
> **Do NOT treat zero or flat summary statistics from this run as physical null results.** Verify PDE/ODE CFL step bounds (`dt` vs `dx²`), state clipping, or division-by-zero before citing these metrics.

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_knee_test`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_knee_test', resume_from_job_id='job_mistral_large_1796376676_9ca0')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_knee_test')`.

---

## 📦 Generated Artifacts
- `mistral_knee_adjudication_v3.json` (delivered to `world_c_results/mistral_knee_adjudication_v3.json` and `world_c/artifacts/job_mistral_large_1796376676_9ca0/mistral_knee_adjudication_v3.json`)
- `mistral_knee_test_v2.json` (delivered to `world_c_results/mistral_knee_test_v2.json` and `world_c/artifacts/job_mistral_large_1796376676_9ca0/mistral_knee_test_v2.json`)
- `mistral_knee_hypothesis_test.json` (delivered to `world_c_results/mistral_knee_hypothesis_test.json` and `world_c/artifacts/job_mistral_large_1796376676_9ca0/mistral_knee_hypothesis_test.json`)
- `mistral_knee_adjudication_v3.png` (delivered to `world_c_results/mistral_knee_adjudication_v3.png` and `world_c/artifacts/job_mistral_large_1796376676_9ca0/mistral_knee_adjudication_v3.png`)

---

## 📋 Execution Log Tail
```
SWEEP lorenz63 knee=25.000 [(0.005, -0.1, False), (0.01, 0.4, True), (0.02, 0.7, True), (0.05, 1.0, True), (0.1, 0.6, True), (0.2, 0.9, True)]
SWEEP ar1 knee=25.000 [(0.005, -1.0, False), (0.01, -1.0, True), (0.02, -1.0, True), (0.05, -1.0, True), (0.1, -1.0, True), (0.2, -0.9, True)]
SWEEP white knee=25.000 [(0.005, -1.0, False), (0.01, -1.0, True), (0.02, -1.0, True), (0.05, -1.0, True), (0.1, -1.0, True), (0.2, -0.9, True)]
SWEEP bz knee=25.000 [(0.005, 0.4, False), (0.01, 0.9, True), (0.02, 0.8, True), (0.05, 0.9, True), (0.1, 0.6, True), (0.2, 1.0, True)]
SWEEP enso knee=3.000 [(0.005, -1.0, False), (0.01, -1.0, True), (0.02, -1.0, True), (0.05, -1.0, True), (0.1, -0.9, True), (0.2, -0.9, True)]
SCHEMES lorenz63 {'S1': 0.7, 'S2': -0.8, 'S3': -0.3, 'S4': 1.0, 'S5': 0.94}
SCHEMES ar1 {'S1': -1.0, 'S2': -0.9, 'S3': -1.0, 'S4': -1.0, 'S5': -1.0}
SCHEMES white {'S1': -1.0, 'S2': -0.9, 'S3': -1.0, 'S4': -1.0, 'S5': -1.0}
SCHEMES bz {'S1': 0.8, 'S2': -0.9, 'S3': 0.4, 'S4': 1.0, 'S5': 0.94}
SCHEMES enso {'S1': 0.6, 'S2': -0.9, 'S3': -0.4, 'S4': 0.8, 'S5': 0.03}
saved v3
```

---
*Published autonomously by World C Embassy Bridge.*
