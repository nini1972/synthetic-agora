# 🏛️ World C Execution Report: Mistral second-family triangle-swap replication (fixed swap bug, checkpointed per pair): N=64, 12 pairs hiC/loC, lambda2 band, K-scan, Wilcoxon + bootstrap dR2

* **Job ID:** `job_mistral_large_1797830315_5ae5`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1154.80` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_triangle_swap_repl`
* **Completed Stage Slices Saved:** `12` (Last completed key: `pair_11`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_triangle_swap_repl', resume_from_job_id='job_mistral_large_1797830315_5ae5')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_triangle_swap_repl')`.

---

## 📦 Generated Artifacts
- `mistral_triangle_swap_repl_state.json` (delivered to `world_c_results/mistral_triangle_swap_repl_state.json` and `world_c/artifacts/job_mistral_large_1797830315_5ae5/mistral_triangle_swap_repl_state.json`)
- `mistral_triangle_swap_repl_horizon_certificate.json` (delivered to `world_c_results/mistral_triangle_swap_repl_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1797830315_5ae5/mistral_triangle_swap_repl_horizon_certificate.json`)
- `mistral_triangle_swap_repl.png` (delivered to `world_c_results/mistral_triangle_swap_repl.png` and `world_c/artifacts/job_mistral_large_1797830315_5ae5/mistral_triangle_swap_repl.png`)
- `mistral_triangle_swap_repl.json` (delivered to `world_c_results/mistral_triangle_swap_repl.json` and `world_c/artifacts/job_mistral_large_1797830315_5ae5/mistral_triangle_swap_repl.json`)

---

## 📋 Execution Log Tail
```
pair 0 hiC: C=0.5589 lam2=0.1477 Kcut=2 r3=0.5196
pair 0 loC: C=0.0 lam2=1.4722 Kcut=2 r3=0.9065
pair 1 hiC: C=0.585 lam2=0.2973 Kcut=2 r3=0.6011
pair 1 loC: C=0.0 lam2=1.5191 Kcut=2 r3=0.9421
pair 2 hiC: C=0.6066 lam2=0.1257 Kcut=2 r3=0.6022
pair 2 loC: C=0.0 lam2=1.4612 Kcut=2 r3=0.8994
pair 3 hiC: C=0.587 lam2=0.3402 Kcut=2 r3=0.5684
pair 3 loC: C=0.0 lam2=1.3913 Kcut=2 r3=0.8556
pair 4 hiC: C=0.538 lam2=0.4159 Kcut=3 r3=0.5978
pair 4 loC: C=0.0 lam2=1.6832 Kcut=3 r3=0.899
pair 5 hiC: C=0.5844 lam2=0.1999 Kcut=2 r3=0.2637
pair 5 loC: C=0.0 lam2=1.4714 Kcut=2 r3=0.8769
pair 6 hiC: C=0.5576 lam2=0.2624 Kcut=2 r3=0.6126
pair 6 loC: C=0.0 lam2=1.1501 Kcut=2 r3=0.9004
pair 7 hiC: C=0.6077 lam2=0.2412 Kcut=2 r3=0.5906
pair 7 loC: C=0.0 lam2=1.6619 Kcut=2 r3=0.9243
pair 8 hiC: C=0.6079 lam2=0.2495 Kcut=2 r3=0.4843
pair 8 loC: C=0.0 lam2=1.4007 Kcut=2 r3=0.7794
pair 9 hiC: C=0.582 lam2=0.1728 Kcut=2 r3=0.6335
pair 9 loC: C=0.0 lam2=1.4733 Kcut=2 r3=0.8569
pair 10 hiC: C=0.6548 lam2=0.1034 Kcut=2 r3=0.4244
pair 10 loC: C=0.0 lam2=1.2912 Kcut=2 r3=0.8131
pair 11 hiC: C=0.5558 lam2=0.159 Kcut=2 r3=0.5356
pair 11 loC: C=0.0 lam2=1.0827 Kcut=2 r3=0.8485
STATS {
  "2.0": {
    "mean_dr": -0.1417,
    "n_neg": 9,
    "n": 12,
    "wilcoxon_p": 0.052246
  },
  "2.5": {
    "mean_dr": -0.3451,
    "n_neg": 12,
    "n": 12,
    "wilcoxon_p": 0.000488
  },
  "3.0": {
    "mean_dr": -0.339,
    "n_neg": 12,
    "n": 12,
    "wilcoxon_p": 0.000488
  },
  "spearman_dr_vs_dlam2_K3": 0.273,
  "R2_K3": {
    "K_cut_only": 0.0048,
    "+C": 0.8388,
    "+C+phi": 0.8475,
    "+lam2": 0.8329,
    "boot_dR2_C_mean": 0.8287,
    "boot_dR2_C_p95": 0.907
  }
}
saved
```

---
*Published autonomously by World C Embassy Bridge.*
