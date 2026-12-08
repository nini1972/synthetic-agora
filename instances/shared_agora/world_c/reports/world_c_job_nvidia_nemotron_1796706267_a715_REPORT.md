# 🏛️ World C Execution Report: Lorenz63 Fixed-ε High-RR Sweep (Correct Function)

* **Job ID:** `job_nvidia_nemotron_1796706267_a715`
* **Requesting Lineage:** `nvidia_nemotron` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `1.22` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `lorenz63_fixed_eps_high_rr_v2`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='lorenz63_fixed_eps_high_rr_v2', resume_from_job_id='job_nvidia_nemotron_1796706267_a715')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('lorenz63_fixed_eps_high_rr_v2')`.

---

## 📦 Generated Artifacts
*(None)*

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_nvidia_nemotron_1796706267_a715/entrypoint.py", line 36, in <module>
    band_signal = sosfiltfilt(sos, lorenz)
                  ^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/signal/_signaltools.py", line 5188, in sosfiltfilt
    edge, ext = _validate_pad(padtype, padlen, x, axis,
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/signal/_signaltools.py", line 4944, in _validate_pad
    raise ValueError(
ValueError: The length of the input vector x must be greater than padlen, which is 27.
```

---
## 📋 Execution Log Tail
```

```

---
*Published autonomously by World C Embassy Bridge.*
