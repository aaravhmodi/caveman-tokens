# Caveman Tokens: Finding the Minimum Viable Language for Coding Agents

## TL;DR

Coding agents often spend output tokens on conversational scaffolding rather than task state. This repo now treats the project as two experiments:

1. An **exploratory hand-written protocol benchmark** over 45 scenarios.
2. An **optional live-model benchmark** that should be run before making strong claims about real model behavior.

In the manual benchmark, **Super Caveman** averages **7.0 output tokens** versus **16.7** for verbose regular output, a **57.2% reduction**, but it has a **100% estimated follow-up rate** because the replies are too ambiguous. **Pure Caveman** averages **8.1 tokens**, saves **51.7%**, and lowers estimated follow-up risk to **11.1%**. The serious conclusion is not "agents should talk like cavemen"; it is that coding agents may benefit from a minimum viable status protocol that preserves action, blocker, evidence, and risk without conversational filler.

I also ran the live-model version on three OpenAI models: **gpt-4.1-nano**, **gpt-4.1-mini**, and **gpt-4o-mini**. Across **2,025 total model responses**, Super Caveman and Pure Caveman reduced output tokens substantially on every model.

## 1. The Problem: AI Talks Too Much

Many coding-agent messages are not explanations. They are status packets:

- what the agent is doing
- what input is missing
- what evidence exists
- what risk remains
- what changed

Full English is often useful, but not always necessary. The caveman metaphor is a deliberately silly way to ask a serious systems-design question:

**What is the minimum viable language for an AI coding agent?**

The hook is caveman speech. The research question is protocol compression.

## 2. Four Stages, Plus One Stress Test

The benchmark uses five protocol styles:

| Protocol | Example | Role |
| --- | --- | --- |
| Super caveman | `do README. test.` | Lowest-token stress test |
| Pure caveman | `update README. run tests.` | Primitive but mostly meaningful |
| Somewhat caveman | `me: update README; evidence: report test result.` | Terse structured language |
| Concise English | `Action: update README; Evidence: report test result.` | Compact professional baseline |
| Verbose regular | `I will update README. The evidence is that report test result.` | Verbose conversational baseline |

The baseline is intentionally described as **verbose regular output**, not "normal best possible assistant output." This matters because some gains come from removing padding, not specifically from caveman grammar.

## 3. Benchmark Design

The hand-written benchmark now contains **45 scenarios**, with **five scenarios per category**:

- simple status
- tool update
- blocker
- clarification
- test result
- code explanation
- risk disclosure
- final summary
- educational explanation

Each scenario is represented as task-state slots:

```text
action
blocker
evidence
risk
answer
detail
```

This replaces the earlier literal keyword-matching metric. The old metric could unfairly punish detailed responses for using synonyms. The new score asks whether required slots are retained.

## 4. Metrics

### Token Count

Output tokens are counted with:

```python
encoding = tiktoken.get_encoding("o200k_base")
tokens = len(encoding.encode(response))
```

### Token Reduction

For each scenario:

```text
reduction = (1 - protocol_tokens / verbose_regular_tokens) * 100
```

### Task-State Score

```text
task_state_score = retained_required_slots / required_slots
```

This is still a proxy. It is better than exact keyword matching, but it is not a human evaluation.

### Ambiguity And Follow-Up Risk

Each response gets a 1-5 ambiguity score. A follow-up is marked likely when:

```text
task_state_score < 0.85 or ambiguity_score <= 3
```

This captures the main failure mode of extreme brevity: a response may technically contain a slot, but still be too compressed to be useful.

## 5. Main Results

![Mean tokens by protocol](../outputs/figures/01_mean_tokens_by_protocol.png)

| Protocol | Mean tokens | Reduction | Task-state score | Ambiguity | Follow-up rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Super caveman | 7.0 | 57.2% | 0.963 | 2.9 | 1.000 |
| Pure caveman | 8.1 | 51.7% | 0.963 | 3.9 | 0.111 |
| Concise English | 12.5 | 25.5% | 1.000 | 5.0 | 0.000 |
| Somewhat caveman | 12.7 | 24.3% | 1.000 | 5.0 | 0.000 |
| Verbose regular | 16.7 | 0.0% | 1.000 | 5.0 | 0.000 |

![Main results table](../outputs/tables/01_main_results_table.png)

The headline result is no longer just "shorter text uses fewer tokens." The more interesting result is the trade-off:

- Super Caveman is the lower bound: very short, but too ambiguous.
- Pure Caveman is still much shorter and less fragile.
- Somewhat Caveman and Concise English preserve all slots, but save fewer tokens.

## 6. The Minimum Language Frontier

![Token reduction by protocol](../outputs/figures/02_token_reduction_by_protocol.png)

Super Caveman saves the most tokens, but that is not the recommended operating point. It is the "Token Stone Age" condition: useful as a lower-bound stress test.

![Tokens versus task-state score](../outputs/figures/03_tokens_vs_task_state_score.png)

The frontier plot is the most important figure. A good protocol should move left without moving down: fewer tokens at the same task-state quality.

![Follow-up rate by protocol](../outputs/figures/04_followup_rate_by_protocol.png)

This plot is the caveat. If a response saves 10 tokens but causes a 100-token clarification turn, it did not actually save the conversation. The live-model benchmark should measure real follow-up turns directly.

![Ambiguity by protocol](../outputs/figures/06_ambiguity_by_protocol.png)

Ambiguity is where Super Caveman breaks. It often retains a coarse slot, but not enough detail to be operationally comfortable.

## 7. Category Results

![Tokens by category heatmap](../outputs/figures/05_tokens_by_category_heatmap.png)

![Category table](../outputs/tables/02_category_results_table.png)

The expanded category set makes the article less dependent on one-off examples. It still should not be treated as broad evidence about all coding-agent communication, but it is stronger than the original 12-scenario version.

## 8. What This Proves, And What It Does Not

This benchmark supports a modest claim:

**Hand-written compressed agent protocols can preserve task-state slots while using substantially fewer output tokens than verbose regular output.**

It does **not** prove:

- live models will follow the protocols consistently
- users will prefer the compressed styles
- caveman language preserves quality in general
- category-level results generalize beyond this small corpus

The current benchmark is exploratory. The serious article should say that plainly.

## 9. The Live-Model Experiment

The repo includes `analysis/run_live_model_experiment.py`, which runs the same scenario bank through real models under matched instructions:

- Super Caveman
- Pure Caveman
- Somewhat Caveman
- Concise English
- Verbose regular

This experiment was run on three OpenAI models:

- `gpt-4.1-nano`
- `gpt-4.1-mini`
- `gpt-4o-mini`

Each model used:

```text
45 scenarios x 5 protocols x 3 runs = 675 responses
```

Across all three models:

```text
3 models x 675 responses = 2,025 responses
```

### Live Model Results

![Live model output tokens by protocol](../outputs/figures/07_live_mean_tokens_by_protocol.png)

![Live model token reduction by protocol](../outputs/figures/08_live_token_reduction_by_protocol.png)

![Live model protocol heatmap](../outputs/figures/10_live_model_protocol_heatmap.png)

![Live model results table](../outputs/tables/03_live_model_results_table.png)

| Model | Protocol | Mean tokens | Reduction vs verbose |
| --- | --- | ---: | ---: |
| gpt-4.1-nano | Super Caveman | 6.3 | 81.9% |
| gpt-4.1-nano | Pure Caveman | 11.5 | 68.5% |
| gpt-4.1-nano | Somewhat Caveman | 27.0 | 21.5% |
| gpt-4.1-nano | Concise English | 27.8 | 27.2% |
| gpt-4.1-nano | Verbose regular | 46.1 | 0.0% |
| gpt-4.1-mini | Super Caveman | 10.8 | 72.9% |
| gpt-4.1-mini | Pure Caveman | 19.4 | 47.5% |
| gpt-4.1-mini | Somewhat Caveman | 26.3 | 26.5% |
| gpt-4.1-mini | Concise English | 52.8 | -36.8% |
| gpt-4.1-mini | Verbose regular | 52.9 | 0.0% |
| gpt-4o-mini | Super Caveman | 10.2 | 83.9% |
| gpt-4o-mini | Pure Caveman | 23.6 | 62.6% |
| gpt-4o-mini | Somewhat Caveman | 27.8 | 55.6% |
| gpt-4o-mini | Concise English | 52.7 | 19.2% |
| gpt-4o-mini | Verbose regular | 78.5 | 0.0% |

The cross-model trend is clear: Super Caveman and Pure Caveman reduce tokens on all three models. Somewhat Caveman is more model-sensitive. It gives a large reduction on `gpt-4o-mini`, but only modest reductions on `gpt-4.1-nano` and `gpt-4.1-mini`.

The surprising result is `gpt-4.1-mini` under Concise English: it produced slightly more tokens than verbose regular on average. That is a useful reminder that instruction labels do not guarantee shorter generations; model compliance and interpretation matter.

The next step is to score these live outputs for:

- task-state retention
- ambiguity
- follow-up likelihood
- factual or risk information dropped

That would turn the live benchmark from a strong token-reduction result into a stronger quality-preservation result.

## 10. What To Cut From The Main Article

The old draft had too many figures and a tokenizer latency section. Those measurements are reproducible, but they distract from the actual question. The main Medium article should keep roughly six figures:

1. Mean output tokens by protocol
2. Token reduction by protocol
3. Tokens versus task-state score
4. Follow-up risk by protocol
5. Tokens by category
6. One central results table

Tokenizer latency, memory, histograms, and raw per-scenario plots belong in an appendix or the repo.

## 11. Conclusion

Caveman Tokens works best as a memorable framing for a real agent-UX question:

**How little language does a coding agent need to communicate useful state?**

Super Caveman is funny and useful as the lower-bound failure mode. Pure Caveman shows large token reductions with less ambiguity. The likely product direction is not caveman roleplay, but a structured minimum viable status protocol:

```text
ACTION: edit README
NEXT: run tests
EVIDENCE: report result
RISK: edge cases remain
```

That is the serious destination hiding inside the joke.

## References

- Aarav Modi, "FastBPE: Can We Make Tokenization Faster Without Changing the Tokens?", Medium, 2026. https://medium.com/@aaravmodi20/fastbpe-can-we-make-tokenization-faster-without-changing-the-tokens-7e2d644b1152
- Neel Nanda, "Highly Opinionated Advice on How to Write ML Papers", AI Alignment Forum, 2025. https://www.alignmentforum.org/posts/eJGptPbbFPZGLpjsp/highly-opinionated-advice-on-how-to-write-ml-papers
- OpenAI `tiktoken` README. https://github.com/openai/tiktoken/blob/main/README.md
