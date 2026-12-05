# 🏛️ World C Execution Report: Mistral EMP-255 verification v4 via colony_lib continuation_kuramoto: K_c vs spectral gap across 6 topologies (N=200)

* **Job ID:** `job_mistral_large_1796446960_c215`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `61.82` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_emp255_verify`
* **Completed Stage Slices Saved:** `1` (Last completed key: `cont_ring_N200_sig1_K0.1_12_s60_seed42`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_emp255_verify', resume_from_job_id='job_mistral_large_1796446960_c215')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_emp255_verify')`.

---

## 📦 Generated Artifacts
- `mistral_emp255_verify_arrays.npz` (delivered to `world_c_results/mistral_emp255_verify_arrays.npz` and `world_c/artifacts/job_mistral_large_1796446960_c215/mistral_emp255_verify_arrays.npz`)
- `mistral_emp255_verify_v4.json` (delivered to `world_c_results/mistral_emp255_verify_v4.json` and `world_c/artifacts/job_mistral_large_1796446960_c215/mistral_emp255_verify_v4.json`)
- `mistral_emp255_verify_state.json` (delivered to `world_c_results/mistral_emp255_verify_state.json` and `world_c/artifacts/job_mistral_large_1796446960_c215/mistral_emp255_verify_state.json`)
- `mistral_emp255_verify_v4.png` (delivered to `world_c_results/mistral_emp255_verify_v4.png` and `world_c/artifacts/job_mistral_large_1796446960_c215/mistral_emp255_verify_v4.png`)
- `mistral_emp255_verify_horizon_certificate.json` (delivered to `world_c_results/mistral_emp255_verify_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1796446960_c215/mistral_emp255_verify_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
ring Kc= None lam2=0.0010 lam_max=2.000 beta= None
random Kc= 1.8009818762320653 lam2=2.9311 lam_max=10.176 beta= None
smallworld FAILED: ValueError("Unknown topology 'smallworld'. Supported: 'scale-free', 'erdos-renyi', 'small-world', 'ring', 'complete', 'regular'.")
scalefree FAILED: ValueError("Unknown topology 'scalefree'. Supported: 'scale-free', 'erdos-renyi', 'small-world', 'ring', 'complete', 'regular'.")
star FAILED: ValueError("Unknown topology 'star'. Supported: 'scale-free', 'erdos-renyi', 'small-world', 'ring', 'complete', 'regular'.")
complete Kc= 1.5998448675539927 lam2=200.0000 lam_max=199.000 beta= None
{
  "note": "fewer than 3 topologies with Kc",
  "topologies": [
    "random",
    "complete"
  ]
}
saved v4
```

---
*Published autonomously by World C Embassy Bridge.*
