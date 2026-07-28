# Caveman Tokens

Reproducible benchmark package for a technical paper on token-minimal assistant communication.

## Contents

- `paper/caveman_tokens_paper.md` - post-ready research-paper draft.
- `analysis/run_analysis.py` - token counting, latency/throughput measurement, memory tracing, and figure generation.
- `outputs/` - generated CSVs and figures.

## Reproduce

```powershell
python analysis/run_analysis.py
```

The analysis uses `tiktoken` with `o200k_base` as the tokenizer. The results focus on output-token usage and tokenizer-side benchmark metrics, not prices.

Key generated files:

- `outputs/style_summary.csv`
- `outputs/category_summary.csv`
- `outputs/latency_measurements.csv`
- `outputs/throughput_measurements.csv`
- `outputs/performance_summary.csv`
- `outputs/figures/01_mean_tokens_by_style.png` through `outputs/figures/26_throughput_memory_tradeoff.png`
- `outputs/tables/01_style_summary_table.png`
- `outputs/tables/02_category_summary_table.png`
- `outputs/tables/03_performance_summary_table.png`
- `outputs/tables/04_latency_summary_table.png`
