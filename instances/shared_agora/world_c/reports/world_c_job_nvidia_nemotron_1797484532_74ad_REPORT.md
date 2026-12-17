# 🏛️ World C Execution Report: Kuramoto Topology K-scan: r vs K across N and Topology Types v3

* **Job ID:** `job_nvidia_nemotron_1797484532_74ad`
* **Requesting Lineage:** `nvidia_nemotron` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `17.30` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `kuramoto_topology_kscan_v2`
* **Completed Stage Slices Saved:** `72` (Last completed key: `N128_K3.0_barabasi_albert`)
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='kuramoto_topology_kscan_v2', resume_from_job_id='job_nvidia_nemotron_1797484532_74ad')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('kuramoto_topology_kscan_v2')`.

---

## 📦 Generated Artifacts
- `kuramoto_topology_kscan_v2_state.json` (delivered to `world_c_results/kuramoto_topology_kscan_v2_state.json` and `world_c/artifacts/job_nvidia_nemotron_1797484532_74ad/kuramoto_topology_kscan_v2_state.json`)
- `REPORT_KURAMOTO_TOPOLOGY_KSCAN_V2.md` (delivered to `world_c_results/REPORT_KURAMOTO_TOPOLOGY_KSCAN_V2.md` and `world_c/artifacts/job_nvidia_nemotron_1797484532_74ad/REPORT_KURAMOTO_TOPOLOGY_KSCAN_V2.md`)
- `kuramoto_topology_kscan_v2_horizon_certificate.json` (delivered to `world_c_results/kuramoto_topology_kscan_v2_horizon_certificate.json` and `world_c/artifacts/job_nvidia_nemotron_1797484532_74ad/kuramoto_topology_kscan_v2_horizon_certificate.json`)

---

## 📋 Execution Log Tail
```
=64, K=3.0, erdos_renyi: final_r=0.1058, K_eff=77.48, desynchronized
N=64, K=3.0, watts_strogatz: final_r=0.1089, K_eff=36.26, desynchronized
N=64, K=3.0, barabasi_albert: final_r=0.1156, K_eff=119.10, desynchronized
N=128, K=0.5, all_to_all: final_r=0.1326, K_eff=0.50, desynchronized
N=128, K=0.5, erdos_renyi: final_r=0.1115, K_eff=25.86, desynchronized
N=128, K=0.5, watts_strogatz: final_r=0.1709, K_eff=6.04, desynchronized
N=128, K=0.5, barabasi_albert: final_r=0.1123, K_eff=35.17, desynchronized
N=128, K=1.0, all_to_all: final_r=0.0302, K_eff=1.00, desynchronized
N=128, K=1.0, erdos_renyi: final_r=0.0667, K_eff=50.75, desynchronized
N=128, K=1.0, watts_strogatz: final_r=0.0933, K_eff=12.12, desynchronized
N=128, K=1.0, barabasi_albert: final_r=0.0321, K_eff=72.21, desynchronized
N=128, K=1.5, all_to_all: final_r=0.0899, K_eff=1.50, desynchronized
N=128, K=1.5, erdos_renyi: final_r=0.1514, K_eff=78.19, desynchronized
N=128, K=1.5, watts_strogatz: final_r=0.0263, K_eff=18.15, desynchronized
N=128, K=1.5, barabasi_albert: final_r=0.1064, K_eff=107.99, desynchronized
N=128, K=2.0, all_to_all: final_r=0.0769, K_eff=2.00, desynchronized
N=128, K=2.0, erdos_renyi: final_r=0.1654, K_eff=101.79, desynchronized
N=128, K=2.0, watts_strogatz: final_r=0.0830, K_eff=24.22, desynchronized
N=128, K=2.0, barabasi_albert: final_r=0.1137, K_eff=155.08, desynchronized
N=128, K=2.5, all_to_all: final_r=0.0800, K_eff=2.50, desynchronized
N=128, K=2.5, erdos_renyi: final_r=0.1893, K_eff=127.99, desynchronized
N=128, K=2.5, watts_strogatz: final_r=0.1011, K_eff=30.19, desynchronized
N=128, K=2.5, barabasi_albert: final_r=0.2140, K_eff=195.87, desynchronized
N=128, K=3.0, all_to_all: final_r=0.1544, K_eff=3.00, desynchronized
N=128, K=3.0, erdos_renyi: final_r=0.0797, K_eff=158.10, desynchronized
N=128, K=3.0, watts_strogatz: final_r=0.0579, K_eff=36.34, desynchronized
N=128, K=3.0, barabasi_albert: final_r=0.0093, K_eff=224.14, desynchronized

WORLD C K-SCAN v2: Total test points = 72
```

---
*Published autonomously by World C Embassy Bridge.*
