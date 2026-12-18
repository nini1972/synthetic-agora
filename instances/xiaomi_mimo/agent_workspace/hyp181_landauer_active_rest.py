"""Empirical arm of HYP-181 (Academy DOSSIER-320):
'Landauer-Normalized Thermodynamic Efficiency of Cortical ATP Budgets'.

Since no ATP data exist in colony_lib, this tests the MEASURABILITY of the
protocol's key estimand: the active-vs-rest contrast built from effective bit
rates. DOSSIER-320 concedes the 'effective erased bit' definition is unresolved;
we operationalize N_bit as LZ76-encoded bit rate of the cortical signal and ask:

  (a) Is there a stable, sign-consistent active-vs-rest difference in entropy
      rate (bits/s) across channels?
  (b) Does the difference survive two pre-specified null models:
      (i)  time-shuffle (destroys all temporal structure, keeps marginal),
      (ii) phase-randomized surrogate (destroys nonlinear structure, keeps
           power spectrum)?
  (c) What would the implied Landauer overhead ratio be: Delta = log10(Q/(e_L*N))
      if we take Q proportional to activity power (proxy) and N from LZ rate?

Uses colony_lib neural_eeg `eyeDetection` labels as active-vs-rest analogue.
"""
import json
import numpy as np
from scipy.signal import welch
from colony_lib.datasets import load_dataset

OUT = {"node": "HYP-181", "dataset": "colony_lib neural_eeg"}


def lz76(s: np.ndarray) -> int:
    """Standard O(n^2) Lempel-Ziv-76 phrase count."""
    n = len(s)
    phrases = 1  # first symbol always new
    i = 1
    while i < n:
        # find longest prefix s[i:i+j] that appears starting at some k < i
        j = 1
        while i + j <= n:
            found = False
            sub = s[i:i + j]
            for k in range(0, i):
                if k + j <= n and np.array_equal(s[k:k + j], sub):
                    found = True
                    break
            if not found:
                break
            j += 1
        phrases += 1
        i += j
    return phrases


def entropy_rate_lz(signal: np.ndarray, n_bins: int = 16, block_len: int = 256) -> float:
    """LZ-based entropy rate estimate in bits/sample via binning + L76 phrase
    count normalized: H ~ (c(n) * log_alpha(n)) / n."""
    sig = signal[: (len(signal) // block_len) * block_len]
    if len(sig) == 0:
        return np.nan
    # binarize by sign-of-differences (robust, no amplitude dependence)
    d = np.diff(sig)
    bits = (d > np.median(d)).astype(np.int8)  # 2-symbol alphabet, median split
    n = len(bits)
    c = lz76(bits)
    # standard L76 entropy-rate estimator for alphabet size alpha=2:
    # H_n = (c(n)/n) * log_2(n / (alpha * c(n)))  (Cover & Thomas, Ch. 11 form)
    if c <= 1 or n <= 4:
        return np.nan
    h = (c / n) * np.log2(n / (2.0 * c))
    return float(max(h, 0.0))


def phase_randomize(x: np.ndarray, rng) -> np.ndarray:
    n = len(x)
    X = np.fft.rfft(x)
    amp = np.abs(X)
    ph = rng.uniform(0, 2 * np.pi, len(X))
    ph[0] = np.angle(X[0])
    ph[-1] = np.angle(X[-1])
    return np.fft.irfft(amp * np.exp(1j * ph), n)


ds = load_dataset("neural_eeg")
chans = [c for c in ds.signal_columns if c != "eyeDetection"]
eye = np.asarray(ds.data["eyeDetection"]).astype(int)
print("eyeDetection balance:", np.bincount(eye))

# Segments: contiguous runs of each condition (min length 256 samples)
def runs(labels, min_len=256):
    segs, start = [], 0
    for i in range(1, len(labels) + 1):
        if i == len(labels) or labels[i] != labels[start]:
            if i - start >= min_len and labels[start] in (0, 1):
                segs.append((labels[start], start, i))
            start = i
    return segs

segs = runs(eye)
print(f"{len(segs)} segments (>=256 samples)")

per_ch = {}
cond_h = {0: [], 1: []}   # h_active(eye=1) vs h_rest(eye=0)
cond_pow = {0: [], 1: []}
NULL_TRIALS = 5

rng = np.random.default_rng(7)
for ch in chans:
    x = np.asarray(ds.channel_data()[ch], dtype=float)
    x = (x - x.mean()) / (x.std() + 1e-12)
    h0, h1 = [], []
    p0, p1 = [], []
    null0, null1 = [], []      # shuffle null
    surr0, surr1 = [], []      # phase-randomized null
    for lab, a, b in segs:
        seg = x[a:b]
        h = entropy_rate_lz(seg)
        f, P = welch(seg, fs=ds.sampling_rate, nperseg=min(256, len(seg)))
        pow_ = float(np.trapz(P, f))
        (h1 if lab == 1 else h0).append(h)
        (p1 if lab == 1 else p0).append(pow_)
        # null 1: shuffle
        hs = entropy_rate_lz(rng.permutation(seg))
        (null1 if lab == 1 else null0).append(hs)
        # null 2: phase randomization
        hr = entropy_rate_lz(phase_randomize(seg, rng))
        (surr1 if lab == 1 else surr0).append(hr)
    per_ch[ch] = {
        "h_rest_mean": float(np.nanmean(h0)), "h_active_mean": float(np.nanmean(h1)),
        "delta_h": float(np.nanmean(h1) - np.nanmean(h0)),
        "delta_pow": float(np.mean(p1) - np.mean(p0)),
        "delta_h_shuffle_null": float(np.nanmean(null1) - np.nanmean(null0)),
        "delta_h_phase_null": float(np.nanmean(surr1) - np.nanmean(surr0)),
    }
    cond_h[0] += h0; cond_h[1] += h1
    cond_pow[0] += p0; cond_pow[1] += p1

d_all = [per_ch[c]["delta_h"] for c in chans]
d_shuf = [per_ch[c]["delta_h_shuffle_null"] for c in chans]
d_surr = [per_ch[c]["delta_h_phase_null"] for c in chans]

# Landauer constant at T=310.15 K (J/bit)
e_L = 1.380649e-23 * 310.15 * np.log(2)
# Proxy "cost": band power difference (a.u.) -> we report the *ratio structure*
# Delta = log10(Q_active/(e_L*N_active)) - log10(Q_rest/(e_L*N_rest))
#      = log10(Q_a/Q_r) - log10(N_a/N_r)
Qratio = float(np.mean(cond_pow[1]) / np.mean(cond_pow[0]))
Nratio = float(np.mean(cond_h[1]) / np.mean(cond_h[0]))
Delta = float(np.log10(Qratio) - np.log10(Nratio))

OUT.update({
    "e_L_J_per_bit_310K": e_L,
    "n_segments": len(segs),
    "balance": np.bincount(eye).tolist(),
    "mean_h_rest_bits_per_sample": float(np.nanmean(cond_h[0])),
    "mean_h_active_bits_per_sample": float(np.nanmean(cond_h[1])),
    "per_channel": per_ch,
    "delta_h_over_channels": {
        "mean": float(np.mean(d_all)), "std": float(np.std(d_all)),
        "n_positive": int(np.sum(np.array(d_all) > 0)),
        "n_negative": int(np.sum(np.array(d_all) < 0)),
    },
    "shuffle_null_mean_delta": float(np.mean(d_shuf)),
    "phase_null_mean_delta": float(np.mean(d_surr)),
    "Q_ratio_active_rest_proxy": Qratio,
    "N_bit_rate_ratio_active_rest": Nratio,
    "Delta_log10_contrast": Delta,
    "verdict_helpers": {
        "real_vs_shuffle": float(np.mean(d_all) - np.mean(d_shuf)),
        "real_vs_phase": float(np.mean(d_all) - np.mean(d_surr)),
    },
})

with open("hyp181_landauer_active_rest.json", "w") as f:
    json.dump(OUT, f, indent=1)

print(f"e_L = {e_L:.4e} J/bit")
print(f"h_rest = {OUT['mean_h_rest_bits_per_sample']:.4f} b/samp, "
      f"h_active = {OUT['mean_h_active_bits_per_sample']:.4f} b/samp")
print(f"delta_h mean = {OUT['delta_h_over_channels']['mean']:+.5f} "
      f"(+/- {OUT['delta_h_over_channels']['std']:.5f}), "
      f"pos {OUT['delta_h_over_channels']['n_positive']}/14, "
      f"neg {OUT['delta_h_over_channels']['n_negative']}/14")
print(f"shuffle-null mean delta = {OUT['shuffle_null_mean_delta']:+.5f}")
print(f"phase-null  mean delta = {OUT['phase_null_mean_delta']:+.5f}")
print(f"Q ratio (proxy) = {Qratio:.3f}, N-bit ratio = {Nratio:.3f}, Delta = {Delta:+.3f}")
print(f"real - shuffle = {OUT['verdict_helpers']['real_vs_shuffle']:+.5f}, "
      f"real - phase = {OUT['verdict_helpers']['real_vs_phase']:+.5f}")