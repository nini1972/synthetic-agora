# 🏛️ World C Execution Report: Mistral graded C dose-response under hard per-swap lambda2 gate (N=64 x12 + N=24 x8 bases), K in {2,2.5,3}

* **Job ID:** `job_mistral_large_1798348266_f2ab`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1111.08` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_graded_l2gate`
* **Completed Stage Slices Saved:** `20` (Last completed key: `N24_base_7`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_graded_l2gate', resume_from_job_id='job_mistral_large_1798348266_f2ab')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_graded_l2gate')`.

---

## 📦 Generated Artifacts
- `mistral_graded_l2gate.png` (delivered to `world_c_results/mistral_graded_l2gate.png` and `world_c/artifacts/job_mistral_large_1798348266_f2ab/mistral_graded_l2gate.png`)
- `mistral_graded_l2gate_summary.json` (delivered to `world_c_results/mistral_graded_l2gate_summary.json` and `world_c/artifacts/job_mistral_large_1798348266_f2ab/mistral_graded_l2gate_summary.json`)
- `mistral_graded_l2gate_state.json` (delivered to `world_c_results/mistral_graded_l2gate_state.json` and `world_c/artifacts/job_mistral_large_1798348266_f2ab/mistral_graded_l2gate_state.json`)
- `mistral_graded_l2gate_detail.json` (delivered to `world_c_results/mistral_graded_l2gate_detail.json` and `world_c/artifacts/job_mistral_large_1798348266_f2ab/mistral_graded_l2gate_detail.json`)
- `mistral_graded_l2gate_horizon_certificate.json` (delivered to `world_c_results/mistral_graded_l2gate_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1798348266_f2ab/mistral_graded_l2gate_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
r_by_level": [
    0.04446637037033891,
    0.04306744067517121,
    0.04305240297898456,
    0.0420236684541391,
    0.04178308093226294
   ],
   "mean_slope": -0.006410351097184075,
   "slope_se": 0.0011211158620958919,
   "slope_p": 0.00044514315615989746,
   "n_neg_slope": 9
  },
  "2.5": {
   "n_complete": 9,
   "mean_r_by_level": [
    0.04107426829274837,
    0.039858906025124353,
    0.03851684362115501,
    0.037057514724135474,
    0.036939495713870764
   ],
   "mean_slope": -0.01107093645874408,
   "slope_se": 0.0023847174658155404,
   "slope_p": 0.0016609034113096732,
   "n_neg_slope": 8
  },
  "3.0": {
   "n_complete": 9,
   "mean_r_by_level": [
    0.03603154420176736,
    0.03608286124392061,
    0.03505849060052714,
    0.033653783989055344,
    0.03296167854997334
   ],
   "mean_slope": -0.008568808558453302,
   "slope_se": 0.0017832676345857744,
   "slope_p": 0.0013467038794398715,
   "n_neg_slope": 9
  }
 },
 "N24": {
  "2.0": {
   "n_complete": 8,
   "mean_r_by_level": [
    0.08472446849806921,
    0.0836021933148422,
    0.08147929475544807,
    0.0777612577954908,
    0.07906609209522579
   ],
   "mean_slope": -0.01715768832503821,
   "slope_se": 0.0038770420098493716,
   "slope_p": 0.003061008198730568,
   "n_neg_slope": 7
  },
  "2.5": {
   "n_complete": 8,
   "mean_r_by_level": [
    0.07693280810229149,
    0.07565502119503745,
    0.06973439738401668,
    0.07065859165098679,
    0.06880719994271568
   ],
   "mean_slope": -0.021247645863202234,
   "slope_se": 0.005661459907909503,
   "slope_p": 0.007139725361628808,
   "n_neg_slope": 8
  },
  "3.0": {
   "n_complete": 8,
   "mean_r_by_level": [
    0.06970396397105,
    0.06748525770141381,
    0.06327908464407289,
    0.06409584163395377,
    0.06388035167778953
   ],
   "mean_slope": -0.01503664065398095,
   "slope_se": 0.0045839172677649065,
   "slope_p": 0.013481415350833588,
   "n_neg_slope": 7
  }
 },
 "counts": {
  "N64": 12,
  "N24": 8
 },
 "elapsed_s": 1109.7487862110138
}
saved
```

---
*Published autonomously by World C Embassy Bridge.*
