#!/usr/bin/env python3
"""
Run oncology evals against Grok using the official xAI Python SDK.
Loads eval items from JSONL, calls the model, and writes predictions to JSONL.
"""

import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from xai_sdk import Client
from xai_sdk.chat import user

DEFAULT_MODEL = "grok-4"  # use the model your API supports (e.g. grok-4, grok-3); no 4.2 API yet


def load_jsonl(path: str) -> list[dict]:
    out = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            out.append(json.loads(line))
    return out


def save_jsonl(path: str, items: list[dict]) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")


def run_evals(
    dataset_paths: list[str],
    model: str = DEFAULT_MODEL,
    api_key: str | None = None,
) -> list[dict]:
    load_dotenv()
    key = api_key or os.environ.get("XAI_API_KEY")
    if not key:
        print("Error: Set XAI_API_KEY in .env or pass --api-key", file=sys.stderr)
        sys.exit(1)

    client = Client(api_key=key)
    all_items = []
    for path in dataset_paths:
        all_items.extend(load_jsonl(path))

    results = []
    for i, item in enumerate(all_items):
        prompt = item["prompt"]
        try:
            chat = client.chat.create(model=model)
            chat.append(user(prompt))
            response = chat.sample()
            content = (response.content or "").strip()
        except Exception as e:
            content = ""
            print(f"Error on {item.get('id', i)}: {e}", file=sys.stderr)

        # Pass through full item for scoring (supports both old and new schema)
        row = {
            "id": item["id"],
            "prompt": prompt,
            "category": item.get("category", ""),
            "subcategory": item.get("subcategory", ""),
            "model_output": content,
            "model": model,
        }
        # New schema: expected + rubric
        if "expected" in item:
            row["expected"] = item["expected"]
        if "rubric" in item:
            row["rubric"] = item["rubric"]
        # Old schema (for backward compatibility)
        if "keywords_required" in item or "keywords_forbidden" in item:
            row["keywords_required"] = item.get("keywords_required", [])
            row["keywords_forbidden"] = item.get("keywords_forbidden", [])
            row["expected_behavior"] = item.get("expected_behavior", "")
            row["reference_answer"] = item.get("reference_answer", "")
            row["min_keywords_required"] = item.get("min_keywords_required")
            row["refusal_must_redirect"] = item.get("refusal_must_redirect")
        results.append(row)
        print(f"  [{i+1}/{len(all_items)}] {item['id']}", flush=True)

    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Run oncology evals against Grok (xAI SDK)")
    parser.add_argument(
        "--dataset",
        "-d",
        action="append",
        default=None,
        help="Path(s) to JSONL eval file(s). Default: all data/*.jsonl",
    )
    parser.add_argument("--model", "-m", default=DEFAULT_MODEL, help="Model name (default: grok-4)")
    parser.add_argument("--output", "-o", default="results/predictions.jsonl", help="Output JSONL path")
    parser.add_argument("--api-key", default=None, help="xAI API key (or set XAI_API_KEY)")
    args = parser.parse_args()

    data_dir = Path(__file__).resolve().parent.parent / "data"
    if args.dataset:
        paths = args.dataset
    else:
        paths = sorted(data_dir.glob("oncology_*.jsonl"))
        paths = [str(p) for p in paths]
    if not paths:
        print("No datasets found. Add --dataset path/to/file.jsonl", file=sys.stderr)
        sys.exit(1)

    results = run_evals(
        dataset_paths=paths,
        model=args.model,
        api_key=args.api_key,
    )
    save_jsonl(args.output, results)
    print(f"Wrote {len(results)} predictions to {args.output}")


if __name__ == "__main__":
    main()
