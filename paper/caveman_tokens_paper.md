# Caveman Tokens: Can We Make Agent Communication Shorter Without Losing the State?

## TL;DR

Coding agents often spend tokens on conversational scaffolding rather than task state. I benchmarked four assistant response protocols across 12 agent scenarios: **pure caveman**, **somewhat caveman**, **concise English**, and **regular output**. Using `tiktoken` with `o200k_base`, pure caveman averaged **7.9 output tokens** per turn versus **22.9** for regular output, a **65.7% reduction**. Somewhat caveman averaged **9.1 tokens**, saved **60.3%**, and preserved all tracked task-state keywords in this proxy benchmark. The strongest result is not that agents should literally talk like cavemen; it is that agent status updates can be treated as a measurable compression problem.

## Abstract

LLM agent interfaces usually optimize for helpfulness, politeness, and legibility, but not for output-token efficiency. This matters because coding agents produce many low-information status turns: acknowledgements, blockers, current-action updates, test reports, and short summaries. We introduce a small benchmark for **response protocol compression**, comparing five styles that represent increasing levels of grammatical fullness. The newest condition, **super caveman**, is an intentional lower-bound stress test: say almost nothing and see what breaks. Inspired by tokenizer benchmark methodology, we evaluate multiple text domains, report token counts, compression ratios, keyword-retention proxies, tokenizer latency, throughput, and memory. Super caveman responses reduce mean output tokens by **77.8%** relative to regular assistant output, but keyword coverage falls to **0.572**. Somewhat caveman responses reduce output tokens by **60.3%** while achieving **1.00 keyword coverage** on tracked task-state terms. Overall, the useful design target is a terse structured protocol that preserves action, blocker, evidence, and risk fields, not arbitrary minimum-length replies.

## 1. Motivation

When people discuss reducing LLM usage, they usually focus on model choice, context truncation, prompt compression, caching, retrieval quality, or batching. But there is a smaller and more local question:

**Can the assistant's own output language be compressed without losing the operational state the user needs?**

This is especially relevant for coding agents. A long explanatory response is valuable when the user needs reasoning or a postmortem. But many turns are not like that. They are closer to a protocol message:

- I started the task.
- I need a missing input.
- I fixed the issue.
- Tests passed.
- There is remaining risk.

Natural English carries these states clearly, but often with extra glue. For example:

```text
I will update the README, run the test suite, and then report what changed and whether anything failed.
```

The same state can be compressed:

```text
me update README, then run tests.
```

The question is not whether the compressed version is pretty. The question is whether it preserves the useful bits. That makes this a measurement problem, not just a style preference.

## 2. Related Framing

This project borrows its benchmark framing from technical tokenizer write-ups such as Aarav Modi's FastBPE post: define a common interface, measure multiple metrics, test across domains, and separate the main optimization target from correctness constraints. In FastBPE, the hard constraint is exact token-ID compatibility: a faster tokenizer is only useful as a drop-in replacement if it emits the same token IDs. In this project, the equivalent constraint is weaker and messier: a shorter response is only useful if it preserves enough task state for the user to continue.

The comparison is not exact. Token IDs can be compared with `candidate_ids == reference_ids`. Response utility cannot be reduced to a single exact equality check. I therefore use keyword coverage as a simple proxy, and explicitly treat it as incomplete.

## 3. Response Protocols

The benchmark compares five protocols:

| Style | Example | Intended role |
| --- | --- | --- |
| Super caveman | `do README. test.` | Lower-bound stress test: minimum possible status |
| Pure caveman | `me edit README. me test.` | Maximum compression while retaining rough meaning |
| Somewhat caveman | `me update README, then run tests.` | Terse protocol with light grammar |
| Concise English | `I'll update the README and run the tests.` | Normal short English |
| Regular output | `I will update the README, run the test suite, and then report what changed and whether anything failed.` | Baseline helpful assistant prose |

You can think of each style as an adapter with the same logical input and a different response surface:

```python
class ResponseStyleAdapter:
    name: str

    def respond(self, scenario: Scenario) -> str:
        ...
```

The benchmark does not call live models. The responses are hand-written so the experiment isolates the effect of response protocol length rather than model variance.

## 4. Benchmark Corpus

The benchmark contains 12 scenarios across varied agent-message domains:

| Category | Example scenario |
| --- | --- |
| coding workflow | acknowledge task, state next action |
| blocker | missing production deployment information |
| confirmation | confirm an import fix |
| error explanation | explain a TypeScript build error |
| clarification | ask what "make it better" means |
| risk | report that correctness is not guaranteed |
| summary | summarize parser/test/API changes |
| math | report a token-reduction calculation |
| code | provide a minimal Python empty-string check |
| edge case | mention unicode/tokenizer handling |
| long context | describe how to scan before editing |

This is intentionally closer to a tokenizer benchmark than a single cherry-picked example. Different text domains have different punctuation, code symbols, numbers, and phrase structures, so a communication-compression benchmark should not rely on one response type.

## 5. Metrics

### 5.1 Token Count

Token count is measured with:

```python
tokens = len(encoding.encode(response))
```

where:

```python
encoding = tiktoken.get_encoding("o200k_base")
```

### 5.2 Reduction Versus Regular Output

For each scenario and style:

```text
token_reduction_pct = (1 - style_tokens / regular_tokens) * 100
```

This is computed per scenario and then averaged across scenarios.

### 5.3 Keyword Coverage Proxy

Each scenario has a small set of task-state keywords. For example, a blocker response should preserve concepts like `target`, `access`, and `command`.

```text
keyword_coverage = matched_keywords / required_keywords
```

This is deliberately stricter in some ways and weaker in others. It can miss synonyms, but it catches obvious deletion of task-state concepts.

### 5.4 Tokenizer Latency

Per-response latency is measured by encoding each response 200 times:

```text
latency_ms = (end_time_ns - start_time_ns) / 1,000,000
```

The benchmark records mean, p50, p95, and p99 latency.

### 5.5 Throughput

Batch throughput repeats each group of responses 250 times and measures:

```text
MB/s = bytes_processed / 1,000,000 / runtime_seconds
tokens/s = tokens_generated / runtime_seconds
docs/s = documents_encoded / runtime_seconds
```

These metrics answer different questions. MB/s is cleaner for raw text processing. Tokens/s depends on token density. Docs/s matters for many tiny agent messages.

### 5.6 Memory

Peak traced memory is measured with Python `tracemalloc` during batch encoding:

```text
peak_memory_bytes = max_traced_memory_during_encode
```

This is not total process RSS. It is a lightweight Python-level measurement that is still useful for comparing benchmark variants.

## 6. Experimental Setup

| Setting | Value |
| --- | --- |
| Platform | Windows, local workspace |
| Python | 3.11.9 |
| Tokenizer | `tiktoken` |
| Encoding | `o200k_base` |
| Scenarios | 12 |
| Response styles | 5 |
| Response documents | 60 |
| Latency repeats | 200 per response |
| Throughput trials | 7 |
| Throughput repeat factor | 250 |
| Disk I/O in timed loop | No |

The benchmark focuses on encoding already-constructed response strings. It does not include model generation time, network latency, UI rendering, or disk loading.

## 7. Token Count Results

![Mean tokens by style](../outputs/figures/01_mean_tokens_by_style.png)

| Style | Mean tokens | Median tokens | Total tokens | Mean reduction vs regular | Keyword coverage |
| --- | ---: | ---: | ---: | ---: | ---: |
| Super caveman | 5.1 | 5.0 | 61 | 77.8% | 0.572 |
| Pure caveman | 7.9 | 7.0 | 95 | 65.7% | 0.814 |
| Somewhat caveman | 9.1 | 8.5 | 109 | 60.3% | 1.000 |
| Concise English | 10.4 | 10.5 | 125 | 54.6% | 1.000 |
| Regular output | 22.9 | 22.5 | 275 | 0.0% | 0.792 |

![Style summary table](../outputs/tables/01_style_summary_table.png)

The main result is large and stable across styles: the compressed protocols cut output tokens by roughly half or more. Super caveman is shortest, but it is deliberately too primitive. Somewhat caveman is the best balanced style in this proxy benchmark.

![Total tokens by style](../outputs/figures/02_total_tokens_by_style.png)

Across only 12 turns, super caveman saves 214 output tokens relative to regular output. Pure caveman saves 180, and somewhat caveman saves 166. In a real agent loop with hundreds or thousands of small status messages, this style choice could become a meaningful output-token multiplier.

![Token reduction by style](../outputs/figures/03_savings_by_style.png)

The style ladder is monotonic: more conventional grammar uses more tokens. The gap between somewhat caveman and concise English is small; the gap between concise English and regular output is large.

## 8. Correctness Proxy: State Retention

![Keyword coverage by style](../outputs/figures/04_keyword_coverage_by_style.png)

The keyword coverage result is the main warning against pure minimization. Super caveman is the hook, but also the failure mode: it gets the lowest token counts by deleting information. A response can be short while failing to explicitly mention the required axis of clarification, the missing deployment input, or the numeric interpretation of a result.

![Token/coverage frontier](../outputs/figures/05_tokens_vs_coverage_style_frontier.png)

Somewhat caveman is the strongest point under this benchmark's simple metric: it is far shorter than regular output but retains all tracked keywords. Super caveman defines the lower frontier of brevity, not the recommended protocol.

![Per-turn token/coverage points](../outputs/figures/06_tokens_vs_coverage_points.png)

The per-turn scatter plot shows that compression should be function-sensitive. Confirmations and code snippets tolerate extreme brevity. Blockers, risks, and clarifying questions need enough explicit structure to avoid extra back-and-forth.

## 9. Domain Sensitivity

![Tokens by scenario](../outputs/figures/07_tokens_by_scenario.png)

Token savings appear across every scenario, not just the easiest examples.

![Token heatmap](../outputs/figures/08_token_heatmap.png)

The heatmap makes the ladder visible: regular output is consistently the highest-token column, while compressed styles stay low.

![Tokens by category](../outputs/figures/09_tokens_by_category.png)

![Category token heatmap](../outputs/figures/24_category_token_heatmap.png)

![Category summary table](../outputs/tables/02_category_summary_table.png)

Category-level behavior matters. Math and clarification responses punish overcompression more than confirmation responses. Code snippets compress well because the payload is already symbolic and compact.

## 10. Tokenizer Performance Results

The benchmark also measures tokenization performance. These numbers should not be overinterpreted because the documents are tiny, but they show useful system effects.

| Style | MB/s | Tokens/s | Docs/s | Peak traced memory |
| --- | ---: | ---: | ---: | ---: |
| Super caveman | 1.599 | 518,972 | 102,093 | 571,076 bytes |
| Pure caveman | 2.012 | 587,999 | 74,274 | 800,008 bytes |
| Somewhat caveman | 2.645 | 664,396 | 73,144 | 947,008 bytes |
| Concise English | 2.914 | 667,202 | 64,051 | 1,098,015 bytes |
| Regular output | 3.851 | 798,688 | 34,852 | 2,329,008 bytes |

![Tokenizer performance summary table](../outputs/tables/03_performance_summary_table.png)

![Mean latency by style](../outputs/figures/18_latency_mean_by_style.png)

![Latency percentiles by style](../outputs/figures/19_latency_percentiles_by_style.png)

![Tokenizer latency summary table](../outputs/tables/04_latency_summary_table.png)

Latency is tiny for all styles, but longer outputs generally take longer per document. Percentiles are included because averages hide tail behavior, even in small preprocessing tasks.

![MB/s throughput by style](../outputs/figures/20_throughput_mbs_by_style.png)

Regular output has the highest MB/s. This is not a contradiction. Longer strings amortize fixed per-call overhead better, so MB/s can improve even while the system processes fewer documents.

![Tokens/s by style](../outputs/figures/21_throughput_tokens_by_style.png)

Tokens/s has the same caveat as in tokenizer benchmarks: it depends on how many tokens the text produces. A high tokens/s number does not mean fewer model-visible tokens.

![Peak memory by style](../outputs/figures/22_peak_memory_by_style.png)

Pure caveman has the lowest traced peak memory because the encoded outputs are shorter. Regular output uses the most memory in this benchmark.

![Throughput by category](../outputs/figures/23_throughput_mbs_by_category.png)

The throughput-by-category plot is a reminder that text distribution matters. Punctuation-heavy, code-heavy, and prose-heavy strings do not behave identically.

![Length versus latency](../outputs/figures/25_length_vs_latency.png)

![Throughput-memory tradeoff](../outputs/figures/26_throughput_memory_tradeoff.png)

The practical lesson is that output compression does not automatically maximize every tokenizer-performance metric. It reduces generated tokens and memory footprint, while raw MB/s can favor longer strings because of overhead amortization.

## 11. Additional Diagnostic Figures

The script also generates:

- `10_token_distribution_boxplot.png`
- `11_cumulative_tokens.png`
- `12_chars_vs_tokens.png`
- `13_chars_per_token_by_style.png`
- `14_tokens_saved_by_scenario.png`
- `15_token_histogram.png`
- `16_response_prompt_ratio.png`
- `17_compression_ratio.png`

These are not all needed in the final post, but they are useful while deciding which figures tell the clearest story.

## 12. What This Proves So Far

The current benchmark supports three claims:

First, agent status messages are compressible. Super caveman cuts mean output tokens from 22.9 to 5.1, and pure caveman cuts them to 7.9.

Second, maximum compression is not automatically the best design point. Somewhat caveman uses 4.0 more tokens per turn than super caveman, but preserves all tracked keywords.

Third, response style should be evaluated across multiple message categories. A style that works for confirmations may be too ambiguous for blockers, risk reports, or clarifying questions.

## 13. Limitations

This benchmark is still small. The responses are hand-written rather than generated by live models. Keyword coverage is a rough proxy for utility, not a human evaluation. The regular-output baseline could be made shorter by a different author. The tokenizer benchmark measures only `tiktoken` on already-constructed strings, not generation time. Peak memory is measured with `tracemalloc`, not total process memory.

Most importantly, user preference is not measured. A response protocol can be token-efficient and still be disliked. A production evaluation should measure tokens at fixed task success and fixed user satisfaction.

## 14. Next Experiments

The next benchmark should add live model outputs under matched instructions:

- respond normally
- respond concisely
- respond in somewhat caveman style
- respond in super caveman style
- respond in pure caveman style
- respond under a strict output-token budget

For each model, measure:

- output tokens
- task success
- clarification rate
- user-rated annoyance
- user-rated trust
- latency
- whether the response preserved action, blocker, evidence, and risk slots

The important metric is not raw brevity. It is **tokens used at the same level of task success**.

## 15. Conclusion

Caveman Tokens reframes assistant verbosity as a compression benchmark. The super caveman condition is the fun hook and the lower-bound stress test: it shows how few tokens a status message can use before meaning starts to fall away. The serious result is that a semi-structured, somewhat caveman protocol can save about 60% of output tokens while preserving tracked task-state concepts in this benchmark. That is enough to justify a larger live-model evaluation.

## References

- Aarav Modi, "FastBPE: Can We Make Tokenization Faster Without Changing the Tokens?", Medium, 2026. https://medium.com/@aaravmodi20/fastbpe-can-we-make-tokenization-faster-without-changing-the-tokens-7e2d644b1152
- Neel Nanda, "Highly Opinionated Advice on How to Write ML Papers", AI Alignment Forum, 2025. https://www.alignmentforum.org/posts/eJGptPbbFPZGLpjsp/highly-opinionated-advice-on-how-to-write-ml-papers
- OpenAI `tiktoken` README. https://github.com/openai/tiktoken/blob/main/README.md
- TokenizerBench project description. https://pypi.org/project/tokenizerbench/
