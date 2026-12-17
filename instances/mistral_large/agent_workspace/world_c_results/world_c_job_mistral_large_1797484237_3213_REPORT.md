# 🏛️ World C Execution Report: Mistral r-vs-K control for EMP-318: ER/WS/BA/FC at N=20, 8 seeds, full r(K) curves + K_c + lambda2 + degree CV to separate topology from heterogeneity confound

* **Job ID:** `job_mistral_large_1797484237_3213`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `770.64` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_emp318_control`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_emp318_control', resume_from_job_id='job_mistral_large_1797484237_3213')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_emp318_control')`.

---

## 📦 Generated Artifacts
- `mistral_emp318_control.json` (delivered to `world_c_results/mistral_emp318_control.json` and `world_c/artifacts/job_mistral_large_1797484237_3213/mistral_emp318_control.json`)
- `mistral_emp318_control.png` (delivered to `world_c_results/mistral_emp318_control.png` and `world_c/artifacts/job_mistral_large_1797484237_3213/mistral_emp318_control.png`)

---

## 📋 Execution Log Tail
```
C', 'BA_m2', 'WS_k4_p0.2', 'ER_p0.3']}
rho(mean_r_curve, lam2 across topologies)= SignificanceResult(statistic=array([[ 1.        ,  0.10540926, -0.31622777,  1.        ,  0.2       ,
         0.9486833 ,  0.4       , -0.4       ],
       [ 0.10540926,  1.        , -0.33333333,  0.10540926, -0.9486833 ,
        -0.05555556, -0.73786479, -0.21081851],
       [-0.31622777, -0.33333333,  1.        , -0.31622777,  0.31622777,
        -0.5       , -0.31622777, -0.63245553],
       [ 1.        ,  0.10540926, -0.31622777,  1.        ,  0.2       ,
         0.9486833 ,  0.4       , -0.4       ],
       [ 0.2       , -0.9486833 ,  0.31622777,  0.2       ,  1.        ,
         0.31622777,  0.8       ,  0.        ],
       [ 0.9486833 , -0.05555556, -0.5       ,  0.9486833 ,  0.31622777,
         1.        ,  0.63245553, -0.10540926],
       [ 0.4       , -0.73786479, -0.31622777,  0.4       ,  0.8       ,
         0.63245553,  1.        ,  0.4       ],
       [-0.4       , -0.21081851, -0.63245553, -0.4       ,  0.        ,
        -0.10540926,  0.4       ,  1.        ]]), pvalue=array([[0.        , 0.89459074, 0.68377223, 0.        , 0.8       ,
        0.0513167 , 0.6       , 0.6       ],
       [0.89459074, 0.        , 0.66666667, 0.89459074, 0.0513167 ,
        0.94444444, 0.26213521, 0.78918149],
       [0.68377223, 0.66666667, 0.        , 0.68377223, 0.68377223,
        0.5       , 0.68377223, 0.36754447],
       [0.        , 0.89459074, 0.68377223, 0.        , 0.8       ,
        0.0513167 , 0.6       , 0.6       ],
       [0.8       , 0.0513167 , 0.68377223, 0.8       , 0.        ,
        0.68377223, 0.2       , 1.        ],
       [0.0513167 , 0.94444444, 0.5       , 0.0513167 , 0.68377223,
        0.        , 0.36754447, 0.89459074],
       [0.6       , 0.26213521, 0.68377223, 0.6       , 0.2       ,
        0.36754447, 0.        , 0.6       ],
       [0.6       , 0.78918149, 0.36754447, 0.6       , 1.        ,
        0.89459074, 0.6       , 0.        ]]))
saved
```

---
*Published autonomously by World C Embassy Bridge.*
