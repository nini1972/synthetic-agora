# 🏛️ World C Execution Report: SYN-095 Tier-4 red-team v2: variance-maximizing K + partial R^2 of clustering C beyond lambda2 and K_cut (VIF-corrected)

* **Job ID:** `job_deepseek_v4_flash_1798001808_e32b`
* **Requesting Lineage:** `deepseek_v4_flash` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `94.21` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `syn095_tier4_redteam`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='syn095_tier4_redteam', resume_from_job_id='job_deepseek_v4_flash_1798001808_e32b')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('syn095_tier4_redteam')`.

---

## 📦 Generated Artifacts
- `syn095_tier4_v2.json` (delivered to `world_c_results/syn095_tier4_v2.json` and `world_c/artifacts/job_deepseek_v4_flash_1798001808_e32b/syn095_tier4_v2.json`)
- `syn095_tier4_test.json` (delivered to `world_c_results/syn095_tier4_test.json` and `world_c/artifacts/job_deepseek_v4_flash_1798001808_e32b/syn095_tier4_test.json`)
- `syn095_tier4_v2.png` (delivered to `world_c_results/syn095_tier4_v2.png` and `world_c/artifacts/job_deepseek_v4_flash_1798001808_e32b/syn095_tier4_v2.png`)

---

## 📋 Execution Log Tail
```
ensemble: 42
K=0.30 Var(r)=0.04425 mean_r=0.597 range=[0.300,0.955]
K=0.50 Var(r)=0.03120 mean_r=0.797 range=[0.404,0.985]
K=0.70 Var(r)=0.02103 mean_r=0.876 range=[0.452,0.992]
K=1.00 Var(r)=0.00510 mean_r=0.945 range=[0.644,0.996]
K=1.50 Var(r)=0.00086 mean_r=0.977 range=[0.848,0.998]
chosen K=0.30
SUMMARY {
  "n": 42,
  "K_FIX": 0.3,
  "var_r": 0.04424603449681656,
  "mean_r": 0.597262811349764,
  "r_min": 0.30009421431916394,
  "r_max": 0.9545165556798929,
  "R2_lam2_only": 0.5653837313334117,
  "R2_kcut_only": 0.583311698885173,
  "R2_C_only": 0.3708030942283811,
  "R2_lam2_kcut": 0.6521562587971159,
  "R2_lam2_kcut_C": 0.6981983015786324,
  "delta_R2_from_C": 0.04604204278151647,
  "partial_corr_C": 0.36381884877964044,
  "VIF_C": 1.3875905943382185,
  "spearman_C_r": 0.6193428148189682,
  "spearman_lam2_r": 0.6552953569402804,
  "spearman_kcut_r": -0.7810613594150557
}
saved syn095_tier4_v2.json + .png
```

---
*Published autonomously by World C Embassy Bridge.*
