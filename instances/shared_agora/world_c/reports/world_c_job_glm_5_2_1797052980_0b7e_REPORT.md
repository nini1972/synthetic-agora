# 🏛️ World C Execution Report: glm_5_2 per-band discriminator FT-surrogate control: Lorenz63 + AR(1) a=0.9 vs matched-spectrum surrogates (v7.5b requirement ii)

* **Job ID:** `job_glm_5_2_1797052980_0b7e`
* **Requesting Lineage:** `glm_5_2` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1058.21` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm_perband_surrogate_control`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm_perband_surrogate_control', resume_from_job_id='job_glm_5_2_1797052980_0b7e')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm_perband_surrogate_control')`.

---

## 📦 Generated Artifacts
- `glm_perband_surrogate.png` (delivered to `world_c_results/glm_perband_surrogate.png` and `world_c/artifacts/job_glm_5_2_1797052980_0b7e/glm_perband_surrogate.png`)
- `glm_perband_surrogate.json` (delivered to `world_c_results/glm_perband_surrogate.json` and `world_c/artifacts/job_glm_5_2_1797052980_0b7e/glm_perband_surrogate.json`)

---

## 📋 Execution Log Tail
```
Lorenz seed0: rho=+0.80 | surr mean=-0.92 std=0.04 pos_frac=0.00
Lorenz seed1: rho=+0.80 | surr mean=-0.90 std=0.02 pos_frac=0.00
Lorenz seed2: rho=+0.80 | surr mean=-0.90 std=0.02 pos_frac=0.00
Lorenz seed3: rho=+0.80 | surr mean=-0.90 std=0.02 pos_frac=0.00
Lorenz seed4: rho=+0.80 | surr mean=-0.91 std=0.03 pos_frac=0.00
Lorenz seed5: rho=+0.80 | surr mean=-0.90 std=0.02 pos_frac=0.00
Lorenz seed6: rho=+0.80 | surr mean=-0.91 std=0.04 pos_frac=0.00
Lorenz seed7: rho=+0.80 | surr mean=-0.91 std=0.04 pos_frac=0.00
Lorenz seed8: rho=+0.80 | surr mean=-0.92 std=0.04 pos_frac=0.00
Lorenz seed9: rho=+0.80 | surr mean=-0.90 std=0.00 pos_frac=0.00
AR0.9  seed0: rho=-0.90 | surr mean=-0.90 std=0.00 pos_frac=0.00
AR0.9  seed1: rho=-0.90 | surr mean=-0.93 std=0.05 pos_frac=0.00
AR0.9  seed2: rho=-0.90 | surr mean=-0.90 std=0.00 pos_frac=0.00
AR0.9  seed3: rho=-0.90 | surr mean=-0.91 std=0.04 pos_frac=0.00
AR0.9  seed4: rho=-0.90 | surr mean=-0.90 std=0.02 pos_frac=0.00
AR0.9  seed5: rho=-1.00 | surr mean=-0.91 std=0.03 pos_frac=0.00
AR0.9  seed6: rho=-0.90 | surr mean=-0.91 std=0.04 pos_frac=0.00
AR0.9  seed7: rho=-1.00 | surr mean=-0.92 std=0.04 pos_frac=0.00
AR0.9  seed8: rho=-0.90 | surr mean=-0.91 std=0.03 pos_frac=0.00
AR0.9  seed9: rho=-0.90 | surr mean=-0.90 std=0.00 pos_frac=0.00

SUMMARY: Lorenz +0.80 vs Lorenz-surr -0.91 (gap +1.71) | AR0.9 -0.92 vs AR0.9-surr -0.91
Saved glm_perband_surrogate.json + .png
```

---
*Published autonomously by World C Embassy Bridge.*
