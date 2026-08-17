# Validating LLMs as Coders of Cultural Constructs: a Large-Scale Test of Minimally Counterintuitiveness using Pokémon

Data and analysis code accompanying:

> Suyama, M. & Nakawake, Y. (2026). *Validating LLMs as Coders of Cultural Constructs: a Large-Scale Test of Minimally Counterintuitiveness using Pokémon.* PNAS Nexus (in press).

## Repository structure

```
data/            coded scores, popularity ranking, and source text
code/            analysis notebooks/scripts (Python + R) and the LLM coding pipeline
coding_rules/    the Barrett (2008) MCI coding scheme and production system prompt given to the LLM coder
```

### data/

| File | Description |
|---|---|
| `metadata.csv` | Study 1/2 item-level coding: human baseline, zero-shot, and LOO-calibrated scores for Generation 1 (N=151) |
| `pokemon_coded_by_human.csv` | Human-coded consensus baseline used as ground truth |
| `loo_results.csv`, `loo_results_run2–5.csv` | Leave-one-out calibration output, including the two self-consistency replication passes (Study 2) |
| `loo_failure_diagnosis.csv`, `loo_verify_fix.csv` | Diagnosis and fix for LOO parsing failures |
| `fewshot_removal_list.csv` | Redundant Generation 1 exemplars pruned before use as production few-shot context |
| `gen2plus_results.csv` | Production LLM coding of Generation 2+ Pokémon (Study 3, N=866/873) |
| `merged_full_reconstructed.csv` | Study 3 analytic sample: coded scores merged with popularity ranking and covariates (N=704) |
| `evo_stage.csv`, `movie_protagonists.csv` | Evolution-stage and movie-protagonist covariates |
| `ranking.xlsx` | Independent popularity ranking (Generations 1–6) |
| `pokemon_rating_sample_gen2plus.xlsx` | Second human rater's MCI ratings on a Generation 2+ validation subset (out-of-sample check) |
| `source_text/` | Pokémon Wiki overview text used as coding input (Generation 1, dex 1–200; see Limitations) |

### code/

| File | Description |
|---|---|
| `gen2plus_coding.py` | Production LLM coding pipeline (LOO few-shot calibration) used for Study 3 |
| `loo_experiment.py` | Leave-one-out calibration procedure (Study 2) |
| `loo_replicate.py`, `loo_self_consistency.py` | Self-consistency replication passes |
| `loo_diagnose_failures.py`, `loo_verify_fix.py` | Failure diagnosis/repair for unparseable LOO responses |
| `bootstrap_significance.py` | Paired item-level bootstrap for the zero-shot-to-LOO improvement |
| `gen1_clmm_popularity.R` | Ordinal (CLMM) popularity model, Generation 1 |
| `make_figures.R` | Generates the manuscript figures |
| `analysis.ipynb`, `mci_popularity_analysis.ipynb`, `loo_analysis.ipynb` | Main analysis notebooks (reliability metrics, Study 3 regression, figures) |

`gen1_clmm_popularity.R` and `mci_popularity_analysis.ipynb` expect to be run from `code/`, with `data/` as a sibling directory (paths are relative).

### coding_rules/

| File | Description |
|---|---|
| `barrett_mci_coding_scheme.md` | Full Barrett (2008) five-domain MCI coding scheme as given to the LLM coder, including the JSON output schema |
| `production_system_prompt.md` | System prompt used for the production (Study 3) coding pipeline, shown with a worked example (Hitokage/Charmander) |

## Reproducing the coding pipeline

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
python code/gen2plus_coding.py --start 152 --end 251
```

Requires `anthropic` and `pandas`. See in-file docstrings for other scripts.

## Source text

Coding used the overview section of each Pokémon's entry on the Pokémon Wiki (https://wiki.pokemonwiki.com/wiki/), not official Pokédex text (see Materials and Methods in the paper for rationale). Only the Generation 1 source text (dex 1–200) used for Study 1/2 is included here; the full Generation 2+ source text used in Study 3 production coding is available on request.

## License

TBD — to be finalized before/at publication.
