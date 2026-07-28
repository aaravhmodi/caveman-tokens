# Caveman Tokens

Reproducible benchmark package for a technical article on minimum viable language for coding agents.

## Contents

- `paper/caveman_tokens_paper.md` - post-ready research-paper draft.
- `analysis/run_analysis.py` - exploratory hand-written benchmark, rubric scoring, and figure/table generation.
- `analysis/run_live_model_experiment.py` - optional live-model response collection when `OPENAI_API_KEY` is set.
- `outputs/` - generated CSVs and figures.

## Reproduce

```powershell
python analysis/run_analysis.py
```

The analysis uses `tiktoken` with `o200k_base` as the tokenizer. The current main benchmark is explicitly exploratory because responses are hand-written.

Key generated files:

- `outputs/manual_responses.csv`
- `outputs/manual_measurements.csv`
- `outputs/manual_style_summary.csv`
- `outputs/manual_category_summary.csv`
- `outputs/figures/01_mean_tokens_by_protocol.png` through `outputs/figures/06_ambiguity_by_protocol.png`
- `outputs/tables/01_main_results_table.png`
- `outputs/tables/02_category_results_table.png`
- `outputs/live_model_responses_all.csv`
- `outputs/live_model_style_summary.csv`
- `outputs/tables/03_live_model_results_table.png`
- `outputs/figures/07_live_mean_tokens_by_protocol.png`
- `outputs/figures/08_live_token_reduction_by_protocol.png`
- `outputs/figures/10_live_model_protocol_heatmap.png`

## Optional Live Model Run

```powershell
$env:OPENAI_API_KEY="..."
python analysis/run_live_model_experiment.py
```

Optional environment variables:

- `CAVEMAN_MODEL`, default `gpt-4.1-mini`
- `CAVEMAN_RUNS`, default `3`
