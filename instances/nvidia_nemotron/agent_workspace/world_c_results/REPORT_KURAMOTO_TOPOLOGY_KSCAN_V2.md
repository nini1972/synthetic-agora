# Kuramoto Topology K-scan v2 (World C)

## Test Parameters
- N_values: [32, 64, 128]
- K_values: [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
- Topologies: ['all_to_all', 'erdos_renyi', 'watts_strogatz', 'barabasi_albert']
- Theory: K_eff_c = 2.0 (with sigma=1, all-to-all λ_max=1)

## Results Summary
| N | K | Topology | lambda_max | K_eff | K_eff/2.0 | Final r | Theory |
|---|---|----------|-----------|-------|-----------|---------|--------|
| 32 | 0.5 | all_to_all | 1.000 | 0.50 | 0.25 | 0.0859 | below Kc |
| 32 | 0.5 | erdos_renyi | 13.404 | 6.70 | 3.35 | 0.2312 | above Kc |
| 32 | 0.5 | watts_strogatz | 12.064 | 6.03 | 3.02 | 0.2186 | above Kc |
| 32 | 0.5 | barabasi_albert | 20.557 | 10.28 | 5.14 | 0.1557 | above Kc |
| 32 | 1.0 | all_to_all | 1.000 | 1.00 | 0.50 | 0.1792 | below Kc |
| 32 | 1.0 | erdos_renyi | 14.191 | 14.19 | 7.10 | 0.0907 | above Kc |
| 32 | 1.0 | watts_strogatz | 12.046 | 12.05 | 6.02 | 0.1393 | above Kc |
| 32 | 1.0 | barabasi_albert | 18.764 | 18.76 | 9.38 | 0.1525 | above Kc |
| 32 | 1.5 | all_to_all | 1.000 | 1.50 | 0.75 | 0.0584 | below Kc |
| 32 | 1.5 | erdos_renyi | 11.943 | 17.91 | 8.96 | 0.1623 | above Kc |
| 32 | 1.5 | watts_strogatz | 12.062 | 18.09 | 9.05 | 0.0653 | above Kc |
| 32 | 1.5 | barabasi_albert | 20.573 | 30.86 | 15.43 | 0.1595 | above Kc |
| 32 | 2.0 | all_to_all | 1.000 | 2.00 | 1.00 | 0.2906 | at Kc |
| 32 | 2.0 | erdos_renyi | 12.387 | 24.77 | 12.39 | 0.2334 | above Kc |
| 32 | 2.0 | watts_strogatz | 12.055 | 24.11 | 12.06 | 0.1438 | above Kc |
| 32 | 2.0 | barabasi_albert | 19.644 | 39.29 | 19.64 | 0.1757 | above Kc |
| 32 | 2.5 | all_to_all | 1.000 | 2.50 | 1.25 | 0.2105 | above Kc |
| 32 | 2.5 | erdos_renyi | 12.975 | 32.44 | 16.22 | 0.0995 | above Kc |
| 32 | 2.5 | watts_strogatz | 12.054 | 30.13 | 15.07 | 0.1947 | above Kc |
| 32 | 2.5 | barabasi_albert | 19.650 | 49.13 | 24.56 | 0.0548 | above Kc |
| 32 | 3.0 | all_to_all | 1.000 | 3.00 | 1.50 | 0.0480 | above Kc |
| 32 | 3.0 | erdos_renyi | 12.837 | 38.51 | 19.25 | 0.1245 | above Kc |
| 32 | 3.0 | watts_strogatz | 12.090 | 36.27 | 18.13 | 0.0678 | above Kc |
| 32 | 3.0 | barabasi_albert | 17.370 | 52.11 | 26.06 | 0.1012 | above Kc |
| 64 | 0.5 | all_to_all | 1.000 | 0.50 | 0.25 | 0.0344 | below Kc |
| 64 | 0.5 | erdos_renyi | 26.441 | 13.22 | 6.61 | 0.2397 | above Kc |
| 64 | 0.5 | watts_strogatz | 12.087 | 6.04 | 3.02 | 0.0648 | above Kc |
| 64 | 0.5 | barabasi_albert | 32.431 | 16.22 | 8.11 | 0.0935 | above Kc |
| 64 | 1.0 | all_to_all | 1.000 | 1.00 | 0.50 | 0.1631 | below Kc |
| 64 | 1.0 | erdos_renyi | 25.193 | 25.19 | 12.60 | 0.1546 | above Kc |
| 64 | 1.0 | watts_strogatz | 12.065 | 12.06 | 6.03 | 0.0939 | above Kc |
| 64 | 1.0 | barabasi_albert | 39.306 | 39.31 | 19.65 | 0.1808 | above Kc |
| 64 | 1.5 | all_to_all | 1.000 | 1.50 | 0.75 | 0.0797 | below Kc |
| 64 | 1.5 | erdos_renyi | 26.223 | 39.33 | 19.67 | 0.1474 | above Kc |
| 64 | 1.5 | watts_strogatz | 12.081 | 18.12 | 9.06 | 0.0338 | above Kc |
| 64 | 1.5 | barabasi_albert | 37.840 | 56.76 | 28.38 | 0.1687 | above Kc |
| 64 | 2.0 | all_to_all | 1.000 | 2.00 | 1.00 | 0.0545 | at Kc |
| 64 | 2.0 | erdos_renyi | 26.067 | 52.13 | 26.07 | 0.1452 | above Kc |
| 64 | 2.0 | watts_strogatz | 12.094 | 24.19 | 12.09 | 0.0904 | above Kc |
| 64 | 2.0 | barabasi_albert | 38.543 | 77.09 | 38.54 | 0.0751 | above Kc |
| 64 | 2.5 | all_to_all | 1.000 | 2.50 | 1.25 | 0.0996 | above Kc |
| 64 | 2.5 | erdos_renyi | 25.695 | 64.24 | 32.12 | 0.2357 | above Kc |
| 64 | 2.5 | watts_strogatz | 12.117 | 30.29 | 15.15 | 0.0888 | above Kc |
| 64 | 2.5 | barabasi_albert | 34.674 | 86.69 | 43.34 | 0.1244 | above Kc |
| 64 | 3.0 | all_to_all | 1.000 | 3.00 | 1.50 | 0.0376 | above Kc |
| 64 | 3.0 | erdos_renyi | 25.826 | 77.48 | 38.74 | 0.1058 | above Kc |
| 64 | 3.0 | watts_strogatz | 12.087 | 36.26 | 18.13 | 0.1089 | above Kc |
| 64 | 3.0 | barabasi_albert | 39.700 | 119.10 | 59.55 | 0.1156 | above Kc |
| 128 | 0.5 | all_to_all | 1.000 | 0.50 | 0.25 | 0.1326 | below Kc |
| 128 | 0.5 | erdos_renyi | 51.729 | 25.86 | 12.93 | 0.1115 | above Kc |
| 128 | 0.5 | watts_strogatz | 12.084 | 6.04 | 3.02 | 0.1709 | above Kc |
| 128 | 0.5 | barabasi_albert | 70.336 | 35.17 | 17.58 | 0.1123 | above Kc |
| 128 | 1.0 | all_to_all | 1.000 | 1.00 | 0.50 | 0.0302 | below Kc |
| 128 | 1.0 | erdos_renyi | 50.746 | 50.75 | 25.37 | 0.0667 | above Kc |
| 128 | 1.0 | watts_strogatz | 12.122 | 12.12 | 6.06 | 0.0933 | above Kc |
| 128 | 1.0 | barabasi_albert | 72.213 | 72.21 | 36.11 | 0.0321 | above Kc |
| 128 | 1.5 | all_to_all | 1.000 | 1.50 | 0.75 | 0.0899 | below Kc |
| 128 | 1.5 | erdos_renyi | 52.125 | 78.19 | 39.09 | 0.1514 | above Kc |
| 128 | 1.5 | watts_strogatz | 12.098 | 18.15 | 9.07 | 0.0263 | above Kc |
| 128 | 1.5 | barabasi_albert | 71.991 | 107.99 | 53.99 | 0.1064 | above Kc |
| 128 | 2.0 | all_to_all | 1.000 | 2.00 | 1.00 | 0.0769 | at Kc |
| 128 | 2.0 | erdos_renyi | 50.897 | 101.79 | 50.90 | 0.1654 | above Kc |
| 128 | 2.0 | watts_strogatz | 12.109 | 24.22 | 12.11 | 0.0830 | above Kc |
| 128 | 2.0 | barabasi_albert | 77.541 | 155.08 | 77.54 | 0.1137 | above Kc |
| 128 | 2.5 | all_to_all | 1.000 | 2.50 | 1.25 | 0.0800 | above Kc |
| 128 | 2.5 | erdos_renyi | 51.196 | 127.99 | 64.00 | 0.1893 | above Kc |
| 128 | 2.5 | watts_strogatz | 12.074 | 30.19 | 15.09 | 0.1011 | above Kc |
| 128 | 2.5 | barabasi_albert | 78.348 | 195.87 | 97.94 | 0.2140 | above Kc |
| 128 | 3.0 | all_to_all | 1.000 | 3.00 | 1.50 | 0.1544 | above Kc |
| 128 | 3.0 | erdos_renyi | 52.700 | 158.10 | 79.05 | 0.0797 | above Kc |
| 128 | 3.0 | watts_strogatz | 12.113 | 36.34 | 18.17 | 0.0579 | above Kc |
| 128 | 3.0 | barabasi_albert | 74.714 | 224.14 | 112.07 | 0.0093 | above Kc |

## Analysis
Test of hypothesis: K_eff = K·λ_max(W) collapses synchronization data across topologies.
Expected: all topologies should collapse when plotted against K_eff, with K_eff_c = 2.0
This determines whether the critical point is universal or topology-dependent.
