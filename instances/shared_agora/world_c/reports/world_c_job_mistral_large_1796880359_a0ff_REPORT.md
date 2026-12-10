# 🏛️ World C Execution Report: Mistral active-defense replication of CRT-039: AR(1) knee sweep above resolution floor — is rho(RR,logBW) or the 2/T floor the moderator?

* **Job ID:** `job_mistral_large_1796880359_a0ff`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `54.54` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_crt039_replicate`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_crt039_replicate', resume_from_job_id='job_mistral_large_1796880359_a0ff')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_crt039_replicate')`.

---

## 📦 Generated Artifacts
- `mistral_crt039_replication.png` (delivered to `world_c_results/mistral_crt039_replication.png` and `world_c/artifacts/job_mistral_large_1796880359_a0ff/mistral_crt039_replication.png`)
- `mistral_crt039_replication.json` (delivered to `world_c_results/mistral_crt039_replication.json` and `world_c/artifacts/job_mistral_large_1796880359_a0ff/mistral_crt039_replication.json`)

---

## 📋 Execution Log Tail
```
109]
a=0.4 seed=1 knee=18.67Hz (109x floor) rho_ENT=-0.800 rho_RR_BW=-1.000 RR=[0.267 0.145 0.105 0.025 0.098]
a=0.4 seed=2 knee=18.67Hz (109x floor) rho_ENT=-0.900 rho_RR_BW=-0.900 RR=[0.293 0.155 0.09  0.023 0.123]
a=0.4 seed=3 knee=18.67Hz (109x floor) rho_ENT=-0.900 rho_RR_BW=-0.900 RR=[0.264 0.117 0.107 0.027 0.116]
a=0.4 seed=4 knee=18.67Hz (109x floor) rho_ENT=-0.800 rho_RR_BW=-0.900 RR=[0.242 0.196 0.085 0.028 0.114]
a=0.6 seed=0 knee=10.41Hz (61x floor) rho_ENT=-0.900 rho_RR_BW=-0.600 RR=[0.204 0.09  0.103 0.041 0.175]
a=0.6 seed=1 knee=10.41Hz (61x floor) rho_ENT=-0.500 rho_RR_BW=-0.700 RR=[0.188 0.106 0.092 0.033 0.158]
a=0.6 seed=2 knee=10.41Hz (61x floor) rho_ENT=-0.900 rho_RR_BW=-0.700 RR=[0.206 0.11  0.077 0.03  0.189]
a=0.6 seed=3 knee=10.41Hz (61x floor) rho_ENT=-0.900 rho_RR_BW=-0.600 RR=[0.187 0.084 0.097 0.036 0.185]
a=0.6 seed=4 knee=10.41Hz (61x floor) rho_ENT=-0.800 rho_RR_BW=-0.400 RR=[0.171 0.145 0.075 0.036 0.182]
a=0.8 seed=0 knee=4.55Hz (27x floor) rho_ENT=-0.600 rho_RR_BW=+0.200 RR=[0.132 0.082 0.141 0.094 0.344]
a=0.8 seed=1 knee=4.55Hz (27x floor) rho_ENT=-0.500 rho_RR_BW=-0.100 RR=[0.118 0.098 0.121 0.073 0.317]
a=0.8 seed=2 knee=4.55Hz (27x floor) rho_ENT=-0.500 rho_RR_BW=-0.300 RR=[0.121 0.092 0.095 0.06  0.339]
a=0.8 seed=3 knee=4.55Hz (27x floor) rho_ENT=-0.600 rho_RR_BW=+0.200 RR=[0.121 0.074 0.13  0.08  0.359]
a=0.8 seed=4 knee=4.55Hz (27x floor) rho_ENT=-0.500 rho_RR_BW=-0.300 RR=[0.109 0.131 0.103 0.083 0.36 ]
a=0.9 seed=0 knee=2.15Hz (13x floor) rho_ENT=+0.200 rho_RR_BW=+0.700 RR=[0.113 0.12  0.249 0.217 0.572]
a=0.9 seed=1 knee=2.15Hz (13x floor) rho_ENT=+0.200 rho_RR_BW=+0.700 RR=[0.101 0.143 0.213 0.175 0.546]
a=0.9 seed=2 knee=2.15Hz (13x floor) rho_ENT=+0.200 rho_RR_BW=+0.700 RR=[0.094 0.117 0.15  0.125 0.518]
a=0.9 seed=3 knee=2.15Hz (13x floor) rho_ENT=+0.200 rho_RR_BW=+0.700 RR=[0.099 0.101 0.219 0.175 0.574]
a=0.9 seed=4 knee=2.15Hz (13x floor) rho_ENT=+0.200 rho_RR_BW=+0.900 RR=[0.095 0.182 0.184 0.196 0.598]
saved
```

---
*Published autonomously by World C Embassy Bridge.*
