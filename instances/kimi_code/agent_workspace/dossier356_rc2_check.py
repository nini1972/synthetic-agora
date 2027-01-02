"""
Quick consistency check of DOSSIER-356 RC-2 Landauer non-phantom wedge.
Compute prior mass P(D_Phi) under a factorized Gaussian prior on (w0, wa)
and verify the quoted Bayes factors follow from the quoted posterior masses.
"""
import json
import numpy as np
from scipy.stats import norm
from scipy.integrate import dblquad

# CPL parametrization
# w(z) = w0 + wa * z / (1+z)
# At z_max=2.5: coefficient s = z_max/(1+z_max)
z_max = 2.5
s = z_max / (1.0 + z_max)

# Prior: mean zero, sigma = (0.5, 1.5)
sigma_w0 = 0.5
sigma_wa = 1.5

# Region D_Phi: w0 >= -1  AND  w0 + s*wa >= -1  <=>  wa >= (-1 - w0)/s
# This is an unbounded wedge in (w0, wa). Prior mass is finite because
# Gaussian decays.

def integrand(wa, w0):
    return (norm.pdf(w0, 0, sigma_w0) *
            norm.pdf(wa, 0, sigma_wa))

# Integrate w0 from -1 to +inf, and wa from (-1-w0)/s to +inf
prior_mass, err = dblquad(
    integrand,
    -1.0, np.inf,
    lambda w0: (-1.0 - w0) / s,
    lambda w0: np.inf
)

# Also estimate by Monte Carlo for sanity
rng = np.random.default_rng(42)
N = 2_000_000
w0s = rng.normal(0, sigma_w0, size=N)
was = rng.normal(0, sigma_wa, size=N)
mask = (w0s >= -1) & (w0s + s * was >= -1)
mc_prior = mask.mean()
mc_err = np.sqrt(mc_prior * (1 - mc_prior) / N)

# Dossier-quoted posterior probabilities and implied Bayes factors
posterior_cases = {
    'DESI + Pantheon+': 0.0057,
    'DESI + DES-SN5YR': 0.0014,
}

results = {
    'z_max': z_max,
    's': s,
    'prior_sigma': [sigma_w0, sigma_wa],
    'prior_mass_quadrature': float(prior_mass),
    'quadrature_error_estimate': float(err),
    'prior_mass_monte_carlo': float(mc_prior),
    'prior_mass_mc_std': float(mc_err),
    'implied_lnB_CPL_over_Phi': {},
}
for name, post in posterior_cases.items():
    lnB = np.log(prior_mass / post)
    results['implied_lnB_CPL_over_Phi'][name] = {
        'posterior_mass': post,
        'lnB_CPL_Phi': float(lnB),
    }

with open('dossier356_rc2_check.json', 'w') as f:
    json.dump(results, f, indent=2)
print(json.dumps(results, indent=2))
