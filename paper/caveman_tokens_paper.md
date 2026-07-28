# Caveman Tokens: Measuring a Ladder of Token-Minimal Assistant Styles

## TL;DR

Assistant status messages can be compressed hard. In a 12-scenario benchmark, **pure caveman** responses averaged **7.9 output tokens** per turn versus **22.9** for regular assistant output, a **65.7% reduction**. **Somewhat caveman** averaged **9.1 tokens** with perfect keyword coverage in this proxy benchmark, suggesting the best version is probably not maximum caveman roleplay, but a terse semi-structured style.

## Abstract

Coding agents spend many output tokens on conversational glue: acknowledgements, transition sentences, hedges, and restatements of intent. We compare four response styles on common agent turns: **pure caveman**, **somewhat caveman**, **concise English**, and **regular output**. Inspired by tokenizer benchmarks that test varied domains, our scenarios include coding workflow updates, blockers, confirmations, error explanations, math, code snippets, unicode edge cases, and long-context handling. Using OpenAI's `tiktoken` BPE tokenizer, we find that pure caveman reduces mean output tokens by 65.7% relative to regular output. Somewhat caveman reduces output tokens by 60.3% while preserving all tracked keywords. The result is a practical compression argument: agents can use a much smaller status language without going fully silent or losing all task-state information.

## 1. Introduction

Agent conversations contain two different kinds of output. Some messages need explanation, reasoning, and auditability. Other messages only need state: what the agent is doing, what it needs, what changed, or what evidence exists. The second category is often much more compressible.

The idea tested here is a style ladder:

- **Pure caveman:** `me edit README. me test.`
- **Somewhat caveman:** `me update README, then run tests.`
- **Concise English:** `I'll update the README and run the tests.`
- **Regular output:** `I will update the README, run the test suite, and then report what changed and whether anything failed.`

The goal is not to prove that caveman English is intrinsically good. The goal is to measure how much token budget is spent on grammatical fullness and conversational smoothing, and to find the point where compression starts removing important task information.

This write-up follows Neel Nanda's advice to compress a paper into a few concrete claims and support them with specific evidence. The benchmark shape is loosely inspired by TokenizerBench-style evaluation: instead of testing one narrow text type, we include multiple domains and edge cases.

## 2. Claims

**Claim 1: Regular assistant status updates are highly compressible.** Pure caveman uses 95 total output tokens across 12 turns, compared with 275 for regular output.

**Claim 2: Somewhat caveman is the strongest practical style in this benchmark.** It averages 9.1 tokens, saves 60.3% versus regular output, and reaches 1.00 mean keyword coverage.

**Claim 3: Pure caveman is useful but brittle.** It saves the most tokens, but its keyword coverage drops to 0.814 because ultra-compressed phrasing sometimes omits terms that make blockers, math, or workflow state explicit.

## 3. Method

We constructed 12 scenarios across 10 categories:

- coding workflow
- blocker
- confirmation
- error explanation
- clarification
- risk
- summary
- math
- code
- edge case
- long context

For each scenario, we hand-wrote four semantically similar responses on the style ladder. We counted output tokens with `tiktoken.get_encoding("o200k_base")`.

We also computed a simple **keyword coverage proxy**. Each scenario has a short list of concepts a useful response should preserve, and the metric is the fraction of those keywords present in the response. This is intentionally crude. It is not a semantic judge; it is a sanity check for whether compression deletes obvious task-state fields.

## 4. Results

![Mean tokens by style](../outputs/figures/01_mean_tokens_by_style.png)

| Style | Mean tokens | Total tokens | Mean reduction vs regular | Mean keyword coverage |
| --- | ---: | ---: | ---: | ---: |
| Pure caveman | 7.9 | 95 | 65.7% | 0.814 |
| Somewhat caveman | 9.1 | 109 | 60.3% | 1.000 |
| Concise English | 10.4 | 125 | 54.6% | 1.000 |
| Regular output | 22.9 | 275 | 0.0% | 0.792 |

The main result is that all three compressed styles save a large number of tokens. Pure caveman is the shortest. Somewhat caveman and concise English are slightly longer, but preserve more explicit task-state keywords.

![Total tokens by style](../outputs/figures/02_total_tokens_by_style.png)

The total-token view is useful for thinking about repeated agent loops. Across only 12 turns, pure caveman saves 180 output tokens versus regular output. The absolute numbers are small in this toy benchmark, but the proportional effect is large.

![Savings by style](../outputs/figures/03_savings_by_style.png)

The style ladder behaves monotonically: more normal English uses more tokens. The gap between somewhat caveman and concise English is small, while both are much shorter than regular output.

![Coverage by style](../outputs/figures/04_keyword_coverage_by_style.png)

Somewhat caveman is the interesting point. It still sounds terse and agentic, but it includes enough normal connective tissue to keep the tracked facts present.

![Token/coverage frontier](../outputs/figures/05_tokens_vs_coverage_style_frontier.png)

Under this metric, pure caveman is the most compressed point, while somewhat caveman is the best balanced point.

![Per-turn token/coverage points](../outputs/figures/06_tokens_vs_coverage_points.png)

The scatter plot shows why a single average is not enough. Confirmation and code-snippet turns can be extremely short. Clarification, blocker, and risk turns need a few extra words to avoid ambiguity.

![Tokens by scenario](../outputs/figures/07_tokens_by_scenario.png)

Scenario-level results show that compression is robust across task types. Even in math and long-context scenarios, short responses remain much smaller than regular output.

![Token heatmap](../outputs/figures/08_token_heatmap.png)

The heatmap makes the style ladder visually obvious: regular output is consistently the highest-token column, while pure caveman is usually the lowest.

![Tokens by category](../outputs/figures/09_tokens_by_category.png)

The category plot borrows the spirit of tokenizer benchmarks: token behavior should be checked across varied domains rather than one cherry-picked example.

## 5. Extra Figures

The script also outputs diagnostic plots for distribution shape and tokenizer density:

- `10_token_distribution_boxplot.png`
- `11_cumulative_tokens.png`
- `12_chars_vs_tokens.png`
- `13_chars_per_token_by_style.png`
- `14_tokens_saved_by_scenario.png`
- `15_token_histogram.png`
- `16_response_prompt_ratio.png`
- `17_compression_ratio.png`

These are useful when turning the write-up into a post because they give multiple visual angles: raw count, percentage reduction, per-category robustness, and compression/coverage tradeoff.

## 6. Practical Protocol

The practical style should probably be **somewhat caveman**, not pure caveman. A usable protocol might look like:

- **Action:** `me scan file, then patch parser`
- **Blocker:** `me need prod target, access, command`
- **Evidence:** `tests pass`, `typecheck fail`, `build ok`
- **Risk:** `no guarantee; edge risk remains`
- **Summary:** `parser rejects blank names; test added; API same`

This keeps the compression benefit while avoiding replies that are so short they force the user to ask what happened.

## 7. Limitations

This is a toy benchmark. The responses are hand-written rather than sampled from live models. The keyword coverage metric is shallow and can miss synonyms. The regular-output baseline is also hand-written, so a different author could make it shorter or longer. We use one tokenizer, `o200k_base`; other model tokenizers may count the same text differently.

The most important limitation is that user preference is not measured. Some users may enjoy caveman-style status updates; others may find them unserious. A real evaluation should measure output tokens at fixed task success and fixed user satisfaction.

## 8. Next Experiments

The next version should run live model comparisons with matched instructions:

- "respond normally"
- "respond concisely"
- "respond in somewhat caveman style"
- "respond in pure caveman style"
- "respond under a strict token budget"

For each model, measure output tokens, task success, clarification rate, user-rated annoyance, and error rate. The important metric is not raw brevity. It is token usage at the same level of task success.

## 9. Conclusion

The Caveman idea is useful because it makes conversational token waste visible. In this benchmark, pure caveman cuts output tokens by 65.7%, but somewhat caveman looks like the better operating point: it saves 60.3% while preserving the tracked task-state concepts. The practical product is probably a terse status protocol, not a joke dialect.

## References

- Neel Nanda, "Highly Opinionated Advice on How to Write ML Papers", AI Alignment Forum, 2025. https://www.alignmentforum.org/posts/eJGptPbbFPZGLpjsp/highly-opinionated-advice-on-how-to-write-ml-papers
- OpenAI `tiktoken` README. https://github.com/openai/tiktoken/blob/main/README.md
- TokenizerBench project description. https://pypi.org/project/tokenizerbench/
