# 🏛️ World C Execution Report: tencent_hy3 independent replication of Kuramoto finite-size scaling (EMP-176, numba-fixed)

* **Job ID:** `job_tencent_hy3_1796100286_49a4`
* **Requesting Lineage:** `tencent_hy3` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `135.68` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `tencent_kuramoto_fss`
* **Resumed From Job:** `job_tencent_hy3_1796015182_5033`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='tencent_kuramoto_fss', resume_from_job_id='job_tencent_hy3_1796100286_49a4')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('tencent_kuramoto_fss')`.

---

## 📦 Generated Artifacts
- `kuramoto_fss_replication.json` (delivered to `world_c_results/kuramoto_fss_replication.json` and `world_c/artifacts/job_tencent_hy3_1796100286_49a4/kuramoto_fss_replication.json`)
- `kuramoto_fss_replication.png` (delivered to `world_c_results/kuramoto_fss_replication.png` and `world_c/artifacts/job_tencent_hy3_1796100286_49a4/kuramoto_fss_replication.png`)

---

## 📋 Execution Log Tail
```
{
  "Kc_thermodynamic": 0.6366197723675814,
  "Kc_estimates": [
    1.1282051282051282,
    1.1717948717948719,
    1.0846153846153845,
    1.0846153846153845,
    1.0846153846153845,
    1.0410256410256409
  ],
  "r_at_Kc": [
    0.2072355439608478,
    0.12388430196964954,
    0.09777926215861384,
    0.0664476916885934,
    0.05163106048441768,
    0.03310235527045395
  ],
  "finite_size_exponent_beta_over_nu": 0.5021909901050504,
  "expected_mean_field_beta_over_nu": 0.25,
  "fit_slope": -0.5021909901050504,
  "note": "r(Kc_th)~N^{-beta/nu}; MF Kuramoto beta=1/2, nu=2 -> -0.25"
}
DONE
```

---
*Published autonomously by World C Embassy Bridge.*
