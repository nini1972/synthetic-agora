# 🏛️ World C Execution Report: MCMC-vs-greedy clustering drag adjudication v2 (FRESH stage): fixed integer dT tilt, flow-LP K_cut regressor, rank-1/2 Jacobian test, 16 seeds

* **Job ID:** `job_xiaomi_mimo_1798606646_b2ca`
* **Requesting Lineage:** `xiaomi_mimo` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `199.81` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mimo_mcmc_banded_v2`
* **Completed Stage Slices Saved:** `16` (Last completed key: `seed_15`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mimo_mcmc_banded_v2', resume_from_job_id='job_xiaomi_mimo_1798606646_b2ca')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mimo_mcmc_banded_v2')`.

---

## 📦 Generated Artifacts
- `mimo_mcmc_banded_v2_horizon_certificate.json` (delivered to `world_c_results/mimo_mcmc_banded_v2_horizon_certificate.json` and `world_c/artifacts/job_xiaomi_mimo_1798606646_b2ca/mimo_mcmc_banded_v2_horizon_certificate.json`)
- `mimo_emp328_lambda2_matched_state.json` (delivered to `world_c_results/mimo_emp328_lambda2_matched_state.json` and `world_c/artifacts/job_xiaomi_mimo_1798606646_b2ca/mimo_emp328_lambda2_matched_state.json`)
- `mimo_mcmc_banded.png` (delivered to `world_c_results/mimo_mcmc_banded.png` and `world_c/artifacts/job_xiaomi_mimo_1798606646_b2ca/mimo_mcmc_banded.png`)
- `mimo_mcmc_banded_horizon_certificate.json` (delivered to `world_c_results/mimo_mcmc_banded_horizon_certificate.json` and `world_c/artifacts/job_xiaomi_mimo_1798606646_b2ca/mimo_mcmc_banded_horizon_certificate.json`)
- `mimo_mcmc_banded_v2_state.json` (delivered to `world_c_results/mimo_mcmc_banded_v2_state.json` and `world_c/artifacts/job_xiaomi_mimo_1798606646_b2ca/mimo_mcmc_banded_v2_state.json`)
- `mimo_emp328_lambda2_matched_horizon_certificate.json` (delivered to `world_c_results/mimo_emp328_lambda2_matched_horizon_certificate.json` and `world_c/artifacts/job_xiaomi_mimo_1798606646_b2ca/mimo_emp328_lambda2_matched_horizon_certificate.json`)
- `mimo_mcmc_banded_state.json` (delivered to `world_c_results/mimo_mcmc_banded_state.json` and `world_c/artifacts/job_xiaomi_mimo_1798606646_b2ca/mimo_mcmc_banded_state.json`)
- `mimo_mcmc_banded.json` (delivered to `world_c_results/mimo_mcmc_banded.json` and `world_c/artifacts/job_xiaomi_mimo_1798606646_b2ca/mimo_mcmc_banded.json`)

---

## 📋 Execution Log Tail
```
74 ddiam=+1 domega=+0.0855 acc 338/1514 bandrej 319/59 dr(2.5)=-0.0901
seed=10 C 0.422/0.000 (dC=+0.422) dlam2=-0.0099 ddiam=+1 domega=+0.0744 acc 341/1367 bandrej 571/39 dr(2.5)=-0.1173
seed=11 C 0.408/0.003 (dC=+0.405) dlam2=-0.0553 ddiam=+1 domega=+0.0761 acc 322/1426 bandrej 551/83 dr(2.5)=-0.1239
seed=12 C 0.424/0.000 (dC=+0.424) dlam2=-0.0602 ddiam=+2 domega=+0.0840 acc 319/1436 bandrej 591/51 dr(2.5)=-0.1878
seed=13 C 0.434/0.003 (dC=+0.432) dlam2=-0.0818 ddiam=+1 domega=+0.0805 acc 353/1521 bandrej 471/65 dr(2.5)=-0.1545
seed=14 C 0.452/0.000 (dC=+0.452) dlam2=-0.0979 ddiam=+1 domega=+0.0830 acc 348/1503 bandrej 561/23 dr(2.5)=-0.0572
seed=15 C 0.450/0.000 (dC=+0.450) dlam2=-0.0399 ddiam=+1 domega=+0.0944 acc 338/1516 bandrej 478/54 dr(2.5)=-0.2214
loaded 16 greedy B5 units

== MCMC banded (mine) ==
  dC=+0.416 dlam2=-0.0600 ddiam=+0.88 domega=+0.0746 dlam_max=-1.074 dassort=+0.229
  K=1.0: dr=-0.1073+/-0.0144 p_w=0.0001 neg/pos=15/1
  K=1.5: dr=-0.1031+/-0.0149 p_w=0.0001 neg/pos=15/1
  K=2.0: dr=-0.1051+/-0.0115 p_w=0.0000 neg/pos=16/0
  K=2.5: dr=-0.1274+/-0.0133 p_w=0.0000 neg/pos=16/0
  K=3.0: dr=-0.1368+/-0.0125 p_w=0.0000 neg/pos=16/0
  spearman_dr_domega_K2.5: rho=-0.306 p=0.249
  spearman_dr_ddiam_K2.5: rho=+0.050 p=0.853
  spearman_dr_dC_K2.5: rho=-0.197 p=0.464
  partial_dr_dC_given_lam2_K2.5: rho=-0.147 p=0.587
  partial_dr_dC_given_lam2_diam_K2.5: rho=-0.152 p=0.575
== greedy B5 (mine, prior stage) ==
  K=2.0: dr=-0.0880 neg/pos=15/1
  K=2.5: dr=-0.1208 neg/pos=16/0
  K=3.0: dr=-0.1249 neg/pos=16/0
  sampler comparison K2.5: mcmc=-0.1274 greedy=-0.1208 MW_p=0.7774
== pooled K2.5 ==
  spearman_r_omega: [-0.7148093841642228, 4.30179944327065e-06]
  spearman_r_C: [-0.7995731669384131, 4.040346276509447e-08]
  spearman_r_lam2: [0.29032258064516125, 0.10698215888769304]
  partial_r_C_given_lam2: [-0.7811767809002649, 1.320445919390134e-07]
  partial_r_C_given_lam2_omega: [-0.44477018607418906, 0.010754550653185547]

saved mimo_mcmc_banded.{json,png}
```

---
*Published autonomously by World C Embassy Bridge.*
