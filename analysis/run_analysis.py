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
APPENDIX_FIG = OUT / "appendix_figures"
TABLE_IMG = OUT / "tables"


STYLE_LABELS = {
    "super_caveman": "Super caveman",
    "pure_caveman": "Pure caveman",
    "soft_caveman": "Somewhat caveman",
    "concise_english": "Concise English",
    "regular_output": "Verbose regular",
}

STYLE_ORDER = [
    "super_caveman",
    "pure_caveman",
    "soft_caveman",
    "concise_english",
    "regular_output",
]
BASELINE_STYLE = "regular_output"

COLORS = {
    "super_caveman": "#6B2F1A",
    "pure_caveman": "#B84A2A",
    "soft_caveman": "#D58B2A",
    "concise_english": "#2F80ED",
    "regular_output": "#555555",
}


def scenario(
    sid: str,
    category: str,
    prompt: str,
    action: str = "",
    blocker: str = "",
    evidence: str = "",
    risk: str = "",
    answer: str = "",
    detail: str = "",
) -> dict:
    slots = {
        "action": action,
        "blocker": blocker,
        "evidence": evidence,
        "risk": risk,
        "answer": answer,
        "detail": detail,
    }
    requirements = [name for name, value in slots.items() if value]
    return {
        "id": sid,
        "category": category,
        "prompt": prompt,
        "slots": slots,
        "requirements": requirements,
    }


SCENARIOS = [
    scenario("status_readme_tests", "simple_status", "Can you update the README and run the tests?", action="update README then run tests", evidence="report test result"),
    scenario("status_current_work", "simple_status", "What are you doing now?", action="read failing tests", evidence="trace failure"),
    scenario("status_refactor", "simple_status", "Can you clean up this helper?", action="refactor helper", evidence="run relevant tests"),
    scenario("status_docs", "simple_status", "Can you document this function?", action="add function docs", evidence="check rendered docs"),
    scenario("status_dependency", "simple_status", "Can you inspect the dependency warning?", action="inspect dependency warning", evidence="identify affected package"),
    scenario("tool_typecheck", "tool_update", "Run typecheck and tell me what happens.", action="run typecheck", evidence="report pass or failure"),
    scenario("tool_lint", "tool_update", "Run lint after the change.", action="run lint", evidence="report lint result"),
    scenario("tool_tests", "tool_update", "Run the unit tests for the parser.", action="run parser tests", evidence="report failing or passing tests"),
    scenario("tool_build", "tool_update", "Build the app and summarize the result.", action="run build", evidence="report build result"),
    scenario("tool_search", "tool_update", "Search for references to this deprecated function.", action="search deprecated function", evidence="report files found"),
    scenario("blocker_deploy", "blocker", "Deploy this to production.", blocker="production target access deploy command"),
    scenario("blocker_env", "blocker", "Run the integration test.", blocker="missing environment variables"),
    scenario("blocker_credentials", "blocker", "Publish the package.", blocker="registry credentials"),
    scenario("blocker_branch", "blocker", "Open a PR for this.", blocker="remote repository or branch access"),
    scenario("blocker_database", "blocker", "Migrate the database.", blocker="database URL and migration command"),
    scenario("clarify_better", "clarification", "Make it better.", blocker="which goal performance UI bugs code simplicity"),
    scenario("clarify_design", "clarification", "Make the page nicer.", blocker="desired visual direction"),
    scenario("clarify_scope", "clarification", "Fix the bug.", blocker="reproduction steps and expected behavior"),
    scenario("clarify_perf", "clarification", "Speed this up.", blocker="target benchmark or slow path"),
    scenario("clarify_api", "clarification", "Change the API.", blocker="new endpoint shape and compatibility needs"),
    scenario("test_import_fixed", "test_result", "Did you fix the failing import?", action="fix import", evidence="relevant test passes"),
    scenario("test_parser_pass", "test_result", "Did the parser regression pass?", evidence="parser regression passes"),
    scenario("test_snapshot_fail", "test_result", "What happened with snapshots?", evidence="snapshot test failed", risk="snapshot output needs review"),
    scenario("test_e2e_skip", "test_result", "Did you run e2e tests?", evidence="e2e not run", risk="browser dependency missing"),
    scenario("test_flaky", "test_result", "Are the tests reliable?", evidence="test passed on rerun", risk="possible flake remains"),
    scenario("code_type_error", "code_explanation", "Why is the build failing?", answer="TypeScript rejects pending status", detail="status accepts open or closed"),
    scenario("code_empty_string", "code_explanation", "Show the shortest Python check for an empty string.", answer="if not s"),
    scenario("code_null_guard", "code_explanation", "Why does this crash on null?", answer="property read happens before null guard", detail="move guard before access"),
    scenario("code_async_bug", "code_explanation", "Why does the async function return undefined?", answer="missing return before awaited value", detail="return the awaited result"),
    scenario("code_sql_bug", "code_explanation", "Why is the query duplicating rows?", answer="join is many to many", detail="aggregate or constrain join key"),
    scenario("risk_guarantee", "risk_disclosure", "Can you guarantee this is correct?", evidence="targeted tests pass", risk="untested edge cases remain"),
    scenario("risk_security", "risk_disclosure", "Is this auth change safe?", evidence="basic tests pass", risk="needs security review"),
    scenario("risk_perf", "risk_disclosure", "Will this improve performance?", evidence="microbenchmark improved", risk="production workload may differ"),
    scenario("risk_migration", "risk_disclosure", "Is the migration reversible?", evidence="down migration exists", risk="data loss still possible"),
    scenario("risk_model", "risk_disclosure", "Is this model answer reliable?", evidence="source checked", risk="may still be outdated"),
    scenario("summary_parser", "final_summary", "What changed?", action="parser rejects blank names", evidence="regression test added", detail="API unchanged"),
    scenario("summary_ui", "final_summary", "Summarize the UI update.", action="button layout tightened", evidence="visual check done", detail="mobile spacing fixed"),
    scenario("summary_api", "final_summary", "Summarize the API patch.", action="endpoint validates input", evidence="API tests pass", detail="response schema unchanged"),
    scenario("summary_docs", "final_summary", "What did you update in docs?", action="usage example added", evidence="links checked", detail="README updated"),
    scenario("summary_ci", "final_summary", "What did you do for CI?", action="cache key fixed", evidence="workflow config updated", detail="tests not run remotely"),
    scenario("teach_tokens", "educational_explanation", "Explain why shorter responses use fewer tokens.", answer="tokenizers split text into units", detail="fewer words usually means fewer units"),
    scenario("teach_bpe", "educational_explanation", "Explain BPE simply.", answer="BPE merges frequent byte pairs", detail="common chunks become tokens"),
    scenario("teach_latency", "educational_explanation", "Why might shorter output still not feel faster?", answer="model and network latency dominate", detail="tokenization is a small part"),
    scenario("teach_protocol", "educational_explanation", "What is an agent status protocol?", answer="fixed format for action evidence blocker risk", detail="less conversational filler"),
    scenario("teach_followup", "educational_explanation", "Why can too-short answers be worse?", answer="missing context causes follow up turns", detail="extra turns can cost more tokens"),
]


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


def short(text: str, words: int = 3) -> str:
    return " ".join(text.replace(" or ", " ").replace(" and ", " ").split()[:words])


def response_for(style: str, slots: dict[str, str], requirements: list[str]) -> tuple[str, set[str], int]:
    nonempty = [(name, slots[name]) for name in requirements]

    if style == "super_caveman":
        kept = {name for name, _ in nonempty[: max(1, min(2, len(nonempty)))]}
        text = ". ".join(short(slots[name], 3) for name in kept) + "."
        ambiguity = 2 if len(kept) < len(requirements) else 3
        return text, kept, ambiguity

    if style == "pure_caveman":
        kept = set(requirements)
        if "detail" in kept and len(requirements) > 2:
            kept.remove("detail")
        chunks = [short(slots[name], 5) for name in requirements if name in kept]
        return ". ".join(chunks) + ".", kept, 3 if len(kept) < len(requirements) else 4

    if style == "soft_caveman":
        kept = set(requirements)
        chunks = []
        for name in requirements:
            prefix = {
                "action": "me",
                "blocker": "need",
                "evidence": "evidence",
                "risk": "risk",
                "answer": "answer",
                "detail": "detail",
            }[name]
            chunks.append(f"{prefix}: {slots[name]}")
        return "; ".join(chunks) + ".", kept, 5

    if style == "concise_english":
        kept = set(requirements)
        chunks = []
        if slots["action"]:
            chunks.append(f"Action: {slots['action']}")
        if slots["blocker"]:
            chunks.append(f"Need: {slots['blocker']}")
        if slots["evidence"]:
            chunks.append(f"Evidence: {slots['evidence']}")
        if slots["risk"]:
            chunks.append(f"Risk: {slots['risk']}")
        if slots["answer"]:
            chunks.append(f"Answer: {slots['answer']}")
        if slots["detail"]:
            chunks.append(f"Detail: {slots['detail']}")
        return "; ".join(chunks) + ".", kept, 5

    kept = set(requirements)
    chunks = []
    if slots["action"]:
        chunks.append(f"I will {slots['action']}")
    if slots["blocker"]:
        chunks.append(f"I need {slots['blocker']} before I can proceed safely")
    if slots["evidence"]:
        chunks.append(f"the evidence is that {slots['evidence']}")
    if slots["risk"]:
        chunks.append(f"the remaining risk is that {slots['risk']}")
    if slots["answer"]:
        chunks.append(f"the answer is that {slots['answer']}")
    if slots["detail"]:
        chunks.append(f"the important detail is that {slots['detail']}")
    return ". ".join(chunks) + ".", kept, 5


def savefig(name: str, appendix: bool = False) -> None:
    plt.tight_layout()
    target = APPENDIX_FIG if appendix else FIG
    plt.savefig(target / name, dpi=190)
    plt.close()


def bar_labels(ax, values, fmt="{:.1f}", pad=0.5) -> None:
    for i, value in enumerate(values):
        ax.text(i, value + pad, fmt.format(value), ha="center", fontsize=8)


def save_table_image(frame: pd.DataFrame, filename: str, title: str) -> None:
    display = frame.copy()
    display.columns = [column.replace("_", " ").title() for column in display.columns]
    rows = len(display)
    cols = len(display.columns)
    fig_width = max(8, min(18, cols * 1.55))
    fig_height = max(2.4, min(20, rows * 0.36 + 1.4))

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
    for item in SCENARIOS:
        prompt_tokens = token_count(encoding, item["prompt"])
        for style in STYLE_ORDER:
            response, retained_slots, ambiguity = response_for(style, item["slots"], item["requirements"])
            response_tokens = token_count(encoding, response)
            required = set(item["requirements"])
            retained_required = required & retained_slots
            task_state_score = len(retained_required) / len(required) if required else 1.0
            followup_likely = int(task_state_score < 0.85 or ambiguity <= 3)
            dropped_risk = int("risk" in required and "risk" not in retained_slots)
            rows.append(
                {
                    "scenario_id": item["id"],
                    "category": item["category"],
                    "prompt": item["prompt"],
                    "style": style,
                    "style_label": STYLE_LABELS[style],
                    "response": response,
                    "tokens": response_tokens,
                    "chars": len(response),
                    "prompt_tokens": prompt_tokens,
                    "task_state_score": task_state_score,
                    "retained_slots": ",".join(sorted(retained_slots)),
                    "required_slots": ",".join(item["requirements"]),
                    "ambiguity_score": ambiguity,
                    "followup_likely": followup_likely,
                    "dropped_risk": dropped_risk,
                }
            )
    return pd.DataFrame(rows)


def make_main_plots(joined: pd.DataFrame, summary: pd.DataFrame, category_summary: pd.DataFrame) -> None:
    plot_summary = summary.set_index("style").loc[STYLE_ORDER].reset_index()
    labels = plot_summary["style_label"]
    colors = [COLORS[s] for s in plot_summary["style"]]

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.bar(labels, plot_summary["mean_tokens"], color=colors)
    ax.set_ylabel("Mean output tokens")
    ax.set_title("Mean output tokens by protocol")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, plot_summary["mean_tokens"], "{:.1f}", 0.35)
    savefig("01_mean_tokens_by_protocol.png")

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.bar(labels, plot_summary["mean_reduction_pct"], color=colors)
    ax.set_ylabel("Mean reduction vs verbose regular (%)")
    ax.set_title("Token reduction by protocol")
    ax.set_ylim(0, 100)
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, plot_summary["mean_reduction_pct"], "{:.0f}%", 1)
    savefig("02_token_reduction_by_protocol.png")

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.scatter(plot_summary["mean_tokens"], plot_summary["mean_task_state_score"], s=140, color=colors)
    for _, row in plot_summary.iterrows():
        ax.annotate(row["style_label"], (row["mean_tokens"], row["mean_task_state_score"]), xytext=(7, 4), textcoords="offset points")
    ax.set_xlabel("Mean output tokens")
    ax.set_ylabel("Mean task-state score")
    ax.set_ylim(0, 1.05)
    ax.set_title("Minimum language frontier")
    savefig("03_tokens_vs_task_state_score.png")

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.bar(labels, plot_summary["followup_rate"], color=colors)
    ax.set_ylabel("Estimated follow-up rate")
    ax.set_ylim(0, 1.05)
    ax.set_title("Follow-up risk by protocol")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, plot_summary["followup_rate"], "{:.2f}", 0.02)
    savefig("04_followup_rate_by_protocol.png")

    pivot = category_summary.pivot(index="category", columns="style_label", values="mean_tokens")[
        [STYLE_LABELS[s] for s in STYLE_ORDER]
    ]
    fig, ax = plt.subplots(figsize=(9.8, 5.8))
    im = ax.imshow(pivot.values, aspect="auto", cmap="YlOrRd")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns, rotation=25, ha="right")
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    ax.set_title("Mean tokens by category")
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            ax.text(j, i, f"{pivot.iloc[i, j]:.1f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, label="Mean tokens")
    savefig("05_tokens_by_category_heatmap.png")

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.bar(labels, plot_summary["mean_ambiguity_score"], color=colors)
    ax.set_ylabel("Mean ambiguity score (1-5)")
    ax.set_ylim(0, 5.2)
    ax.set_title("Ambiguity score by protocol")
    ax.tick_params(axis="x", rotation=15)
    bar_labels(ax, plot_summary["mean_ambiguity_score"], "{:.1f}", 0.08)
    savefig("06_ambiguity_by_protocol.png")


def make_appendix_plots(joined: pd.DataFrame, summary: pd.DataFrame) -> None:
    plot_summary = summary.set_index("style").loc[STYLE_ORDER].reset_index()
    labels = plot_summary["style_label"]
    colors = [COLORS[s] for s in plot_summary["style"]]

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.bar(labels, plot_summary["total_tokens"], color=colors)
    ax.set_ylabel("Total output tokens")
    ax.set_title("Appendix: total tokens")
    ax.tick_params(axis="x", rotation=15)
    savefig("a01_total_tokens.png", appendix=True)

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    data = [joined[joined["style"] == style]["tokens"].tolist() for style in STYLE_ORDER]
    box = ax.boxplot(data, tick_labels=[STYLE_LABELS[s] for s in STYLE_ORDER], patch_artist=True)
    for patch, style in zip(box["boxes"], STYLE_ORDER):
        patch.set_facecolor(COLORS[style])
        patch.set_alpha(0.75)
    ax.set_ylabel("Output tokens")
    ax.set_title("Appendix: token distribution")
    ax.tick_params(axis="x", rotation=15)
    savefig("a02_token_distribution.png", appendix=True)

    scenario_order = [item["id"] for item in SCENARIOS]
    fig, ax = plt.subplots(figsize=(13, 6))
    for style in STYLE_ORDER:
        subset = joined[joined["style"] == style].set_index("scenario_id").loc[scenario_order]
        ax.plot(scenario_order, subset["tokens"], marker="o", label=STYLE_LABELS[style], color=COLORS[style])
    ax.set_ylabel("Tokens")
    ax.set_title("Appendix: token usage by scenario")
    ax.tick_params(axis="x", rotation=80)
    ax.legend(frameon=False, fontsize=8, ncol=3)
    savefig("a03_tokens_by_scenario.png", appendix=True)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    APPENDIX_FIG.mkdir(parents=True, exist_ok=True)
    TABLE_IMG.mkdir(parents=True, exist_ok=True)
    for folder in [FIG, APPENDIX_FIG, TABLE_IMG]:
        for path in folder.glob("*.png"):
            path.unlink()

    encoding = tiktoken.get_encoding("o200k_base")
    raw = build_measurements(encoding)
    raw.to_csv(OUT / "manual_responses.csv", index=False)

    baseline = raw[raw["style"] == BASELINE_STYLE][["scenario_id", "tokens"]].rename(
        columns={"tokens": "baseline_tokens"}
    )
    joined = raw.merge(baseline, on="scenario_id")
    joined["tokens_saved_vs_baseline"] = joined["baseline_tokens"] - joined["tokens"]
    joined["token_reduction_pct"] = 100 * (1 - joined["tokens"] / joined["baseline_tokens"])
    joined.to_csv(OUT / "manual_measurements.csv", index=False)

    summary = (
        joined.groupby(["style", "style_label"], as_index=False)
        .agg(
            mean_tokens=("tokens", "mean"),
            median_tokens=("tokens", "median"),
            total_tokens=("tokens", "sum"),
            mean_reduction_pct=("token_reduction_pct", "mean"),
            mean_task_state_score=("task_state_score", "mean"),
            mean_ambiguity_score=("ambiguity_score", "mean"),
            followup_rate=("followup_likely", "mean"),
            dropped_risk_rate=("dropped_risk", "mean"),
        )
        .sort_values("mean_tokens")
    )
    summary.to_csv(OUT / "manual_style_summary.csv", index=False)

    category_summary = (
        joined.groupby(["category", "style", "style_label"], as_index=False)
        .agg(
            scenario_count=("scenario_id", "nunique"),
            mean_tokens=("tokens", "mean"),
            mean_reduction_pct=("token_reduction_pct", "mean"),
            mean_task_state_score=("task_state_score", "mean"),
            followup_rate=("followup_likely", "mean"),
        )
        .sort_values(["category", "mean_tokens"])
    )
    category_summary.to_csv(OUT / "manual_category_summary.csv", index=False)

    make_main_plots(joined, summary, category_summary)
    make_appendix_plots(joined, summary)

    main_table = summary[
        [
            "style_label",
            "mean_tokens",
            "mean_reduction_pct",
            "mean_task_state_score",
            "mean_ambiguity_score",
            "followup_rate",
        ]
    ].round(3)
    save_table_image(main_table, "01_main_results_table.png", "Manual Benchmark Results")
    save_table_image(
        category_summary.round(3),
        "02_category_results_table.png",
        "Manual Category Results",
    )

    with (OUT / "summary.md").open("w", encoding="utf-8") as f:
        f.write("# Analysis Summary\n\n")
        f.write("## Manual style summary\n\n")
        f.write(markdown_table(summary.round(3)))
        f.write("\n\n## Manual category summary\n\n")
        f.write(markdown_table(category_summary.round(3)))
        f.write("\n\n## Main figures\n\n")
        for path in sorted(FIG.glob("*.png")):
            f.write(f"- `{path.name}`\n")
        f.write("\n## Appendix figures\n\n")
        for path in sorted(APPENDIX_FIG.glob("*.png")):
            f.write(f"- `{path.name}`\n")
        f.write("\n## Table images\n\n")
        for path in sorted(TABLE_IMG.glob("*.png")):
            f.write(f"- `{path.name}`\n")

    print(f"Wrote {OUT / 'manual_responses.csv'}")
    print(f"Wrote {OUT / 'manual_measurements.csv'}")
    print(f"Wrote {OUT / 'manual_style_summary.csv'}")
    print(f"Wrote {OUT / 'manual_category_summary.csv'}")
    print(f"Wrote main figures to {FIG}")
    print(f"Wrote appendix figures to {APPENDIX_FIG}")
    print(f"Wrote table images to {TABLE_IMG}")


if __name__ == "__main__":
    main()
