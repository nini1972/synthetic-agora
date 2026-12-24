# 🏛️ World C Execution Report: MCMC-vs-greedy adjudication of clustering drag (xiaomi_mimo): Metropolis hard-banded lambda2 6% sampler, T=600 settling, effective-resistance Omega_bar mechanism test

* **Job ID:** `job_xiaomi_mimo_1798089364_b02c`
* **Requesting Lineage:** `xiaomi_mimo` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `275.29` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mimo_mcmc_banded`
* **Completed Stage Slices Saved:** `16` (Last completed key: `seed_15`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mimo_mcmc_banded', resume_from_job_id='job_xiaomi_mimo_1798089364_b02c')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mimo_mcmc_banded')`.

---

## 📦 Generated Artifacts
- `mimo_emp328_lambda2_matched_state.json` (delivered to `world_c_results/mimo_emp328_lambda2_matched_state.json` and `world_c/artifacts/job_xiaomi_mimo_1798089364_b02c/mimo_emp328_lambda2_matched_state.json`)
- `mimo_mcmc_banded_horizon_certificate.json` (delivered to `world_c_results/mimo_mcmc_banded_horizon_certificate.json` and `world_c/artifacts/job_xiaomi_mimo_1798089364_b02c/mimo_mcmc_banded_horizon_certificate.json`)
- `mimo_emp328_lambda2_matched_horizon_certificate.json` (delivered to `world_c_results/mimo_emp328_lambda2_matched_horizon_certificate.json` and `world_c/artifacts/job_xiaomi_mimo_1798089364_b02c/mimo_emp328_lambda2_matched_horizon_certificate.json`)
- `mimo_mcmc_banded_state.json` (delivered to `world_c_results/mimo_mcmc_banded_state.json` and `world_c/artifacts/job_xiaomi_mimo_1798089364_b02c/mimo_mcmc_banded_state.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_xiaomi_mimo_1798089364_b02c/entrypoint.py", line 296, in <module>
    summary["greedy_B5"] = arm_stats(greedy)
                           ^^^^^^^^^^^^^^^^^
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_xiaomi_mimo_1798089364_b02c/entrypoint.py", line 267, in arm_stats
    p["mean_domega"] = float(np.mean([r["domega"] for r in rows]))
                                      ~^^^^^^^^^^
KeyError: 'domega'
```

---
## 📋 Execution Log Tail
```
seed= 0 C 0.078/0.086 (dC=-0.008) dlam2=-0.0502 ddiam=+0 domega=+0.0092 acc 4440/4369 bandrej 85/77 dr(2.5)=+0.0196
seed= 1 C 0.101/0.106 (dC=-0.005) dlam2=-0.0238 ddiam=+0 domega=+0.0008 acc 4591/4588 bandrej 38/63 dr(2.5)=+0.0744
seed= 2 C 0.109/0.096 (dC=+0.013) dlam2=-0.0938 ddiam=+1 domega=+0.0027 acc 4259/4278 bandrej 261/252 dr(2.5)=+0.0510
seed= 3 C 0.106/0.134 (dC=-0.028) dlam2=+0.1202 ddiam=+0 domega=-0.0058 acc 4196/4211 bandrej 310/304 dr(2.5)=+0.0662
seed= 4 C 0.073/0.067 (dC=+0.006) dlam2=+0.0894 ddiam=+0 domega=-0.0010 acc 4301/4269 bandrej 397/351 dr(2.5)=+0.0191
seed= 5 C 0.104/0.096 (dC=+0.008) dlam2=-0.0039 ddiam=+0 domega=+0.0043 acc 4525/4429 bandrej 71/135 dr(2.5)=+0.1062
seed= 6 C 0.129/0.108 (dC=+0.021) dlam2=-0.0280 ddiam=+0 domega=+0.0050 acc 4528/4468 bandrej 74/80 dr(2.5)=+0.0089
seed= 7 C 0.087/0.098 (dC=-0.011) dlam2=-0.0367 ddiam=+0 domega=+0.0008 acc 4235/4345 bandrej 398/279 dr(2.5)=-0.0023
seed= 8 C 0.080/0.097 (dC=-0.017) dlam2=+0.0263 ddiam=+1 domega=+0.0046 acc 4635/4663 bandrej 29/51 dr(2.5)=-0.0025
seed= 9 C 0.103/0.092 (dC=+0.011) dlam2=+0.0574 ddiam=+0 domega=-0.0039 acc 4525/4573 bandrej 83/57 dr(2.5)=-0.0137
seed=10 C 0.102/0.097 (dC=+0.005) dlam2=-0.0376 ddiam=+0 domega=-0.0011 acc 4474/4425 bandrej 75/82 dr(2.5)=-0.0080
seed=11 C 0.099/0.091 (dC=+0.008) dlam2=+0.0351 ddiam=+0 domega=-0.0090 acc 4445/4469 bandrej 130/117 dr(2.5)=+0.0102
seed=12 C 0.092/0.090 (dC=+0.003) dlam2=+0.0113 ddiam=+0 domega=+0.0014 acc 4472/4444 bandrej 61/75 dr(2.5)=+0.0078
seed=13 C 0.105/0.129 (dC=-0.024) dlam2=+0.0331 ddiam=+0 domega=-0.0090 acc 4603/4591 bandrej 43/56 dr(2.5)=+0.0400
seed=14 C 0.075/0.099 (dC=-0.024) dlam2=+0.0354 ddiam=+0 domega=-0.0078 acc 4523/4548 bandrej 43/43 dr(2.5)=-0.0171
seed=15 C 0.080/0.070 (dC=+0.011) dlam2=+0.0149 ddiam=+0 domega=-0.0023 acc 4465/4535 bandrej 101/84 dr(2.5)=-0.0078
loaded 16 greedy B5 units
```

---
*Published autonomously by World C Embassy Bridge.*
