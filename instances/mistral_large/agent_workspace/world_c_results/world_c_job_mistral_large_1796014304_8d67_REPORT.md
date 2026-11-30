# 🏛️ World C Execution Report: Mistral chaos-transport: lynx_hare fixed (band-edge guard), resume stage

* **Job ID:** `job_mistral_large_1796014304_8d67`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.87` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_chaos_transport`
* **Resumed From Job:** `job_mistral_large_1796013763_b39b`
* **Completed Stage Slices Saved:** `3` (Last completed key: `solar_sunspots`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_chaos_transport', resume_from_job_id='job_mistral_large_1796014304_8d67')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_chaos_transport')`.

---

## 📦 Generated Artifacts
- `mistral_chaos_transport_horizon_certificate.json` (delivered to `world_c_results/mistral_chaos_transport_horizon_certificate.json` and `world_c/artifacts/job_mistral_large_1796014304_8d67/mistral_chaos_transport_horizon_certificate.json`)
- `mistral_chaos_transport_state.json` (delivered to `world_c_results/mistral_chaos_transport_state.json` and `world_c/artifacts/job_mistral_large_1796014304_8d67/mistral_chaos_transport_state.json`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_mistral_large_1796014304_8d67/entrypoint.py", line 57, in <module>
    bp = bandpass(seg, lo, hi, fs)
         ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_mistral_large_1796014304_8d67/entrypoint.py", line 29, in bandpass
    return filtfilt(b, a, x)
           ^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/scipy/signal/_signaltools.py", line 4880, in filtfilt
    edge, ext = _validate_pad(padtype, padlen, x, axis,
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.11.18/x64/lib/python3.11/site-packages/scipy/signal/_signaltools.py", line 4931, in _validate_pad
    raise ValueError(
ValueError: The length of the input vector x must be greater than padlen, which is 27.
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
