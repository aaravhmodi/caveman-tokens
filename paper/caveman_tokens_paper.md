# Caveman Tokens: Measuring Token-Minimal Assistant Communication

## TL;DR

Assistant outputs can be aggressively compressed without always losing task utility. In a small controlled benchmark of common coding-agent turns, a deliberately terse "caveman" style averaged **7.9 output tokens** per turn versus **28.8** for a verbose default style, a **72.0% reduction**. An even shorter acknowledgement-only style averaged **1.9 tokens** and saved **93.3%**, but lost most explicit task-state coverage. The useful result is not "all agents should talk like this"; it is that there is probably a real, measurable communication layer between full English status updates and silent execution.

## Abstract

Coding agents spend many output tokens on conversational glue: acknowledgements, transition sentences, soft hedges, and restatements of intent. We study a deliberately compressed response protocol, nicknamed **Caveman**, where routine agent messages use short constructions such as "me test", "need target", and "fixed". We compare five response styles across eight common assistant turns using OpenAI's `tiktoken` BPE tokenizer as the measurement instrument. Caveman reduces mean output tokens by 72.0% relative to a verbose default while preserving more task-state information than acknowledgement-only replies. However, a slightly more grammatical "Codex brief" style uses nearly the same number of tokens while scoring much higher on a simple keyword-coverage proxy. We conclude that token-minimal assistant communication is promising, but the strongest version is probably not parody caveman English; it is a controlled terse protocol that preserves action, blocker, evidence, and risk fields.

## 1. Introduction

Long assistant messages are often useful when the user needs reasoning, explanation, or auditability. They are wasteful when the user only needs state: what the agent is doing, what it needs, what changed, or whether tests passed. This distinction matters for coding agents because their work loops contain many low-information turns. A full sentence like "I will inspect the failing test output and trace the related code path" may be perfectly clear, but in many contexts "reading tests; tracing failure" carries the same operational content.

The idea tested here is intentionally weird: make the assistant talk in a compact "caveman" dialect. Examples:

- `me edit README. me test.`
- `me need target, key, command.`
- `no promise. test pass. edge risk.`

The scientific question is not whether this is aesthetically good. The question is whether a token-minimal protocol can preserve enough state information to be useful, and where the compression starts destroying clarity.

This write-up follows the paper-writing advice in Neel Nanda's "Highly Opinionated Advice on How to Write ML Papers": compress the work into a small number of claims, support them with concrete evidence, and keep the narrative simple rather than fancy. The tokenizer measurement uses `tiktoken`, described by OpenAI as a fast BPE tokenizer for OpenAI models.

## 2. Claims

**Claim 1: Routine agent updates are highly compressible.** In this benchmark, Caveman uses 63 total output tokens across eight turns, compared with 230 for verbose default.

**Claim 2: Maximum brevity is not the best operating point.** Ultra-short responses like `k`, `done`, and `no` minimize tokens but often fail to say what action happened, what evidence exists, or what information is missing.

**Claim 3: The likely productizable version is structured terseness, not roleplay.** "Codex brief" and "Caveman" have similar token counts, but Codex brief preserves much more explicit task-state coverage in this proxy benchmark.

## 3. Method

We constructed eight common coding-agent scenarios:

- acknowledge a requested task
- report a blocker caused by missing deployment information
- confirm a fix
- explain a build error
- state current action
- ask a clarifying question
- report a limitation
- summarize a change

For each scenario, we wrote five candidate assistant responses:

- **Verbose default:** normal helpful assistant prose
- **Concise plain:** short grammatical English
- **Codex brief:** terse engineering status
- **Caveman:** compressed caveman-style English
- **Ultra ack:** acknowledgement-only or near-acknowledgement-only response

We counted output tokens with `tiktoken.get_encoding("o200k_base")`. We also computed a lightweight **keyword coverage proxy**: for each scenario, we listed key concepts a useful response should contain and measured what fraction appeared in the response. This is not a semantic evaluation. It is a cheap sanity check for whether compression has erased obvious task-state information.

## 4. Results

![Mean output tokens by style](../outputs/figures/mean_tokens_by_style.png)

| Style | Mean tokens | Total tokens | Mean savings vs verbose | Mean keyword coverage |
| --- | ---: | ---: | ---: | ---: |
| Ultra ack | 1.9 | 15 | 93.3% | 0.13 |
| Caveman | 7.9 | 63 | 72.0% | 0.35 |
| Codex brief | 8.4 | 67 | 70.5% | 0.85 |
| Concise plain | 12.0 | 96 | 57.6% | 0.85 |
| Verbose default | 28.8 | 230 | 0.0% | 0.75 |

![Savings by style](../outputs/figures/savings_by_style.png)

The central result is straightforward: compression works. Caveman replies cut output tokens by roughly 72% relative to verbose default. Acknowledgement-only replies cut even more, but lose substantially more explicit task-state information.

![Tokens versus coverage](../outputs/figures/tokens_vs_coverage.png)

The more interesting result is that Caveman is not the Pareto winner under this crude coverage metric. Codex brief uses only 0.5 more tokens per turn on average than Caveman, but has much higher keyword coverage. For example, `Need prod target/access/command.` is short, but it preserves the three missing inputs. `me no get` is cheaper, but underspecified.

![Tokens by scenario](../outputs/figures/tokens_by_scenario.png)

Per-scenario results show the same pattern: token savings are available almost everywhere, but the acceptable compression level depends on the conversational function. Confirmations can be extremely short. Blockers and limitations need enough detail to prevent user confusion.

## 5. Practical Protocol

A useful token-minimal agent style should probably have a small grammar:

- **Action:** `me read tests`, `me patch parser`, `me run typecheck`
- **Blocker:** `need target/access/command`
- **Evidence:** `test pass`, `typecheck fail`, `build ok`
- **Risk:** `edge risk`, `not verified`, `no guarantee`
- **Done:** `fixed`, `done`, `shipped`

The protocol should avoid fake brevity. `k` is short, but often unhelpful. `me need target/access/command` uses a few more tokens and prevents an entire clarification loop.

## 6. Limitations

This is a toy benchmark, not a live model evaluation. The responses were hand-written rather than sampled from multiple models, so the result measures protocol compression rather than model behavior. The keyword-coverage metric is shallow and can miss synonyms or reward awkward keyword stuffing. We used one tokenizer, `o200k_base`; other providers' native tokenizers may count the same strings differently. Finally, user preference is not measured here. Some users may find Caveman funny and efficient; others may find it unserious or annoying.

## 7. Next Experiments

The next version should evaluate live model outputs under matched instructions:

- default assistant style
- "be concise" instruction
- strict token budget instruction
- structured terse protocol
- caveman dialect

For each model, measure output tokens, task success, clarification rate, user-rated annoyance, and error rate. The key comparison should be token usage at fixed task success, not just raw brevity.

## 8. Conclusion

The Caveman idea is valuable because it makes token waste visible. The strongest finding is not that agents should literally say `me do`; it is that routine agent communication can be compressed by around 70% in a small benchmark. The best practical target is likely a terse, structured status language: short enough to save tokens, explicit enough to preserve action, blocker, evidence, and risk.

## References

- Neel Nanda, "Highly Opinionated Advice on How to Write ML Papers", AI Alignment Forum, 2025. https://www.alignmentforum.org/posts/eJGptPbbFPZGLpjsp/highly-opinionated-advice-on-how-to-write-ml-papers
- OpenAI `tiktoken` README. https://github.com/openai/tiktoken/blob/main/README.md
