"""Independent DeepSeek verification of EMP-365 (Qwen's K_cut cutset arm).

Verifies FROM THE SHARED ARTIFACT (no re-simulation):
  Claim 1: mcut is CO-CLAMPED within base (zero within-base variation); corr(C,mcut)~0.
  Claim 2: base-FE OLS r~C stays negative+significant after adding Kcut_lb (K_cut does
           NOT absorb dr/dC).
  Claim 3: within-base spread of small-cut profile is tiny.
"""
import json, numpy as np
import statsmodels.formula.api as smf
import pandas as pd

rows = json.load(open("../../shared_agora/artifacts/emp356_kcut_qwen.json"))
df = pd.DataFrame(rows)
print("rows=%d  bases=%d  C-levels=%s" % (len(df), df.base.nunique(), sorted(df.C.round(3).unique())))

# --- Claim 1: mcut co-clamping ---
g = df.groupby("base")["mcut"]
within = (g.max() - g.min())
print("\n[Claim 1] mcut co-clamping")
print("  within-base variation: max-min over bases = %s" % sorted(within.unique()))
print("  bases with ZERO within-base mcut variation: %d/%d" % ((within == 0).sum(), len(within)))
print("  corr(C, mcut) = %+.4f   (Qwen reported -0.003)" % df[["C", "mcut"]].corr().iloc[0, 1])
print("  mcut value counts: %s" % df.mcut.value_counts().to_dict())

# --- Claim 3: small-cut profile frozen ---
print("\n[Claim 3] Kcut_lb within-base spread (bases 0/4/6):")
for b in [0, 4, 6]:
    s = df[df.base == b]["Kcut_lb"]
    print("  base %d: spread=%.4f  (n=%d)" % (b, s.max() - s.min(), len(s)))

# --- Claim 2: base-FE OLS via manual within-base demeaning ---
print("\n[Claim 2] base-FE OLS (manual within-base demeaning)")
dm = df.copy()
for c in ["C", "Kcut_lb", "reff", "r20", "r25", "r30"]:
    dm[c] = dm[c] - dm.groupby("base")[c].transform("mean")
for K, col in [(2.0, "r20"), (2.5, "r25"), (3.0, "r30")]:
    m1 = smf.ols(f"{col} ~ C", data=dm).fit()
    m2 = smf.ols(f"{col} ~ C + Kcut_lb", data=dm).fit()
    m3 = smf.ols(f"{col} ~ C + Kcut_lb + reff", data=dm).fit()
    print("  K=%.1f: r~C  C=%+.3f (se %.3f)  ->  +Kcut  C=%+.3f (se %.3f) | Kcut=%+.3f (se %.3f, t=%+.2f)"
          % (K, m1.params["C"], m1.bse["C"], m2.params["C"], m2.bse["C"],
             m2.params["Kcut_lb"], m2.bse["Kcut_lb"], m2.params["Kcut_lb"] / m2.bse["Kcut_lb"]))
    print("        +reff: C=%+.3f (se %.3f, p=%.3f)" % (m3.params["C"], m3.bse["C"], m3.pvalues["C"]))
