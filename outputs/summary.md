# Analysis Summary

## Manual style summary

| style           | style_label      | mean_tokens | median_tokens | total_tokens | mean_reduction_pct | mean_task_state_score | mean_ambiguity_score | followup_rate | dropped_risk_rate |
| --------------- | ---------------- | ----------- | ------------- | ------------ | ------------------ | --------------------- | -------------------- | ------------- | ----------------- |
| super_caveman   | Super caveman    | 7.0         | 8.0           | 315          | 57.477             | 0.963                 | 2.889                | 1.0           | 0.0               |
| pure_caveman    | Pure caveman     | 8.067       | 8.0           | 363          | 51.678             | 0.963                 | 3.889                | 0.111         | 0.0               |
| concise_english | Concise English  | 12.533      | 13.0          | 564          | 25.537             | 1.0                   | 5.0                  | 0.0           | 0.0               |
| soft_caveman    | Somewhat caveman | 12.733      | 13.0          | 573          | 24.283             | 1.0                   | 5.0                  | 0.0           | 0.0               |
| regular_output  | Verbose regular  | 16.667      | 16.0          | 750          | 0.0                | 1.0                   | 5.0                  | 0.0           | 0.0               |

## Manual category summary

| category                | style           | style_label      | scenario_count | mean_tokens | mean_reduction_pct | mean_task_state_score | followup_rate |
| ----------------------- | --------------- | ---------------- | -------------- | ----------- | ------------------ | --------------------- | ------------- |
| blocker                 | super_caveman   | Super caveman    | 5              | 3.8         | 68.266             | 1.0                   | 1.0           |
| blocker                 | pure_caveman    | Pure caveman     | 5              | 4.6         | 62.112             | 1.0                   | 0.0           |
| blocker                 | concise_english | Concise English  | 5              | 7.0         | 42.168             | 1.0                   | 0.0           |
| blocker                 | soft_caveman    | Somewhat caveman | 5              | 7.0         | 42.168             | 1.0                   | 0.0           |
| blocker                 | regular_output  | Verbose regular  | 5              | 12.0        | 0.0                | 1.0                   | 0.0           |
| clarification           | super_caveman   | Super caveman    | 5              | 4.2         | 67.833             | 1.0                   | 1.0           |
| clarification           | pure_caveman    | Pure caveman     | 5              | 5.4         | 59.233             | 1.0                   | 0.0           |
| clarification           | concise_english | Concise English  | 5              | 8.2         | 38.285             | 1.0                   | 0.0           |
| clarification           | soft_caveman    | Somewhat caveman | 5              | 8.2         | 38.285             | 1.0                   | 0.0           |
| clarification           | regular_output  | Verbose regular  | 5              | 13.2        | 0.0                | 1.0                   | 0.0           |
| code_explanation        | super_caveman   | Super caveman    | 5              | 7.4         | 58.19              | 1.0                   | 1.0           |
| code_explanation        | pure_caveman    | Pure caveman     | 5              | 9.6         | 47.571             | 1.0                   | 0.0           |
| code_explanation        | concise_english | Concise English  | 5              | 13.8        | 24.286             | 1.0                   | 0.0           |
| code_explanation        | soft_caveman    | Somewhat caveman | 5              | 13.8        | 24.286             | 1.0                   | 0.0           |
| code_explanation        | regular_output  | Verbose regular  | 5              | 18.2        | 0.0                | 1.0                   | 0.0           |
| educational_explanation | super_caveman   | Super caveman    | 5              | 8.8         | 59.976             | 1.0                   | 1.0           |
| educational_explanation | pure_caveman    | Pure caveman     | 5              | 11.8        | 46.399             | 1.0                   | 0.0           |
| educational_explanation | concise_english | Concise English  | 5              | 17.0        | 22.765             | 1.0                   | 0.0           |
| educational_explanation | soft_caveman    | Somewhat caveman | 5              | 17.0        | 22.765             | 1.0                   | 0.0           |
| educational_explanation | regular_output  | Verbose regular  | 5              | 22.0        | 0.0                | 1.0                   | 0.0           |
| final_summary           | super_caveman   | Super caveman    | 5              | 7.8         | 65.797             | 0.667                 | 1.0           |
| final_summary           | pure_caveman    | Pure caveman     | 5              | 8.0         | 64.928             | 0.667                 | 1.0           |
| final_summary           | concise_english | Concise English  | 5              | 17.8        | 21.972             | 1.0                   | 0.0           |
| final_summary           | soft_caveman    | Somewhat caveman | 5              | 17.8        | 21.972             | 1.0                   | 0.0           |
| final_summary           | regular_output  | Verbose regular  | 5              | 22.8        | 0.0                | 1.0                   | 0.0           |
| risk_disclosure         | super_caveman   | Super caveman    | 5              | 8.0         | 55.101             | 1.0                   | 1.0           |
| risk_disclosure         | pure_caveman    | Pure caveman     | 5              | 9.0         | 49.598             | 1.0                   | 0.0           |
| risk_disclosure         | concise_english | Concise English  | 5              | 12.8        | 28.139             | 1.0                   | 0.0           |
| risk_disclosure         | soft_caveman    | Somewhat caveman | 5              | 13.8        | 22.511             | 1.0                   | 0.0           |
| risk_disclosure         | regular_output  | Verbose regular  | 5              | 17.8        | 0.0                | 1.0                   | 0.0           |
| simple_status           | super_caveman   | Super caveman    | 5              | 7.8         | 44.945             | 1.0                   | 1.0           |
| simple_status           | pure_caveman    | Pure caveman     | 5              | 8.2         | 42.445             | 1.0                   | 0.0           |
| simple_status           | concise_english | Concise English  | 5              | 12.2        | 14.148             | 1.0                   | 0.0           |
| simple_status           | soft_caveman    | Somewhat caveman | 5              | 12.2        | 14.148             | 1.0                   | 0.0           |
| simple_status           | regular_output  | Verbose regular  | 5              | 14.2        | 0.0                | 1.0                   | 0.0           |
| test_result             | super_caveman   | Super caveman    | 5              | 7.6         | 50.816             | 1.0                   | 1.0           |
| test_result             | pure_caveman    | Pure caveman     | 5              | 8.2         | 47.704             | 1.0                   | 0.0           |
| test_result             | concise_english | Concise English  | 5              | 11.8        | 23.896             | 1.0                   | 0.0           |
| test_result             | soft_caveman    | Somewhat caveman | 5              | 12.6        | 18.232             | 1.0                   | 0.0           |
| test_result             | regular_output  | Verbose regular  | 5              | 15.6        | 0.0                | 1.0                   | 0.0           |
| tool_update             | super_caveman   | Super caveman    | 5              | 7.6         | 46.366             | 1.0                   | 1.0           |
| tool_update             | pure_caveman    | Pure caveman     | 5              | 7.8         | 45.116             | 1.0                   | 0.0           |
| tool_update             | concise_english | Concise English  | 5              | 12.2        | 14.178             | 1.0                   | 0.0           |
| tool_update             | soft_caveman    | Somewhat caveman | 5              | 12.2        | 14.178             | 1.0                   | 0.0           |
| tool_update             | regular_output  | Verbose regular  | 5              | 14.2        | 0.0                | 1.0                   | 0.0           |

## Main figures

- `01_mean_tokens_by_protocol.png`
- `02_token_reduction_by_protocol.png`
- `03_tokens_vs_task_state_score.png`
- `04_followup_rate_by_protocol.png`
- `05_tokens_by_category_heatmap.png`
- `06_ambiguity_by_protocol.png`

## Appendix figures

- `a01_total_tokens.png`
- `a02_token_distribution.png`
- `a03_tokens_by_scenario.png`

## Table images

- `01_main_results_table.png`
- `02_category_results_table.png`
