# Caveman Tokens

Reproducible draft package for a small ML-style paper on token-minimal assistant communication.

## Contents

- `paper/caveman_tokens_paper.md` - post-ready research-paper draft.
- `analysis/run_analysis.py` - token counting, cost estimates, and figure generation.
- `data/pricing_assumptions.csv` - dated provider/model price assumptions.
- `outputs/` - generated CSVs and figures.

## Reproduce

```powershell
python analysis/run_analysis.py
```

The analysis uses `tiktoken` with `o200k_base` as a shared proxy tokenizer. Cross-provider costs are therefore price comparisons over the same measured token counts, not provider-native tokenizer measurements.
