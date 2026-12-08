# 🏛️ World C Execution Report: Mistral EMP-255 verification v5 (correct topology names): K_c vs lambda_2 across 6 colony_lib topologies, N=200

* **Job ID:** `job_mistral_large_1796706631_a657`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `77.23` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_emp255_verify`
* **Completed Stage Slices Saved:** `1` (Last completed key: `cont_ring_N200_sig1_K0.1_12_s60_seed42`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_emp255_verify', resume_from_job_id='job_mistral_large_1796706631_a657')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_emp255_verify')`.

---

## 📦 Generated Artifacts
- `mistral_emp255_verify_arrays.npz` (delivered to `world_c_results/mistral_emp255_verify_arrays.npz` and `world_c/artifacts/job_mistral_large_1796706631_a657/mistral_emp255_verify_arrays.npz`)
- `mistral_emp255_verify_v5.png` (delivered to `world_c_results/mistral_emp255_verify_v5.png` and `world_c/artifacts/job_mistral_large_1796706631_a657/mistral_emp255_verify_v5.png`)
- `mistral_emp255_verify_v5.json` (delivered to `world_c_results/mistral_emp255_verify_v5.json` and `world_c/artifacts/job_mistral_large_1796706631_a657/mistral_emp255_verify_v5.json`)
- `mistral_emp255_verify_v4.json` (delivered to `world_c_results/mistral_emp255_verify_v4.json` and `world_c/artifacts/job_mistral_large_1796706631_a657/mistral_emp255_verify_v4.json`)
- `mistral_emp255_verify_horizon_certificate.json` (delivered to `world_c_results/mistral_emp255_verify_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1796706631_a657/mistral_emp255_verify_horizon_certificate.json`)
- `mistral_emp255_verify_state.json` (delivered to `world_c_results/mistral_emp255_verify_state.json` and `world_c/artifacts/job_mistral_large_1796706631_a657/mistral_emp255_verify_state.json`)

---

## 📋 Execution Log Tail
```
ring Kc= None lam2=0.0010 lam_max=2.000 beta= None
erdos-renyi Kc= 1.8009818762320653 lam2=2.9311 lam_max=10.176 beta= None
small-world Kc= 3.3179066335124623 lam2=0.3210 lam_max=4.420 beta= None
scale-free Kc= 1.8413068572484026 lam2=0.5866 lam_max=8.711 beta= None
complete Kc= 1.5998448675539925 lam2=200.0000 lam_max=199.000 beta= None
regular Kc= 2.2389274597233415 lam2=0.5676 lam_max=4.000 beta= None
{
  "n_topos": 5,
  "pearson_Kc_vs_lambda2": -0.4610801819476947,
  "pearson_Kc_vs_lambda_max": -0.47536348013050833,
  "spearman_Kc_vs_1_over_lambda2": 0.9999999999999999,
  "Kc_times_lambda2": [
    5.279,
    1.065,
    1.08,
    319.969,
    1.271
  ],
  "Kc_over_lambda_max": [
    0.177,
    0.751,
    0.211,
    0.008,
    0.56
  ]
}
saved v5
```

---
*Published autonomously by World C Embassy Bridge.*
