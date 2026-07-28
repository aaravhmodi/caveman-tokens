from __future__ import annotations

import os
import time
from pathlib import Path

import pandas as pd
import tiktoken
from openai import OpenAI

from run_analysis import SCENARIOS, STYLE_LABELS, STYLE_ORDER, token_count


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"

MODEL = os.getenv("CAVEMAN_MODEL", "gpt-4.1-mini")
RUNS_PER_STYLE = int(os.getenv("CAVEMAN_RUNS", "3"))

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


def main() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("OPENAI_API_KEY is not set. Set it before running live model trials.")

    OUT.mkdir(exist_ok=True)
    client = OpenAI()
    encoding = tiktoken.get_encoding("o200k_base")
    rows = []

    for scenario in SCENARIOS:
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
                    }
                )

    frame = pd.DataFrame(rows)
    output_path = OUT / "live_model_responses.csv"
    frame.to_csv(output_path, index=False)
    print(f"Wrote {output_path}")


if __name__ == "__main__":
    main()
