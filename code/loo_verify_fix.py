"""
Re-run the 21 items that were STILL failing after the max_tokens=4096 retry
(scripts/loo_diagnose_failures.py), now that scripts/loo_experiment.py bypasses
the local ANTHROPIC_BASE_URL proxy that was injecting a foreign tool into
every request. Uses the original max_tokens=1024, no thinking param — testing
whether the proxy bypass alone is sufficient.

Output: analysis/loo_verify_fix.csv
"""
import time
from pathlib import Path

import scripts.loo_experiment as loo
import pandas as pd

BASE = Path(__file__).parent.parent
OUT_CSV = BASE / "analysis" / "loo_verify_fix.csv"

STUBBORN_DEX = [36, 37, 38, 47, 51, 69, 73, 78, 82, 91, 94, 97, 104, 114,
                117, 120, 125, 131, 133, 145, 150]


def main():
    df = loo.load_data()
    df = df[df["dex_no"].isin(STUBBORN_DEX)].reset_index(drop=True)

    results = []
    for i, row in df.iterrows():
        dex = int(row["dex_no"])
        print(f"[{i+1}/{len(df)}] #{dex:03d} {row['name_h']} (human={row['n_viol_h']})...", end=" ")
        examples_text = loo.format_examples(loo.load_data(), exclude_dex=dex)
        target_text = loo.format_target(row)
        score, coding, basic_level, raw = loo.call_claude(examples_text, target_text)
        print(f"LOO={score} ({coding})")
        results.append({
            "dex_no": dex, "name": row["name_h"], "n_viol_h": row["n_viol_h"],
            "score_loo": score, "coding_loo": coding, "basic_level_loo": basic_level,
        })
        pd.DataFrame(results).to_csv(OUT_CSV, index=False)
        time.sleep(0.3)

    final = pd.DataFrame(results)
    n_ok = final["score_loo"].notna().sum()
    print(f"\n{n_ok}/{len(final)} succeeded after proxy bypass.")


if __name__ == "__main__":
    main()
