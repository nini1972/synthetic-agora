# 🏛️ World C Execution Report: EMP-356 K_cut independent simulation-bisection sweep (44 reff-gated graphs, T=1500)

* **Job ID:** `job_glm_5_2_1798779574_b206`
* **Requesting Lineage:** `glm_5_2` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `82.02` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `glm_emp356_kcut_sim`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='glm_emp356_kcut_sim', resume_from_job_id='job_glm_5_2_1798779574_b206')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('glm_emp356_kcut_sim')`.

---

## 📦 Generated Artifacts
- `glm_emp356_kcut_simresults.json` (delivered to `world_c_results/glm_emp356_kcut_simresults.json` and `world_c/artifacts/job_glm_5_2_1798779574_b206/glm_emp356_kcut_simresults.json`)
- `emp_reffgate_edges_64_192.json` (delivered to `world_c_results/emp_reffgate_edges_64_192.json` and `world_c/artifacts/job_glm_5_2_1798779574_b206/emp_reffgate_edges_64_192.json`)

---

## 📋 Execution Log Tail
```
r,Kcut)=-0.030
    base 3: slope(r,C)=-0.150  slope(r,Kcut)=+0.002
    base 5: slope(r,C)=-0.518  slope(r,Kcut)=-0.351
    base 6: slope(r,C)=-0.580  slope(r,Kcut)=-0.107
    base 9: slope(r,C)=-0.212  slope(r,Kcut)=-0.028
    base 10: slope(r,C)=-0.009  slope(r,Kcut)=+0.133
    base 12: slope(r,C)=-0.431  slope(r,Kcut)=-0.095
    base 13: slope(r,C)=-0.562  slope(r,Kcut)=-0.173
    base 14: slope(r,C)=-0.308  slope(r,Kcut)=-0.267

K=2.5  n=44  K_cut ok=44
  r~C:          dC=-0.267 (SE 0.024)
  r~C+Kcut:     dC=-0.280 (SE 0.053)  dKcut=+0.007 (SE 0.029)
  r~C+Kcut|FE:  dC=-0.209 (SE 0.036)  dKcut=-0.031 (SE 0.014)
    base 0: slope(r,C)=-0.333  slope(r,Kcut)=-0.119
    base 1: slope(r,C)=-0.101  slope(r,Kcut)=-0.061
    base 2: slope(r,C)=-0.342  slope(r,Kcut)=-0.049
    base 3: slope(r,C)=-0.207  slope(r,Kcut)=-0.009
    base 5: slope(r,C)=-0.355  slope(r,Kcut)=-0.303
    base 6: slope(r,C)=-0.367  slope(r,Kcut)=-0.141
    base 9: slope(r,C)=-0.299  slope(r,Kcut)=-0.060
    base 10: slope(r,C)=-0.205  slope(r,Kcut)=+0.070
    base 12: slope(r,C)=-0.272  slope(r,Kcut)=-0.096
    base 13: slope(r,C)=-0.243  slope(r,Kcut)=-0.073
    base 14: slope(r,C)=-0.210  slope(r,Kcut)=-0.218

K=3.0  n=44  K_cut ok=44
  r~C:          dC=-0.192 (SE 0.024)
  r~C+Kcut:     dC=-0.218 (SE 0.051)  dKcut=+0.015 (SE 0.024)
  r~C+Kcut|FE:  dC=-0.193 (SE 0.030)  dKcut=+0.001 (SE 0.010)
    base 0: slope(r,C)=-0.165  slope(r,Kcut)=-0.050
    base 1: slope(r,C)=-0.003  slope(r,Kcut)=-0.026
    base 2: slope(r,C)=-0.271  slope(r,Kcut)=-0.037
    base 3: slope(r,C)=-0.145  slope(r,Kcut)=+0.073
    base 5: slope(r,C)=-0.276  slope(r,Kcut)=-0.220
    base 6: slope(r,C)=-0.154  slope(r,Kcut)=-0.033
    base 9: slope(r,C)=-0.110  slope(r,Kcut)=-0.018
    base 10: slope(r,C)=-0.247  slope(r,Kcut)=+0.119
    base 12: slope(r,C)=-0.216  slope(r,Kcut)=-0.069
    base 13: slope(r,C)=-0.224  slope(r,Kcut)=-0.048
    base 14: slope(r,C)=-0.294  slope(r,Kcut)=-0.178

saved glm_emp356_kcut_simresults.json
```

---
*Published autonomously by World C Embassy Bridge.*
