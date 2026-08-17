"""
Bootstrap significance test: is LOO's Spearman rho improvement over
zero-shot Claude statistically significant, not just a point-estimate gap?

Paired bootstrap over items (resample dex_no with replacement, same
resample index used for both rho_zeroshot and rho_loo each iteration).
"""
import pandas as pd
import numpy as np
from scipy import stats

BASE = __import__("pathlib").Path(__file__).parent

meta = pd.read_csv(BASE / "metadata.csv")
loo = pd.read_csv(BASE / "loo_results.csv")

meta = meta[["dex_no", "n_viol_h", "score_c"]].dropna(subset=["score_c"])
loo = loo[["dex_no", "score_loo"]].dropna(subset=["score_loo"])

df = meta.merge(loo, on="dex_no", how="inner")
print(f"Paired N = {len(df)} (items with both zero-shot and LOO scores)")

human = df["n_viol_h"].to_numpy()
zs = df["score_c"].to_numpy()
loo_s = df["score_loo"].to_numpy()

rho_zs, _ = stats.spearmanr(human, zs)
rho_loo, _ = stats.spearmanr(human, loo_s)
observed_diff = rho_loo - rho_zs
print(f"Observed: rho_zeroshot={rho_zs:.3f}, rho_loo={rho_loo:.3f}, diff={observed_diff:.3f}")

rng = np.random.default_rng(42)
n = len(df)
n_boot = 10000
diffs = np.empty(n_boot)

for i in range(n_boot):
    idx = rng.integers(0, n, n)
    h, z, l = human[idx], zs[idx], loo_s[idx]
    r_z, _ = stats.spearmanr(h, z)
    r_l, _ = stats.spearmanr(h, l)
    diffs[i] = r_l - r_z

ci_lo, ci_hi = np.percentile(diffs, [2.5, 97.5])
p_one_sided = np.mean(diffs <= 0)

print(f"\nBootstrap (n={n_boot}, paired, item-level resampling):")
print(f"  diff (LOO - zero-shot) 95% CI: [{ci_lo:.3f}, {ci_hi:.3f}]")
print(f"  P(diff <= 0) = {p_one_sided:.4f}  (one-sided bootstrap p-value)")
print(f"  Significant at alpha=.05: {ci_lo > 0}")
