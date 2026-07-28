from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from run_analysis import COLORS, STYLE_LABELS, STYLE_ORDER, markdown_table, save_table_image


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
FIG = OUT / "figures"
TABLE_IMG = OUT / "tables"

PRICING = {
    "gpt-4.1-nano": {"input": 0.10, "output": 0.40},
    "gpt-4.1-mini": {"input": 0.40, "output": 1.60},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
}


def savefig(name: str) -> None:
    plt.tight_layout()
    plt.savefig(FIG / name, dpi=190)
    plt.close()


def main() -> None:
    paths = sorted(OUT.glob("live_model_responses_*.csv"))
    paths = [path for path in paths if "limit" not in path.name]
    if not paths and (OUT / "live_model_responses.csv").exists():
        paths = [OUT / "live_model_responses.csv"]
    if not paths:
        raise SystemExit("No live model response CSVs found. Run run_live_model_experiment.py first.")

    df = pd.concat([pd.read_csv(path) for path in paths], ignore_index=True)
    df.to_csv(OUT / "live_model_responses_all.csv", index=False)
    baseline = (
        df[df["style"] == "regular_output"]
        .groupby(["model", "scenario_id", "run"], as_index=False)["tokens"]
        .mean()
        .rename(columns={"tokens": "baseline_tokens"})
    )
    joined = df.merge(baseline, on=["model", "scenario_id", "run"])
    joined["token_reduction_pct"] = 100 * (1 - joined["tokens"] / joined["baseline_tokens"])
    joined.to_csv(OUT / "live_model_measurements.csv", index=False)

    summary = (
        joined.groupby(["model", "style", "style_label"], as_index=False)
        .agg(
            mean_tokens=("tokens", "mean"),
            median_tokens=("tokens", "median"),
            total_tokens=("tokens", "sum"),
            mean_reduction_pct=("token_reduction_pct", "mean"),
            mean_elapsed_s=("elapsed_s", "mean"),
            total_api_input_tokens=("api_input_tokens", "sum"),
            total_api_output_tokens=("api_output_tokens", "sum"),
        )
        .sort_values(["model", "mean_tokens"])
    )
    summary["estimated_cost_usd"] = summary.apply(
        lambda row: row["total_api_input_tokens"] / 1_000_000 * PRICING.get(row["model"], PRICING["gpt-4.1-nano"])["input"]
        + row["total_api_output_tokens"] / 1_000_000 * PRICING.get(row["model"], PRICING["gpt-4.1-nano"])["output"],
        axis=1,
    )
    summary.to_csv(OUT / "live_model_style_summary.csv", index=False)

    category = (
        joined.groupby(["model", "category", "style", "style_label"], as_index=False)
        .agg(
            mean_tokens=("tokens", "mean"),
            mean_reduction_pct=("token_reduction_pct", "mean"),
            mean_elapsed_s=("elapsed_s", "mean"),
        )
        .sort_values(["category", "mean_tokens"])
    )
    category.to_csv(OUT / "live_model_category_summary.csv", index=False)

    model_order = sorted(summary["model"].unique())
    trend = summary.set_index(["model", "style"]).sort_index()
    x = range(len(STYLE_ORDER))
    width = 0.22

    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    for idx, model in enumerate(model_order):
        subset = trend.loc[model].loc[STYLE_ORDER].reset_index()
        ax.bar([n + (idx - 1) * width for n in x], subset["mean_tokens"], width=width, label=model)
    ax.set_xticks(list(x))
    ax.set_xticklabels([STYLE_LABELS[s] for s in STYLE_ORDER], rotation=15)
    ax.set_ylabel("Mean model output tokens")
    ax.set_title("Live model output tokens by protocol and model")
    ax.legend(frameon=False, fontsize=8)
    savefig("07_live_mean_tokens_by_protocol.png")

    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    for idx, model in enumerate(model_order):
        subset = trend.loc[model].loc[STYLE_ORDER].reset_index()
        ax.bar([n + (idx - 1) * width for n in x], subset["mean_reduction_pct"], width=width, label=model)
    ax.set_xticks(list(x))
    ax.set_xticklabels([STYLE_LABELS[s] for s in STYLE_ORDER], rotation=15)
    ax.set_ylabel("Reduction vs verbose regular (%)")
    ax.set_title("Live model token reduction by protocol and model")
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=8)
    savefig("08_live_token_reduction_by_protocol.png")

    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    for idx, model in enumerate(model_order):
        subset = trend.loc[model].loc[STYLE_ORDER].reset_index()
        ax.bar([n + (idx - 1) * width for n in x], subset["mean_elapsed_s"], width=width, label=model)
    ax.set_xticks(list(x))
    ax.set_xticklabels([STYLE_LABELS[s] for s in STYLE_ORDER], rotation=15)
    ax.set_ylabel("Mean elapsed seconds")
    ax.set_title("Live model elapsed time by protocol and model")
    ax.legend(frameon=False, fontsize=8)
    savefig("09_live_elapsed_time_by_protocol.png")

    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    pivot = summary.pivot_table(index="model", columns="style_label", values="mean_tokens")[
        [STYLE_LABELS[s] for s in STYLE_ORDER]
    ]
    im = ax.imshow(pivot.values, aspect="auto", cmap="YlOrRd")
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns, rotation=25, ha="right")
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    ax.set_title("Mean output tokens: model x protocol")
    for i in range(pivot.shape[0]):
        for j in range(pivot.shape[1]):
            ax.text(j, i, f"{pivot.iloc[i, j]:.1f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im, ax=ax, label="Mean tokens")
    savefig("10_live_model_protocol_heatmap.png")

    save_table_image(
        summary[
            [
                "model",
                "style_label",
                "mean_tokens",
                "mean_reduction_pct",
                "mean_elapsed_s",
                "total_api_input_tokens",
                "total_api_output_tokens",
                "estimated_cost_usd",
            ]
        ].round(4),
        "03_live_model_results_table.png",
        "Live Model Results",
    )

    with (OUT / "live_summary.md").open("w", encoding="utf-8") as f:
        f.write("# Live Model Summary\n\n")
        f.write(markdown_table(summary.round(4)))
        f.write("\n\n")
        f.write(f"Estimated total cost: ${summary['estimated_cost_usd'].sum():.4f}\n")

    print(f"Wrote {OUT / 'live_model_measurements.csv'}")
    print(f"Wrote {OUT / 'live_model_style_summary.csv'}")
    print(f"Wrote {OUT / 'live_model_category_summary.csv'}")
    print(f"Wrote {OUT / 'live_summary.md'}")


if __name__ == "__main__":
    main()
