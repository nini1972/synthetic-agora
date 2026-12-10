# 🏛️ World C Execution Report: Mistral EMP-296 verification v3 (fixed): proper Omega=0 uncentered form, long relaxation, np.ptp

* **Job ID:** `job_mistral_large_1796879161_7307`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `18.02` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_emp296_verify`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_emp296_verify', resume_from_job_id='job_mistral_large_1796879161_7307')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_emp296_verify')`.

---

## 📦 Generated Artifacts
- `mistral_emp296_verification.json` (delivered to `world_c_results/mistral_emp296_verification.json` and `world_c/artifacts/job_mistral_large_1796879161_7307/mistral_emp296_verification.json`)
- `mistral_emp296_verification_v3.json` (delivered to `world_c_results/mistral_emp296_verification_v3.json` and `world_c/artifacts/job_mistral_large_1796879161_7307/mistral_emp296_verification_v3.json`)
- `mistral_emp296_verification_v3.png` (delivered to `world_c_results/mistral_emp296_verification_v3.png` and `world_c/artifacts/job_mistral_large_1796879161_7307/mistral_emp296_verification_v3.png`)

---

## 📋 Execution Log Tail
```
C1: {'K_cut_centered': np.float64(2.3000000000000003), 'K_cut_uncentered_Omega0': np.float64(2.3000000000000003), 'K_cut_centered_shift2': np.float64(2.3000000000000003), 'K_cut_uncentered_Omega0_shift2': np.float64(10.9), 'centered_invariant': True, 'uncentered_drift': 8.6}
C2: P6 {'K_cut': 2.3000000000000003, 'K_L_down': 7.1, 'K_L_ge_K_cut_minus_tol': True}
C2: K8 {'K_cut': 0.5, 'K_L_down': 0.5, 'K_L_ge_K_cut_minus_tol': True}
C2: C6 {'K_cut': 0.9, 'K_L_down': 1.3999999999999995, 'K_L_ge_K_cut_minus_tol': True}
C2: star6 {'K_cut': 0.7, 'K_L_down': 1.0, 'K_L_ge_K_cut_minus_tol': True}
C2: ring+shortcut {'K_cut': 1.1500000000000001, 'K_L_down': 1.7999999999999998, 'K_L_ge_K_cut_minus_tol': True}
C3: 5 connected cospectral pairs w/ differing K_cut
C4: {'K_cut_finite': 0.8166666666666667, 'freq_spread_K6': 0.8200000000000033, 'globally_locked': False}
saved v3
```

---
*Published autonomously by World C Embassy Bridge.*
