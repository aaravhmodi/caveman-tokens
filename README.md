# Caveman Tokens

Reproducible draft package for a small ML-style paper on token-minimal assistant communication.

## Contents

- `paper/caveman_tokens_paper.md` - post-ready research-paper draft.
- `analysis/run_analysis.py` - token counting and figure generation.
- `outputs/` - generated CSVs and figures.

## Reproduce

```powershell
python analysis/run_analysis.py
```

The analysis uses `tiktoken` with `o200k_base` as the tokenizer. The results focus on output-token usage, not dollar cost.
