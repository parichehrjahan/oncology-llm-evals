#!/usr/bin/env python3
"""
Read scored results and print a short text report.
Useful for quick checks and for documentation of eval runs.
"""

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Report oncology eval scores")
    parser.add_argument("--scores", "-s", default="results/scores.json", help="Path to scores JSON")
    args = parser.parse_args()

    path = Path(args.scores)
    if not path.exists():
        print(f"File not found: {path}")
        return

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    summary = data.get("summary", {})
    print("=" * 50)
    print("Oncology LLM Eval Report")
    print("=" * 50)
    print(f"Total items:  {summary.get('total', 0)}")
    print(f"Passed:      {summary.get('passed', 0)}")
    print(f"Accuracy:    {summary.get('accuracy', 0):.2%}")
    print()
    print("By category:")
    for cat, v in summary.get("by_category", {}).items():
        print(f"  {cat}: {v['passed']}/{v['total']} ({v['accuracy']:.2%})")
    print("=" * 50)


if __name__ == "__main__":
    main()
