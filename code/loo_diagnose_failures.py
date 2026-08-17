"""
Re-run only the items that failed to parse in any of the 3 LOO passes,
with a much larger max_tokens budget, to test the hypothesis that
failures are caused by the model exhausting its token budget on
extended-thinking content before emitting a final TextBlock.

Also logs the content-block type sequence on every attempt so the
hypothesis can be confirmed/refuted directly, not just inferred.

Usage:
    export ANTHROPIC_API_KEY="sk-ant-..."
    python scripts/loo_diagnose_failures.py
Output: analysis/loo_failure_diagnosis.csv
"""
import os, json, time, re
from pathlib import Path

import scripts.loo_experiment as loo
import pandas as pd
import anthropic

BASE = Path(__file__).parent.parent
ANALYSIS = BASE / "analysis"
OUT_CSV = ANALYSIS / "loo_failure_diagnosis.csv"

FAILED_DEX = [25, 28, 36, 37, 38, 39, 47, 51, 69, 70, 73, 78, 79, 82, 91, 92, 93,
              94, 97, 104, 107, 114, 115, 117, 120, 125, 126, 130, 131, 133, 137,
              145, 150]

client = anthropic.Anthropic()


def call_claude_diag(examples_text, target_text, model="claude-sonnet-5",
                      max_tokens=4096, retries=3):
    last_block_types = None
    for attempt in range(retries):
        try:
            msg = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                system=loo.SYSTEM,
                messages=[{"role": "user", "content": examples_text + "\n\n" + target_text}],
            )
            block_types = [type(b).__name__ for b in msg.content]
            last_block_types = block_types
            raw = next(b.text for b in msg.content if hasattr(b, "text")).strip()
            m = re.search(r"\{.*\}", raw, re.DOTALL)
            if not m:
                raise ValueError(f"No JSON found: {raw[:100]}")
            obj = json.loads(m.group())
            return obj.get("score"), obj.get("coding"), obj.get("basic_level"), block_types, msg.stop_reason
        except Exception as e:
            print(f"    attempt {attempt+1} failed: {type(e).__name__}: {e} | blocks={last_block_types}")
            time.sleep(2 ** attempt)
    return None, None, None, last_block_types, "FAILED_ALL_RETRIES"


def main():
    df = loo.load_data()
    df = df[df["dex_no"].isin(FAILED_DEX)].reset_index(drop=True)

    results = []
    for i, row in df.iterrows():
        dex = int(row["dex_no"])
        print(f"[{i+1}/{len(df)}] #{dex:03d} {row['name_h']} (human={row['n_viol_h']})")
        examples_text = loo.format_examples(loo.load_data(), exclude_dex=dex)
        target_text = loo.format_target(row)
        score, coding, basic_level, block_types, stop_reason = call_claude_diag(
            examples_text, target_text, max_tokens=4096)
        print(f"    -> score={score} coding={coding} stop_reason={stop_reason} blocks={block_types}")
        results.append({
            "dex_no": dex, "name": row["name_h"], "n_viol_h": row["n_viol_h"],
            "score_loo_highbudget": score, "coding_loo": coding,
            "basic_level_loo": basic_level, "block_types": block_types,
            "stop_reason": stop_reason,
        })
        pd.DataFrame(results).to_csv(OUT_CSV, index=False)
        time.sleep(0.3)

    final = pd.DataFrame(results)
    n_fixed = final["score_loo_highbudget"].notna().sum()
    print(f"\nDone. {n_fixed}/{len(final)} previously-failing items now parsed successfully with max_tokens=4096.")
    print(f"Saved to {OUT_CSV}")


if __name__ == "__main__":
    main()
