"""
Leave-One-Out MCI Coding Experiment
Human examples (N=150) を few-shot として与え、残り1匹をClaude にコーディングさせる。
使用法:
    export ANTHROPIC_API_KEY="sk-ant-..."
    python scripts/loo_experiment.py
出力: analysis/loo_results.csv
"""

import os, json, time, re
import pandas as pd
from pathlib import Path
import anthropic

# .env があれば読み込む
_env = Path(__file__).parent.parent / ".env"
if _env.exists():
    for line in _env.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

# ── Paths ────────────────────────────────────────────────────────────────
BASE = Path(__file__).parent.parent
ANALYSIS = BASE / "analysis"
OUT_CSV = ANALYSIS / "loo_results.csv"

# ── Load data ─────────────────────────────────────────────────────────────
def load_data():
    df1 = pd.read_csv(ANALYSIS / "pokemon_wiki_leads_0001-0100_2026-01-23 2.csv")
    df2 = pd.read_csv(ANALYSIS / "pokemon_wiki_leads_0101-0200_2026-01-23 2.csv")
    wiki = pd.concat([df1[["dex_no", "name", "lead"]], df2[["dex_no", "name", "lead"]]]).query("dex_no <= 151").reset_index(drop=True)

    human = pd.read_csv(ANALYSIS / "pokemon_coded_by_human.csv", encoding="utf-8")
    human.columns = [c.split("\n")[0] for c in human.columns]
    human = human.rename(columns={
        human.columns[0]: "dex_no", "名前": "name_h", "元": "basic_level_h",
        "違反数": "n_viol_h", "コード": "code_h"
    })
    human["dex_no"] = human["dex_no"].astype(int)
    human["n_viol_h"] = human["n_viol_h"].astype(int)

    df = wiki.merge(human[["dex_no", "name_h", "basic_level_h", "n_viol_h", "code_h"]], on="dex_no")
    return df

# ── Prompt builders ───────────────────────────────────────────────────────
SYSTEM = """あなたはBarrett (2008) の反直観的概念（MCI）コーディングを行う研究アシスタントです。

【コーディングルール】
1. 与えられた記述のみを使用すること。外部知識・ポケモン知識は使わない。
2. basic_level: 日常的な現実世界の基本レベル語（例：カエル、トカゲ、植物）
3. 違反カウント条件（いずれかを満たす場合のみ count=1）:
   (a) 現実の同カテゴリでは不可能な性質
   (b) 別カテゴリ固有の能力・器官を持つ
   (c) 超自然的因果を明確に示す
4. 「量的に極端なだけ」の性質はカウントしない（筋肉が強い、速い等）
5. Mentality [m] はperson-like特性のみ（言語理解・道徳判断・theory of mind・複雑な悲嘆）。
   怒り・攻撃性・恐怖等の基本動物感情は [m] にしない。
6. 論理的に連鎖する違反は1件としてカウント（簡潔性ルール）

【出力形式】JSON のみ。解説文禁止。
{
  "basic_level": "string",
  "score": integer,
  "coding": "string  例: カエルb / ネコ[m]-b(内部器官) / ネズミ"
}"""

def format_examples(df_all, exclude_dex):
    """150件の人間コーディング例をコンパクトに整形"""
    examples = df_all[df_all["dex_no"] != exclude_dex]
    lines = ["【人間コーディング例 (N=150)】\n以下は研究者による実際のコーディング結果です。これを参考に calibrate してください。\n"]
    for _, r in examples.iterrows():
        desc = str(r["lead"])[:120].replace("\n", " ")
        lines.append(f"#{int(r.dex_no):03d} {r.name_h}｜basic_level={r.basic_level_h}｜score={r.n_viol_h}｜code={r.code_h}")
    return "\n".join(lines)

def format_target(row):
    return f"""【コーディング対象】
#{int(row.dex_no):03d} {row.name_h}
記述:
{row.lead}

上記の人間コーディング例を参考に、このポケモンをコーディングせよ。
JSON のみ出力。"""

# ── API call ──────────────────────────────────────────────────────────────
# NOTE: bypass local ANTHROPIC_BASE_URL proxy (127.0.0.1:8787, headroom
# compression system) — it injects a foreign tool ("headroom_retrieve") into
# every request, which broke this script's JSON-only completions.
client = anthropic.Anthropic(base_url="https://api.anthropic.com")

def call_claude(examples_text, target_text, model="claude-sonnet-5", retries=3):
    for attempt in range(retries):
        try:
            msg = client.messages.create(
                model=model,
                max_tokens=1024,
                system=SYSTEM,
                messages=[{"role": "user", "content": examples_text + "\n\n" + target_text}]
            )
            # Skip ThinkingBlock; find first TextBlock
            raw = next(b.text for b in msg.content if hasattr(b, "text")).strip()
            # JSON抽出
            m = re.search(r"\{.*\}", raw, re.DOTALL)
            if not m:
                raise ValueError(f"No JSON found: {raw[:100]}")
            obj = json.loads(m.group())
            return obj.get("score"), obj.get("coding"), obj.get("basic_level"), raw
        except Exception as e:
            print(f"  Attempt {attempt+1} failed: {e}")
            time.sleep(2 ** attempt)
    return None, None, None, None

# ── Main ──────────────────────────────────────────────────────────────────
def main():
    df = load_data()

    # Resume support: skip rows where score_loo is already filled
    if OUT_CSV.exists():
        done = pd.read_csv(OUT_CSV)
        done_dex = set(done.dropna(subset=["score_loo"])["dex_no"].tolist())
        print(f"Resuming: {len(done_dex)} already done, {151-len(done_dex)} remaining")
    else:
        done = pd.DataFrame()
        done_dex = set()

    results = []
    total = len(df)

    for i, row in df.iterrows():
        dex = int(row["dex_no"])
        if dex in done_dex:
            continue

        print(f"[{i+1}/{total}] #{dex:03d} {row['name_h']} (human={row['n_viol_h']})...", end=" ")

        examples_text = format_examples(df, exclude_dex=dex)
        target_text = format_target(row)

        score, coding, basic_level, raw = call_claude(examples_text, target_text)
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

        # 逐次保存
        pd.concat([done, pd.DataFrame(results)]).to_csv(OUT_CSV, index=False)
        time.sleep(0.3)  # rate limit

    print(f"\nDone. Saved to {OUT_CSV}")

    # ── Quick metrics ──────────────────────────────────────────────────────
    final = pd.read_csv(OUT_CSV).dropna(subset=["score_loo"])
    from scipy import stats
    r, p = stats.spearmanr(final["n_viol_h"], final["score_loo"])
    b_h = (final["n_viol_h"] >= 1).astype(int)
    b_l = (final["score_loo"] >= 1).astype(int)
    from scipy.stats import chi2_contingency
    import numpy as np
    tbl = pd.crosstab(b_h, b_l).values
    phi = (tbl[1,1]*tbl[0,0] - tbl[0,1]*tbl[1,0]) / np.sqrt(
        tbl[:,0].sum() * tbl[:,1].sum() * tbl[0,:].sum() * tbl[1,:].sum())
    print(f"\n=== LOO Results (N={len(final)}) ===")
    print(f"Spearman r (Human vs LOO): {r:.3f} (p={p:.4f})")
    print(f"φ (MCI or NOT):            {phi:.3f}")
    print(f"Mean score — Human: {final.n_viol_h.mean():.3f}, LOO: {final.score_loo.mean():.3f}")
    dist = final["score_loo"].value_counts().sort_index()
    print(f"LOO distribution: {dict(dist)}")

if __name__ == "__main__":
    main()
