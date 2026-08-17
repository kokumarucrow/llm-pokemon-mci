"""
Self-consistency check across 3 independent LOO passes (run1 = original
analysis/loo_results.csv, run2/run3 = scripts/loo_replicate.py outputs).

Reports: per-item unanimous-agreement rate, majority-vote score, and
Spearman rho / phi of the majority-vote score against human baseline,
compared to any single run.
"""
import pandas as pd
import numpy as np
from scipy import stats
from pathlib import Path
from collections import Counter

BASE = Path(__file__).parent

def load_dedup(path, col):
    d = pd.read_csv(BASE / path)
    d = d.drop_duplicates(subset="dex_no", keep="last")
    return d[["dex_no", "score_loo"]].rename(columns={"score_loo": col})

run1_full = pd.read_csv(BASE / "loo_results.csv").drop_duplicates(subset="dex_no", keep="last")
run1 = run1_full[["dex_no", "n_viol_h", "score_loo"]].rename(columns={"score_loo": "run1"})
run2 = load_dedup("loo_results_run2.csv", "run2")
run3 = load_dedup("loo_results_run3.csv", "run3")

for name, d in [("run1", run1), ("run2", run2), ("run3", run3)]:
    n_total = len(d)
    n_fail = d[name].isna().sum()
    print(f"{name}: N={n_total}, parse failures={n_fail} ({n_fail/n_total:.1%})")

merged = run1.merge(run2, on="dex_no").merge(run3, on="dex_no")
df = merged.dropna(subset=["run1", "run2", "run3"])
print(f"\nN with all 3 runs successfully parsed = {len(df)} (of {len(merged)} total)")

def majority(row):
    votes = [row.run1, row.run2, row.run3]
    c = Counter(votes)
    top, n = c.most_common(1)[0]
    return top, n  # n=3 unanimous, n=2 majority, n=1 all different (use median as tiebreak)

maj_score, agree_n = [], []
for _, r in df.iterrows():
    top, n = majority(r)
    if n == 1:  # all 3 disagree -> fall back to median
        top = np.median([r.run1, r.run2, r.run3])
    maj_score.append(top)
    agree_n.append(n)

df["majority_score"] = maj_score
df["agree_n"] = agree_n

unanimous_rate = (df["agree_n"] == 3).mean()
majority2_rate = (df["agree_n"] >= 2).mean()
print(f"Unanimous (3/3 identical) rate: {unanimous_rate:.3f}")
print(f"Majority (>=2/3 identical) rate: {majority2_rate:.3f}")

for col in ["run1", "run2", "run3", "majority_score"]:
    r, p = stats.spearmanr(df["n_viol_h"], df[col])
    print(f"Spearman rho (human vs {col}): {r:.3f} (p={p:.4g})")

# item-level score range (max-min across 3 runs) as a dispersion measure
df["range"] = df[["run1", "run2", "run3"]].max(axis=1) - df[["run1", "run2", "run3"]].min(axis=1)
print(f"\nMean per-item range (max-min score across 3 runs): {df['range'].mean():.3f}")
print(f"Items with range=0 (fully stable): {(df['range']==0).sum()}/{len(df)}")
