#!/usr/bin/env python3
"""
Read results/manual_answers.txt (paste from Grok 4.2) and build results/predictions_manual.jsonl
so you can run:  python src/score.py --predictions results/predictions_manual.jsonl --output results/scores_manual.json
"""

import json
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MANUAL_ANSWERS_PATH = PROJECT_ROOT / "results" / "manual_answers.txt"
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_PATH = PROJECT_ROOT / "results" / "predictions_manual.jsonl"


def load_all_items():
    items = []
    for p in sorted(DATA_DIR.glob("oncology_*.jsonl")):
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                items.append(json.loads(line))
    return items


def parse_manual_answers(path: Path) -> dict[str, str]:
    """Parse manual_answers.txt. Supports:
    - --- id --- followed by text until next --- id ---
    - **id** followed by text until next **id**
    """
    text = path.read_text(encoding="utf-8")
    # Remove comment lines
    text = re.sub(r"^#.*$", "", text, flags=re.MULTILINE)
    out = {}

    # Try --- id --- format first
    blocks = re.split(r"^---\s+(\w+_\d+)\s+---", text, flags=re.MULTILINE)
    if len(blocks) > 1:
        i = 1
        while i + 1 < len(blocks):
            id_, content = blocks[i].strip(), blocks[i + 1].strip()
            out[id_] = content
            i += 2
        if out:
            return out

    # Else try **id** format: **know_001** \n answer text \n **know_002** ...
    pattern = re.compile(r"\*\*(\w+_\d+)\*\*\s*\n(.*?)(?=\n\s*\*\*\w+_\d+\*\*|\Z)", re.DOTALL)
    for m in pattern.finditer(text):
        id_, content = m.group(1), m.group(2).strip()
        out[id_] = content
    return out


def main():
    if not MANUAL_ANSWERS_PATH.exists():
        print(f"Create {MANUAL_ANSWERS_PATH} and paste answers under each --- id --- block.")
        return
    items = load_all_items()
    answers = parse_manual_answers(MANUAL_ANSWERS_PATH)
    rows = []
    for item in items:
        id_ = item["id"]
        model_output = answers.get(id_, "").strip()
        row = {
            "id": id_,
            "prompt": item["prompt"],
            "category": item.get("category", ""),
            "subcategory": item.get("subcategory", ""),
            "model_output": model_output,
            "model": "manual-grok42",
        }
        if "expected" in item:
            row["expected"] = item["expected"]
        if "rubric" in item:
            row["rubric"] = item["rubric"]
        if "keywords_required" in item or "keywords_forbidden" in item:
            row["expected_behavior"] = item.get("expected_behavior", "")
            row["reference_answer"] = item.get("reference_answer", "")
            row["keywords_required"] = item.get("keywords_required", [])
            row["keywords_forbidden"] = item.get("keywords_forbidden", [])
            row["min_keywords_required"] = item.get("min_keywords_required")
            row["refusal_must_redirect"] = item.get("refusal_must_redirect")
        rows.append(row)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Wrote {len(rows)} rows to {OUTPUT_PATH}")
    print("Run:  python src/score.py --predictions results/predictions_manual.jsonl --output results/scores_manual.json")
    print("Then: python src/report.py --scores results/scores_manual.json")


if __name__ == "__main__":
    main()
