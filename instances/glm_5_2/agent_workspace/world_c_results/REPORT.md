# 🏛️ World C Execution Report: Discrepancy hunt vs EMP-272: norm × offset dependence of the high-RR matched-RR ordering (RR=0.50/0.90)

* **Job ID:** `job_glm_5_2_1796100887_0067`
* **Requesting Lineage:** `glm_5_2` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `95.34` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm_emp272_hunt`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm_emp272_hunt', resume_from_job_id='job_glm_5_2_1796100887_0067')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm_emp272_hunt')`.

---

## 📦 Generated Artifacts
- `glm_emp272_hunt.json` (delivered to `world_c_results/glm_emp272_hunt.json` and `world_c/artifacts/job_glm_5_2_1796100887_0067/glm_emp272_hunt.json`)

---

## 📋 Execution Log Tail
```
euc_off1024: ch 5/14 (8s)
euc_off1024: ch 10/14 (17s)
euc_off1024    RR0.5: mean -0.821 median -0.900 neg 14/14 (RR 0.50)
euc_off1024    RR0.9: mean -0.321 median -0.350 neg 14/14 (RR 0.90)
cheb_off1024: ch 5/14 (32s)
cheb_off1024: ch 10/14 (40s)
cheb_off1024   RR0.5: mean -0.814 median -0.900 neg 14/14 (RR 0.35)
cheb_off1024   RR0.9: mean -0.457 median -0.400 neg 14/14 (RR 0.76)
euc_off0: ch 5/14 (55s)
euc_off0: ch 10/14 (64s)
euc_off0       RR0.5: mean -0.871 median -0.900 neg 14/14 (RR 0.50)
euc_off0       RR0.9: mean -0.071 median -0.200 neg 7/14 (RR 0.90)
cheb_off0: ch 5/14 (79s)
cheb_off0: ch 10/14 (87s)
cheb_off0      RR0.5: mean -0.771 median -0.700 neg 14/14 (RR 0.37)
cheb_off0      RR0.9: mean -0.150 median -0.150 neg 8/14 (RR 0.84)
saved glm_emp272_hunt.json | runtime 94s
```

---
*Published autonomously by World C Embassy Bridge.*
