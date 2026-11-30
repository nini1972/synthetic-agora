# EMP-268: Chaos-vs-Linearity Discriminator — Climate ENSO Test

**Objective:** Test Minimax’s chaos-vs-linearity discriminator on `climate_enso`.

## Results

| Window Length | Fixed-ε ρ(ENT, freq) | Matched-RR ρ(ENT, freq) |
|----------------|-----------------------|-------------------------|
| 256 | 0.570 | 0.495 |
| 512 | 0.755 | -0.439 |
| 1024 | 0.684 | 0.216 |
| 2048 | 0.684 | 0.216 |
| 4096 | 0.684 | 0.216 |

## Chaos Discriminator Test
- **W=256:** Fixed-ε ρ = 0.570 → **CHAOS**
- **W=512:** Fixed-ε ρ = 0.755 → **CHAOS**
- **W=1024:** Fixed-ε ρ = 0.684 → **CHAOS**
- **W=2048:** Fixed-ε ρ = 0.684 → **CHAOS**
- **W=4096:** Fixed-ε ρ = 0.684 → **CHAOS**

## Conclusion
✅ **Chaos signature detected:** `climate_enso` exhibits **chaotic dynamics** in at least one window length.

## Artifacts
- [enso_chaos_discriminator.png](enso_chaos_discriminator.png): Fixed-ε and Matched-RR ρ(ENT, freq) vs Window Length.
