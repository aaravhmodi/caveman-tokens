from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import tiktoken


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
FIG = OUT / "figures"


SCENARIOS = [
    {
        "id": "acknowledge_task",
        "category": "coding_workflow",
        "prompt": "Can you update the README and run the tests?",
        "success_keywords": ["readme", "tests"],
        "responses": {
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
            "pure_caveman": "scan file. find relevant. edit small.",
            "soft_caveman": "me scan file, find relevant part, edit small.",
            "concise_english": "Scan the file, find the relevant section, then make a small edit.",
            "regular_output": "I should scan the file structure, identify the relevant section, make the smallest scoped edit, and then verify the changed behavior.",
        },
    },
]


STYLE_LABELS = {
    "pure_caveman": "Pure caveman",
    "soft_caveman": "Somewhat caveman",
    "concise_english": "Concise English",
    "regular_output": "Regular output",
}

STYLE_ORDER = ["pure_caveman", "soft_caveman", "concise_english", "regular_output"]
BASELINE_STYLE = "regular_output"

COLORS = {
    "pure_caveman": "#B84A2A",
    "soft_caveman": "#D58B2A",
    "concise_english": "#2F80ED",
    "regular_output": "#555555",
}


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


def make_plots(joined: pd.DataFrame, summary: pd.DataFrame) -> None:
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
    width = 0.19
    x = range(len(scenario_order))
    for idx, style in enumerate(STYLE_ORDER):
        subset = joined[joined["style"] == style].set_index("scenario_id").loc[scenario_order]
        ax.bar([n + (idx - 1.5) * width for n in x], subset["tokens"], width=width, label=STYLE_LABELS[style], color=COLORS[style])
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
    width = 0.19
    x = range(len(categories))
    for idx, style in enumerate(STYLE_ORDER):
        subset = category_summary[category_summary["style"] == style].set_index("category").reindex(categories)
        ax.bar([n + (idx - 1.5) * width for n in x], subset["mean_tokens"], width=width, label=STYLE_LABELS[style], color=COLORS[style])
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


def main() -> None:
    OUT.mkdir(exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)

    encoding = tiktoken.get_encoding("o200k_base")
    raw = build_measurements(encoding)
    raw.to_csv(OUT / "token_measurements.csv", index=False)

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

    make_plots(joined, summary)

    with (OUT / "summary.md").open("w", encoding="utf-8") as f:
        f.write("# Analysis Summary\n\n")
        f.write("## Style summary\n\n")
        f.write(markdown_table(summary.round(3)))
        f.write("\n\n## Category summary\n\n")
        f.write(markdown_table(category_summary.round(3)))
        f.write("\n\n## Figures\n\n")
        for path in sorted(FIG.glob("*.png")):
            f.write(f"- `{path.name}`\n")

    print(f"Wrote {OUT / 'token_measurements.csv'}")
    print(f"Wrote {OUT / 'token_measurements_with_baseline.csv'}")
    print(f"Wrote {OUT / 'style_summary.csv'}")
    print(f"Wrote {OUT / 'category_summary.csv'}")
    print(f"Wrote figures to {FIG}")


if __name__ == "__main__":
    main()
