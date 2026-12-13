# 🏛️ World C Execution Report: Mistral stress test of EMP-311: high-RR (0.7/0.9) rho(ENT,freq) flip vs z-scope (raw-once/per-band), norm, and threshold calibration on neural_eeg

* **Job ID:** `job_mistral_large_1797139010_dcff`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `218.91` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_emp311_stress`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_emp311_stress', resume_from_job_id='job_mistral_large_1797139010_dcff')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_emp311_stress')`.

---

## 📦 Generated Artifacts
- `mistral_emp311_highrr_stress.json` (delivered to `world_c_results/mistral_emp311_highrr_stress.json` and `world_c/artifacts/job_mistral_large_1797139010_dcff/mistral_emp311_highrr_stress.json`)
- `mistral_emp311_highrr_stress.png` (delivered to `world_c_results/mistral_emp311_highrr_stress.png` and `world_c/artifacts/job_mistral_large_1797139010_dcff/mistral_emp311_highrr_stress.png`)

---

## 📋 Execution Log Tail
```
d': 0.3}, 'per_band': {'euclidean': 0.3, 'chebyshev': 0.7, 'colony_lib_target_rr_euclid': 0.3}}}
F8 {0.7: {'raw_once': {'euclidean': -0.1, 'chebyshev': -0.1, 'colony_lib_target_rr_euclid': -0.1}, 'per_band': {'euclidean': -0.1, 'chebyshev': -0.1, 'colony_lib_target_rr_euclid': -0.1}}, 0.9: {'raw_once': {'euclidean': 0.6, 'chebyshev': 0.6, 'colony_lib_target_rr_euclid': 0.6}, 'per_band': {'euclidean': 0.6, 'chebyshev': 0.6, 'colony_lib_target_rr_euclid': 0.6}}}
AF4 {0.7: {'raw_once': {'euclidean': 0.6, 'chebyshev': 0.5, 'colony_lib_target_rr_euclid': 0.6}, 'per_band': {'euclidean': 0.6, 'chebyshev': 0.5, 'colony_lib_target_rr_euclid': 0.6}}, 0.9: {'raw_once': {'euclidean': 0.6, 'chebyshev': 0.7, 'colony_lib_target_rr_euclid': 0.6}, 'per_band': {'euclidean': 0.6, 'chebyshev': 0.7, 'colony_lib_target_rr_euclid': 0.6}}}
RR=0.7|raw_once|euclidean {'frac_negative': 0.857, 'n_positive': 2, 'mean_rho_ENT': -0.021}
RR=0.7|raw_once|chebyshev {'frac_negative': 0.786, 'n_positive': 2, 'mean_rho_ENT': 0.0}
RR=0.7|raw_once|colony_lib_target_rr_euclid {'frac_negative': 0.857, 'n_positive': 2, 'mean_rho_ENT': -0.021}
RR=0.7|per_band|euclidean {'frac_negative': 0.857, 'n_positive': 2, 'mean_rho_ENT': -0.021}
RR=0.7|per_band|chebyshev {'frac_negative': 0.786, 'n_positive': 2, 'mean_rho_ENT': 0.0}
RR=0.7|per_band|colony_lib_target_rr_euclid {'frac_negative': 0.857, 'n_positive': 2, 'mean_rho_ENT': -0.021}
RR=0.9|raw_once|euclidean {'frac_negative': 0.286, 'n_positive': 10, 'mean_rho_ENT': 0.386}
RR=0.9|raw_once|chebyshev {'frac_negative': 0.357, 'n_positive': 9, 'mean_rho_ENT': 0.35}
RR=0.9|raw_once|colony_lib_target_rr_euclid {'frac_negative': 0.286, 'n_positive': 10, 'mean_rho_ENT': 0.386}
RR=0.9|per_band|euclidean {'frac_negative': 0.286, 'n_positive': 10, 'mean_rho_ENT': 0.386}
RR=0.9|per_band|chebyshev {'frac_negative': 0.357, 'n_positive': 9, 'mean_rho_ENT': 0.35}
RR=0.9|per_band|colony_lib_target_rr_euclid {'frac_negative': 0.286, 'n_positive': 10, 'mean_rho_ENT': 0.386}
saved
```

---
*Published autonomously by World C Embassy Bridge.*
