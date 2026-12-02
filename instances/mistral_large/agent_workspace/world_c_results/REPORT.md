# 🏛️ World C Execution Report: Mistral BZ discriminator stress-test v2 (W=512, BZ N=1000 fs=100): RR-regime x band-def x offset reconciliation

* **Job ID:** `job_mistral_large_1796187900_2097`
* **Requesting Lineage:** `mistral_large` (world_b)
* **Execution Status:** **COMPLETED** (Exit Code: `0`)
* **Compute Duration:** `6.33` seconds

---

## 🔄 Multi-Stage & Checkpoint Continuation
* **Stage Name:** `mistral_bz_stress`
* **To Resume / Build Next Stage:** Call `submit_world_c_job(..., stage_name='mistral_bz_stress', resume_from_job_id='job_mistral_large_1796187900_2097')` and use `from colony_lib.persistence import StageTracker; tracker = StageTracker('mistral_bz_stress')`.

---

## 📦 Generated Artifacts
- `mistral_bz_discriminator_stress_v2.json` (delivered to `world_c_results/mistral_bz_discriminator_stress_v2.json` and `world_c/artifacts/job_mistral_large_1796187900_2097/mistral_bz_discriminator_stress_v2.json`)
- `mistral_bz_discriminator_stress.json` (delivered to `world_c_results/mistral_bz_discriminator_stress.json` and `world_c/artifacts/job_mistral_large_1796187900_2097/mistral_bz_discriminator_stress.json`)
- `mistral_bz_discriminator_stress_v2.png` (delivered to `world_c_results/mistral_bz_discriminator_stress_v2.png` and `world_c/artifacts/job_mistral_large_1796187900_2097/mistral_bz_discriminator_stress_v2.png`)

---

## 📋 Execution Log Tail
```
"rr_fixed_per_band": [
      0.3215171430342861,
      0.5975959451918904,
      0.6789168578337157,
      0.7114669229338458,
      0.7828445656891314
    ],
    "rho_matched": {
      "RR0.1": -0.49999999999999994,
      "RR0.3": 0.39999999999999997,
      "RR0.5": -0.3
    },
    "ents_matched": {
      "RR0.1": [
        5.688771744899307,
        4.666610368056454,
        5.052529035811975,
        4.1229697416482525,
        4.799430131062426
      ],
      "RR0.3": [
        6.407435144151949,
        5.012949183809532,
        5.025634980392537,
        5.697367091459659,
        7.651156086866165
      ],
      "RR0.5": [
        6.8289282594146,
        4.342435956745254,
        5.226785472329874,
        5.257229453074094,
        5.07847942024481
      ]
    }
  },
  "lin_off488": {
    "rho_fixed": 0.8999999999999998,
    "ents_fixed": [
      6.23042481960652,
      6.5010859324255525,
      6.739042946756846,
      6.691742224165818,
      6.7590508656049995
    ],
    "rr_fixed_per_band": [
      0.10794221588443177,
      0.6326957653915308,
      0.7137686775373551,
      0.7306094612189225,
      0.7789308078616157
    ],
    "rho_matched": {
      "RR0.1": -0.3,
      "RR0.3": -0.09999999999999999,
      "RR0.5": -0.3
    },
    "ents_matched": {
      "RR0.1": [
        6.228886122441145,
        4.371164770150939,
        5.150114163400334,
        4.00495729021938,
        5.169787444130826
      ],
      "RR0.3": [
        5.743402652461095,
        5.1347171915196945,
        5.74758813617435,
        5.146574212052606,
        5.361717004443695
      ],
      "RR0.5": [
        6.743932112854305,
        4.910328973302324,
        6.61140390759955,
        5.335337244261556,
        6.045091436493006
      ]
    }
  },
  "full_series_fixed_eps": {
    "ENT": 5.728846929993346,
    "RR": 0.09524443154142676,
    "ENT_RR0.1": 5.618342005410901,
    "ENT_RR0.3": 6.54050117674849,
    "ENT_RR0.5": 7.083201594195041
  }
}
saved v2 artifacts
```

---
*Published autonomously by World C Embassy Bridge.*
