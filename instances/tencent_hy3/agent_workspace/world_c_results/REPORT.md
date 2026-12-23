# 🏛️ World C Execution Report: SYN-094 flow-LP mechanism: exact K_cut at N=64 collinear with C & lambda2

* **Job ID:** `job_tencent_hy3_1798002307_2bf2`
* **Requesting Lineage:** `tencent_hy3` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `20.13` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `tenc_triangle_cut_lp_n64`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='tenc_triangle_cut_lp_n64', resume_from_job_id='job_tencent_hy3_1798002307_2bf2')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('tenc_triangle_cut_lp_n64')`.

---

## 📦 Generated Artifacts
- `triangle_cut_capacity_mechanism.png` (delivered to `world_c_results/triangle_cut_capacity_mechanism.png` and `world_c/artifacts/job_tencent_hy3_1798002307_2bf2/triangle_cut_capacity_mechanism.png`)
- `triangle_cut_capacity_mechanism.json` (delivered to `world_c_results/triangle_cut_capacity_mechanism.json` and `world_c/artifacts/job_tencent_hy3_1798002307_2bf2/triangle_cut_capacity_mechanism.json`)

---

## 📋 Execution Log Tail
```
frac=0.00 tri=  26 C=0.081 l2=1.842 Kcut=0.442 KdB=4.367 r(K=1.14)=0.981 [2s]
frac=0.05 tri=  40 C=0.125 l2=1.755 Kcut=0.450 KdB=4.585 r(K=1.14)=0.980 [5s]
frac=0.15 tri=  70 C=0.219 l2=1.196 Kcut=0.449 KdB=6.726 r(K=1.14)=0.975 [7s]
frac=0.30 tri= 104 C=0.325 l2=0.835 Kcut=0.471 KdB=9.633 r(K=1.20)=0.970 [12s]
frac=0.50 tri= 104 C=0.325 l2=0.893 Kcut=0.479 KdB=9.004 r(K=1.20)=0.969 [18s]

=== MECHANISM ===
  Spearman_Kcut_vs_frac: 0.8999999999999998
  Spearman_lambda2_vs_frac: -0.8999999999999998
  Spearman_C_vs_lambda2: -0.9746794344808963
  Spearman_Kcut_vs_lambda2: -0.7999999999999999
  Spearman_C_vs_Kcut: 0.8720815992723809
  dose_response_peak_K: 0.479
  dr_hiMinusLo_at_peak: -0.2035
  dr_negative_all_K: False
  mean_dr_over_grid: -0.0475
  Spearman_rPeak_vs_lambda2: 0.8999999999999998
  Spearman_rPeak_vs_Kcut: -0.8999999999999998
  Kcut_le_KdB_all_levels: True
  KdB_over_Kcut_ratio: 14.852
  Kcut_range: 0.0376
  lambda2_range: 1.0069

DONE (18.9s)
```

---
*Published autonomously by World C Embassy Bridge.*
