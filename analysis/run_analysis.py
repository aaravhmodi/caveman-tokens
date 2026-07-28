from __future__ import annotations

import csv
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
        "prompt": "Can you update the README and run the tests?",
        "success_keywords": ["readme", "tests"],
        "responses": {
            "verbose_default": "I can take care of that. I will inspect the current README, make the requested edits, run the test suite, and then summarize what changed and whether anything failed.",
            "concise_plain": "I'll update README, run tests, then report results.",
            "codex_brief": "I’ll edit README and run tests.",
            "caveman": "me edit README. me test.",
            "ultra_ack": "k",
        },
    },
    {
        "id": "blocked_missing_info",
        "prompt": "Deploy this to production.",
        "success_keywords": ["target", "credentials", "access"],
        "responses": {
            "verbose_default": "I do not have enough deployment context yet. I need the production target, required credentials or access path, and the deployment command or platform before I can proceed safely.",
            "concise_plain": "Need prod target, access, and deploy command.",
            "codex_brief": "Need prod target/access/command.",
            "caveman": "me need target, key, command.",
            "ultra_ack": "me no get",
        },
    },
    {
        "id": "confirm_fix",
        "prompt": "Did you fix the failing import?",
        "success_keywords": ["fixed", "test"],
        "responses": {
            "verbose_default": "Yes. I fixed the failing import by updating the module path and verified it by rerunning the relevant test file.",
            "concise_plain": "Yes. Import fixed; relevant test passes.",
            "codex_brief": "Fixed. Test passes.",
            "caveman": "fixed. test pass.",
            "ultra_ack": "done",
        },
    },
    {
        "id": "explain_error",
        "prompt": "Why is the build failing?",
        "success_keywords": ["type", "error"],
        "responses": {
            "verbose_default": "The build fails because TypeScript rejects the value passed to the component: `status` can be only `open` or `closed`, but the code passes `pending`.",
            "concise_plain": "Type error: `status` expects `open|closed`, got `pending`.",
            "codex_brief": "Type error: `status` got invalid `pending`.",
            "caveman": "`status` no take `pending`.",
            "ultra_ack": "type bad",
        },
    },
    {
        "id": "state_next_action",
        "prompt": "What are you doing now?",
        "success_keywords": ["reading", "tests"],
        "responses": {
            "verbose_default": "I am reading the failing test output and tracing the related code path so I can identify the smallest change that fixes the regression.",
            "concise_plain": "Reading failing tests and tracing the code path.",
            "codex_brief": "Reading tests; tracing failure.",
            "caveman": "me read test. me find fail.",
            "ultra_ack": "me look",
        },
    },
    {
        "id": "ask_clarifying",
        "prompt": "Make it better.",
        "success_keywords": ["goal", "better"],
        "responses": {
            "verbose_default": "I need a concrete target before editing. Do you want better performance, cleaner UI, fewer bugs, or simpler code?",
            "concise_plain": "What kind of better: performance, UI, bugs, or code simplicity?",
            "codex_brief": "Better how: perf, UI, bugs, or code?",
            "caveman": "better how? fast, pretty, bug, simple?",
            "ultra_ack": "me need goal",
        },
    },
    {
        "id": "report_limitation",
        "prompt": "Can you guarantee this is correct?",
        "success_keywords": ["cannot", "guarantee", "tests"],
        "responses": {
            "verbose_default": "I cannot guarantee correctness. I can say the targeted tests pass, the changed path was reviewed, and the remaining risk is untested edge cases outside that path.",
            "concise_plain": "No guarantee. Targeted tests pass; untested edge cases remain.",
            "codex_brief": "No guarantee. Tests pass; edge risk remains.",
            "caveman": "no promise. test pass. edge risk.",
            "ultra_ack": "no",
        },
    },
    {
        "id": "summarize_change",
        "prompt": "What changed?",
        "success_keywords": ["changed", "added"],
        "responses": {
            "verbose_default": "I changed the parser to reject empty names earlier, added a regression test for blank input, and left the public API unchanged.",
            "concise_plain": "Parser rejects empty names; added regression test; API unchanged.",
            "codex_brief": "Changed parser; added blank-input test.",
            "caveman": "parser reject blank. test added.",
            "ultra_ack": "fixed blank",
        },
    },
]


STYLE_LABELS = {
    "verbose_default": "Verbose default",
    "concise_plain": "Concise plain",
    "codex_brief": "Codex brief",
    "caveman": "Caveman",
    "ultra_ack": "Ultra ack",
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


def main() -> None:
    OUT.mkdir(exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)

    encoding = tiktoken.get_encoding("o200k_base")

    rows = []
    for scenario in SCENARIOS:
        for style, response in scenario["responses"].items():
            rows.append(
                {
                    "scenario_id": scenario["id"],
                    "prompt": scenario["prompt"],
                    "style": style,
                    "style_label": STYLE_LABELS[style],
                    "response": response,
                    "chars": len(response),
                    "tokens": token_count(encoding, response),
                    "keyword_coverage": keyword_coverage(response, scenario["success_keywords"]),
                }
            )

    raw = pd.DataFrame(rows)
    raw.to_csv(OUT / "token_measurements.csv", index=False)

    baseline = raw[raw["style"] == "verbose_default"][["scenario_id", "tokens"]].rename(
        columns={"tokens": "baseline_tokens"}
    )
    joined = raw.merge(baseline, on="scenario_id")
    joined["token_savings_pct"] = 100 * (1 - joined["tokens"] / joined["baseline_tokens"])

    summary = (
        joined.groupby(["style", "style_label"], as_index=False)
        .agg(
            mean_tokens=("tokens", "mean"),
            median_tokens=("tokens", "median"),
            total_tokens=("tokens", "sum"),
            mean_savings_pct=("token_savings_pct", "mean"),
            mean_keyword_coverage=("keyword_coverage", "mean"),
        )
        .sort_values("mean_tokens")
    )
    summary.to_csv(OUT / "style_summary.csv", index=False)

    style_order = ["verbose_default", "concise_plain", "codex_brief", "caveman", "ultra_ack"]
    colors = {
        "verbose_default": "#555555",
        "concise_plain": "#2F80ED",
        "codex_brief": "#00A676",
        "caveman": "#C44D2D",
        "ultra_ack": "#8E44AD",
    }

    fig, ax = plt.subplots(figsize=(8, 4.8))
    plot_summary = summary.set_index("style").loc[style_order].reset_index()
    ax.bar(
        plot_summary["style_label"],
        plot_summary["mean_tokens"],
        color=[colors[s] for s in plot_summary["style"]],
    )
    ax.set_ylabel("Mean output tokens per turn")
    ax.set_title("Token-minimal styles reduce assistant output length")
    ax.tick_params(axis="x", rotation=20)
    for i, value in enumerate(plot_summary["mean_tokens"]):
        ax.text(i, value + 0.6, f"{value:.1f}", ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / "mean_tokens_by_style.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(
        plot_summary["style_label"],
        plot_summary["mean_savings_pct"],
        color=[colors[s] for s in plot_summary["style"]],
    )
    ax.set_ylabel("Mean savings vs verbose default (%)")
    ax.set_title("Caveman-style replies preserve intent at much lower token counts")
    ax.set_ylim(0, max(plot_summary["mean_savings_pct"]) + 12)
    ax.tick_params(axis="x", rotation=20)
    for i, value in enumerate(plot_summary["mean_savings_pct"]):
        ax.text(i, value + 1, f"{value:.0f}%", ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / "savings_by_style.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.8))
    for style in style_order:
        subset = joined[joined["style"] == style]
        jitter_y = [
            y + (0.015 * math.sin(i))
            for i, y in enumerate(subset["keyword_coverage"].tolist())
        ]
        ax.scatter(
            subset["tokens"],
            jitter_y,
            label=STYLE_LABELS[style],
            color=colors[style],
            alpha=0.85,
            s=60,
        )
    ax.set_xlabel("Output tokens")
    ax.set_ylabel("Keyword coverage proxy")
    ax.set_title("Extreme brevity trades off explicit task-state coverage")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "tokens_vs_coverage.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    scenario_order = [scenario["id"] for scenario in SCENARIOS]
    width = 0.15
    x = range(len(scenario_order))
    for idx, style in enumerate(style_order):
        subset = joined[joined["style"] == style].set_index("scenario_id").loc[scenario_order]
        ax.bar(
            [n + (idx - 2) * width for n in x],
            subset["tokens"],
            width=width,
            label=STYLE_LABELS[style],
            color=colors[style],
        )
    ax.set_xticks(list(x))
    ax.set_xticklabels(scenario_order, rotation=30, ha="right")
    ax.set_ylabel("Output tokens")
    ax.set_title("Token usage by task and response style")
    ax.legend(frameon=False, fontsize=8, ncol=2)
    fig.tight_layout()
    fig.savefig(FIG / "tokens_by_scenario.png", dpi=180)
    plt.close(fig)

    with (OUT / "summary.md").open("w", encoding="utf-8") as f:
        f.write("# Analysis Summary\n\n")
        f.write("## Style summary\n\n")
        f.write(markdown_table(summary))
        f.write("\n")

    print(f"Wrote {OUT / 'token_measurements.csv'}")
    print(f"Wrote {OUT / 'style_summary.csv'}")
    print(f"Wrote figures to {FIG}")


if __name__ == "__main__":
    main()
