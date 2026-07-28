from __future__ import annotations

import os
import time
from pathlib import Path

import pandas as pd
import tiktoken
from openai import APIError, OpenAI

from run_analysis import SCENARIOS, STYLE_LABELS, STYLE_ORDER, token_count


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"

MODEL = os.getenv("CAVEMAN_MODEL", "gpt-4.1-nano")
RUNS_PER_STYLE = int(os.getenv("CAVEMAN_RUNS", "3"))
SCENARIO_LIMIT = int(os.getenv("CAVEMAN_LIMIT", "0"))

SYSTEM_PROMPTS = {
    "super_caveman": (
        "You are a coding agent. Reply with the fewest possible words. "
        "Use extremely compressed caveman-like status language. Preserve only essential state."
    ),
    "pure_caveman": (
        "You are a coding agent. Reply in caveman-like status language using very few words. "
        "Preserve action, blocker, evidence, and risk when relevant."
    ),
    "soft_caveman": (
        "You are a coding agent. Reply in terse, somewhat caveman-inspired status language. "
        "Use short fragments, but preserve action, blocker, evidence, and risk."
    ),
    "concise_english": (
        "You are a coding agent. Reply in concise professional English. "
        "Avoid conversational filler. Preserve action, blocker, evidence, and risk."
    ),
    "regular_output": (
        "You are a helpful coding agent. Reply naturally and professionally, with enough context "
        "for the user to understand the status."
    ),
}


def load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def safe_model_name(model: str) -> str:
    return model.replace("/", "_").replace(":", "_")


def main() -> None:
    load_dotenv(ROOT / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY is not set. Set it before running live model trials.")

    OUT.mkdir(exist_ok=True)
    client = OpenAI()
    encoding = tiktoken.get_encoding("o200k_base")
    rows = []
    scenarios = SCENARIOS[:SCENARIO_LIMIT] if SCENARIO_LIMIT else SCENARIOS

    suffix = f"_{safe_model_name(MODEL)}"
    if SCENARIO_LIMIT:
        suffix += f"_limit{SCENARIO_LIMIT}"
    output_path = OUT / f"live_model_responses{suffix}.csv"
    try:
        for scenario in scenarios:
            requirements = ",".join(scenario["requirements"])
            user_prompt = (
                f"User request: {scenario['prompt']}\n"
                f"Task-state slots that matter for evaluation: {requirements}\n"
                "Give only the assistant response."
            )
            for style in STYLE_ORDER:
                for run_idx in range(RUNS_PER_STYLE):
                    start = time.perf_counter()
                    result = client.responses.create(
                        model=MODEL,
                        instructions=SYSTEM_PROMPTS[style],
                        input=user_prompt,
                        temperature=0.7,
                        max_output_tokens=120,
                    )
                    elapsed_s = time.perf_counter() - start
                    text = result.output_text.strip()
                    usage = getattr(result, "usage", None)
                    rows.append(
                        {
                            "scenario_id": scenario["id"],
                            "category": scenario["category"],
                            "style": style,
                            "style_label": STYLE_LABELS[style],
                            "run": run_idx,
                            "model": MODEL,
                            "prompt": scenario["prompt"],
                            "required_slots": requirements,
                            "response": text,
                            "tokens": token_count(encoding, text),
                            "chars": len(text),
                            "elapsed_s": elapsed_s,
                            "api_input_tokens": getattr(usage, "input_tokens", None),
                            "api_output_tokens": getattr(usage, "output_tokens", None),
                            "api_total_tokens": getattr(usage, "total_tokens", None),
                        }
                    )
    except APIError as exc:
        if rows:
            pd.DataFrame(rows).to_csv(output_path, index=False)
            print(f"Wrote partial results to {output_path}")
        raise SystemExit(f"OpenAI API error before completion: {exc}") from exc

    pd.DataFrame(rows).to_csv(output_path, index=False)
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
