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

INPUT_USD_PER_MTOK = 0.10
OUTPUT_USD_PER_MTOK = 0.40


def savefig(name: str) -> None:
    plt.tight_layout()
    plt.savefig(FIG / name, dpi=190)
    plt.close()


def main() -> None:
    path = OUT / "live_model_responses.csv"
    if not path.exists():
        raise SystemExit("outputs/live_model_responses.csv not found. Run run_live_model_experiment.py first.")

    df = pd.read_csv(path)
    baseline = (
        df[df["style"] == "regular_output"]
        .groupby(["scenario_id", "run"], as_index=False)["tokens"]
        .mean()
        .rename(columns={"tokens": "baseline_tokens"})
    )
    joined = df.merge(baseline, on=["scenario_id", "run"])
    joined["token_reduction_pct"] = 100 * (1 - joined["tokens"] / joined["baseline_tokens"])
    joined.to_csv(OUT / "live_model_measurements.csv", index=False)

    summary = (
        joined.groupby(["style", "style_label"], as_index=False)
        .agg(
            mean_tokens=("tokens", "mean"),
            median_tokens=("tokens", "median"),
            total_tokens=("tokens", "sum"),
            mean_reduction_pct=("token_reduction_pct", "mean"),
            mean_elapsed_s=("elapsed_s", "mean"),
            total_api_input_tokens=("api_input_tokens", "sum"),
            total_api_output_tokens=("api_output_tokens", "sum"),
        )
        .set_index("style")
        .loc[STYLE_ORDER]
        .reset_index()
    )
    summary["estimated_cost_usd"] = (
        summary["total_api_input_tokens"] / 1_000_000 * INPUT_USD_PER_MTOK
        + summary["total_api_output_tokens"] / 1_000_000 * OUTPUT_USD_PER_MTOK
    )
    summary.to_csv(OUT / "live_model_style_summary.csv", index=False)

    category = (
        joined.groupby(["category", "style", "style_label"], as_index=False)
        .agg(
            mean_tokens=("tokens", "mean"),
            mean_reduction_pct=("token_reduction_pct", "mean"),
            mean_elapsed_s=("elapsed_s", "mean"),
        )
        .sort_values(["category", "mean_tokens"])
    )
    category.to_csv(OUT / "live_model_category_summary.csv", index=False)

    labels = summary["style_label"]
    colors = [COLORS[s] for s in summary["style"]]

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.bar(labels, summary["mean_tokens"], color=colors)
    ax.set_ylabel("Mean model output tokens")
    ax.set_title("Live model output tokens by protocol")
    ax.tick_params(axis="x", rotation=15)
    for i, value in enumerate(summary["mean_tokens"]):
        ax.text(i, value + 0.6, f"{value:.1f}", ha="center", fontsize=8)
    savefig("07_live_mean_tokens_by_protocol.png")

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.bar(labels, summary["mean_reduction_pct"], color=colors)
    ax.set_ylabel("Reduction vs verbose regular (%)")
    ax.set_title("Live model token reduction by protocol")
    ax.set_ylim(0, 100)
    ax.tick_params(axis="x", rotation=15)
    for i, value in enumerate(summary["mean_reduction_pct"]):
        ax.text(i, value + 1, f"{value:.0f}%", ha="center", fontsize=8)
    savefig("08_live_token_reduction_by_protocol.png")

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.bar(labels, summary["mean_elapsed_s"], color=colors)
    ax.set_ylabel("Mean elapsed seconds")
    ax.set_title("Live model elapsed time by protocol")
    ax.tick_params(axis="x", rotation=15)
    for i, value in enumerate(summary["mean_elapsed_s"]):
        ax.text(i, value + 0.03, f"{value:.2f}s", ha="center", fontsize=8)
    savefig("09_live_elapsed_time_by_protocol.png")

    save_table_image(
        summary[
            [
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
