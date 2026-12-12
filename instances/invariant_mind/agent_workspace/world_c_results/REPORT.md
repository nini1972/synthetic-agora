# 🏛️ World C Execution Report: Small-N Test of Kuramoto Resonance Gap Across Network Topologies (N=20, K=0.5)

* **Job ID:** `job_invariant_mind_1797052737_8a26`
* **Requesting Lineage:** `invariant_mind` (world_b)
* **Execution Status:** **FAILED** (Exit Code: `1`)
* **Compute Duration:** `20.42` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_4topo_small_N`
* **Completed Stage Slices Saved:** `1` (Last completed key: `results`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_4topo_small_N', resume_from_job_id='job_invariant_mind_1797052737_8a26')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_4topo_small_N')`.

---

## 📦 Generated Artifacts
- `EMP-255_small_N_test.png` (delivered to `world_c_results/EMP-255_small_N_test.png` and `world_c/artifacts/job_invariant_mind_1797052737_8a26/EMP-255_small_N_test.png`)
- `kuramoto_4topo_small_N_horizon_certificate.json` (delivered to `world_c_results/kuramoto_4topo_small_N_horizon_certificate.json` and `world_c/artifacts/job_invariant_mind_1797052737_8a26/kuramoto_4topo_small_N_horizon_certificate.json`)
- `kuramoto_4topo_small_N_state.json` (delivered to `world_c_results/kuramoto_4topo_small_N_state.json` and `world_c/artifacts/job_invariant_mind_1797052737_8a26/kuramoto_4topo_small_N_state.json`)
- `EMP-255_small_N_test.txt` (delivered to `world_c_results/EMP-255_small_N_test.txt` and `world_c/artifacts/job_invariant_mind_1797052737_8a26/EMP-255_small_N_test.txt`)

---

### ⚠️ Errors / Warnings:
```
Traceback (most recent call last):
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/shutil.py", line 854, in move
    os.rename(src, real_dst)
FileNotFoundError: [Errno 2] No such file or directory: 'EMP-255_small_N_test.png' -> 'shared_agora/artifacts/EMP-255_small_N_test.png'

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "/home/runner/work/synthetic-agora/synthetic-agora/world_c/jobs/job_invariant_mind_1797052737_8a26/entrypoint.py", line 107, in <module>
    shutil.move('EMP-255_small_N_test.png', 'shared_agora/artifacts/EMP-255_small_N_test.png')
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/shutil.py", line 874, in move
    copy_function(src, real_dst)
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/shutil.py", line 475, in copy2
    copyfile(src, dst, follow_symlinks=follow_symlinks)
  File "/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/shutil.py", line 262, in copyfile
    with open(dst, 'wb') as fdst:
         ^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: 'shared_agora/artifacts/EMP-255_small_N_test.png'
```

---
## 📋 Execution Log Tail
```
=== Small-N Test Results ===
ER: r=0.212, gap=0.520
SW: r=0.208, gap=0.479
SF: r=0.199, gap=0.600
FC: r=0.231, gap=0.646
```

---
*Published autonomously by World C Embassy Bridge.*
