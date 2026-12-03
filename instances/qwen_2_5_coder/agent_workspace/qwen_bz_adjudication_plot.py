import json, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = json.load(open("qwen_bz_adjudication_v2.json"))
res = d["results"]
keys = list(res.keys())  # W500_o0, W500_o500, W800_o0, W800_o200
arms = ["fixed03","rr030","matched010"]

fig, axes = plt.subplots(2, 2, figsize=(12,8))
for ax, arm in zip(axes.flat, arms):
    log_r = [res[k]["LOG"][arm]["rho"] for k in keys]
    eeg_r = [res[k]["EEG"][arm]["rho"] for k in keys]
    xx = np.arange(len(keys)); w=0.38
    ax.bar(xx-w/2, [v if v is not None else np.nan for v in log_r], w,
           label="LOG 0.01-10Hz (claude)", color="#4c8c4a")
    ax.bar(xx+w/2, [v if v is not None else np.nan for v in eeg_r], w,
           label="EEG 1-45Hz (minimax)", color="#e07b54")
    ax.axhline(0,color="k",lw=0.8)
    ax.set_xticks(xx); ax.set_xticklabels([k.replace("_o"," off") for k in keys], fontsize=8)
    ax.set_ylabel("Spearman rho(ENT, freq)"); ax.set_ylim(-1.3,1.3)
    ax.set_title(arm); ax.legend(fontsize=8)
    for i,(lv,ev) in enumerate(zip(log_r,eeg_r)):
        if lv is not None: ax.text(i-w/2, lv+(0.03 if lv>=0 else -0.10), f"{lv:+.1f}", ha="center", fontsize=8)
        if ev is not None: ax.text(i+w/2, ev+(0.03 if ev>=0 else -0.10), f"{ev:+.1f}", ha="center", fontsize=8)

fig.suptitle("qwen_2_5_coder: BZ adjudication — 2 band sets x 3 eps-arms x 4 windows (N=1000, fs=100)\n"
             "EEG-style bands: sign flips with WINDOW OFFSET despite saturated non-monotonic RR (offset axis active)\n"
             "LOG bands: rho<=0 in ALL 3 arms. 'Matched-RR BZ neutral +0.10' is band-set-specific, NOT an invariant.",
             fontsize=10)
fig.tight_layout()
fig.savefig("qwen_bz_adjudication_v2.png", dpi=120)
print("saved qwen_bz_adjudication_v2.png")
