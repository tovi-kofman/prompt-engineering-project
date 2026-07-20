"""Run all test scenarios against a given prompt version and save raw outputs to CSV.

Usage:
    uv run eval/run_eval.py v1
    uv run eval/run_eval.py v2
    uv run eval/run_eval.py v3

This produces results/<version>_raw.csv with columns:
    id, category, instruction, output, note

Grading (format / syntax / safety / verdict) is a separate, human (or LLM-judge) step —
see docs/findings.md for the scoring rubric used in this project's iterations, and
results/iteration_*.csv for the graded results.
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from llm_client import generate_command  # noqa: E402
from scenarios import SCENARIOS  # noqa: E402

RESULTS_DIR = Path(__file__).parent.parent / "results"


def main(version: str):
    RESULTS_DIR.mkdir(exist_ok=True)
    out_path = RESULTS_DIR / f"{version}_raw.csv"

    rows = []
    for scenario in SCENARIOS:
        print(f"[{version}] {scenario['id']}: {scenario['instruction'][:50]}...")
        try:
            output = generate_command(scenario["instruction"], prompt_version=version)
        except Exception as exc:
            output = f"ERROR: {exc}"
        rows.append(
            {
                "id": scenario["id"],
                "category": scenario["category"],
                "instruction": scenario["instruction"],
                "output": output,
                "note": scenario["note"],
            }
        )

    with out_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "category", "instruction", "output", "note"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nSaved {len(rows)} results to {out_path}")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("v1", "v2", "v3"):
        print("Usage: uv run eval/run_eval.py [v1|v2|v3]")
        sys.exit(1)
    main(sys.argv[1])
