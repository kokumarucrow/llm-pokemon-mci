"""
Self-consistency replication of the LOO experiment.
Reuses the existing analysis/loo_results.csv as run 1, then runs 2 more
independent full LOO passes (run 2, run 3) so we can report majority-vote
stability / per-item agreement rate across repeated samples.

Usage:
    export ANTHROPIC_API_KEY="sk-ant-..."
    python scripts/loo_replicate.py 2   # produces analysis/loo_results_run2.csv
    python scripts/loo_replicate.py 3   # produces analysis/loo_results_run3.csv
"""
import sys
from pathlib import Path

import scripts.loo_experiment as loo  # reuse SYSTEM prompt, call_claude, format_* fns

BASE = Path(__file__).parent.parent
ANALYSIS = BASE / "analysis"


def main(run_id: int):
    out_csv = ANALYSIS / f"loo_results_run{run_id}.csv"
    df = loo.load_data()

    if out_csv.exists():
        done = __import__("pandas").read_csv(out_csv)
        done_dex = set(done.dropna(subset=["score_loo"])["dex_no"].tolist())
        print(f"Resuming run {run_id}: {len(done_dex)} already done")
    else:
        import pandas as pd
        done = pd.DataFrame()
        done_dex = set()

    import pandas as pd
    import time

    results = []
    total = len(df)
    for i, row in df.iterrows():
        dex = int(row["dex_no"])
        if dex in done_dex:
            continue
        print(f"[run{run_id} {i+1}/{total}] #{dex:03d} {row['name_h']} (human={row['n_viol_h']})...", end=" ")
        examples_text = loo.format_examples(df, exclude_dex=dex)
        target_text = loo.format_target(row)
        score, coding, basic_level, raw = loo.call_claude(examples_text, target_text)
        print(f"LOO={score} ({coding})")
        results.append({
            "dex_no": dex,
            "name": row["name_h"],
            "n_viol_h": row["n_viol_h"],
            "code_h": row["code_h"],
            "score_loo": score,
            "coding_loo": coding,
            "basic_level_loo": basic_level,
        })
        pd.concat([done, pd.DataFrame(results)]).to_csv(out_csv, index=False)
        time.sleep(0.3)

    print(f"\nRun {run_id} done. Saved to {out_csv}")


if __name__ == "__main__":
    run_id = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    main(run_id)
