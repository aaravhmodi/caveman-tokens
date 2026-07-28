# Analysis Summary

## Style summary

| style           | style_label      | mean_tokens | median_tokens | total_tokens | mean_savings_pct | mean_keyword_coverage | mean_chars_per_token | mean_response_to_prompt_token_ratio |
| --------------- | ---------------- | ----------- | ------------- | ------------ | ---------------- | --------------------- | -------------------- | ----------------------------------- |
| pure_caveman    | Pure caveman     | 7.917       | 7.0           | 95           | 65.727           | 0.814                 | 3.499                | 1.297                               |
| soft_caveman    | Somewhat caveman | 9.083       | 8.5           | 109          | 60.281           | 1.0                   | 3.969                | 1.532                               |
| concise_english | Concise English  | 10.417      | 10.5          | 125          | 54.595           | 1.0                   | 4.344                | 1.705                               |
| regular_output  | Regular output   | 22.917      | 22.5          | 275          | 0.0              | 0.792                 | 4.886                | 3.668                               |

## Category summary

| category          | style           | style_label      | mean_tokens | total_tokens | mean_reduction_pct | mean_keyword_coverage |
| ----------------- | --------------- | ---------------- | ----------- | ------------ | ------------------ | --------------------- |
| blocker           | pure_caveman    | Pure caveman     | 7.0         | 7            | 69.565             | 1.0                   |
| blocker           | concise_english | Concise English  | 10.0        | 10           | 56.522             | 1.0                   |
| blocker           | soft_caveman    | Somewhat caveman | 11.0        | 11           | 52.174             | 1.0                   |
| blocker           | regular_output  | Regular output   | 23.0        | 23           | 0.0                | 1.0                   |
| clarification     | pure_caveman    | Pure caveman     | 11.0        | 11           | 54.167             | 0.6                   |
| clarification     | soft_caveman    | Somewhat caveman | 12.0        | 12           | 50.0               | 1.0                   |
| clarification     | concise_english | Concise English  | 13.0        | 13           | 45.833             | 1.0                   |
| clarification     | regular_output  | Regular output   | 24.0        | 24           | 0.0                | 1.0                   |
| code              | concise_english | Concise English  | 7.0         | 7            | 66.667             | 1.0                   |
| code              | pure_caveman    | Pure caveman     | 7.0         | 7            | 66.667             | 1.0                   |
| code              | soft_caveman    | Somewhat caveman | 7.0         | 7            | 66.667             | 1.0                   |
| code              | regular_output  | Regular output   | 21.0        | 21           | 0.0                | 1.0                   |
| coding_workflow   | pure_caveman    | Pure caveman     | 7.0         | 14           | 64.912             | 0.5                   |
| coding_workflow   | soft_caveman    | Somewhat caveman | 7.5         | 15           | 62.531             | 1.0                   |
| coding_workflow   | concise_english | Concise English  | 9.0         | 18           | 54.887             | 1.0                   |
| coding_workflow   | regular_output  | Regular output   | 20.0        | 40           | 0.0                | 0.25                  |
| confirmation      | pure_caveman    | Pure caveman     | 5.0         | 5            | 72.222             | 1.0                   |
| confirmation      | concise_english | Concise English  | 7.0         | 7            | 61.111             | 1.0                   |
| confirmation      | soft_caveman    | Somewhat caveman | 7.0         | 7            | 61.111             | 1.0                   |
| confirmation      | regular_output  | Regular output   | 18.0        | 18           | 0.0                | 1.0                   |
| edge_case         | pure_caveman    | Pure caveman     | 6.0         | 6            | 72.727             | 1.0                   |
| edge_case         | soft_caveman    | Somewhat caveman | 7.0         | 7            | 68.182             | 1.0                   |
| edge_case         | concise_english | Concise English  | 8.0         | 8            | 63.636             | 1.0                   |
| edge_case         | regular_output  | Regular output   | 22.0        | 22           | 0.0                | 0.667                 |
| error_explanation | pure_caveman    | Pure caveman     | 5.0         | 5            | 79.167             | 0.667                 |
| error_explanation | soft_caveman    | Somewhat caveman | 8.0         | 8            | 66.667             | 1.0                   |
| error_explanation | concise_english | Concise English  | 11.0        | 11           | 54.167             | 1.0                   |
| error_explanation | regular_output  | Regular output   | 24.0        | 24           | 0.0                | 0.667                 |
| long_context      | pure_caveman    | Pure caveman     | 9.0         | 9            | 64.0               | 1.0                   |
| long_context      | soft_caveman    | Somewhat caveman | 11.0        | 11           | 56.0               | 1.0                   |
| long_context      | concise_english | Concise English  | 15.0        | 15           | 40.0               | 1.0                   |
| long_context      | regular_output  | Regular output   | 25.0        | 25           | 0.0                | 1.0                   |
| math              | soft_caveman    | Somewhat caveman | 9.0         | 9            | 70.968             | 1.0                   |
| math              | concise_english | Concise English  | 11.0        | 11           | 64.516             | 1.0                   |
| math              | pure_caveman    | Pure caveman     | 12.0        | 12           | 61.29              | 0.5                   |
| math              | regular_output  | Regular output   | 31.0        | 31           | 0.0                | 1.0                   |
| risk              | pure_caveman    | Pure caveman     | 9.0         | 9            | 59.091             | 1.0                   |
| risk              | soft_caveman    | Somewhat caveman | 10.0        | 10           | 54.545             | 1.0                   |
| risk              | concise_english | Concise English  | 13.0        | 13           | 40.909             | 1.0                   |
| risk              | regular_output  | Regular output   | 22.0        | 22           | 0.0                | 0.667                 |
| summary           | pure_caveman    | Pure caveman     | 10.0        | 10           | 60.0               | 1.0                   |
| summary           | concise_english | Concise English  | 12.0        | 12           | 52.0               | 1.0                   |
| summary           | soft_caveman    | Somewhat caveman | 12.0        | 12           | 52.0               | 1.0                   |
| summary           | regular_output  | Regular output   | 25.0        | 25           | 0.0                | 1.0                   |

## Tokenizer performance summary

| style           | style_label      | mb_per_s | tokens_per_s | docs_per_s | peak_memory_bytes |
| --------------- | ---------------- | -------- | ------------ | ---------- | ----------------- |
| concise_english | Concise English  | 2.072    | 474279.875   | 45530.868  | 1098008.0         |
| pure_caveman    | Pure caveman     | 1.509    | 441188.28    | 55729.046  | 800008.0          |
| regular_output  | Regular output   | 2.677    | 555249.168   | 24229.055  | 2329014.857       |
| soft_caveman    | Somewhat caveman | 1.676    | 420849.308   | 46332.034  | 947008.0          |

## Figures

- `01_mean_tokens_by_style.png`
- `02_total_tokens_by_style.png`
- `03_savings_by_style.png`
- `04_keyword_coverage_by_style.png`
- `05_tokens_vs_coverage_style_frontier.png`
- `06_tokens_vs_coverage_points.png`
- `07_tokens_by_scenario.png`
- `08_token_heatmap.png`
- `09_tokens_by_category.png`
- `10_token_distribution_boxplot.png`
- `11_cumulative_tokens.png`
- `12_chars_vs_tokens.png`
- `13_chars_per_token_by_style.png`
- `14_tokens_saved_by_scenario.png`
- `15_token_histogram.png`
- `16_response_prompt_ratio.png`
- `17_compression_ratio.png`
- `18_latency_mean_by_style.png`
- `19_latency_percentiles_by_style.png`
- `20_throughput_mbs_by_style.png`
- `21_throughput_tokens_by_style.png`
- `22_peak_memory_by_style.png`
- `23_throughput_mbs_by_category.png`
- `24_category_token_heatmap.png`
- `25_length_vs_latency.png`
- `26_throughput_memory_tradeoff.png`
