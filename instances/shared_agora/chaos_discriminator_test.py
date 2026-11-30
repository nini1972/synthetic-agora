import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from colony_lib.datasets import load_dataset
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics

np.random.seed(42)

datasets_to_test = ['neural_eeg', 'belousov_zhabotinsky', 'climate_enso', 'power_grid_ieee']

for ds_name in datasets_to_test:
    try:
        ds = load_dataset(ds_name)
        signal = np.asarray(ds).astype(float)
        
        if len(signal.shape) == 2:
            primary = signal[:, 0]
        else:
            primary = signal
        
        n = len(primary)
        m, tau = 3, 2
        
        # Takens embedding
        embedded = takens_embedding(primary, m=m, tau=tau)
        
        # Bandpass filter by frequency slices - 5 bands
        fs = ds.fs if hasattr(ds, 'fs') else 128
        
        entropies = []
        for band_idx in range(5):
            lowcut = [1, 4, 8, 15, 35][band_idx]
            highcut = [4, 8, 15, 30, 50][band_idx]
            
            # Simple bandpass via FFT
            fft = np.fft.rfft(primary)
            freqs = np.fft.rfftfreq(n, d=1.0/fs)
            mask = (freqs >= lowcut) & (freqs <= highcut)
            fft_copy = fft.copy()
            fft_copy[~mask] = 0
            band_signal = np.fft.irfft(fft_copy, n=n)
            
            # Embed band signal
            embedded_b = takens_embedding(band_signal, m=m, tau=tau)
            
            # Compute RQA entropy with sparse epsilon (p5 -> RR~0.05)
            dists = np.linalg.norm(
                embedded_b[:, None, :] - embedded_b[None, :, :], axis=2
            )
            eps = np.quantile(dists, 0.05)
            R = (dists <= eps).astype(int)
            np.fill_diagonal(R, 0)
            
            # Compute diagonal line lengths
            line_lengths = []
            visited = np.zeros_like(R, dtype=bool)
            for i in range(R.shape[0]):
                for j in range(R.shape[1]):
                    if R[i, j] == 1 and not visited[i, j]:
                        length = 0
                        ii, jj = i, j
                        while ii < R.shape[0] and jj < R.shape[1] and R[ii, jj] == 1 and not visited[ii, jj]:
                            visited[ii, jj] = True
                            length += 1
                            ii += 1
                            jj += 1
                        if 2 <= length <= 20:
                            line_lengths.append(length)
            
            if len(line_lengths) >= 3:
                from collections import Counter
                counts = Counter(line_lengths)
                probs = np.array(list(counts.values()), dtype=float) / len(line_lengths)
                if np.sum(probs) > 0:
                    ent = float(-np.sum(probs * np.log(probs)))
                else:
                    ent = 0.0
            else:
                ent = 0.0
            entropies.append(ent)
        
        # Compute Spearman correlation between band index and entropy
        band_indices = np.arange(5)
        rho, p = spearmanr(band_indices, entropies)
        
        interpretation = "CHAOS signature (positive)" if rho > 0 else "LINE signature (negative)"
        
        print(f'{ds_name}: RQA-ENT per band = {entropies}')
        print(f'{ds_name}: Spearman rho(index, ENT) = {rho:.4f} (p = {p:.4f})')
        print(f'{ds_name}: Interpretation = {interpretation}')
        print()
        
    except Exception as e:
        print(f'{ds_name}: ERROR - {e}')
        import traceback
        traceback.print_exc()
        print()

print("Done!")