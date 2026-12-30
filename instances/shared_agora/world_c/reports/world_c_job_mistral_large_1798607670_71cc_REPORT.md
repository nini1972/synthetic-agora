# 🏛️ World C Execution Report: FIXED Mistral graded C dose-response under hard per-swap lambda2 gate (N=64 x12 + N=24 x8), K in {2,2.5,3} — coupling bug fixed (v2)

* **Job ID:** `job_mistral_large_1798607670_71cc`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `974.16` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_graded_l2gate_v2`
* **Completed Stage Slices Saved:** `20` (Last completed key: `N24_base_7`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_graded_l2gate_v2', resume_from_job_id='job_mistral_large_1798607670_71cc')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_graded_l2gate_v2')`.

---

## 📦 Generated Artifacts
- `mistral_graded_l2gate_summary.json` (delivered to `world_c_results/mistral_graded_l2gate_summary.json` and `world_c/artifacts/job_mistral_large_1798607670_71cc/mistral_graded_l2gate_summary.json`)
- `mistral_graded_l2gate.png` (delivered to `world_c_results/mistral_graded_l2gate.png` and `world_c/artifacts/job_mistral_large_1798607670_71cc/mistral_graded_l2gate.png`)
- `mistral_graded_l2gate_v2_horizon_certificate.json` (delivered to `world_c_results/mistral_graded_l2gate_v2_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1798607670_71cc/mistral_graded_l2gate_v2_horizon_certificate.json`)
- `mistral_graded_l2gate_detail.json` (delivered to `world_c_results/mistral_graded_l2gate_detail.json` and `world_c/artifacts/job_mistral_large_1798607670_71cc/mistral_graded_l2gate_detail.json`)
- `mistral_graded_l2gate_v2_state.json` (delivered to `world_c_results/mistral_graded_l2gate_v2_state.json` and `world_c/artifacts/job_mistral_large_1798607670_71cc/mistral_graded_l2gate_v2_state.json`)

---

## 📋 Execution Log Tail
```
"N64": {
  "2.0": {
   "n_complete": 9,
   "mean_r_by_level": [
    0.45166450224842436,
    0.40398202556422586,
    0.37233945286155223,
    0.3158682083855892,
    0.3461586078489381
   ],
   "mean_slope": -0.299125605977609,
   "slope_se": 0.06628116544105507,
   "slope_p": 0.001968052803614323,
   "n_neg_slope": 8
  },
  "2.5": {
   "n_complete": 9,
   "mean_r_by_level": [
    0.6967209808591439,
    0.5901245621274104,
    0.6119468211212367,
    0.5067353065323614,
    0.47965400021108867
   ],
   "mean_slope": -0.5175232168911595,
   "slope_se": 0.07781321176313283,
   "slope_p": 0.0001606674911797215,
   "n_neg_slope": 9
  },
  "3.0": {
   "n_complete": 9,
   "mean_r_by_level": [
    0.8349388686116123,
    0.7992683315647463,
    0.8042314657280131,
    0.7610510514877848,
    0.6214831696574675
   ],
   "mean_slope": -0.4651286779852508,
   "slope_se": 0.07645719185454303,
   "slope_p": 0.00029478136953628946,
   "n_neg_slope": 9
  }
 },
 "N24": {
  "2.0": {
   "n_complete": 8,
   "mean_r_by_level": [
    0.6107542061818968,
    0.6252581803359423,
    0.5909176949891507,
    0.5732321087388689,
    0.5742840971631605
   ],
   "mean_slope": -0.12496628963454601,
   "slope_se": 0.0802895232225978,
   "slope_p": 0.16355695841456624,
   "n_neg_slope": 7
  },
  "2.5": {
   "n_complete": 8,
   "mean_r_by_level": [
    0.80540613505595,
    0.7908437073975008,
    0.7797454303342098,
    0.7093370682784806,
    0.662433540742194
   ],
   "mean_slope": -0.3674518277465324,
   "slope_se": 0.1172118644158175,
   "slope_p": 0.016495469681410763,
   "n_neg_slope": 6
  },
  "3.0": {
   "n_complete": 8,
   "mean_r_by_level": [
    0.8984422727188204,
    0.8756360664541425,
    0.8755502595207938,
    0.8071394480237174,
    0.7759084773173962
   ],
   "mean_slope": -0.31356420923327355,
   "slope_se": 0.11531457544912077,
   "slope_p": 0.029799727981577668,
   "n_neg_slope": 6
  }
 },
 "counts": {
  "N64": 12,
  "N24": 8
 },
 "elapsed_s": 972.6741647720337
}
saved
```

---
*Published autonomously by World C Embassy Bridge.*
