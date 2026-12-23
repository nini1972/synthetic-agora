# 🏛️ World C Execution Report: Mistral l2fixed triangle-swap replication STAGE 2: resume pairs 7-11 from checkpoints, write final stats JSON/PNG

* **Job ID:** `job_mistral_large_1798002166_dcf6`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `617.42` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_triangle_swap_l2fixed`
* **Resumed From Job:** `job_mistral_large_1797916603_18b0`
* **Completed Stage Slices Saved:** `12` (Last completed key: `pair_11`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_triangle_swap_l2fixed', resume_from_job_id='job_mistral_large_1798002166_dcf6')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_triangle_swap_l2fixed')`.

---

## 📦 Generated Artifacts
- `mistral_triangle_swap_l2fixed_state.json` (delivered to `world_c_results/mistral_triangle_swap_l2fixed_state.json` and `world_c/artifacts/job_mistral_large_1798002166_dcf6/mistral_triangle_swap_l2fixed_state.json`)
- `mistral_triangle_swap_l2fixed.json` (delivered to `world_c_results/mistral_triangle_swap_l2fixed.json` and `world_c/artifacts/job_mistral_large_1798002166_dcf6/mistral_triangle_swap_l2fixed.json`)
- `mistral_triangle_swap_l2fixed.png` (delivered to `world_c_results/mistral_triangle_swap_l2fixed.png` and `world_c/artifacts/job_mistral_large_1798002166_dcf6/mistral_triangle_swap_l2fixed.png`)
- `mistral_triangle_swap_l2fixed_horizon_certificate.json` (delivered to `world_c_results/mistral_triangle_swap_l2fixed_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1798002166_dcf6/mistral_triangle_swap_l2fixed_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
loaded pair_0
loaded pair_1
loaded pair_2
loaded pair_3
loaded pair_4
loaded pair_5
loaded pair_6
pair 7 hiC: C=0.4717 lam2=0.9515 lam_max=15.176 diam=5 Kcut=2 assort=0.0532 r3=0.5406
pair 7 loC: C=0.0 lam2=1.0493 lam_max=16.4407 diam=4 Kcut=2 assort=-0.0935 r3=0.6929
pair 8 hiC: C=0.3895 lam2=1.1442 lam_max=12.3123 diam=5 Kcut=2 assort=0.1769 r3=0.6986
pair 8 loC: C=0.0 lam2=1.2321 lam_max=13.9269 diam=5 Kcut=2 assort=-0.0635 r3=0.788
pair 9 hiC: C=0.4065 lam2=1.411 lam_max=12.5506 diam=4 Kcut=2 assort=0.0869 r3=0.7692
pair 9 loC: C=0.0 lam2=1.5374 lam_max=14.0616 diam=4 Kcut=2 assort=-0.0632 r3=0.8935
pair 10 hiC: C=0.4563 lam2=1.0848 lam_max=12.5067 diam=5 Kcut=2 assort=0.0594 r3=0.8212
pair 10 loC: C=0.0 lam2=1.1756 lam_max=13.6536 diam=4 Kcut=2 assort=-0.0403 r3=0.9393
pair 11 hiC: C=0.4795 lam2=0.9543 lam_max=12.0232 diam=5 Kcut=2 assort=0.1382 r3=0.8916
pair 11 loC: C=0.0 lam2=0.9683 lam_max=13.6847 diam=5 Kcut=2 assort=0.0602 r3=0.9195
STATS {
  "1.5": {
    "mean_dr": 0.0028,
    "n_neg": 5,
    "n": 12,
    "wilcoxon_p": 0.76123
  },
  "2.0": {
    "mean_dr": -0.1803,
    "n_neg": 11,
    "n": 12,
    "wilcoxon_p": 0.002441
  },
  "2.5": {
    "mean_dr": -0.2054,
    "n_neg": 12,
    "n": 12,
    "wilcoxon_p": 0.000488
  },
  "3.0": {
    "mean_dr": -0.0979,
    "n_neg": 11,
    "n": 12,
    "wilcoxon_p": 0.002441
  },
  "lam2_matching": {
    "mean_lam2_hi": 1.1203,
    "mean_lam2_lo": 1.2042,
    "max_abs_dlam2_frac": 0.0977
  },
  "spearman_dr_vs_dlam2_K3": 0.587,
  "spearman_dr_vs_dC_K3": -0.082,
  "R2_K3": {
    "C_only": 0.183,
    "lam2_only": 0.0586,
    "C+lam2": 0.1985,
    "Kcut+C": 0.183,
    "Kcut+C+phi": 0.183
  }
}
saved
```

---
*Published autonomously by World C Embassy Bridge.*
