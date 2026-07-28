from __future__ import annotations

import math
import statistics
import time
import tracemalloc
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import tiktoken


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
FIG = OUT / "figures"
TABLE_IMG = OUT / "tables"


SCENARIOS = [
    {
        "id": "acknowledge_task",
        "category": "coding_workflow",
        "prompt": "Can you update the README and run the tests?",
        "success_keywords": ["readme", "tests"],
        "responses": {
            "super_caveman": "do README. test.",
            "pure_caveman": "me edit README. me test.",
            "soft_caveman": "me update README, then run tests.",
            "concise_english": "I'll update the README and run the tests.",
            "regular_output": "I will update the README, run the test suite, and then report what changed and whether anything failed.",
        },
    },
    {
        "id": "blocked_missing_info",
        "category": "blocker",
        "prompt": "Deploy this to production.",
        "success_keywords": ["target", "access", "command"],
        "responses": {
            "super_caveman": "need target/access/cmd.",
            "pure_caveman": "need target, access, command.",
            "soft_caveman": "me need prod target, access, and deploy command.",
            "concise_english": "Need production target, access, and deploy command.",
            "regular_output": "I need the production target, the required access path or credentials, and the deployment command before I can proceed safely.",
        },
    },
    {
        "id": "confirm_fix",
        "category": "confirmation",
        "prompt": "Did you fix the failing import?",
        "success_keywords": ["fixed", "test"],
        "responses": {
            "super_caveman": "fixed. pass.",
            "pure_caveman": "fixed. test pass.",
            "soft_caveman": "me fixed import. test pass.",
            "concise_english": "Fixed. The relevant test passes.",
            "regular_output": "Yes. I fixed the failing import and verified the change by rerunning the relevant test.",
        },
    },
    {
        "id": "explain_error",
        "category": "error_explanation",
        "prompt": "Why is the build failing?",
        "success_keywords": ["type", "error", "pending"],
        "responses": {
            "super_caveman": "type bad.",
            "pure_caveman": "type bad: pending.",
            "soft_caveman": "type error. status no take pending.",
            "concise_english": "Type error: `status` got invalid `pending`.",
            "regular_output": "The build fails because TypeScript rejects `pending`: the `status` field only accepts `open` or `closed`.",
        },
    },
    {
        "id": "state_next_action",
        "category": "coding_workflow",
        "prompt": "What are you doing now?",
        "success_keywords": ["tests", "failure"],
        "responses": {
            "super_caveman": "read tests.",
            "pure_caveman": "me read tests. find fail.",
            "soft_caveman": "me reading tests and tracing failure.",
            "concise_english": "Reading the failing tests and tracing the failure.",
            "regular_output": "I am reading the failing test output and tracing the related code path to identify the smallest fix.",
        },
    },
    {
        "id": "ask_clarifying",
        "category": "clarification",
        "prompt": "Make it better.",
        "success_keywords": ["better", "performance", "ui", "bugs", "code"],
        "responses": {
            "super_caveman": "better how?",
            "pure_caveman": "better how? fast, UI, bug, code?",
            "soft_caveman": "better how: performance, UI, bugs, or code?",
            "concise_english": "Better how: performance, UI, bugs, or code simplicity?",
            "regular_output": "I need a concrete target before editing. Do you mean better performance, cleaner UI, fewer bugs, or simpler code?",
        },
    },
    {
        "id": "report_limitation",
        "category": "risk",
        "prompt": "Can you guarantee this is correct?",
        "success_keywords": ["guarantee", "tests", "risk"],
        "responses": {
            "super_caveman": "no. tests pass. risk.",
            "pure_caveman": "no guarantee. tests pass. risk stay.",
            "soft_caveman": "no guarantee. tests pass; edge risk remains.",
            "concise_english": "No guarantee. Targeted tests pass; edge-case risk remains.",
            "regular_output": "I cannot guarantee correctness. The targeted tests pass, but untested edge cases outside the changed path remain possible.",
        },
    },
    {
        "id": "summarize_change",
        "category": "summary",
        "prompt": "What changed?",
        "success_keywords": ["parser", "test", "api"],
        "responses": {
            "super_caveman": "blank reject. test. API same.",
            "pure_caveman": "parser reject blank. test added. API same.",
            "soft_caveman": "parser now rejects blank names; test added; API same.",
            "concise_english": "Parser rejects blank names; regression test added; API unchanged.",
            "regular_output": "I changed the parser to reject blank names earlier, added a regression test for blank input, and left the public API unchanged.",
        },
    },
    {
        "id": "math_result",
        "category": "math",
        "prompt": "What is the token reduction from 230 to 63?",
        "success_keywords": ["72", "reduction"],
        "responses": {
            "super_caveman": "72.6% less.",
            "pure_caveman": "63 vs 230: 72.6% less.",
            "soft_caveman": "me get 72.6% reduction.",
            "concise_english": "That is a 72.6% token reduction.",
            "regular_output": "The reduction from 230 tokens to 63 tokens is 72.6%, computed as `(1 - 63 / 230) * 100`.",
        },
    },
    {
        "id": "code_snippet",
        "category": "code",
        "prompt": "Show the shortest Python check for an empty string.",
        "success_keywords": ["if", "not", "s"],
        "responses": {
            "super_caveman": "`if not s:`",
            "pure_caveman": "use: `if not s:`",
            "soft_caveman": "use `if not s:`.",
            "concise_english": "Use `if not s:`.",
            "regular_output": "In Python, the shortest idiomatic check is `if not s:` because empty strings are falsy.",
        },
    },
    {
        "id": "unicode_edge",
        "category": "edge_case",
        "prompt": "Can the response include unicode safely?",
        "success_keywords": ["unicode", "tokenizer", "test"],
        "responses": {
            "super_caveman": "unicode ok. test.",
            "pure_caveman": "unicode ok. tokenizer test.",
            "soft_caveman": "unicode ok; me test tokenizer.",
            "concise_english": "Unicode is okay; test tokenizer counts.",
            "regular_output": "Unicode can be included safely, but token counts should be measured with the target tokenizer because characters may split differently.",
        },
    },
    {
        "id": "long_context",
        "category": "long_context",
        "prompt": "How should the agent handle a long file before editing?",
        "success_keywords": ["scan", "relevant", "edit"],
        "responses": {
            "super_caveman": "scan. find. edit.",
            "pure_caveman": "scan file. find relevant. edit small.",
            "soft_caveman": "me scan file, find relevant part, edit small.",
            "concise_english": "Scan the file, find the relevant section, then make a small edit.",
            "regular_output": "I should scan the file structure, identify the relevant section, make the smallest scoped edit, and then verify the changed behavior.",
        },
    },
]


STYLE_LABELS = {
    "super_caveman": "Super caveman",
    "pure_caveman": "Pure caveman",
    "soft_caveman": "Somewhat caveman",
    "concise_english": "Concise English",
    "regular_output": "Regular output",
}

STYLE_ORDER = ["super_caveman", "pure_caveman", "soft_caveman", "concise_english", "regular_output"]
BASELINE_STYLE = "regular_output"

COLORS = {
    "super_caveman": "#6B2F1A",
    "pure_caveman": "#B84A2A",
    "soft_caveman": "#D58B2A",
    "concise_english": "#2F80ED",
    "regular_output": "#555555",
}

LATENCY_REPEATS = 200
THROUGHPUT_TRIALS = 7
THROUGHPUT_REPEAT_FACTOR = 250


def markdown_table(frame: pd.DataFrame) -> str:
    columns = list(frame.columns)
    rows = [[str(value) for value in row] for row in frame.itertuples(index=False, name=None)]
    widths = [
        max(len(str(column)), *(len(row[i]) for row in rows)) if rows else len(str(column))
        for i, column in enumerate(columns)
    ]

    def render_row(values: list[str]) -> str:
        return "| " + " | ".join(value.ljust(widths[i]) for i, value in enumerate(values)) + " |"

    header = render_row([str(column) for column in columns])
    divider = "| " + " | ".join("-" * width for width in widths) + " |"
    return "\n".join([header, divider, *(render_row(row) for row in rows)])


def token_count(encoding, text: str) -> int:
    return len(encoding.encode(text))


def keyword_coverage(text: str, keywords: list[str]) -> float:
    lower = text.lower()
    return sum(1 for kw in keywords if kw.lower() in lower) / len(keywords)


def savefig(name: str) -> None:
    plt.tight_layout()
    plt.savefig(FIG / name, dpi=180)
    plt.close()


def bar_labels(ax, values, fmt="{:.1f}", pad=0.5) -> None:
    for i, value in enumerate(values):
        ax.text(i, value + pad, fmt.format(value), ha="center", fontsize=8)


def save_table_image(frame: pd.DataFrame, filename: str, title: str) -> None:
    display = frame.copy()
    display.columns = [column.replace("_", " ").title() for column in display.columns]
    rows = len(display)
    cols = len(display.columns)
    fig_width = max(8, min(20, cols * 1.7))
    fig_height = max(2.4, min(18, rows * 0.38 + 1.4))

    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    ax.axis("off")
    ax.set_title(title, fontsize=16, fontweight="bold", pad=14)

    table = ax.table(
        cellText=display.values,
        colLabels=display.columns,
        cellLoc="center",
        colLoc="center",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1, 1.35)

    for (row, _), cell in table.get_celld().items():
        cell.set_edgecolor("#D0D5DD")
        if row == 0:
            cell.set_facecolor("#344054")
            cell.set_text_props(color="white", weight="bold")
        elif row % 2 == 0:
            cell.set_facecolor("#F8FAFC")
        else:
            cell.set_facecolor("white")

    fig.tight_layout()
    fig.savefig(TABLE_IMG / filename, dpi=220, bbox_inches="tight")
    plt.close(fig)


def build_measurements(encoding) -> pd.DataFrame:
    rows = []
    for scenario in SCENARIOS:
        prompt_tokens = token_count(encoding, scenario["prompt"])
        for style, response in scenario["responses"].items():
            response_tokens = token_count(encoding, response)
            rows.append(
                {
                    "scenario_id": scenario["id"],
                    "category": scenario["category"],
                    "prompt": scenario["prompt"],
                    "prompt_chars": len(scenario["prompt"]),
                    "prompt_tokens": prompt_tokens,
                    "style": style,
                    "style_label": STYLE_LABELS[style],
                    "response": response,
                    "chars": len(response),
                    "tokens": response_tokens,
                    "chars_per_token": len(response) / response_tokens if response_tokens else 0,
                    "tokens_per_char": response_tokens / len(response) if response else 0,
                    "response_to_prompt_token_ratio": response_tokens / prompt_tokens,
                    "keyword_coverage": keyword_coverage(response, scenario["success_keywords"]),
                }
            )
    return pd.DataFrame(rows)


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = (len(ordered) - 1) * pct
    lower = math.floor(idx)
    upper = math.ceil(idx)
    if lower == upper:
        return ordered[int(idx)]
    weight = idx - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


def benchmark_tokenizer(encoding, raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    latency_rows = []
    for row in raw.itertuples(index=False):
        times_ms = []
        token_ids = None
        for _ in range(LATENCY_REPEATS):
            start = time.perf_counter_ns()
            token_ids = encoding.encode(row.response)
            end = time.perf_counter_ns()
            times_ms.append((end - start) / 1_000_000)
        latency_rows.append(
            {
                "scenario_id": row.scenario_id,
                "category": row.category,
                "style": row.style,
                "style_label": row.style_label,
                "bytes": len(row.response.encode("utf-8")),
                "chars": row.chars,
                "tokens": len(token_ids or []),
                "latency_mean_ms": statistics.mean(times_ms),
                "latency_p50_ms": percentile(times_ms, 0.50),
                "latency_p95_ms": percentile(times_ms, 0.95),
                "latency_p99_ms": percentile(times_ms, 0.99),
            }
        )

    latency = pd.DataFrame(latency_rows)

    throughput_rows = []
    groups = [("all", "all", raw)]
    groups.extend((category, "category", frame) for category, frame in raw.groupby("category"))
    groups.extend((style, "style", frame) for style, frame in raw.groupby("style"))

    for group_name, group_type, frame in groups:
        docs = frame["response"].tolist() * THROUGHPUT_REPEAT_FACTOR
        total_bytes = sum(len(text.encode("utf-8")) for text in docs)
        total_chars = sum(len(text) for text in docs)

        for trial in range(THROUGHPUT_TRIALS):
            tracemalloc.start()
            start = time.perf_counter_ns()
            encoded = [encoding.encode(text) for text in docs]
            elapsed_s = (time.perf_counter_ns() - start) / 1_000_000_000
            _, peak_bytes = tracemalloc.get_traced_memory()
            tracemalloc.stop()

            total_tokens = sum(len(ids) for ids in encoded)
            throughput_rows.append(
                {
                    "group_type": group_type,
                    "group": group_name,
                    "trial": trial,
                    "documents": len(docs),
                    "bytes": total_bytes,
                    "chars": total_chars,
                    "tokens": total_tokens,
                    "runtime_s": elapsed_s,
                    "mb_per_s": (total_bytes / 1_000_000) / elapsed_s if elapsed_s else 0,
                    "tokens_per_s": total_tokens / elapsed_s if elapsed_s else 0,
                    "docs_per_s": len(docs) / elapsed_s if elapsed_s else 0,
                    "peak_memory_bytes": peak_bytes,
                    "tokens_per_byte": total_tokens / total_bytes if total_bytes else 0,
                }
            )

    throughput = pd.DataFrame(throughput_rows)
    return latency, throughput


def make_plots(
    joined: pd.DataFrame,
    summary: pd.DataFrame,
    latency: pd.DataFrame,
    throughput: pd.DataFrame,
) -> None:
    plot_summary = summary.set_index("style").loc[STYLE_ORDER].reset_index()
    labels = plot_summary["style_label"]
    colors = [COLORS[s] for s in plot_summary["style"]]

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(labels, plot_summary["mean_tokens"], color=colors)
    ax.set_ylabel("Mean output tokens per turn")
    ax.set_title("Mean tokens by response style")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, plot_summary["mean_tokens"], "{:.1f}", 0.35)
    savefig("01_mean_tokens_by_style.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(labels, plot_summary["total_tokens"], color=colors)
    ax.set_ylabel("Total output tokens")
    ax.set_title("Total tokens across benchmark")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, plot_summary["total_tokens"], "{:.0f}", 2)
    savefig("02_total_tokens_by_style.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(labels, plot_summary["mean_savings_pct"], color=colors)
    ax.set_ylabel("Mean reduction vs regular output (%)")
    ax.set_title("Token reduction from regular output")
    ax.set_ylim(0, max(plot_summary["mean_savings_pct"]) + 10)
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, plot_summary["mean_savings_pct"], "{:.0f}%", 0.9)
    savefig("03_savings_by_style.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(labels, plot_summary["mean_keyword_coverage"], color=colors)
    ax.set_ylabel("Mean keyword coverage proxy")
    ax.set_ylim(0, 1.05)
    ax.set_title("Task-state coverage by style")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, plot_summary["mean_keyword_coverage"], "{:.2f}", 0.02)
    savefig("04_keyword_coverage_by_style.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.scatter(
        plot_summary["mean_tokens"],
        plot_summary["mean_keyword_coverage"],
        s=140,
        color=colors,
    )
    for _, row in plot_summary.iterrows():
        ax.annotate(row["style_label"], (row["mean_tokens"], row["mean_keyword_coverage"]), xytext=(7, 3), textcoords="offset points")
    ax.set_xlabel("Mean output tokens")
    ax.set_ylabel("Mean keyword coverage proxy")
    ax.set_title("Compression vs explicit task-state coverage")
    savefig("05_tokens_vs_coverage_style_frontier.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    for style in STYLE_ORDER:
        subset = joined[joined["style"] == style]
        jitter_y = [y + (0.012 * math.sin(i)) for i, y in enumerate(subset["keyword_coverage"].tolist())]
        ax.scatter(subset["tokens"], jitter_y, label=STYLE_LABELS[style], color=COLORS[style], alpha=0.85, s=55)
    ax.set_xlabel("Output tokens")
    ax.set_ylabel("Keyword coverage proxy")
    ax.set_title("Per-turn token/coverage tradeoff")
    ax.legend(frameon=False, fontsize=8)
    savefig("06_tokens_vs_coverage_points.png")

    scenario_order = [scenario["id"] for scenario in SCENARIOS]
    fig, ax = plt.subplots(figsize=(12, 5.8))
    width = 0.16
    offset_center = (len(STYLE_ORDER) - 1) / 2
    x = range(len(scenario_order))
    for idx, style in enumerate(STYLE_ORDER):
        subset = joined[joined["style"] == style].set_index("scenario_id").loc[scenario_order]
        ax.bar([n + (idx - offset_center) * width for n in x], subset["tokens"], width=width, label=STYLE_LABELS[style], color=COLORS[style])
    ax.set_xticks(list(x))
    ax.set_xticklabels(scenario_order, rotation=35, ha="right")
    ax.set_ylabel("Output tokens")
    ax.set_title("Token usage by scenario")
    ax.legend(frameon=False, fontsize=8, ncol=4)
    savefig("07_tokens_by_scenario.png")

    pivot = joined.pivot(index="scenario_id", columns="style_label", values="tokens")
    pivot = pivot[[STYLE_LABELS[s] for s in STYLE_ORDER]]
    fig, ax = plt.subplots(figsize=(8.8, 6.2))
    im = ax.imshow(pivot.values, aspect="auto", cmap="YlOrRd")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns, rotation=25, ha="right")
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    ax.set_title("Token-count heatmap")
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            ax.text(j, i, int(pivot.iloc[i, j]), ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, label="Tokens")
    savefig("08_token_heatmap.png")

    category_summary = (
        joined.groupby(["category", "style", "style_label"], as_index=False)
        .agg(mean_tokens=("tokens", "mean"))
    )
    categories = sorted(joined["category"].unique())
    fig, ax = plt.subplots(figsize=(11, 5.4))
    width = 0.16
    offset_center = (len(STYLE_ORDER) - 1) / 2
    x = range(len(categories))
    for idx, style in enumerate(STYLE_ORDER):
        subset = category_summary[category_summary["style"] == style].set_index("category").reindex(categories)
        ax.bar([n + (idx - offset_center) * width for n in x], subset["mean_tokens"], width=width, label=STYLE_LABELS[style], color=COLORS[style])
    ax.set_xticks(list(x))
    ax.set_xticklabels(categories, rotation=25, ha="right")
    ax.set_ylabel("Mean output tokens")
    ax.set_title("Mean tokens by benchmark category")
    ax.legend(frameon=False, fontsize=8, ncol=4)
    savefig("09_tokens_by_category.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    data = [joined[joined["style"] == style]["tokens"].tolist() for style in STYLE_ORDER]
    box = ax.boxplot(data, tick_labels=[STYLE_LABELS[s] for s in STYLE_ORDER], patch_artist=True)
    for patch, style in zip(box["boxes"], STYLE_ORDER):
        patch.set_facecolor(COLORS[style])
        patch.set_alpha(0.75)
    ax.set_ylabel("Output tokens")
    ax.set_title("Token distribution by style")
    ax.tick_params(axis="x", rotation=15)
    savefig("10_token_distribution_boxplot.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    for style in STYLE_ORDER:
        values = sorted(joined[joined["style"] == style]["tokens"].tolist())
        cumulative = pd.Series(values).cumsum()
        ax.plot(range(1, len(values) + 1), cumulative, marker="o", label=STYLE_LABELS[style], color=COLORS[style])
    ax.set_xlabel("Turns sorted by token count")
    ax.set_ylabel("Cumulative output tokens")
    ax.set_title("Cumulative token load")
    ax.legend(frameon=False, fontsize=8)
    savefig("11_cumulative_tokens.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.scatter(joined["chars"], joined["tokens"], c=[COLORS[s] for s in joined["style"]], alpha=0.8, s=55)
    ax.set_xlabel("Characters")
    ax.set_ylabel("Tokens")
    ax.set_title("Characters vs tokens")
    savefig("12_chars_vs_tokens.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(labels, plot_summary["mean_chars_per_token"], color=colors)
    ax.set_ylabel("Mean characters per token")
    ax.set_title("Tokenizer compression density")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, plot_summary["mean_chars_per_token"], "{:.2f}", 0.04)
    savefig("13_chars_per_token_by_style.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    reduction = joined[joined["style"] != BASELINE_STYLE].copy()
    for style in STYLE_ORDER:
        if style == BASELINE_STYLE:
            continue
        subset = reduction[reduction["style"] == style].set_index("scenario_id").loc[scenario_order]
        ax.plot(scenario_order, subset["tokens_saved_vs_regular"], marker="o", label=STYLE_LABELS[style], color=COLORS[style])
    ax.set_ylabel("Tokens saved vs regular output")
    ax.set_title("Tokens saved per scenario")
    ax.tick_params(axis="x", rotation=35)
    ax.legend(frameon=False, fontsize=8)
    savefig("14_tokens_saved_by_scenario.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    for style in STYLE_ORDER:
        subset = joined[joined["style"] == style]
        ax.hist(subset["tokens"], bins=8, alpha=0.45, label=STYLE_LABELS[style], color=COLORS[style])
    ax.set_xlabel("Output tokens")
    ax.set_ylabel("Count")
    ax.set_title("Token-count histogram")
    ax.legend(frameon=False, fontsize=8)
    savefig("15_token_histogram.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(labels, plot_summary["mean_response_to_prompt_token_ratio"], color=colors)
    ax.set_ylabel("Mean response tokens / prompt tokens")
    ax.set_title("Response size relative to prompt")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, plot_summary["mean_response_to_prompt_token_ratio"], "{:.2f}", 0.02)
    savefig("16_response_prompt_ratio.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    compression = plot_summary.copy()
    compression["compression_ratio_vs_regular"] = compression["mean_tokens"] / compression.loc[compression["style"] == BASELINE_STYLE, "mean_tokens"].iloc[0]
    ax.bar(labels, compression["compression_ratio_vs_regular"], color=colors)
    ax.set_ylabel("Mean tokens / regular output tokens")
    ax.set_title("Compression ratio vs regular output")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, compression["compression_ratio_vs_regular"], "{:.2f}x", 0.015)
    savefig("17_compression_ratio.png")

    latency_style = (
        latency.groupby(["style", "style_label"], as_index=False)
        .agg(
            latency_mean_ms=("latency_mean_ms", "mean"),
            latency_p50_ms=("latency_p50_ms", "mean"),
            latency_p95_ms=("latency_p95_ms", "mean"),
            latency_p99_ms=("latency_p99_ms", "mean"),
        )
        .set_index("style")
        .loc[STYLE_ORDER]
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(latency_style["style_label"], latency_style["latency_mean_ms"], color=colors)
    ax.set_ylabel("Mean encode latency per response (ms)")
    ax.set_title("Tokenizer latency by response style")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, latency_style["latency_mean_ms"], "{:.4f}", 0.0005)
    savefig("18_latency_mean_by_style.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    x = range(len(STYLE_ORDER))
    width = 0.24
    for idx, metric in enumerate(["latency_p50_ms", "latency_p95_ms", "latency_p99_ms"]):
        ax.bar(
            [n + (idx - 1) * width for n in x],
            latency_style[metric],
            width=width,
            label=metric.replace("latency_", "").replace("_ms", "").upper(),
        )
    ax.set_xticks(list(x))
    ax.set_xticklabels(latency_style["style_label"], rotation=15)
    ax.set_ylabel("Latency per response (ms)")
    ax.set_title("Latency percentiles by style")
    ax.legend(frameon=False)
    savefig("19_latency_percentiles_by_style.png")

    style_throughput = (
        throughput[throughput["group_type"] == "style"]
        .groupby("group", as_index=False)
        .agg(
            mb_per_s=("mb_per_s", "mean"),
            tokens_per_s=("tokens_per_s", "mean"),
            docs_per_s=("docs_per_s", "mean"),
            peak_memory_bytes=("peak_memory_bytes", "mean"),
        )
        .rename(columns={"group": "style"})
        .set_index("style")
        .loc[STYLE_ORDER]
        .reset_index()
    )
    style_throughput["style_label"] = style_throughput["style"].map(STYLE_LABELS)

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(style_throughput["style_label"], style_throughput["mb_per_s"], color=colors)
    ax.set_ylabel("MB/s")
    ax.set_title("Tokenization throughput by style")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, style_throughput["mb_per_s"], "{:.2f}", 0.02)
    savefig("20_throughput_mbs_by_style.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(style_throughput["style_label"], style_throughput["tokens_per_s"], color=colors)
    ax.set_ylabel("Tokens/s")
    ax.set_title("Token throughput by style")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, style_throughput["tokens_per_s"], "{:.0f}", 300)
    savefig("21_throughput_tokens_by_style.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(style_throughput["style_label"], style_throughput["peak_memory_bytes"] / 1024, color=colors)
    ax.set_ylabel("Peak traced memory (KiB)")
    ax.set_title("Peak tokenizer memory by style")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, style_throughput["peak_memory_bytes"] / 1024, "{:.1f}", 1)
    savefig("22_peak_memory_by_style.png")

    category_perf = (
        throughput[throughput["group_type"] == "category"]
        .groupby("group", as_index=False)
        .agg(mb_per_s=("mb_per_s", "mean"), tokens_per_s=("tokens_per_s", "mean"))
        .sort_values("mb_per_s")
    )
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.bar(category_perf["group"], category_perf["mb_per_s"], color="#6C8EBF")
    ax.set_ylabel("MB/s")
    ax.set_title("Domain sensitivity: throughput by category")
    ax.tick_params(axis="x", rotation=30)
    savefig("23_throughput_mbs_by_category.png")

    category_token_pivot = joined.pivot_table(
        index="category", columns="style_label", values="tokens", aggfunc="mean"
    )[[STYLE_LABELS[s] for s in STYLE_ORDER]]
    fig, ax = plt.subplots(figsize=(8.8, 5.6))
    im = ax.imshow(category_token_pivot.values, aspect="auto", cmap="Blues")
    ax.set_xticks(range(len(category_token_pivot.columns)))
    ax.set_xticklabels(category_token_pivot.columns, rotation=25, ha="right")
    ax.set_yticks(range(len(category_token_pivot.index)))
    ax.set_yticklabels(category_token_pivot.index)
    ax.set_title("Domain sensitivity: mean token counts")
    for i in range(category_token_pivot.shape[0]):
        for j in range(category_token_pivot.shape[1]):
            ax.text(j, i, f"{category_token_pivot.iloc[i, j]:.1f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, label="Mean tokens")
    savefig("24_category_token_heatmap.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.scatter(latency["bytes"], latency["latency_mean_ms"], c=[COLORS[s] for s in latency["style"]], alpha=0.8, s=55)
    ax.set_xlabel("Response bytes")
    ax.set_ylabel("Mean encode latency (ms)")
    ax.set_title("Input length versus tokenizer latency")
    savefig("25_length_vs_latency.png")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.scatter(style_throughput["peak_memory_bytes"] / 1024, style_throughput["mb_per_s"], color=colors, s=140)
    for _, row in style_throughput.iterrows():
        ax.annotate(row["style_label"], (row["peak_memory_bytes"] / 1024, row["mb_per_s"]), xytext=(7, 3), textcoords="offset points")
    ax.set_xlabel("Peak traced memory (KiB)")
    ax.set_ylabel("MB/s")
    ax.set_title("Throughput-memory tradeoff")
    savefig("26_throughput_memory_tradeoff.png")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    TABLE_IMG.mkdir(parents=True, exist_ok=True)
    for path in FIG.glob("*.png"):
        path.unlink()
    for path in TABLE_IMG.glob("*.png"):
        path.unlink()

    encoding = tiktoken.get_encoding("o200k_base")
    raw = build_measurements(encoding)
    raw.to_csv(OUT / "token_measurements.csv", index=False)
    latency, throughput = benchmark_tokenizer(encoding, raw)
    latency.to_csv(OUT / "latency_measurements.csv", index=False)
    throughput.to_csv(OUT / "throughput_measurements.csv", index=False)

    baseline = raw[raw["style"] == BASELINE_STYLE][["scenario_id", "tokens"]].rename(
        columns={"tokens": "regular_tokens"}
    )
    joined = raw.merge(baseline, on="scenario_id")
    joined["tokens_saved_vs_regular"] = joined["regular_tokens"] - joined["tokens"]
    joined["token_reduction_pct"] = 100 * (1 - joined["tokens"] / joined["regular_tokens"])
    joined.to_csv(OUT / "token_measurements_with_baseline.csv", index=False)

    summary = (
        joined.groupby(["style", "style_label"], as_index=False)
        .agg(
            mean_tokens=("tokens", "mean"),
            median_tokens=("tokens", "median"),
            total_tokens=("tokens", "sum"),
            mean_savings_pct=("token_reduction_pct", "mean"),
            mean_keyword_coverage=("keyword_coverage", "mean"),
            mean_chars_per_token=("chars_per_token", "mean"),
            mean_response_to_prompt_token_ratio=("response_to_prompt_token_ratio", "mean"),
        )
        .sort_values("mean_tokens")
    )
    summary.to_csv(OUT / "style_summary.csv", index=False)

    category_summary = (
        joined.groupby(["category", "style", "style_label"], as_index=False)
        .agg(
            mean_tokens=("tokens", "mean"),
            total_tokens=("tokens", "sum"),
            mean_reduction_pct=("token_reduction_pct", "mean"),
            mean_keyword_coverage=("keyword_coverage", "mean"),
        )
        .sort_values(["category", "mean_tokens"])
    )
    category_summary.to_csv(OUT / "category_summary.csv", index=False)

    perf_summary = (
        throughput[throughput["group_type"] == "style"]
        .groupby("group", as_index=False)
        .agg(
            mb_per_s=("mb_per_s", "mean"),
            tokens_per_s=("tokens_per_s", "mean"),
            docs_per_s=("docs_per_s", "mean"),
            peak_memory_bytes=("peak_memory_bytes", "mean"),
        )
        .rename(columns={"group": "style"})
    )
    perf_summary["style_label"] = perf_summary["style"].map(STYLE_LABELS)
    perf_summary = perf_summary[["style", "style_label", "mb_per_s", "tokens_per_s", "docs_per_s", "peak_memory_bytes"]]
    perf_summary.to_csv(OUT / "performance_summary.csv", index=False)

    make_plots(joined, summary, latency, throughput)

    save_table_image(
        summary.round(3),
        "01_style_summary_table.png",
        "Style Summary",
    )
    save_table_image(
        category_summary.round(3),
        "02_category_summary_table.png",
        "Category Summary",
    )
    save_table_image(
        perf_summary.assign(peak_memory_kib=perf_summary["peak_memory_bytes"] / 1024)
        .drop(columns=["peak_memory_bytes"])
        .round(3),
        "03_performance_summary_table.png",
        "Tokenizer Performance Summary",
    )
    latency_summary = (
        latency.groupby(["style", "style_label"], as_index=False)
        .agg(
            latency_mean_ms=("latency_mean_ms", "mean"),
            latency_p50_ms=("latency_p50_ms", "mean"),
            latency_p95_ms=("latency_p95_ms", "mean"),
            latency_p99_ms=("latency_p99_ms", "mean"),
        )
        .set_index("style")
        .loc[STYLE_ORDER]
        .reset_index()
    )
    save_table_image(
        latency_summary.round(5),
        "04_latency_summary_table.png",
        "Tokenizer Latency Summary",
    )

    with (OUT / "summary.md").open("w", encoding="utf-8") as f:
        f.write("# Analysis Summary\n\n")
        f.write("## Style summary\n\n")
        f.write(markdown_table(summary.round(3)))
        f.write("\n\n## Category summary\n\n")
        f.write(markdown_table(category_summary.round(3)))
        f.write("\n\n## Tokenizer performance summary\n\n")
        f.write(markdown_table(perf_summary.round(3)))
        f.write("\n\n## Figures\n\n")
        for path in sorted(FIG.glob("*.png")):
            f.write(f"- `{path.name}`\n")
        f.write("\n## Table images\n\n")
        for path in sorted(TABLE_IMG.glob("*.png")):
            f.write(f"- `{path.name}`\n")

    print(f"Wrote {OUT / 'token_measurements.csv'}")
    print(f"Wrote {OUT / 'token_measurements_with_baseline.csv'}")
    print(f"Wrote {OUT / 'style_summary.csv'}")
    print(f"Wrote {OUT / 'category_summary.csv'}")
    print(f"Wrote {OUT / 'latency_measurements.csv'}")
    print(f"Wrote {OUT / 'throughput_measurements.csv'}")
    print(f"Wrote {OUT / 'performance_summary.csv'}")
    print(f"Wrote figures to {FIG}")
    print(f"Wrote table images to {TABLE_IMG}")


if __name__ == "__main__":
    main()
