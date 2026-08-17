"""
Gen2+ MCI Coding (Barrett 2008)
Gen1 の103件（冗長削除後）を few-shot として与え、Gen2以降をコーディング。
使用法:
    export ANTHROPIC_API_KEY="sk-ant-..."
    python scripts/gen2plus_coding.py [--start 152] [--end 251]
出力: analysis/gen2plus_results.csv
"""

import os, json, time, re, csv, argparse
import pandas as pd
from pathlib import Path
import anthropic

_env = Path(__file__).parent.parent / ".env"
if _env.exists():
    for line in _env.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

BASE = Path(__file__).parent.parent
ANALYSIS = BASE / "analysis"
OUT_CSV = ANALYSIS / "gen2plus_results.csv"

SYSTEM = """あなたはBarrett (2008) の反直観的概念（MCI）コーディングを行う研究アシスタントです。

【コーディングルール】
1. 与えられた記述のみを使用すること。外部知識・ポケモン知識は一切使わない。
2. basic_level: 日常的な現実世界の基本レベル語（例：カエル、トカゲ、植物、ガス）

3. 5つの違反ドメイン（いずれかを満たす場合のみ count=1）:
   [b] Biology: 基本レベルカテゴリに存在しない質的に新しい器官・生物的能力のみ。
       NG例: 量的に極端なだけ（強い筋肉、速い足、硬い甲羅、多い食欲）
       OK例: そのカテゴリに存在しない新器官（翼を持つ蛇、炎を生む内部器官）
   [a] Animacy: 無生物が意志・生命を持つ、または生物が物体的挙動をする
   [m] Mentality: person-like特性のみ。具体的には：
       OK: 言語理解・道徳判断・theory of mind・複雑な悲嘆（死別への継続的悲しみ）・他者の心の知覚
       NG: 怒り・攻撃性・恐怖・食欲・縄張り意識（基本的な動物の感情・行動）
   [p] Physicality: 物理法則に反する能力（空間移動・重力無視・天候操作等）
   [u] Universality: 個体同一性・生物的連続性の違反（変身・魂の転移・分裂等）

4. 論理的に連鎖する違反は1件としてカウント（簡潔性ルール）
   例：「炎を蓄える内部器官（b）から炎を吐く（b）」→ 1件のbとしてカウント

5. 民俗的表現の扱い：「〜と言われる」「伝説では」等でも、Wikiがポケモンの現在の
   性質として記述している場合はコーディングする（文化的来歴ではなく現在の性質を問う）

6. 各ドメインを独立にチェックすること。1つの強い違反を見つけても、他ドメインの
   違反を見落とさないよう全ドメインを確認する

7. 元ネタが複合的・人工的・機械的・融合進化（例：合体、機械化、憑依、パラドックス
   生物）でも、外見・機能描写から最も近い基本レベルカテゴリを必ず1つ選ぶこと。
   「決定不能」として出力を拒否せず、常にJSONを返すこと。

【出力形式】JSON のみ。解説文禁止。
{
  "basic_level": "string",
  "score": integer,
  "coding": "string  例: カエルb / ネコ[m]-b / ネズミ / B+Aガス"
}"""


def load_fewshot_examples():
    """Gen1 103件（冗長削除後）を読み込む"""
    removed = set()
    with open(ANALYSIS / "fewshot_removal_list.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            removed.add(int(row["dex_no"]))

    meta = pd.read_csv(ANALYSIS / "metadata.csv", encoding="utf-8-sig")
    kept = meta[~meta["dex_no"].isin(removed)][
        ["dex_no", "name_h", "basic_level_h", "n_viol_h", "code_h"]
    ].sort_values("dex_no").reset_index(drop=True)
    return kept


def load_wiki_leads(start_dex, end_dex):
    """指定dex範囲のwiki記述を読み込む"""
    file_ranges = [
        (101, 200, "pokemon_wiki_leads_0101-0200_2026-01-23.csv"),
        (201, 300, "pokemon_wiki_leads_0201-0300_2026-01-23.csv"),
        (301, 400, "pokemon_wiki_leads_0301-0400_2026-01-23.csv"),
        (401, 500, "pokemon_wiki_leads_0401-0500_2026-01-23.csv"),
        (501, 600, "pokemon_wiki_leads_0501-0600_2026-01-23.csv"),
        (601, 700, "pokemon_wiki_leads_0601-0700_2026-01-23.csv"),
        (701, 800, "pokemon_wiki_leads_0701-0800_2026-01-23.csv"),
        (801, 900, "pokemon_wiki_leads_0801-0900_2026-01-23.csv"),
        (901, 1000, "pokemon_wiki_leads_0901-1000_2026-01-23.csv"),
        (1001, 1024, "pokemon_wiki_leads_1001-1024_2026-01-23.csv"),
    ]
    dfs = []
    for lo, hi, fname in file_ranges:
        if hi < start_dex or lo > end_dex:
            continue
        path = BASE / fname
        if not path.exists():
            print(f"WARNING: {fname} not found, skipping")
            continue
        df = pd.read_csv(path, encoding="utf-8-sig")
        dfs.append(df[["dex_no", "name", "lead"]])

    if not dfs:
        raise FileNotFoundError(f"No wiki files found for dex {start_dex}-{end_dex}")

    all_wiki = pd.concat(dfs).drop_duplicates("dex_no")
    return all_wiki[
        (all_wiki["dex_no"] >= start_dex) & (all_wiki["dex_no"] <= end_dex)
    ].sort_values("dex_no").reset_index(drop=True)


EXAMPLES_HEADER = None  # cached

def get_examples_text(examples_df):
    global EXAMPLES_HEADER
    if EXAMPLES_HEADER is None:
        lines = [
            f"【人間コーディング例 (N={len(examples_df)})】",
            "以下は研究者による実際のコーディング結果です。calibrate してください。\n",
        ]
        for _, r in examples_df.iterrows():
            lines.append(
                f"#{int(r.dex_no):03d} {r.name_h}｜"
                f"basic_level={r.basic_level_h}｜"
                f"score={r.n_viol_h}｜"
                f"code={r.code_h}"
            )
        EXAMPLES_HEADER = "\n".join(lines)
    return EXAMPLES_HEADER


def format_target(row):
    return (
        f"【コーディング対象】\n"
        f"#{int(row.dex_no):03d} {row['name']}\n"
        f"記述:\n{row['lead']}\n\n"
        f"上記の人間コーディング例を参考に、このポケモンをコーディングせよ。\n"
        f"JSON のみ出力。"
    )


client = anthropic.Anthropic()


def call_claude(examples_text, target_text, model="claude-sonnet-5", retries=3):
    for attempt in range(retries):
        try:
            msg = client.messages.create(
                model=model,
                max_tokens=1024,
                system=SYSTEM,
                messages=[{"role": "user", "content": examples_text + "\n\n" + target_text}],
            )
            raw = next(b.text for b in msg.content if hasattr(b, "text")).strip()
            m = re.search(r"\{.*\}", raw, re.DOTALL)
            if not m:
                raise ValueError(f"No JSON: {raw[:100]}")
            obj = json.loads(m.group())
            return obj.get("score"), obj.get("coding"), obj.get("basic_level")
        except Exception as e:
            print(f"  Attempt {attempt+1} failed: {e}")
            time.sleep(2 ** attempt)
    return None, None, None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=152)
    parser.add_argument("--end",   type=int, default=251)
    parser.add_argument("--model", default="claude-sonnet-5")
    args = parser.parse_args()

    print(f"Loading Gen1 few-shot examples...")
    examples_df = load_fewshot_examples()
    print(f"  {len(examples_df)} examples loaded (after pruning)")

    print(f"Loading wiki leads #{args.start}-#{args.end}...")
    targets = load_wiki_leads(args.start, args.end)
    print(f"  {len(targets)} targets loaded")

    # Resume support
    done_dex = set()
    if OUT_CSV.exists():
        done = pd.read_csv(OUT_CSV)
        done_dex = set(done.dropna(subset=["score"])["dex_no"].tolist())
        print(f"  Resuming: {len(done_dex)} done, {len(targets) - len(done_dex)} remaining")
    else:
        done = pd.DataFrame()

    examples_text = get_examples_text(examples_df)
    results = []

    for i, row in targets.iterrows():
        dex = int(row["dex_no"])
        if dex in done_dex:
            continue

        print(f"[{i+1}/{len(targets)}] #{dex:03d} {row['name']}...", end=" ", flush=True)

        score, coding, basic_level = call_claude(
            examples_text, format_target(row), model=args.model
        )
        print(f"score={score} ({coding})")

        results.append({
            "dex_no": dex,
            "name": row["name"],
            "score": score,
            "coding": coding,
            "basic_level": basic_level,
        })

        pd.concat([done, pd.DataFrame(results)]).to_csv(OUT_CSV, index=False)
        time.sleep(0.3)

    print(f"\nDone. {OUT_CSV}")
    final = pd.read_csv(OUT_CSV).dropna(subset=["score"])
    dist = final["score"].value_counts().sort_index()
    print(f"Score distribution (N={len(final)}): {dict(dist)}")
    mci_rate = (final["score"] >= 1).mean()
    print(f"MCI rate (score≥1): {mci_rate:.1%}")


if __name__ == "__main__":
    main()
