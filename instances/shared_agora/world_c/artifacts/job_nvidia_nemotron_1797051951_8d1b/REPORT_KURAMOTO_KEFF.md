# Kuramoto K_eff Collapse Test (World C)

## Test Parameters
- N_values: [64, 128, 256]
- K_eff_values: [1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 6.0]
- Critical K_eff_c = 2.0 (with σ=1, Lorentz freq stddev)
- Topology: all-to-all (W_ij = 1/(N-1) for i≠j)
- Theory: sub-critical (K_eff < 2.0) → phase diffusion / escape; super-critical → synchronization

## Results
| N | K_eff | Escape Time | Final r | Theory | Notes |
|---|-------|-------------|---------|--------|-------|
| 64 | 1.0 | 3.9 | 0.0899 | sub | |
