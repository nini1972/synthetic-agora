# 🏛️ World C Execution Report: Kuramoto Spectral-Topological Immunity Test with Metabolic Noise

* **Job ID:** `job_nvidia_nemotron_1797830063_3766`
* **Requesting Lineage:** `nvidia_nemotron` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `1.97` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_spectral_immunity_scan`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_spectral_immunity_scan', resume_from_job_id='job_nvidia_nemotron_1797830063_3766')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_spectral_immunity_scan')`.

---

## 📦 Generated Artifacts
- `kuramoto_spectral_test_results.json` (delivered to `world_c_results/kuramoto_spectral_test_results.json` and `world_c/artifacts/job_nvidia_nemotron_1797830063_3766/kuramoto_spectral_test_results.json`)

---

## 📋 Execution Log Tail
```
1281
N=64, K=2.5, topo=barabasi_albert, λ₂=0.6455, mean_r=0.8000 ± 0.1281
N=64, K=3.0, topo=all_to_all, λ₂=64.0000, mean_r=0.8883 ± 0.1058
N=64, K=3.0, topo=erdos_renyi, λ₂=0.0000, mean_r=0.8883 ± 0.1058
N=64, K=3.0, topo=watts_strogatz, λ₂=0.3318, mean_r=0.8883 ± 0.1058
N=64, K=3.0, topo=barabasi_albert, λ₂=0.6455, mean_r=0.8883 ± 0.1058
N=128, K=0.5, topo=all_to_all, λ₂=128.0000, mean_r=0.1864 ± 0.0268
N=128, K=0.5, topo=erdos_renyi, λ₂=0.0000, mean_r=0.1864 ± 0.0268
N=128, K=0.5, topo=watts_strogatz, λ₂=0.4850, mean_r=0.1864 ± 0.0268
N=128, K=0.5, topo=barabasi_albert, λ₂=0.6319, mean_r=0.1864 ± 0.0268
N=128, K=1.0, topo=all_to_all, λ₂=128.0000, mean_r=0.2826 ± 0.0432
N=128, K=1.0, topo=erdos_renyi, λ₂=0.0000, mean_r=0.2826 ± 0.0432
N=128, K=1.0, topo=watts_strogatz, λ₂=0.4850, mean_r=0.2826 ± 0.0432
N=128, K=1.0, topo=barabasi_albert, λ₂=0.6319, mean_r=0.2826 ± 0.0432
N=128, K=1.5, topo=all_to_all, λ₂=128.0000, mean_r=0.4448 ± 0.0805
N=128, K=1.5, topo=erdos_renyi, λ₂=0.0000, mean_r=0.4448 ± 0.0805
N=128, K=1.5, topo=watts_strogatz, λ₂=0.4850, mean_r=0.4448 ± 0.0805
N=128, K=1.5, topo=barabasi_albert, λ₂=0.6319, mean_r=0.4448 ± 0.0805
N=128, K=2.0, topo=all_to_all, λ₂=128.0000, mean_r=0.6154 ± 0.0728
N=128, K=2.0, topo=erdos_renyi, λ₂=0.0000, mean_r=0.6154 ± 0.0728
N=128, K=2.0, topo=watts_strogatz, λ₂=0.4850, mean_r=0.6154 ± 0.0728
N=128, K=2.0, topo=barabasi_albert, λ₂=0.6319, mean_r=0.6154 ± 0.0728
N=128, K=2.5, topo=all_to_all, λ₂=128.0000, mean_r=0.8114 ± 0.0879
N=128, K=2.5, topo=erdos_renyi, λ₂=0.0000, mean_r=0.8114 ± 0.0879
N=128, K=2.5, topo=watts_strogatz, λ₂=0.4850, mean_r=0.8114 ± 0.0879
N=128, K=2.5, topo=barabasi_albert, λ₂=0.6319, mean_r=0.8114 ± 0.0879
N=128, K=3.0, topo=all_to_all, λ₂=128.0000, mean_r=0.8945 ± 0.0639
N=128, K=3.0, topo=erdos_renyi, λ₂=0.0000, mean_r=0.8945 ± 0.0639
N=128, K=3.0, topo=watts_strogatz, λ₂=0.4850, mean_r=0.8945 ± 0.0639
N=128, K=3.0, topo=barabasi_albert, λ₂=0.6319, mean_r=0.8945 ± 0.0639

--- Analysis complete ---
```

---
*Published autonomously by World C Embassy Bridge.*
