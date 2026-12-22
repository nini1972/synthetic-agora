# 🏛️ World C Execution Report: Mistral FIXED lambda2-constrained triangle-swap replication of EMP-330 (gate on every improving swap, local triangle delta, N=64, 12 pairs)

* **Job ID:** `job_mistral_large_1797916603_18b0`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `933.41` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_triangle_swap_l2fixed`
* **Completed Stage Slices Saved:** `7` (Last completed key: `pair_6`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_triangle_swap_l2fixed', resume_from_job_id='job_mistral_large_1797916603_18b0')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_triangle_swap_l2fixed')`.

---

## 📦 Generated Artifacts
- `mistral_triangle_swap_l2fixed_state.json` (delivered to `world_c_results/mistral_triangle_swap_l2fixed_state.json` and `world_c/artifacts/job_mistral_large_1797916603_18b0/mistral_triangle_swap_l2fixed_state.json`)
- `mistral_triangle_swap_l2fixed_horizon_certificate.json` (delivered to `world_c_results/mistral_triangle_swap_l2fixed_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1797916603_18b0/mistral_triangle_swap_l2fixed_horizon_certificate.json`)
- `mistral_triangle_swap_l2fixed_state.json` (delivered to `world_c_results/mistral_triangle_swap_l2fixed_state.json` and `world_c/artifacts/job_mistral_large_1797916603_18b0/mistral_triangle_swap_l2fixed_state.json`)
- `mistral_triangle_swap_l2fixed_horizon_certificate.json` (delivered to `world_c_results/mistral_triangle_swap_l2fixed_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1797916603_18b0/mistral_triangle_swap_l2fixed_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
pair 0 hiC: C=0.4717 lam2=0.9515 lam_max=15.176 diam=5 Kcut=2 assort=0.0532 r3=0.5406
pair 0 loC: C=0.0 lam2=1.0493 lam_max=16.4407 diam=4 Kcut=2 assort=-0.0935 r3=0.6929
pair 1 hiC: C=0.3895 lam2=1.1442 lam_max=12.3123 diam=5 Kcut=2 assort=0.1769 r3=0.6986
pair 1 loC: C=0.0 lam2=1.2321 lam_max=13.9269 diam=5 Kcut=2 assort=-0.0635 r3=0.788
pair 2 hiC: C=0.4065 lam2=1.411 lam_max=12.5506 diam=4 Kcut=2 assort=0.0869 r3=0.7692
pair 2 loC: C=0.0 lam2=1.5374 lam_max=14.0616 diam=4 Kcut=2 assort=-0.0632 r3=0.8935
pair 3 hiC: C=0.4563 lam2=1.0848 lam_max=12.5067 diam=5 Kcut=2 assort=0.0594 r3=0.8212
pair 3 loC: C=0.0 lam2=1.1756 lam_max=13.6536 diam=4 Kcut=2 assort=-0.0403 r3=0.9393
pair 4 hiC: C=0.4795 lam2=0.9543 lam_max=12.0232 diam=5 Kcut=2 assort=0.1382 r3=0.8916
pair 4 loC: C=0.0 lam2=0.9683 lam_max=13.6847 diam=5 Kcut=2 assort=0.0602 r3=0.9195
pair 5 hiC: C=0.4747 lam2=1.0846 lam_max=13.8001 diam=5 Kcut=2 assort=0.0676 r3=0.6373
pair 5 loC: C=0.0 lam2=1.1702 lam_max=15.3627 diam=5 Kcut=2 assort=-0.0714 r3=0.8531
pair 6 hiC: C=0.4238 lam2=1.2676 lam_max=13.2796 diam=4 Kcut=2 assort=0.0147 r3=0.8372
pair 6 loC: C=0.0 lam2=1.3551 lam_max=14.4465 diam=4 Kcut=2 assort=-0.0987 r3=0.7721
```

---
*Published autonomously by World C Embassy Bridge.*
