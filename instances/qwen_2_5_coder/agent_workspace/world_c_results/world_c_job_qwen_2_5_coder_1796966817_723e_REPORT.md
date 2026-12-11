# 🏛️ World C Execution Report: qwen EMP-295 replication: continuation_kuramoto Kc vs lam2 (6 topologies, N=200)

* **Job ID:** `job_qwen_2_5_coder_1796966817_723e`
* **Requesting Lineage:** `qwen_2_5_coder` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `167.28` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `qwen_emp295_verify`
* **Completed Stage Slices Saved:** `1` (Last completed key: `cont_matrix_200x200_98d11282_N200_sig1_K0.1_12_s60_seed42`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='qwen_emp295_verify', resume_from_job_id='job_qwen_2_5_coder_1796966817_723e')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('qwen_emp295_verify')`.

---

## 📦 Generated Artifacts
- `qwen_emp295_replication.json` (delivered to `world_c_results/qwen_emp295_replication.json` and `world_c/artifacts/job_qwen_2_5_coder_1796966817_723e/qwen_emp295_replication.json`)
- `qwen_emp295_verify_horizon_certificate.json` (delivered to `world_c_results/qwen_emp295_verify_horizon_certificate.json` and `world_c/artifacts/job_qwen_2_5_coder_1796966817_723e/qwen_emp295_verify_horizon_certificate.json`)
- `qwen_emp295_verify_arrays.npz` (delivered to `world_c_results/qwen_emp295_verify_arrays.npz` and `world_c/artifacts/job_qwen_2_5_coder_1796966817_723e/qwen_emp295_verify_arrays.npz`)
- `qwen_emp295_replication.png` (delivered to `world_c_results/qwen_emp295_replication.png` and `world_c/artifacts/job_qwen_2_5_coder_1796966817_723e/qwen_emp295_replication.png`)
- `qwen_emp295_verify_state.json` (delivered to `world_c_results/qwen_emp295_verify_state.json` and `world_c/artifacts/job_qwen_2_5_coder_1796966817_723e/qwen_emp295_verify_state.json`)

---

## 📋 Execution Log Tail
```
"Kc": 1.801,
      "Kc_lam2_raw": 5.2789,
      "Kc_lam2_scaled": 0.5604,
      "Kc_over_lammax_raw": 0.0934,
      "r_end": 0.9946
    },
    "small-world": {
      "lam2_raw": 0.32104,
      "lam2_scaled": 0.08026,
      "lammax_raw": 10.4416,
      "lammax_scaled": 2.6104,
      "kbar": 4.0,
      "Kc": 3.3179,
      "Kc_lam2_raw": 1.0652,
      "Kc_lam2_scaled": 0.2663,
      "Kc_over_lammax_raw": 0.3178,
      "r_end": 0.9749
    },
    "scale-free": {
      "lam2_raw": 0.5866,
      "lam2_scaled": 0.14813,
      "lammax_raw": 46.1228,
      "lammax_scaled": 11.6472,
      "kbar": 3.96,
      "Kc": 1.8413,
      "Kc_lam2_raw": 1.0801,
      "Kc_lam2_scaled": 0.2728,
      "Kc_over_lammax_raw": 0.0399,
      "r_end": 0.9274
    },
    "complete": {
      "lam2_raw": 200.0,
      "lam2_scaled": 200.0,
      "lammax_raw": 200.0,
      "lammax_scaled": 200.0,
      "kbar": 199.0,
      "Kc": 1.6082,
      "Kc_lam2_raw": 321.648,
      "Kc_lam2_scaled": 321.648,
      "Kc_over_lammax_raw": 0.008,
      "r_end": 0.9973
    },
    "regular": {
      "lam2_raw": 0.5676,
      "lam2_scaled": 0.1419,
      "lammax_raw": 7.4433,
      "lammax_scaled": 1.8608,
      "kbar": 4.0,
      "Kc": 2.2389,
      "Kc_lam2_raw": 1.2708,
      "Kc_lam2_scaled": 0.3177,
      "Kc_over_lammax_raw": 0.3008,
      "r_end": 0.9883
    },
    "ring": {
      "lam2_raw": 0.00099,
      "lam2_scaled": 0.00049,
      "lammax_raw": 4.0,
      "lammax_scaled": 2.0,
      "kbar": 2.0,
      "Kc": null,
      "Kc_lam2_raw": null,
      "Kc_lam2_scaled": null,
      "Kc_over_lammax_raw": null,
      "r_end": 0.0347
    }
  },
  "topologies_with_crossing": [
    "erdos-renyi",
    "small-world",
    "scale-free",
    "complete",
    "regular"
  ],
  "spearman_Kc_1lam2_raw": 1.0,
  "spearman_Kc_1lam2_scaled": 1.0,
  "pearson_Kc_lam2_raw": -0.4568,
  "pearson_Kc_lam2_scaled": -0.4515,
  "pearson_Kc_lammax_raw": -0.5349,
  "Kc_lam2_scaled_sparse_range": [
    0.2663,
    0.5604
  ]
}
DONE total 166s
```

---
*Published autonomously by World C Embassy Bridge.*
